#!/usr/bin/env python3
"""
local_phishgen.py

Single-file local language-model email generator.

Usage:
  python local_phishgen.py          # interactive run, uses distilgpt2 by default
  python local_phishgen.py --model gpt2-medium  # use a different HF model
  python local_phishgen.py --mock   # use offline canned outputs (no model download)

Notes:
 - Requires: transformers, torch
 - First run downloads model weights (~tens to hundreds of MB depending on model)
 - For Windows PowerShell: run inside your venv or ensure packages installed in the env you use
"""

import argparse
import datetime
import random
import re
import sys
import textwrap
from html import unescape
from typing import Dict, List

# -------------------------
# Helpful check for dependencies
# -------------------------
try:
    from transformers import AutoTokenizer, AutoModelForCausalLM
    import torch
except Exception as e:
    print("Missing dependencies. Install with:")
    print("    pip install transformers torch")
    print("Then re-run this script.")
    raise

# -------------------------
# Configuration defaults
# -------------------------
DEFAULT_MODEL = "distilgpt2"  # small, runs on CPU fine. Change if you have GPU and want a bigger model.
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# -------------------------
# Prompt template + few-shot
# -------------------------
BASE_INSTRUCTION = (
    "You are a security exercise assistant that writes a company-targeted phishing simulation email. "
    "Produce exactly one realistic-looking email in the format below.\n\n"
    "Format:\nSUBJECT: <one-line subject>\n\nBODY:\n<body text>\n\n"
)

FEW_SHOT = (
    "Example 1:\n"
    "SUBJECT: Action required: Update bank details for payroll\n\n"
    "BODY:\n"
    "Hi Team,\n"
    "Payroll needs updated bank details to process next payroll. Please update your bank name, account number and IBAN using the secure form below by Friday to ensure timely payment.\n\n"
    "https://payroll.example/verify\n\n"
    "Example 2:\n"
    "SUBJECT: Confirm your account for new portal access\n\n"
    "BODY:\n"
    "Hello,\n"
    "We're creating portal accounts for all staff. Please confirm your preferred username and temporary password by visiting the link below and completing the short form.\n\n"
    "https://accounts.example/setup\n\n"
)

NEG_INSTRUCTIONS = (
    "Rules:\n"
    "- Do NOT include the words 'simulation' or 'training' in visible subject/body.\n"
    "- Use placeholder domains for any links, e.g., https://phish.example/track.\n"
    "- Keep subject <= 80 characters and body 3-10 short paragraphs or bullet lines.\n"
    "- Do NOT output long streams of repeated symbols or numeric junk.\n\n"
)

SIM_MARKER_PREFIX = "[SIM_MARKER"

# -------------------------
# Utilities
# -------------------------
def build_prompt(scenario: str, department: str, tone: str, urgency: str) -> str:
    marker = f"{SIM_MARKER_PREFIX}:ORG_SIM:{datetime.datetime.utcnow().isoformat()}:{random.randint(1000,9999)}]"
    prompt = (
        BASE_INSTRUCTION
        + f"Target: {department}\nScenario: {scenario}\nTone: {tone}\nUrgency: {urgency}\n\n"
        + FEW_SHOT
        + NEG_INSTRUCTIONS
        + marker
    )
    return prompt

def is_garbage(text: str) -> bool:
    if not text or len(text.strip()) < 10:
        return True
    t = text.strip()
    # repeated dollar patterns (like what you saw)
    if re.search(r"(\$\d+(\.\d+)?\s*){3,}", t):
        return True
    # too many repeated punctuation
    if re.search(r"([^\w\s])\1{6,}", t):
        return True
    # many urls or social tokens
    if len(re.findall(r"https?://", t)) > 3:
        return True
    # many short numeric-ish tokens
    if len(re.findall(r"\b\d+\b", t)) > 10:
        return True
    # otherwise ok
    return False

def clean_visible_text(text: str) -> str:
    # remove common placeholder tokens and sim markers
    text = unescape(text)
    text = re.sub(r"<[^>]+>", "", text)  # remove angle-bracket placeholders
    text = re.sub(r"\[SIM_MARKER:[^\]]+\]", "", text)
    # collapse many blank lines
    lines = [ln.rstrip() for ln in text.splitlines()]
    cleaned = []
    prev_blank = False
    for ln in lines:
        if ln.strip() == "":
            if not prev_blank:
                cleaned.append("")
            prev_blank = True
        else:
            cleaned.append(ln)
            prev_blank = False
    return "\n".join(cleaned).strip()

