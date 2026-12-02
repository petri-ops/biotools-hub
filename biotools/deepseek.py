"""Minimal DeepSeek OpenAI-compatible client used by survey and interpretation."""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from typing import Any

import requests

from .core.errors import LLMError


@dataclass
class ChatResult:
    content: str
    model: str
    usage: dict[str, Any] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict)


def parse_json_content(content: str) -> Any:
    text = content.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    for opener, closer in (("{", "}"), ("[", "]")):
        start = text.find(opener)
        end = text.rfind(closer)
        if start >= 0 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                continue
    raise LLMError(f"model did not return valid JSON: {text[:300]}")


class DeepSeekClient:
    def __init__(
        self,
        api_key: str | None,
        base_url: str = "https://api.deepseek.com",
        *,
        timeout: int = 180,
        max_retries: int = 3,
    ):
        if not api_key:
            raise LLMError(
                "DEEPSEEK_API_KEY is not configured. Add it to .env or the environment."
            )
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    @property
    def chat_url(self) -> str:
        return f"{self.base_url}/chat/completions"

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def list_models(self) -> list[str]:
        try:
            response = requests.get(
                f"{self.base_url}/models",
                headers=self._headers(),
                timeout=min(self.timeout, 30),
            )
        except requests.RequestException as exc:
            raise LLMError(f"cannot reach DeepSeek API: {exc}") from exc
        if response.status_code == 401:
            raise LLMError("DeepSeek API key is invalid or missing (HTTP 401)")
        if response.status_code >= 400:
            raise LLMError(
                f"DeepSeek /models failed: HTTP {response.status_code} "
                f"{response.text[:200]}"
            )
        data = response.json()
        return [item.get("id", "") for item in data.get("data", []) if item.get("id")]

    def chat(
        self,
        *,
        model: str,
        messages: list[dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 4096,
        json_mode: bool = False,
        thinking: bool | str | None = None,
        reasoning_effort: str | None = None,
    ) -> ChatResult:
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if thinking is not None:
            mode = (
                ("enabled" if thinking else "disabled")
                if isinstance(thinking, bool)
                else str(thinking)
            )
            if mode not in ("enabled", "disabled"):
                raise LLMError(f"thinking must be enabled/disabled, got {mode!r}")
            # DeepSeek V4: thinking is a request-level mode, not a separate model ID.
            payload["thinking"] = {"type": mode}
        if reasoning_effort:
            if reasoning_effort not in ("none", "low", "high", "max"):
                raise LLMError(
                    f"reasoning_effort must be none/low/high/max, got {reasoning_effort!r}"
                )
            payload["reasoning_effort"] = reasoning_effort
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.post(
                    self.chat_url,
                    headers=self._headers(),
                    json=payload,
                    timeout=self.timeout,
                )
            except requests.RequestException as exc:
                last_error = exc
                if attempt < self.max_retries:
                    time.sleep(2**attempt)
                    continue
                raise LLMError(f"DeepSeek request failed: {exc}") from exc

            if response.status_code == 400 and json_mode:
                # Some models reject response_format; retry once with prompt-only JSON.
                payload.pop("response_format", None)
                json_mode = False
                continue
            if response.status_code in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                time.sleep(min(2**attempt, 20))
                continue
            if response.status_code == 401:
                raise LLMError("DeepSeek API key is invalid or missing (HTTP 401)")
            if response.status_code >= 400:
                raise LLMError(
                    f"DeepSeek request failed: HTTP {response.status_code} "
                    f"{response.text[:400]}"
                )
            data = response.json()
            try:
                content = data["choices"][0]["message"]["content"]
            except (KeyError, IndexError, TypeError) as exc:
                raise LLMError(f"unexpected DeepSeek response: {data}") from exc
            return ChatResult(
                content=content,
                model=data.get("model", model),
                usage=data.get("usage", {}),
                raw=data,
            )
        raise LLMError(f"DeepSeek request failed after retries: {last_error}")


def client_from_settings(settings: Any) -> DeepSeekClient:
    return DeepSeekClient(
        settings.deepseek_api_key,
        settings.deepseek_base_url,
    )
