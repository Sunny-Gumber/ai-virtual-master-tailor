# SPDX-License-Identifier: AGPL-3.0-or-later
"""Optional AI Master Tailor API (Free Offline Deterministic Default + Local Ollama / Custom LLM)."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from navic_knowledge import AIProviderConfig, ask_master_tailor
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.learning_and_ai import AssistantMessage, UserAISettings
from app.models.pattern_run import PatternRun
from app.models.user import User
from app.schemas.learning_and_ai import (
    AISettingsResponse,
    AISettingsUpdate,
    AssistantAskRequest,
    AssistantMessageResponse,
)

router = APIRouter(prefix="/assistant", tags=["AI Master Tailor"])


def _get_or_create_settings(user: User, db: Session) -> UserAISettings:
    row = db.scalar(select(UserAISettings).where(UserAISettings.user_id == user.id))
    if row is None:
        row = UserAISettings(user_id=user.id, provider="offline")
        db.add(row)
        db.commit()
        db.refresh(row)
    return row


@router.get("/settings", response_model=AISettingsResponse)
def get_ai_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AISettingsResponse:
    row = _get_or_create_settings(current_user, db)
    return AISettingsResponse(
        provider=row.provider,  # type: ignore[arg-type]
        base_url=row.base_url,
        model_name=row.model_name,
        has_api_key=bool(row.api_key_secret),
    )


@router.put("/settings", response_model=AISettingsResponse)
def update_ai_settings(
    payload: AISettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AISettingsResponse:
    row = _get_or_create_settings(current_user, db)
    row.provider = payload.provider
    row.base_url = payload.base_url.strip() if payload.base_url else None
    row.model_name = payload.model_name.strip() if payload.model_name else None
    if payload.clear_api_key:
        row.api_key_secret = None
    elif payload.api_key is not None and payload.api_key.strip():
        row.api_key_secret = payload.api_key.strip()

    db.commit()
    db.refresh(row)
    return AISettingsResponse(
        provider=row.provider,  # type: ignore[arg-type]
        base_url=row.base_url,
        model_name=row.model_name,
        has_api_key=bool(row.api_key_secret),
    )


@router.get("/history", response_model=list[AssistantMessageResponse])
def get_assistant_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AssistantMessage]:
    return list(
        db.scalars(
            select(AssistantMessage)
            .where(AssistantMessage.user_id == current_user.id)
            .order_by(AssistantMessage.created_at.asc())
            .limit(80)
        ).all()
    )


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
def clear_assistant_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    db.execute(delete(AssistantMessage).where(AssistantMessage.user_id == current_user.id))
    db.commit()


@router.post("/ask")
def ask_assistant(
    payload: AssistantAskRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Answer a tailoring question grounded in the user's selected PatternRun (strictly isolated)."""
    pattern_context: dict[str, Any] | None = None
    run_id = payload.pattern_run_id
    if run_id is not None:
        run = db.scalar(
            select(PatternRun).where(
                PatternRun.id == run_id,
                PatternRun.owner_user_id == current_user.id,
            )
        )
        if run is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pattern run not found for your account.",
            )
        summary = run.summary_json or {}
        pattern_context = {
            "garment_code": run.garment_code,
            "garment_name": run.garment_name,
            "unit_display": run.unit_display,
            "measurements_used_mm": run.measurements_snapshot_mm,
            "qc_report": run.qc_report_json,
            "fabric": {
                "total_main_metres": summary.get("total_main_metres"),
                "fabric_width_inches": (run.fabric_config_json or {}).get("fabric_width_inches", 44),
                "fabric_type_label": (run.fabric_config_json or {}).get("fabric_type", "cotton"),
                "cutting_wastage_pct": summary.get("cutting_wastage_pct"),
                "cloth_sufficiency": summary.get("cloth_sufficiency"),
            },
            "pieces": [
                {"name": f"Piece {i + 1}", "cut_instruction": ""}
                for i in range(int(summary.get("piece_count", 0)))
            ],
        }

    settings_row = _get_or_create_settings(current_user, db)
    provider_cfg = AIProviderConfig(
        provider=settings_row.provider,  # type: ignore[arg-type]
        base_url=settings_row.base_url,
        model_name=settings_row.model_name,
        api_key=settings_row.api_key_secret,
    )

    # Fetch recent user history for conversational context (isolated to current user)
    recent_rows = list(
        db.scalars(
            select(AssistantMessage)
            .where(AssistantMessage.user_id == current_user.id)
            .order_by(AssistantMessage.created_at.desc())
            .limit(6)
        ).all()
    )
    history_payload = [
        {"role": r.role, "content": r.content} for r in reversed(recent_rows)
    ]

    result = ask_master_tailor(
        payload.question,
        pattern_context=pattern_context,
        provider_config=provider_cfg,
        history=history_payload,
    )

    user_msg = AssistantMessage(
        user_id=current_user.id,
        pattern_run_id=run_id,
        role="user",
        content=payload.question.strip(),
        provider_used=result["provider_used"],
        model_used=result["model_used"],
        verified_facts_json=[],
    )
    bot_msg = AssistantMessage(
        user_id=current_user.id,
        pattern_run_id=run_id,
        role="assistant",
        content=result["answer"],
        provider_used=result["provider_used"],
        model_used=result["model_used"],
        verified_facts_json=result["verified_facts"],
    )
    db.add(user_msg)
    db.add(bot_msg)
    db.commit()
    db.refresh(bot_msg)

    return {
        "message_id": str(bot_msg.id),
        "answer": result["answer"],
        "provider_used": result["provider_used"],
        "model_used": result["model_used"],
        "fallback_notice": result["fallback_notice"],
        "verified_facts": result["verified_facts"],
        "quick_actions": result["quick_actions"],
        "related_lesson": result["related_lesson"],
        "created_at": bot_msg.created_at.isoformat(),
    }
