"""
FastAPI application entry point for Browser Use WebUI.
Serves REST API, WebSocket endpoints, and Vue 3 static files.
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.server.dependencies import init_state, get_state
from src.server.api.router import router as api_router
from src.server.ws.agent_ws import router as agent_ws_router
from src.server.ws.browser_ws import router as browser_ws_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    state = init_state()
    logger.info("StateManager initialized.")
    yield
    # Cleanup
    if state.bu_browser:
        try:
            await state.bu_browser.close()
        except Exception:
            pass
    logger.info("Application shutting down.")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Browser Use WebUI API",
        description="REST + WebSocket API for Browser Use agent control",
        version="1.0.0",
        lifespan=lifespan,
    )

    # CORS — allow all origins for development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register API routes
    app.include_router(api_router, prefix="/api")
    app.include_router(agent_ws_router)
    app.include_router(browser_ws_router)

    # Serve Vue 3 static files (production build)
    vue_dist = Path(__file__).parent.parent.parent / "vue-webui" / "dist"
    if vue_dist.exists():
        app.mount("/app", StaticFiles(directory=str(vue_dist), html=True), name="app")
        logger.info(f"Serving Vue app from: {vue_dist}")
    else:
        logger.warning(
            f"Vue dist directory not found at: {vue_dist}. "
            "Run 'cd vue-webui && npm run build' to build the frontend."
        )

    return app


# Application instance
app = create_app()
