"""
watsonx_client.py — Reusable IBM watsonx.ai client
Shared between Flask (app.py) and Streamlit (streamlit_app.py)
"""

import os
import requests
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()

WATSONX_API_KEY    = os.getenv("WATSONX_API_KEY",    "lYer_GOWwKdDMmeEUbO6CUfc_G7U7k7hY0_nGaCURFwg")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "b731dbce-c267-49c6-8f3f-7f41de2a4c5e")
WATSONX_URL        = os.getenv("WATSONX_URL",        "https://us-south.ml.cloud.ibm.com")
WATSONX_MODEL      = os.getenv("WATSONX_MODEL",      "ibm/granite-3-3-8b-instruct")
IAM_TOKEN_URL      = "https://iam.cloud.ibm.com/identity/token"

SYSTEM_PROMPT = (
    "You are an Intelligent Market Research Assistant powered by IBM watsonx.ai. "
    "You specialize in analyzing market trends, competitor activity, customer sentiment, "
    "and demand forecasting. Provide concise, data-driven, and professional insights. "
    "Format responses with clear structure using line breaks and bullet points where helpful. "
    "Always ground your analysis in real market dynamics and business strategy."
)


class WatsonXClient:
    """Thin wrapper around the IBM watsonx.ai REST API."""

    def __init__(
        self,
        api_key:    str = WATSONX_API_KEY,
        project_id: str = WATSONX_PROJECT_ID,
        url:        str = WATSONX_URL,
        model_id:   str = WATSONX_MODEL,
    ):
        self.api_key    = api_key
        self.project_id = project_id
        self.url        = url.rstrip("/")
        self.model_id   = model_id
        self._token: str | None = None

    # ── Authentication ────────────────────────────────────────────────────────
    def get_token(self) -> str:
        """Fetch a fresh IBM Cloud IAM Bearer token."""
        resp = requests.post(
            IAM_TOKEN_URL,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                "apikey":     self.api_key,
            },
            timeout=20,
        )
        resp.raise_for_status()
        self._token = resp.json()["access_token"]
        return self._token

    # ── Chat ──────────────────────────────────────────────────────────────────
    def chat(
        self,
        prompt:  str,
        history: list[dict] | None = None,
        max_new_tokens: int   = 1024,
        temperature:    float = 0.7,
        top_p:          float = 0.9,
    ) -> str:
        """
        Send a prompt to the WatsonX chat API.

        Args:
            prompt:         The user's message.
            history:        Optional list of prior {"role": ..., "content": ...} turns.
            max_new_tokens: Maximum tokens to generate.
            temperature:    Sampling temperature.
            top_p:          Nucleus sampling parameter.

        Returns:
            The model's reply as a string.
        """
        token = self.get_token()

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        if history:
            for turn in history[-10:]:
                messages.append({"role": turn["role"], "content": turn["content"]})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model_id":   self.model_id,
            "project_id": self.project_id,
            "messages":   messages,
            "parameters": {
                "max_new_tokens": max_new_tokens,
                "temperature":    temperature,
                "top_p":          top_p,
            },
        }

        resp = requests.post(
            f"{self.url}/ml/v1/text/chat?version=2024-05-31",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type":  "application/json",
                "Accept":        "application/json",
            },
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()

        choices = data.get("choices", [])
        if choices:
            return choices[0].get("message", {}).get("content", "No response received.")
        return "No response received from IBM watsonx.ai."

    # ── Text generation (non-chat) ────────────────────────────────────────────
    def generate(
        self,
        prompt:         str,
        max_new_tokens: int   = 512,
        temperature:    float = 0.5,
    ) -> str:
        """Single-turn text generation (non-chat) via WatsonX text generation API."""
        token = self.get_token()

        payload = {
            "model_id":   self.model_id,
            "project_id": self.project_id,
            "input":      f"{SYSTEM_PROMPT}\n\nUser: {prompt}\n\nAssistant:",
            "parameters": {
                "max_new_tokens": max_new_tokens,
                "temperature":    temperature,
            },
        }

        resp = requests.post(
            f"{self.url}/ml/v1/text/generation?version=2024-05-31",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type":  "application/json",
                "Accept":        "application/json",
            },
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()

        results = data.get("results", [])
        if results:
            return results[0].get("generated_text", "No response received.")
        return "No response received from IBM watsonx.ai."

    def __repr__(self) -> str:
        return f"WatsonXClient(model={self.model_id!r}, project={self.project_id[:8]}...)"


# Module-level singleton for convenience
_default_client: WatsonXClient | None = None


def get_client() -> WatsonXClient:
    """Return (and cache) the module-level default WatsonXClient."""
    global _default_client
    if _default_client is None:
        _default_client = WatsonXClient()
    return _default_client


def quick_chat(prompt: str, history: list[dict] | None = None) -> str:
    """Convenience function: send a message and get a reply."""
    return get_client().chat(prompt, history=history)
