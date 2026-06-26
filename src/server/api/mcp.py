"""MCP configuration parsing API."""

import json
import logging

from fastapi import APIRouter, File, HTTPException, UploadFile

from src.server.schemas import McpParseResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/mcp/parse", response_model=McpParseResponse)
async def parse_mcp_config(file: UploadFile = File(...)):
    """Parse an MCP server JSON configuration file."""
    if not file.filename or not file.filename.endswith('.json'):
        raise HTTPException(status_code=400, detail="Only .json files are accepted")

    content = await file.read()
    try:
        config_data = json.loads(content)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {e}")

    logger.info(f"MCP config parsed from: {file.filename}")
    return McpParseResponse(config=config_data)
