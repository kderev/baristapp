"""AI provider config, conversational Barista Coach, and smart coffee bag scanner endpoints."""

from __future__ import annotations

import asyncio
import json

import httpx
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.core.crypto import decrypt_secret, encrypt_secret, mask_api_key
from app.core.database import get_db
from app.core.uploads import process_and_save_image, resolve_upload_path
from app.models.ai import AIProviderConfig, CoachConversation, CoachMessage
from app.models.upload import UploadedFile
from app.models.user import User, UserProfile
from app.schemas.ai import (
    AIProviderConfigResponse,
    AIProviderConfigUpdate,
    AITestConnectionResponse,
    BagScanResult,
    CoachAskRequest,
    CoachConversationDetail,
    CoachConversationSummary,
    CoachMessageResponse,
)
from app.services.ai_providers import (
    call_ai_chat,
    extract_json_object,
    resolve_provider_endpoint,
)
from app.services.ai_usage import release_request, reserve_request
from app.services.coach import (
    build_coach_system_prompt,
    build_deterministic_coach_reply,
    build_user_coffee_context,
)

router = APIRouter(prefix="/ai", tags=["ai"])


def _get_or_create_ai_config(db: Session, user_id: str) -> AIProviderConfig:
    cfg = db.scalar(select(AIProviderConfig).where(AIProviderConfig.user_id == user_id))
    if cfg is None:
        cfg = AIProviderConfig(user_id=user_id, enabled=False, provider="none")
        db.add(cfg)
        try:
            db.commit()
            db.refresh(cfg)
        except IntegrityError:
            db.rollback()
            cfg = db.scalar(select(AIProviderConfig).where(AIProviderConfig.user_id == user_id))
            assert cfg is not None
    return cfg


def _serialize_config(cfg: AIProviderConfig) -> AIProviderConfigResponse:
    return AIProviderConfigResponse(
        enabled=cfg.enabled,
        provider=cfg.provider,
        model_name=cfg.model_name,
        api_base_url=cfg.api_base_url,
        has_api_key=bool(cfg.encrypted_api_key),
        key_hint=cfg.key_hint,
        temperature=cfg.temperature,
        max_tokens=cfg.max_tokens,
        monthly_request_limit=cfg.monthly_request_limit,
        requests_used_month=cfg.requests_used_month,
        usage_month_key=cfg.usage_month_key,
        share_profile_context=cfg.share_profile_context,
        allow_image_scan_external=cfg.allow_image_scan_external,
    )


