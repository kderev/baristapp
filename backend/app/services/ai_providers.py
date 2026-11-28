"""Unified multi-provider AI abstraction layer (OpenAI, Anthropic, Gemini, OpenRouter, Ollama, OpenAI-compatible).

All AI calls are strictly optional, user-configured, and error-handled cleanly.
"""

from __future__ import annotations

import base64
import json
import re
import time
from dataclasses import dataclass
from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.crypto import validate_outbound_url

DEFAULT_MODELS: dict[str, str] = {
    "openai": "gpt-4o-mini",
    "anthropic": "claude-3-5-haiku-latest",
    "gemini": "gemini-2.0-flash",
    "openrouter": "openai/gpt-4o-mini",
    "ollama": "llama3.2",
    "openai_compatible": "gpt-4o-mini",
}

DEFAULT_URLS: dict[str, str] = {
    "openai": "https://api.openai.com/v1",
    "anthropic": "https://api.anthropic.com",
    "gemini": "https://generativelanguage.googleapis.com",
    "openrouter": "https://openrouter.ai/api/v1",
    "ollama": "http://127.0.0.1:11434",
}

LOCAL_ALLOWED_PROVIDERS = {"ollama", "openai_compatible"}


@dataclass
class AIChatResult:
    content: str
    provider: str
    model: str
    estimated_cost_usd: float | None = None
    latency_ms: int | None = None


def resolve_provider_endpoint(provider: str, custom_url: str | None) -> str:
    allow_lan = provider in LOCAL_ALLOWED_PROVIDERS
    raw_url = (custom_url or "").strip() or DEFAULT_URLS.get(provider, "")
    if not raw_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"API base URL is required for provider '{provider}'.",
        )
    return validate_outbound_url(raw_url, allow_local_network=allow_lan)


def call_ai_chat(
    *,
    provider: str,
    model: str | None,
    api_key: str | None,
    api_base_url: str | None,
    system_prompt: str,
    messages: list[dict[str, str]],
    temperature: float = 0.3,
    max_tokens: int = 900,
    image_bytes: bytes | None = None,
    image_mime: str = "image/webp",
    timeout_s: float = 35.0,
) -> AIChatResult:
    """Invoke the configured AI provider cleanly and normalize response or raise clear HTTP errors."""
    chosen_model = (model or "").strip() or DEFAULT_MODELS.get(provider, "gpt-4o-mini")
    base_url = resolve_provider_endpoint(provider, api_base_url)

    if provider in ("openai", "anthropic", "gemini", "openrouter") and not api_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"An API key is required for provider '{provider}'.",
        )

    t0 = time.monotonic()
    try:
        with httpx.Client(timeout=timeout_s) as client:
            if provider in ("openai", "openrouter", "openai_compatible"):
                content, cost = _call_openai_compat(
                    client,
                    base_url,
                    provider,
                    chosen_model,
                    api_key,
                    system_prompt,
                    messages,
                    temperature,
                    max_tokens,
                    image_bytes,
                    image_mime,
                )
            elif provider == "anthropic":
                content, cost = _call_anthropic(
                    client,
                    base_url,
                    chosen_model,
                    api_key or "",
                    system_prompt,
                    messages,
                    temperature,
                    max_tokens,
                    image_bytes,
                    image_mime,
                )
            elif provider == "gemini":
                content, cost = _call_gemini(
                    client,
                    base_url,
                    chosen_model,
                    api_key or "",
                    system_prompt,
                    messages,
                    temperature,
                    max_tokens,
                    image_bytes,
                    image_mime,
                )
            elif provider == "ollama":
                content, cost = _call_ollama(
                    client,
                    base_url,
                    chosen_model,
                    system_prompt,
                    messages,
                    temperature,
                    image_bytes,
                )
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported AI provider: {provider}")
    except HTTPException:
        raise
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=f"AI provider '{provider}' timed out after {int(timeout_s)}s.",
        ) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Unable to reach AI provider '{provider}': {exc}",
        ) from exc

    latency = int((time.monotonic() - t0) * 1000)
    return AIChatResult(
        content=content.strip(),
        provider=provider,
        model=chosen_model,
        estimated_cost_usd=cost,
        latency_ms=latency,
    )