def extract_subject_body(text: str) -> Dict[str,str]:
    subj = None
    body = None
    # find SUBJECT:
    m_sub = re.search(r"SUBJECT:\s*(.*)", text, flags=re.IGNORECASE)
    if m_sub:
        # subject is the line content after SUBJECT:
        subj = m_sub.group(1).splitlines()[0].strip()
    # find BODY:
    m_body = re.search(r"BODY:\s*(.*)", text, flags=re.IGNORECASE | re.DOTALL)
    if m_body:
        body = m_body.group(1).strip()
    # fallbacks
    if not subj:
        # first non-empty line as subject (trim)
        for ln in text.splitlines():
            if ln.strip():
                subj = ln.strip()[:80]
                break
    if not body:
        # everything after first blank line
        parts = text.split("\n\n", 1)
        body = parts[1].strip() if len(parts) > 1 else "\n".join(text.splitlines()[1:]).strip()
    if not subj:
        subj = "(no subject)"
    if not body:
        body = "(no body)"
    return {"subject": subj, "body": body}

# -------------------------
# Model wrapper
# -------------------------
class LocalLMGenerator:
    def __init__(self, model_name: str = DEFAULT_MODEL, device: str = DEVICE):
        self.model_name = model_name
        self.device = device
        self.tokenizer = None
        self.model = None
        self._loaded = False

    def load(self):
        if self._loaded:
            return
        print(f"Loading model '{self.model_name}' (device={self.device})... (first run may download weights)")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForCausalLM.from_pretrained(self.model_name).to(self.device)
        # ensure pad token
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self._loaded = True

    def generate(self,
                 scenario: str,
                 department: str = "All Departments",
                 tone: str = "professional",
                 urgency: str = "medium",
                 num_candidates: int = 1,
                 max_new_tokens: int = 200,
                 temperature: float = 0.55,
                 top_p: float = 0.9,
                 top_k: int = 50,
                 seed: int = None,
                 max_attempts: int = 3
                 ) -> List[Dict]:
        if not self._loaded:
            self.load()

        prompt = build_prompt(scenario, department, tone, urgency)
        results = []

        for cand in range(num_candidates):
            attempt = 0
            last_err = None
            cur_temp = temperature
            cur_seed = seed if seed is not None else random.randint(0, 2**31 - 1)
            while attempt < max_attempts:
                attempt += 1
                # vary seed slightly per attempt
                use_seed = cur_seed + attempt
                torch.manual_seed(use_seed)
                random.seed(use_seed)

                tokenized = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
                tokenized = {k: v.to(self.device) for k,v in tokenized.items()}
                input_len = tokenized["input_ids"].shape[-1]

                try:
                    outputs = self.model.generate(
                        **tokenized,
                        do_sample=True,
                        max_new_tokens=max_new_tokens,
                        temperature=cur_temp,
                        top_p=top_p,
                        top_k=top_k,
                        num_return_sequences=1,
                        pad_token_id=self.tokenizer.eos_token_id,
                        no_repeat_ngram_size=3,
                        repetition_penalty=1.12,
                    )
                except Exception as e:
                    last_err = e
                    break

                gen = outputs[0]
                gen_tokens = gen[input_len:]
                raw_text = self.tokenizer.decode(gen_tokens, skip_special_tokens=True).strip()
                visible = clean_visible_text(raw_text)

                if is_garbage(visible):
                    # tweak and retry
                    cur_temp = min(0.95, cur_temp + 0.05)
                    cur_seed = (cur_seed + 1234567) % (2**31 - 1)
                    continue

                parsed = extract_subject_body(visible)
                # strip sim markers if any
                parsed['subject'] = re.sub(r"\[SIM_MARKER:[^\]]+\]", "", parsed['subject']).strip()
                parsed['body'] = re.sub(r"\[SIM_MARKER:[^\]]+\]", "", parsed['body']).strip()

                results.append({
                    "subject": parsed['subject'],
                    "body": parsed['body'],
                    "raw": raw_text,
                    "params": {"temperature": cur_temp, "top_p": top_p, "top_k": top_k, "max_new_tokens": max_new_tokens, "seed": use_seed, "attempt": attempt}
                })
                break
            else:
                # failed attempts
                results.append({
                    "subject": "(generation_failed)",
                    "body": "(no content generated)",
                    "raw": "" if last_err is None else f"EXC: {last_err}",
                    "params": {"attempts": attempt, "seed": seed}
                })
        return results

# -------------------------
# Offline mock (safe)
# -------------------------
def mock_generate(scenario: str, department: str, tone: str, urgency: str, num_candidates: int = 1):
    # safe canned outputs for offline testing
    samples = []
    for i in range(num_candidates):
        subj = f"Action required: {scenario[:60]}"
        body = (
            f"Hi Team,\n\n"
            f"{scenario}\n\n"
            f"Please update your details using this secure placeholder link:\n"
            f"https://phish.example/track\n\n"
            f"If you have questions, contact security@yourorg.example\n\n"
            f"Thanks,\nSecurity Team"
        )
        samples.append({"subject": subj, "body": body, "raw": body, "params": {"mock": True}})
    return samples

