import json
from typing import Any

from backend.core.config import get_settings


class LLMService:
    """Gemini wrapper with deterministic demo fallback for local development."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._model = None
        if self.settings.gemini_api_key:
            try:
                import google.generativeai as genai

                genai.configure(api_key=self.settings.gemini_api_key)
                self._model = genai.GenerativeModel(self.settings.gemini_model)
            except Exception:
                self._model = None

    def generate_json(self, prompt: str, fallback: dict[str, Any]) -> dict[str, Any]:
        if not self._model:
            return fallback
        try:
            response = self._model.generate_content(
                f"{prompt}\nReturn only valid JSON without markdown fences."
            )
            return json.loads(response.text)
        except Exception:
            return fallback

    def generate_text(self, prompt: str, fallback: str) -> str:
        if not self._model:
            return fallback
        try:
            response = self._model.generate_content(prompt)
            return response.text.strip()
        except Exception:
            return fallback
