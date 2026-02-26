"""
AI service layer for summarization, explanation, and Q&A generation.
Falls back to deterministic local logic when API keys are not configured.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable
import json
import re
from urllib import request as urllib_request
from urllib.error import URLError, HTTPError

from django.conf import settings


@dataclass
class AIResult:
    text: str
    provider: str
    optimized: bool = True


class AIService:
    def __init__(self):
        self.ai_provider = getattr(settings, "AI_PROVIDER", "auto").lower()
        self.openai_api_key = getattr(settings, "OPENAI_API_KEY", "")
        self.anthropic_api_key = getattr(settings, "ANTHROPIC_API_KEY", "")
        self.tinyllama_endpoint = getattr(
            settings, "TINYLLAMA_ENDPOINT", "http://localhost:8080/completion"
        )
        self.tinyllama_model = getattr(settings, "TINYLLAMA_MODEL", "")
        self.tinyllama_timeout = int(getattr(settings, "TINYLLAMA_TIMEOUT", 20))

    def summarize_notes(self, notes: Iterable[str], length: str = "medium") -> AIResult:
        note_text = "\n\n".join([n.strip() for n in notes if n and n.strip()])
        trimmed = self._trim_text(note_text, 5000)
        prompt = (
            "Summarize these notes with key takeaways and concise bullets. "
            f"Preferred length: {length}.\n\n{trimmed}"
        )
        return self._generate(prompt, fallback=self._fallback_summary(trimmed, length))

    def explain_content(self, content: str, level: str = "beginner") -> AIResult:
        trimmed = self._trim_text(content, 4000)
        prompt = (
            "Explain the following content clearly for a "
            f"{level} audience. Include examples when useful.\n\n{trimmed}"
        )
        return self._generate(prompt, fallback=self._fallback_explanation(trimmed, level))

    def generate_qa(self, content: str, count: int = 5) -> AIResult:
        count = max(1, min(count, 10))
        trimmed = self._trim_text(content, 5000)
        prompt = (
            f"Generate {count} question-answer pairs from the content below. "
            "Return concise, high-value questions and answers.\n\n"
            f"{trimmed}"
        )
        return self._generate(prompt, fallback=self._fallback_qa(trimmed, count))

    def _generate(self, prompt: str, fallback: str) -> AIResult:
        if self.ai_provider == "tinyllama":
            response = self._generate_with_tinyllama(prompt)
            if response:
                return AIResult(text=response, provider="tinyllama")
            return AIResult(text=fallback, provider="local-fallback")

        if self.ai_provider == "openai" and self.openai_api_key:
            response = self._generate_with_openai(prompt)
            if response:
                return AIResult(text=response, provider="openai")
            return AIResult(text=fallback, provider="local-fallback")

        if self.ai_provider == "anthropic" and self.anthropic_api_key:
            response = self._generate_with_anthropic(prompt)
            if response:
                return AIResult(text=response, provider="anthropic")
            return AIResult(text=fallback, provider="local-fallback")

        if self.ai_provider == "auto":
            response = self._generate_with_tinyllama(prompt)
            if response:
                return AIResult(text=response, provider="tinyllama")

        if self.openai_api_key:
            response = self._generate_with_openai(prompt)
            if response:
                return AIResult(text=response, provider="openai")

        if self.anthropic_api_key:
            response = self._generate_with_anthropic(prompt)
            if response:
                return AIResult(text=response, provider="anthropic")

        return AIResult(text=fallback, provider="local-fallback")

    def _generate_with_tinyllama(self, prompt: str) -> str | None:
        payload = {
            "prompt": prompt,
            "temperature": 0.3,
            "n_predict": 600,
            "stream": False,
        }
        if self.tinyllama_model:
            payload["model"] = self.tinyllama_model

        req = urllib_request.Request(
            self.tinyllama_endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib_request.urlopen(req, timeout=self.tinyllama_timeout) as response:
                body = response.read().decode("utf-8")
            data = json.loads(body)
            if isinstance(data, dict):
                if data.get("content"):
                    return str(data["content"]).strip()
                if data.get("response"):
                    return str(data["response"]).strip()
                choices = data.get("choices")
                if isinstance(choices, list) and choices:
                    candidate = choices[0]
                    if isinstance(candidate, dict):
                        if candidate.get("text"):
                            return str(candidate["text"]).strip()
                        message = candidate.get("message")
                        if isinstance(message, dict) and message.get("content"):
                            return str(message["content"]).strip()
            return None
        except (
            HTTPError,
            URLError,
            TimeoutError,
            ValueError,
            json.JSONDecodeError,
            ConnectionError,
            OSError,
        ):
            return None

    def _generate_with_openai(self, prompt: str) -> str | None:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.openai_api_key)
            completion = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a concise learning assistant."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=600,
            )
            return completion.choices[0].message.content or ""
        except Exception:
            return None

    def _generate_with_anthropic(self, prompt: str) -> str | None:
        try:
            from anthropic import Anthropic

            client = Anthropic(api_key=self.anthropic_api_key)
            response = client.messages.create(
                model="claude-3-5-haiku-latest",
                max_tokens=700,
                temperature=0.3,
                messages=[{"role": "user", "content": prompt}],
            )
            text_chunks = [b.text for b in response.content if getattr(b, "type", "") == "text"]
            return "\n".join(text_chunks).strip()
        except Exception:
            return None

    def _trim_text(self, text: str, limit: int) -> str:
        cleaned = re.sub(r"\s+", " ", text or "").strip()
        if len(cleaned) <= limit:
            return cleaned
        return cleaned[:limit] + "..."

    def _fallback_summary(self, text: str, length: str) -> str:
        if not text:
            return "No notes provided for summarization."

        sentences = re.split(r"(?<=[.!?])\s+", text)
        size_map = {"short": 3, "medium": 5, "detailed": 8}
        take = size_map.get(length, 5)
        picked = [s for s in sentences if s][:take]

        bullets = "\n".join(f"- {line}" for line in picked)
        return "Summary:\n" + bullets

    def _fallback_explanation(self, text: str, level: str) -> str:
        if not text:
            return "No content provided for explanation."

        prefix = {
            "beginner": "Simple explanation:",
            "intermediate": "Intermediate explanation:",
            "advanced": "Advanced explanation:",
        }.get(level, "Explanation:")

        return f"{prefix}\n{text[:1200]}"

    def _fallback_qa(self, text: str, count: int) -> str:
        if not text:
            return "No content provided to generate Q&A."

        chunks = [chunk.strip() for chunk in re.split(r"[.!?]", text) if chunk.strip()]
        lines = []
        for idx in range(min(count, len(chunks))):
            base = chunks[idx]
            lines.append(f"Q{idx + 1}: What is a key idea from this section?")
            lines.append(f"A{idx + 1}: {base[:180]}")
        return "\n".join(lines)
