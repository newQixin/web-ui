"""Config import/export API endpoints."""

import json
import logging
import os
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, UploadFile, HTTPException

from src.server.dependencies import get_state
from src.server.schemas import ConfigSaveResponse, ConfigLoadResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/config/save", response_model=ConfigSaveResponse)
async def save_config():
    """Save current UI settings to a JSON file."""
    state = get_state()
    file_path = state.save_config()
    filename = os.path.basename(file_path)
    return ConfigSaveResponse(filename=filename, path=file_path)


@router.post("/config/load", response_model=ConfigLoadResponse)
async def load_config(file: UploadFile = File(...)):
    """Load UI settings from an uploaded JSON file."""
    if not file.filename or not file.filename.endswith('.json'):
        raise HTTPException(status_code=400, detail="Only .json files are accepted")

    content = await file.read()
    try:
        settings = json.loads(content)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {e}")

    # Save to temp file and load via state manager
    state = get_state()
    with NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(settings, f)
        temp_path = f.name

    try:
        loaded = state.load_config(temp_path)
        return ConfigLoadResponse(settings=loaded)
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)
