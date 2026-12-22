"""Voight provider profile for Hermes Agent."""

import json
import urllib.request

from hermes_cli.version_info import hermes_user_agent
from providers import register_provider
from providers.base import LazyHeaders, ProviderProfile

BASE_URL = "https://gateway.voight.xyz/v1"

# Hermes needs at least this much context, so smaller models stay out of the picker.
MIN_CONTEXT = 64_000

# Used when the live catalog cannot be read. Values match GET /v1/models.
_CONTEXT = {
    "qwen/qwen3.8-27b": 131_072,
    "qwen/qwen4-35b-a3b": 131_072,
    "z-ai/glm-5.4": 1_000_000,
    "z-ai/glm-5.3-flash": 1_000_000,
    "z-ai/glm-4.7": 200_000,
    "google/gemini-4-carbon": 1_048_576,
    "google/gemini-4-neon": 1_048_576,
    "google/gemini-helium": 1_048_576,
    "google/gemini-4-hydrogen": 1_048_576,
    "google/gemini-3.8-flash": 1_048_576,
    "google/gemini-3.6-flash": 1_048_576,
    "google/gemini-3.1-pro-preview": 200_000,
    "google/gemini-3-flash-preview": 1_048_576,
    "google/gemini-3.5-flash-lite": 1_048_576,
    "google/gemini-3.1-flash-lite": 1_048_576,
}


class VoightProfile(ProviderProfile):
    """Reads models and context windows from Voight's public catalog."""

    def _catalog(self, base_url: str | None, timeout: float) -> dict[str, int]:
        """Model id -> context window. The catalog is public, so no key is sent."""
        url = (base_url or self.base_url).rstrip("/") + "/models"
        request = urllib.request.Request(url, headers={"Accept": "application/json", **self.default_headers})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            items = json.load(response)["data"]
        return {item["id"]: int(item.get("context_length") or 0) for item in items}

    def fetch_models(
        self, *, api_key: str | None = None, base_url: str | None = None, timeout: float = 8.0
    ) -> list[str] | None:
        try:
            catalog = self._catalog(base_url, timeout)
        except Exception:
            return None  # Hermes falls back to fallback_models
        return [model for model, context in catalog.items() if context >= MIN_CONTEXT] or None

    def live_context_length(self, model: str, *, api_key: str = "", base_url: str = "") -> int | None:
        """Covers models added to Voight after this version was released."""
        if model in _CONTEXT:
            return _CONTEXT[model]
        try:
            return self._catalog(base_url, 5.0).get(model) or None
        except Exception:
            return None


register_provider(
    VoightProfile(
        name="voight",
        aliases=("voight-gateway",),
        display_name="Voight",
        description="Voight (open and frontier models with one key, OpenAI-compatible API)",
        signup_url="https://dashboard.voight.xyz/keys",
        # API key first; the trailing *_BASE_URL entry is the base-URL override (Hermes convention).
        env_vars=("VOIGHT_API_KEY", "VOIGHT_BASE_URL"),
        base_url=BASE_URL,
        auth_type="api_key",
        default_headers=LazyHeaders({"User-Agent": lambda: hermes_user_agent("HermesAgent")}),
        fallback_models=tuple(_CONTEXT),
        # Voight's API takes text only for now, including for models that read images elsewhere.
        supports_vision_tool_messages=False,
        model_capabilities={
            model: {"context_window": context, "supports_tools": True, "supports_vision": False}
            for model, context in _CONTEXT.items()
        },
    )
)
