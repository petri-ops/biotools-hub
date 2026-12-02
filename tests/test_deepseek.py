from __future__ import annotations

import json

import requests

from biotools.core.config import load_settings
from biotools.deepseek import DeepSeekClient


class _Response:
    status_code = 200
    text = ""

    def json(self):
        return {
            "model": "deepseek-flash",
            "choices": [{"message": {"content": json.dumps({"ok": True})}}],
            "usage": {"total_tokens": 3},
        }


def test_current_model_defaults(monkeypatch, tmp_path):
    for name in (
        "DEEPSEEK_MODEL",
        "DEEPSEEK_PRO_MODEL",
        "DEEPSEEK_REASONER_MODEL",
        "BIOTOOLS_MODEL_DISCOVER",
        "BIOTOOLS_MODEL_VERIFY",
        "BIOTOOLS_MODEL_ENRICH",
    ):
        monkeypatch.delenv(name, raising=False)
    settings = load_settings(runs_dir=tmp_path / "runs", cache_dir=tmp_path / "cache")
    assert settings.deepseek_model == "deepseek-flash"
    assert settings.deepseek_pro_model == "deepseek-v4-pro"
    assert settings.model_discover == "deepseek-flash"
    assert settings.model_verify == "deepseek-v4-pro"
    assert settings.model_enrich == "deepseek-flash"


def test_retired_model_names_are_migrated(monkeypatch, tmp_path):
    monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-chat")
    monkeypatch.setenv("DEEPSEEK_REASONER_MODEL", "deepseek-reasoner")
    monkeypatch.setenv("BIOTOOLS_MODEL_VERIFY", "deepseek-reasoner")
    settings = load_settings(runs_dir=tmp_path / "runs", cache_dir=tmp_path / "cache")
    assert settings.deepseek_model == "deepseek-flash"
    assert settings.deepseek_pro_model == "deepseek-v4-pro"
    assert settings.model_verify == "deepseek-v4-pro"


def test_thinking_payload(monkeypatch):
    captured = {}

    def fake_post(url, headers, json, timeout):
        captured.update(json)
        return _Response()

    monkeypatch.setattr(requests, "post", fake_post)
    client = DeepSeekClient("test-key")
    result = client.chat(
        model="deepseek-flash",
        messages=[{"role": "user", "content": "hi"}],
        thinking=False,
        json_mode=True,
    )
    assert captured["model"] == "deepseek-flash"
    assert captured["thinking"] == {"type": "disabled"}
    assert captured["response_format"] == {"type": "json_object"}
    assert json.loads(result.content) == {"ok": True}
