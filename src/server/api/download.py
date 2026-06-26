"""File download endpoint."""

import logging
import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/download/{file_path:path}")
async def download_file(file_path: str):
    """Download a file by its relative or absolute path."""
    # Security: prevent path traversal attacks
    sanitized = os.path.normpath(file_path)
    if sanitized.startswith("..") or os.path.isabs(sanitized):
        # For absolute paths, verify they are under allowed directories
        allowed_prefixes = ["./tmp", os.path.abspath("./tmp")]
        abs_path = os.path.abspath(sanitized)
        allowed = any(abs_path.startswith(os.path.abspath(p)) for p in allowed_prefixes)
        if not allowed:
            raise HTTPException(status_code=403, detail="Access denied: path outside allowed directories")
        file_path = abs_path

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"File not found: {file_path}")

    if not os.path.isfile(file_path):
        raise HTTPException(status_code=400, detail="Path is not a file")

    logger.info(f"Downloading file: {file_path}")
    return FileResponse(
        path=file_path,
        filename=os.path.basename(file_path),
        media_type="application/octet-stream",
    )
