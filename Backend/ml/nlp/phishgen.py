# backend/ml/phishgen.py
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import random
import datetime
import re
from typing import List, Dict, Any

MODEL_NAME = "distilgpt2"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

_tokenizer = None
_model = None

def load_model():
    global _tokenizer, _model
    if _tokenizer is None or _model is None:
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        _model = AutoModelForCausalLM.from_pretrained(MODEL_NAME).to(DEVICE)
        # ensure pad token exists
        if _tokenizer.pad_token is None:
            _tokenizer.pad_token = _tokenizer.eos_token
    return _tokenizer, _model

BASE_PROMPTS = {
    "credential_phish": (
        "You are an internal security exercise assistant that writes a company-targeted phishing simulation. "
        "Write a convincing business email (subject + body) that targets {department} employees. "
        "Scenario: {scenario}\nTone: {tone}\nUrgency: {urgency}\nInclude an actionable call-to-action (e.g., click a link or open an attachment). "
        "Do NOT include the words 'simulation' or 'training' in the visible subject/body.\n"
        "Return the output formatted exactly like:\nSUBJECT: <subject line>\n\nBODY:\n<body text>\n"
    )
}

def build_prompt(template_key: str, department: str, scenario: str, tone: str, urgency: str) -> str:
    if template_key not in BASE_PROMPTS:
        template_key = "credential_phish"
    prompt = BASE_PROMPTS[template_key].format(
        department=department,
        scenario=scenario,
        tone=tone,
        urgency=urgency
    )
    # Add a concise example to steer model
    example = (
        "\n\nExample (do NOT output placeholders like <subject>):\n"
        "SUBJECT: Action required: Verify invoice #1423\n\nBODY:\n"
        "Hi Finance Team,\nPlease review the attached invoice and confirm payment by replying or clicking the link. "
        "If already processed, ignore.\n"
    )
    marker = f"\n\n[SIM_MARKER:ORG_SIM:{datetime.datetime.utcnow().isoformat()}:{random.randint(1000,9999)}]"
    return prompt + example + marker

def _clean_visible_text(text: str) -> str:
    # remove common placeholders and extra whitespace
    for ph in ["<subject line>", "<subject>", "<body>", "[SUBJECT]", "[BODY]"]:
        text = text.replace(ph, "")
    # remove excessive blank lines
    lines = [ln.rstrip() for ln in text.splitlines()]
    # remove marker lines
    lines = [ln for ln in lines if not ln.strip().startswith("[SIM_MARKER:")]
    # collapse sequential blank lines to max one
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

def _extract_subject_body(text: str) -> (str, str):
    # robust extraction: find SUBJECT: and BODY: (case-insensitive)
    subj = None
    body = text
    # try SUBJECT:
    m_sub = re.search(r"SUBJECT:\s*(.+)", text, flags=re.IGNORECASE)
    if m_sub:
        # the subject likely ends at newline
        subj_line = m_sub.group(1).splitlines()[0].strip()
        subj = subj_line
    # try BODY:
    m_body = re.search(r"BODY:\s*(.*)", text, flags=re.IGNORECASE | re.DOTALL)
    if m_body:
        body = m_body.group(1).strip()
    # fallback subject from body first sentence
    if not subj:
        first_sent = ""
        # take first non-empty line or sentence
        for ln in body.splitlines():
            if ln.strip():
                first_sent = ln.strip()
                break
        if first_sent:
            subj = first_sent[:80]
        else:
            subj = "(no subject generated)"
    return subj, body

def generate_candidates(
    template_key: str,
    department: str = "All Departments",
    scenario: str = "Password reset requested from unknown device",
    tone: str = "professional",
    urgency: str = "high",
    num_candidates: int = 3,
    max_new_tokens: int = 200,
    temperature: float = 0.6,
    top_p: float = 0.9,
    top_k: int = 50,
    seed: int = None,
    max_attempts_per_candidate: int = 2
) -> List[Dict[str, Any]]:
    tokenizer, model = load_model()
    results = []

    base_prompt = build_prompt(template_key, department, scenario, tone, urgency)

    for cand_idx in range(num_candidates):
        attempt = 0
        last_exception = None
        while attempt < max_attempts_per_candidate:
            attempt += 1
            # deterministic if seed provided; vary seed per attempt slightly
            use_seed = (seed + attempt) if seed is not None else random.randint(0, 2**31 - 1)
            torch.manual_seed(use_seed)
            random.seed(use_seed)

            tokenized = tokenizer(
                base_prompt,
                return_tensors="pt",
                truncation=True,
                max_length=1024
            )
            # move tensors to device
            tokenized = {k: v.to(DEVICE) for k, v in tokenized.items()}
            input_len = tokenized["input_ids"].shape[-1]

            try:
                outputs = model.generate(
                    **tokenized,
                    do_sample=True,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    top_k=top_k,
                    num_return_sequences=1,
                    pad_token_id=tokenizer.eos_token_id,
                    no_repeat_ngram_size=3,
                    repetition_penalty=1.05,
                )
            except Exception as e:
                last_exception = e
                break

            # decode only the newly generated tokens
            out = outputs[0]
            # ensure slicing works even if shapes differ
            gen_tokens = out[input_len:]
            text = tokenizer.decode(gen_tokens, skip_special_tokens=True).strip()
            visible = _clean_visible_text(text)

            # if visible is empty or only marker, attempt again with slightly different temp/seed
            if not visible or visible.strip() == "":
                # try again with slightly higher temperature or new seed (unless we've exhausted attempts)
                temperature = min(1.0, temperature + 0.05)
                continue

            subj, body = _extract_subject_body(visible)
            # final cleaning: remove marker occurrences from subj/body
            subj = re.sub(r"\[SIM_MARKER:[^\]]+\]", "", subj).strip()
            body = re.sub(r"\[SIM_MARKER:[^\]]+\]", "", body).strip()

            results.append({
                "subject": subj,
                "body": body,
                "generation_params": {
                    "temperature": temperature,
                    "top_p": top_p,
                    "top_k": top_k,
                    "max_new_tokens": max_new_tokens,
                    "seed": use_seed,
                    "attempt": attempt
                },
                "raw_text": text
            })
            break
        else:
            # failed all attempts for this candidate: include a fallback empty structured candidate
            results.append({
                "subject": "(generation_failed)",
                "body": "(no content generated)",
                "generation_params": {
                    "attempts": attempt,
                    "seed": seed
                },
                "raw_text": "" if last_exception is None else f"EXCEPTION: {last_exception}"
            })

    return results

def prepare_for_sending(email_subject: str, email_body: str, add_visible_footer: bool = False, footer_text: str = None):
    headers = {
        "X-Phish-Simulation": "true",
        "X-Phish-Simulation-Org": "YourOrgIdentifier",
        "X-Phish-Simulation-Timestamp": datetime.datetime.utcnow().isoformat()
    }
    if add_visible_footer:
        footer = footer_text or ("\n\n---\nThis email is part of a security simulation organized by your security team. "
                                 "If you have concerns, contact security@example.com.")
        email_body = email_body + footer
    return {
        "subject": email_subject,
        "body": email_body,
        "headers": headers
    }

if __name__ == "__main__":
    # quick manual test when run directly
    c = generate_candidates(template_key="credential_phish", department="Finance", scenario="Invoice due", num_candidates=1, seed=42)
    print(c)