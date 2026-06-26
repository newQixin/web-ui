"""API router — aggregates all REST endpoint routers."""

from fastapi import APIRouter

from src.server.api.settings import router as settings_router
from src.server.api.agent import router as agent_router
from src.server.api.deep_research import router as dr_router
from src.server.api.config_io import router as config_router
from src.server.api.mcp import router as mcp_router
from src.server.api.download import router as download_router

router = APIRouter()

router.include_router(settings_router, tags=["Settings"])
router.include_router(agent_router, tags=["Agent"])
router.include_router(dr_router, tags=["Deep Research"])
router.include_router(config_router, tags=["Config I/O"])
router.include_router(mcp_router, tags=["MCP"])
router.include_router(download_router, tags=["Download"])