@router.get("/config", response_model=AIProviderConfigResponse)
def get_ai_config(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AIProviderConfigResponse:
    return _serialize_config(_get_or_create_ai_config(db, user.id))


@router.patch("/config", response_model=AIProviderConfigResponse)
def update_ai_config(
    payload: AIProviderConfigUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AIProviderConfigResponse:
    cfg = _get_or_create_ai_config(db, user.id)
    updates = payload.model_dump(exclude_unset=True)
    raw_api_key = updates.pop("api_key", None)
    clear_key = updates.pop("clear_api_key", False)

    next_provider = updates.get("provider", cfg.provider)
    next_url = updates.get("api_base_url", cfg.api_base_url)

    # Validate outbound URL against SSRF immediately on save
    if next_provider == "ollama" and not next_url and not settings.permits_local_network(user.role):
        raise HTTPException(400, "A public Ollama endpoint is required for this account.")
    if next_provider != "none" and next_url:
        updates["api_base_url"] = resolve_provider_endpoint(next_provider, next_url, allow_local_network=settings.permits_local_network(user.role))

    for key, value in updates.items():
        setattr(cfg, key, value)

    if clear_key:
        cfg.encrypted_api_key = None
        cfg.key_hint = None
    elif raw_api_key and raw_api_key.strip():
        secret = settings.resolve_secret_key()
        cfg.encrypted_api_key = encrypt_secret(raw_api_key.strip(), secret)
        cfg.key_hint = mask_api_key(raw_api_key.strip())

    if cfg.provider == "none":
        cfg.enabled = False

    db.add(cfg)
    db.commit()
    db.refresh(cfg)
    return _serialize_config(cfg)


@router.post("/test-connection", response_model=AITestConnectionResponse)
def test_ai_connection(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AITestConnectionResponse:
    cfg = _get_or_create_ai_config(db, user.id)
    if not cfg.enabled or cfg.provider == "none":
        return AITestConnectionResponse(
            ok=False,
            provider=cfg.provider,
            detail="AI is currently disabled.",
        )

    api_key = decrypt_secret(cfg.encrypted_api_key, settings.resolve_secret_key())
    try:
        res = call_ai_chat(
            allow_local_network=settings.permits_local_network(user.role),
            provider=cfg.provider,
            model=cfg.model_name,
            api_key=api_key,
            api_base_url=cfg.api_base_url,
            system_prompt="Reply with OK only.",
            messages=[{"role": "user", "content": "Ping"}],
            temperature=0.0,
            max_tokens=16,
            timeout_s=15.0,
        )
        return AITestConnectionResponse(
            ok=True,
            provider=res.provider,
            model=res.model,
            detail="Connection successful.",
            latency_ms=res.latency_ms,
        )
    except HTTPException as exc:
        return AITestConnectionResponse(
            ok=False,
            provider=cfg.provider,
            model=cfg.model_name,
            detail=str(exc.detail),
        )


# --- Conversational Coach ---


@router.get("/conversations", response_model=list[CoachConversationSummary])
def list_conversations(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[CoachConversationSummary]:
    rows = list(
        db.scalars(
            select(CoachConversation)
            .where(CoachConversation.user_id == user.id)
            .order_by(CoachConversation.updated_at.desc())
            .limit(50)
        )
    )
    if not rows:
        return []
    conv_ids = [c.id for c in rows]
    msg_counts = {
        cid: int(cnt)
        for cid, cnt in db.execute(
            select(CoachMessage.conversation_id, func.count())
            .where(CoachMessage.conversation_id.in_(conv_ids))
            .group_by(CoachMessage.conversation_id)
        ).all()
    }
    return [
        CoachConversationSummary(
            id=conv.id,
            title=conv.title,
            coffee_id=conv.coffee_id,
            message_count=msg_counts.get(conv.id, 0),
            created_at=conv.created_at,
            updated_at=conv.updated_at,
        )
        for conv in rows
    ]


@router.get("/conversations/{conversation_id}", response_model=CoachConversationDetail)
def get_conversation(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CoachConversationDetail:
    conv = db.scalar(
        select(CoachConversation)
        .options(selectinload(CoachConversation.messages))
        .where(CoachConversation.id == conversation_id, CoachConversation.user_id == user.id)
    )
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return CoachConversationDetail(
        id=conv.id,
        title=conv.title,
        coffee_id=conv.coffee_id,
        messages=[CoachMessageResponse.model_validate(m) for m in conv.messages],
        created_at=conv.created_at,
        updated_at=conv.updated_at,
    )


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    conv = db.scalar(
        select(CoachConversation).where(
            CoachConversation.id == conversation_id, CoachConversation.user_id == user.id
        )
    )
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/coach/ask", response_model=CoachConversationDetail)
def ask_coach(
    payload: CoachAskRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> CoachConversationDetail:
    conv: CoachConversation | None = None
    if payload.conversation_id:
        conv = db.scalar(
            select(CoachConversation)
            .options(selectinload(CoachConversation.messages))
            .where(
                CoachConversation.id == payload.conversation_id,
                CoachConversation.user_id == user.id,
            )
        )
        if conv is None:
            raise HTTPException(status_code=404, detail="Conversation not found.")
    else:
        if payload.coffee_id:
            from app.models.coffee import Coffee

            owned_coffee = db.scalar(
                select(Coffee.id).where(Coffee.id == payload.coffee_id, Coffee.user_id == user.id)
            )
            if owned_coffee is None:
                raise HTTPException(status_code=404, detail="Coffee not found.")
        title = payload.message.strip()[:72]
        conv = CoachConversation(
            user_id=user.id,
            title=title or "Barista Coach",
            coffee_id=payload.coffee_id,
        )
        db.add(conv)
        db.flush()

    user_msg = CoachMessage(
        conversation_id=conv.id,
        role="user",
        content=payload.message.strip(),
    )
    conv.messages.append(user_msg)
    cfg = _get_or_create_ai_config(db, user.id)
    profile = db.get(UserProfile, user.id)
    locale = profile.locale if profile else "fr"

    provider_used = "deterministic_rules"
    model_used: str | None = "baristapp-rules-v1"
    est_cost: float | None = 0.0
    metadata: dict[str, object] | None = None

    if cfg.enabled and cfg.provider != "none":
        month_key = reserve_request(db, cfg)
        context = (
            build_user_coffee_context(db, user, coffee_id=conv.coffee_id)
            if (payload.include_context and cfg.share_profile_context)
            else None
        )
        system_prompt = build_coach_system_prompt(locale, context)
        history_msgs = [{"role": m.role, "content": m.content} for m in conv.messages[-12:]]
        api_key = decrypt_secret(cfg.encrypted_api_key, settings.resolve_secret_key())
        provider_name = cfg.provider
        model_name = cfg.model_name
        api_base_url = cfg.api_base_url
        temperature = cfg.temperature
        max_tokens = cfg.max_tokens

        # Release SQLite write lock before making the external network call
        db.commit()

        try:
            ai_res = call_ai_chat(
                allow_local_network=settings.permits_local_network(user.role),
                provider=provider_name,
                model=model_name,
                api_key=api_key,
                api_base_url=api_base_url,
                system_prompt=system_prompt,
                messages=history_msgs,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except (HTTPException, httpx.HTTPError, json.JSONDecodeError):
            if month_key:
                release_request(db, cfg, month_key)
            raise
        reply_text = ai_res.content
        provider_used = ai_res.provider
        model_used = ai_res.model
        est_cost = ai_res.estimated_cost_usd
        metadata = {"context_shared": context is not None, "latency_ms": ai_res.latency_ms}
    else:
        db.flush()
        reply_text, metadata = build_deterministic_coach_reply(
            db, user, payload.message, coffee_id=conv.coffee_id
        )

    assistant_msg = CoachMessage(
        conversation_id=conv.id,
        role="assistant",
        content=reply_text,
        provider_used=provider_used,
        model_used=model_used,
        estimated_cost_usd=est_cost,
        structured_metadata=metadata,
    )
    db.add(assistant_msg)
    db.commit()

    refreshed = db.scalar(
        select(CoachConversation)
        .options(selectinload(CoachConversation.messages))
        .execution_options(populate_existing=True)
        .where(CoachConversation.id == conv.id)
    )
    assert refreshed is not None
    return CoachConversationDetail(
        id=refreshed.id,
        title=refreshed.title,
        coffee_id=refreshed.coffee_id,
        messages=[CoachMessageResponse.model_validate(m) for m in refreshed.messages],
        created_at=refreshed.created_at,
        updated_at=refreshed.updated_at,
    )


# --- Smart Coffee Bag Scanner ---


@router.post("/scan-bag", response_model=BagScanResult)
async def scan_coffee_bag(
    file: UploadFile = File(...),
    consent_external_ai: bool = Form(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> BagScanResult:
    """Save sanitized photo and optionally extract visible bag metadata via configured multimodal AI.

    Strictly enforces explicit user consent before sending any image to an external provider,
    never invents absent fields, and falls back gracefully to manual entry with saved photo.
    """
    cfg = _get_or_create_ai_config(db, user.id)
    ai_active = cfg.enabled and cfg.provider != "none"
    month_key: str | None = None

    # Validate consent and quota BEFORE persisting the image to avoid orphaned files on 403/429
    if ai_active:
        is_external = cfg.provider != "ollama"
        if is_external and not (consent_external_ai or cfg.allow_image_scan_external):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Explicit user consent is required before sending a bag photo to an external AI provider.",
            )
        month_key = reserve_request(db, cfg)
        db.commit()  # Release the write lock before awaiting image processing.

    try:
        file_id, relative_path, mime_type, size_bytes = await process_and_save_image(
            file, settings, user.id
        )
    except (HTTPException, OSError, asyncio.CancelledError):
        if month_key:
            release_request(db, cfg, month_key)
        raise
    record = UploadedFile(
        id=file_id,
        user_id=user.id,
        relative_path=relative_path,
        mime_type=mime_type,
        size_bytes=size_bytes,
    )
    db.add(record)
    db.commit()

    if not ai_active:
        profile = db.get(UserProfile, user.id)
        is_en = bool(profile and profile.locale == "en")
        return BagScanResult(
            used_provider="manual_only",
            photo_id=file_id,
            notes=(
                "Photo saved (EXIF stripped). No AI provider active: fill in the fields manually."
                if is_en
                else "Photo enregistrée (EXIF supprimés). Aucun fournisseur IA actif : complétez les champs manuellement."
            ),
        )

    clean_bytes = await asyncio.to_thread(resolve_upload_path(settings, relative_path).read_bytes)
    api_key = decrypt_secret(cfg.encrypted_api_key, settings.resolve_secret_key())
    scan_prompt = (
        "Extract ONLY clearly visible information from this coffee bag label into strict JSON with keys: "
        "name, roaster, origin_country, region, varietal, process, altitude, roast_level "
        "(one of light, light_medium, medium, medium_dark, dark, or null), advertised_notes (array of strings), "
        "roast_date (YYYY-MM-DD or null), initial_weight_g (number or null), uncertain_fields (array of field names). "
        "NEVER invent or guess any field that is not visibly printed on the bag; set absent fields to null."
    )

    try:
        ai_res = await asyncio.to_thread(
            call_ai_chat,
            allow_local_network=settings.permits_local_network(user.role),
            provider=cfg.provider,
            model=cfg.model_name,
            api_key=api_key,
            api_base_url=cfg.api_base_url,
            system_prompt="You are a strict coffee label OCR extractor. Output valid JSON only. Never hallucinate missing fields.",
            messages=[{"role": "user", "content": scan_prompt}],
            temperature=0.0,
            max_tokens=500,
            image_bytes=clean_bytes,
            image_mime=mime_type,
        )
    except (HTTPException, httpx.HTTPError, json.JSONDecodeError):
        if month_key:
            release_request(db, cfg, month_key)
        raise
    parsed = extract_json_object(ai_res.content)
    valid_roasts = {"light", "light_medium", "medium", "medium_dark", "dark"}
    roast = parsed.get("roast_level")
    if roast not in valid_roasts:
        roast = None

    raw_weight = parsed.get("initial_weight_g")
    weight_val: float | None = None
    if isinstance(raw_weight, int | float) and raw_weight > 0:
        weight_val = float(raw_weight)

    notes_list = parsed.get("advertised_notes")
    if not isinstance(notes_list, list):
        notes_list = []

    uncertain = parsed.get("uncertain_fields")
    if not isinstance(uncertain, list):
        uncertain = []

    return BagScanResult(
        used_provider=f"{ai_res.provider}:{ai_res.model}",
        name=parsed.get("name") if isinstance(parsed.get("name"), str) else None,
        roaster=parsed.get("roaster") if isinstance(parsed.get("roaster"), str) else None,
        origin_country=parsed.get("origin_country")
        if isinstance(parsed.get("origin_country"), str)
        else None,
        region=parsed.get("region") if isinstance(parsed.get("region"), str) else None,
        varietal=parsed.get("varietal") if isinstance(parsed.get("varietal"), str) else None,
        process=parsed.get("process") if isinstance(parsed.get("process"), str) else None,
        altitude=parsed.get("altitude") if isinstance(parsed.get("altitude"), str) else None,
        roast_level=roast,
        advertised_notes=[str(n).strip() for n in notes_list if str(n).strip()],
        roast_date=parsed.get("roast_date") if isinstance(parsed.get("roast_date"), str) else None,
        initial_weight_g=weight_val,
        uncertain_fields=[str(u) for u in uncertain],
        photo_id=file_id,
    )
