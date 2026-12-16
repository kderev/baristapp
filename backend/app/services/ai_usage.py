"""Shared AI quota and consent rules."""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from typing import Any

import httpx
from fastapi import HTTPException
from sqlalchemy import case, update
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.crypto import decrypt_secret
from app.models.ai import AIProviderConfig
from app.models.user import User
from app.services.ai_providers import AIChatResult, call_ai_chat

logger = logging.getLogger(__name__)


def reserve_request(db: Session, cfg: AIProviderConfig) -> str:
    """Atomically reserve one request, including at the UTC month boundary."""
    month = datetime.now(UTC).strftime("%Y-%m")
    used = case(
        (AIProviderConfig.usage_month_key == month, AIProviderConfig.requests_used_month), else_=0
    )
    result = db.execute(
        update(AIProviderConfig)
        .where(
            AIProviderConfig.id == cfg.id,
            AIProviderConfig.user_id == cfg.user_id,
            used < AIProviderConfig.monthly_request_limit,
        )
        .values(usage_month_key=month, requests_used_month=used + 1)
        .execution_options(synchronize_session=False)
    )
    if not result.rowcount:
        raise HTTPException(429, "Monthly AI request limit reached.")
    db.expire(cfg, ["usage_month_key", "requests_used_month"])
    return month


def release_request(db: Session, cfg: AIProviderConfig, month: str) -> None:
    db.execute(
        update(AIProviderConfig)
        .where(
            AIProviderConfig.id == cfg.id,
            AIProviderConfig.user_id == cfg.user_id,
            AIProviderConfig.usage_month_key == month,
            AIProviderConfig.requests_used_month > 0,
        )
        .values(requests_used_month=AIProviderConfig.requests_used_month - 1)
    )
    db.commit()


def optional_chat(
    db: Session,
    cfg: AIProviderConfig,
    settings: Settings,
    prompt: str,
    payload: dict[str, Any],
    *,
    public_keys: set[str],
    temperature: float,
    max_tokens: int,
    timeout_s: float,
) -> AIChatResult | None:
    if not cfg.share_profile_context:
        payload = {key: value for key, value in payload.items() if key in public_keys}
    user = db.get(User, cfg.user_id)
    month = None
    try:
        api_key = decrypt_secret(cfg.encrypted_api_key, settings.resolve_secret_key())
        month = reserve_request(db, cfg)
        db.commit()  # Never hold the SQLite write lock across a network request.
        return call_ai_chat(
            provider=cfg.provider,
            model=cfg.model_name,
            api_key=api_key,
            api_base_url=cfg.api_base_url,
            system_prompt=prompt,
            allow_local_network=settings.permits_local_network(user.role),
            messages=[{"role": "user", "content": json.dumps(payload, ensure_ascii=False)}],
            temperature=temperature,
            max_tokens=max_tokens,
            timeout_s=timeout_s,
        )
    except (HTTPException, httpx.HTTPError, json.JSONDecodeError) as exc:
        if month:
            release_request(db, cfg, month)
        logger.warning("Optional AI unavailable (%s, %s)", cfg.provider, type(exc).__name__)
        return None