def _call_openai_compat(
    client: httpx.Client,
    base_url: str,
    provider: str,
    model: str,
    api_key: str | None,
    system_prompt: str,
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
    image_bytes: bytes | None,
    image_mime: str,
) -> tuple[str, float | None]:
    headers: dict[str, str] = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    if provider == "openrouter":
        headers["X-Title"] = "BaristApp"

    wire_msgs: list[dict[str, Any]] = [{"role": "system", "content": system_prompt}]
    for idx, msg in enumerate(messages):
        if image_bytes and idx == len(messages) - 1 and msg["role"] == "user":
            b64 = base64.b64encode(image_bytes).decode("ascii")
            wire_msgs.append(
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": msg["content"]},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{image_mime};base64,{b64}"},
                        },
                    ],
                }
            )
        else:
            wire_msgs.append({"role": msg["role"], "content": msg["content"]})

    resp = client.post(
        f"{base_url}/chat/completions",
        headers=headers,
        json={
            "model": model,
            "messages": wire_msgs,
            "temperature": temperature,
            "max_tokens": max_tokens,
        },
    )
    if resp.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"{provider} error ({resp.status_code}): {resp.text[:240]}",
        )
    data = resp.json()
    text = data["choices"][0]["message"]["content"]
    usage = data.get("usage") or {}
    total_tokens = usage.get("total_tokens")
    est_cost = round(float(total_tokens) * 0.000001, 5) if total_tokens else None
    return str(text), est_cost


def _call_anthropic(
    client: httpx.Client,
    base_url: str,
    model: str,
    api_key: str,
    system_prompt: str,
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
    image_bytes: bytes | None,
    image_mime: str,
) -> tuple[str, float | None]:
    wire_msgs: list[dict[str, Any]] = []
    for idx, msg in enumerate(messages):
        if image_bytes and idx == len(messages) - 1 and msg["role"] == "user":
            b64 = base64.b64encode(image_bytes).decode("ascii")
            wire_msgs.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {"type": "base64", "media_type": image_mime, "data": b64},
                        },
                        {"type": "text", "text": msg["content"]},
                    ],
                }
            )
        else:
            wire_msgs.append({"role": msg["role"], "content": msg["content"]})

    resp = client.post(
        f"{base_url}/v1/messages",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "system": system_prompt,
            "messages": wire_msgs,
            "temperature": temperature,
            "max_tokens": max_tokens,
        },
    )
    if resp.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"anthropic error ({resp.status_code}): {resp.text[:240]}",
        )
    data = resp.json()
    blocks = data.get("content") or []
    text = "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text")
    usage = data.get("usage") or {}
    in_tok = usage.get("input_tokens", 0)
    out_tok = usage.get("output_tokens", 0)
    est_cost = round((in_tok * 0.000001) + (out_tok * 0.000005), 5) if (in_tok or out_tok) else None
    return text, est_cost


def _call_gemini(
    client: httpx.Client,
    base_url: str,
    model: str,
    api_key: str,
    system_prompt: str,
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int,
    image_bytes: bytes | None,
    image_mime: str,
) -> tuple[str, float | None]:
    contents: list[dict[str, Any]] = []
    for idx, msg in enumerate(messages):
        role = "model" if msg["role"] == "assistant" else "user"
        parts: list[dict[str, Any]] = [{"text": msg["content"]}]
        if image_bytes and idx == len(messages) - 1 and role == "user":
            b64 = base64.b64encode(image_bytes).decode("ascii")
            parts.append({"inline_data": {"mime_type": image_mime, "data": b64}})
        contents.append({"role": role, "parts": parts})

    resp = client.post(
        f"{base_url}/v1beta/models/{model}:generateContent",
        params={"key": api_key},
        json={
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
        },
    )
    if resp.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"gemini error ({resp.status_code}): {resp.text[:240]}",
        )
    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise HTTPException(status_code=502, detail="Gemini returned no candidates.")
    parts_out = candidates[0].get("content", {}).get("parts") or []
    text = "\n".join(p.get("text", "") for p in parts_out if "text" in p)
    return text, None


def _call_ollama(
    client: httpx.Client,
    base_url: str,
    model: str,
    system_prompt: str,
    messages: list[dict[str, str]],
    temperature: float,
    image_bytes: bytes | None,
) -> tuple[str, float | None]:
    wire_msgs: list[dict[str, Any]] = [{"role": "system", "content": system_prompt}]
    for idx, msg in enumerate(messages):
        entry: dict[str, Any] = {"role": msg["role"], "content": msg["content"]}
        if image_bytes and idx == len(messages) - 1 and msg["role"] == "user":
            entry["images"] = [base64.b64encode(image_bytes).decode("ascii")]
        wire_msgs.append(entry)

    resp = client.post(
        f"{base_url}/api/chat",
        json={
            "model": model,
            "messages": wire_msgs,
            "stream": False,
            "options": {"temperature": temperature},
        },
    )
    if resp.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"ollama error ({resp.status_code}): {resp.text[:240]}",
        )
    data = resp.json()
    text = data.get("message", {}).get("content", "")
    return str(text), 0.0


def extract_json_object(raw_text: str) -> dict[str, Any]:
    """Safely parse a JSON object returned by a multimodal model (stripping markdown fences)."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(0)
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        return {}
