"""Settings API endpoints."""

import logging
import os

from fastapi import APIRouter, HTTPException

from src.server.dependencies import get_state
from src.server.schemas import (
    SettingsUpdateRequest,
    SettingsBatchUpdateRequest,
    SettingsResponse,
    ModelChoiceResponse,
    SuccessResponse,
)
from src.utils import config

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/settings", response_model=SettingsResponse)
async def get_settings():
    """Get all current settings grouped by namespace."""
    state = get_state()
    return SettingsResponse(**state.get_all_settings())


@router.put("/settings", response_model=SuccessResponse)
async def update_setting(req: SettingsUpdateRequest):
    """Update a single setting."""
    state = get_state()
    key = f"{req.tab}.{req.key}"
    state.set_setting(key, req.value)
    return SuccessResponse(success=True, message=f"Updated {key}")


@router.put("/settings/batch", response_model=SuccessResponse)
async def update_settings_batch(req: SettingsBatchUpdateRequest):
    """Batch update settings for multiple namespaces."""
    state = get_state()
    if req.agent_settings:
        for k, v in req.agent_settings.items():
            state.set_setting(f"agent_settings.{k}", v)
    if req.browser_settings:
        for k, v in req.browser_settings.items():
            state.set_setting(f"browser_settings.{k}", v)
    return SuccessResponse(success=True, message="Settings updated")


@router.get("/models/{provider}", response_model=ModelChoiceResponse)
async def get_models(provider: str):
    """Get available model names for a given LLM provider."""
    if provider in config.model_names:
        choices = config.model_names[provider]
        default = choices[0] if choices else ""
        return ModelChoiceResponse(provider=provider, choices=choices, default=default)
    else:
        return ModelChoiceResponse(provider=provider, choices=[], default="")
