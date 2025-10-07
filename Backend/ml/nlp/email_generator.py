"""
Simulation Email Generator using DistilGPT2
"""

import logging
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

from .email_cleaner import clean_email

logger = logging.getLogger(__name__)

class SimulationEmailGenerator:
    """Generate phishing simulation emails using DistilGPT2"""

    def __init__(self, model_name: str = "distilgpt2"):
        self.model_name = model_name
        self.max_length = 200
        self.tokenizer = None
        self.model = None
        self._load_model()

    def _load_model(self):
        try:
            logger.info(f"Loading DistilGPT2 model: {self.model_name}")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_name)

            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token

            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise

    def generate_email(self,
                       department: str,
                       difficulty: str,
                       risk_level: str,
                       goal: str,
                       custom_prompt: str = "") -> dict:
        """
        Generate email using guided settings + admin prompt
        """

        if not self.model or not self.tokenizer:
            raise RuntimeError("Model not loaded")

        # Build merged prompt
        prompt = self._build_prompt(department, difficulty, risk_level, goal, custom_prompt)

        try:
            inputs = self.tokenizer.encode(prompt, return_tensors="pt", max_length=512, truncation=True)

            with torch.no_grad():
                outputs = self.model.generate(
                    inputs,
                    max_length=inputs.shape[1] + self.max_length,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id
                )

            text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            generated_content = text[len(prompt):].strip()

            # Split subject/body
            subject, body = self._extract_subject_body(generated_content, department)
            email = {"subject": subject, "body": body, "metadata": {"model_used": self.model_name}}

            # Clean and add metadata
            return clean_email(email)

        except Exception as e:
            logger.error(f"Email generation failed: {e}")
            return clean_email({
                "subject": f"Action Required - {department}",
                "body": "This is a fallback simulation email.",
                "metadata": {"model_used": "fallback"}
            })

    def _build_prompt(self, department, difficulty, risk_level, goal, custom_prompt):
        base_prompt = (
            f"Generate a phishing simulation email for the {department} department.\n"
            f"Risk Level: {risk_level}\n"
            f"Difficulty: {difficulty}\n"
            f"Goal: {goal}\n\n"
        )

        if custom_prompt:
            base_prompt += f"Custom Instructions: {custom_prompt}\n\n"

        base_prompt += (
            "Requirements:\n"
            "- Include subject line and email body\n"
            "- Use professional but persuasive language\n"
            "- Include safe call-to-action links\n"
        )
        return base_prompt

    def _extract_subject_body(self, text, department):
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        subject = ""
        body_lines = []

        for line in lines:
            if line.lower().startswith("subject:"):
                subject = line[len("subject:"):].strip()
            else:
                body_lines.append(line)

        if not subject:
            subject = f"Important Notice for {department} Department"

        body = "\n".join(body_lines) if body_lines else "Please review this important notice."
        return subject, body