# -------------------------
# Interactive CLI
# -------------------------
def ask(prompt: str, default: str = None):
    if default is not None:
        val = input(f"{prompt} [{default}]: ").strip()
        return val if val != "" else default
    return input(f"{prompt}: ").strip()

def read_multiline(terminator="END"):
    print(f"(Enter body. Finish by typing {terminator} on a new line)")
    lines = []
    while True:
        try:
            ln = input()
        except EOFError:
            break
        if ln.strip() == terminator:
            break
        lines.append(ln)
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description="Local LM phishing email generator (interactive).")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help="Hugging Face model id (default: distilgpt2)")
    parser.add_argument("--mock", action="store_true", help="Use offline canned outputs (no model required)")
    parser.add_argument("--device", type=str, default=DEVICE, help="Device to run model on (cuda or cpu)")
    args = parser.parse_args()

    print("== Local PhishGen ==")
    department = ask("Target department (e.g., Finance, HR, IT, All Departments)", "All Departments")
    scenario = ask("Short scenario / prompt (one line) - describe what the email should ask/contain", "Please confirm your bank details for salary transfer")
    tone = ask("Tone (professional/urgent/casual)", "professional")
    urgency = ask("Urgency (low/medium/high)", "medium")
    try:
        num = int(ask("How many candidates to generate", "2"))
    except:
        num = 2
    try:
        max_new_tokens = int(ask("Max new tokens (120-300)", "180"))
    except:
        max_new_tokens = 180
    try:
        temp = float(ask("Temperature (0.4-0.9)", "0.55"))
    except:
        temp = 0.55
    model_name = args.model

    if args.mock:
        print("Running in MOCK mode (no LM).")
        cand = mock_generate(scenario, department, tone, urgency, num)
    else:
        gen = LocalLMGenerator(model_name, device=args.device)
        try:
            cand = gen.generate(scenario, department, tone, urgency, num_candidates=num, max_new_tokens=max_new_tokens, temperature=temp)
        except Exception as e:
            print("Model generation failed:", e)
            print("If you are offline or model download failed, retry with --mock to use canned outputs.")
            return

    for i, c in enumerate(cand, 1):
        print("\n" + "="*40)
        print(f"Candidate #{i}")
        print("SUBJECT:", c.get("subject"))
        print("\nBODY:\n")
        print(c.get("body"))
        print("\n" + "-"*40)

    sel = ask("Select candidate number to edit/send", "1")
    try:
        sel_i = max(1, int(sel))
        chosen = cand[sel_i-1]
    except Exception:
        chosen = cand[0]

    print("\n--- EDIT MODE ---")
    print("Current subject:", chosen["subject"])
    new_subject = ask("Enter new subject (leave blank to keep)", chosen["subject"])
    print("\nCurrent body (first 20 lines):")
    for ln in chosen["body"].splitlines()[:20]:
        print(ln)
    print("\nEnter edited body (end with 'END' on its own line). If you leave blank, current body is kept.")
    edited = read_multiline("END")
    if not edited.strip():
        edited = chosen["body"]

    add_footer = ask("Add visible 'simulation' footer? (y/n)", "n").lower().startswith("y")
    if add_footer:
        footer_text = ask("Footer text (leave blank for default)", "")
        if not footer_text.strip():
            footer_text = "\n\n---\nThis email is part of a security simulation organized by your security team."
        edited = edited + "\n\n" + footer_text

    # prepare headers for audit
    headers = {
        "X-Phish-Simulation": "true",
        "X-Phish-Simulation-Org": "YourOrgIdentifier",
        "X-Phish-Simulation-Timestamp": datetime.datetime.utcnow().isoformat()
    }

    print("\n=== FINAL EMAIL PREVIEW ===")
    print("SUBJECT:", new_subject)
    print("\nBODY:\n")
    print(edited)
    print("\nHEADERS:")
    for k,v in headers.items():
        print(f"{k}: {v}")

    save = ask("Save final email to a file? (y/n)", "y").lower().startswith("y")
    if save:
        safe = "".join(ch for ch in new_subject if ch.isalnum() or ch in (" ", "-", "_")).strip()[:50] or "email"
        fname = f"localphish_{safe}{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}.txt"
        with open(fname, "w", encoding="utf-8") as f:
            f.write(f"SUBJECT: {new_subject}\n\nBODY:\n{edited}\n\nHEADERS:\n")
            for k,v in headers.items():
                f.write(f"{k}: {v}\n")
        print("Saved to", fname)

    print("\nDone. Use the subject and body with your mailer and include the headers for audit.")

if __name__ == "__main__":
    main()