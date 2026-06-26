"""Deep Research API endpoints."""

import logging

from fastapi import APIRouter

from src.server.dependencies import get_state
from src.server.schemas import (
    DeepResearchRunResponse,
    DeepResearchStatusResponse,
    SuccessResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/deep-research/status", response_model=DeepResearchStatusResponse)
async def get_deep_research_status():
    """Get current deep research execution status."""
    state = get_state()
    return DeepResearchStatusResponse(
        running=state.dr_current_task is not None and not state.dr_current_task.done(),
        task_id=state.dr_task_id,
        report_ready=False,  # Updated via WebSocket
    )


@router.post("/deep-research/stop", response_model=SuccessResponse)
async def stop_deep_research():
    """Stop the currently running deep research task."""
    state = get_state()
    agent = state.dr_agent
    task = state.dr_current_task

    if agent and task and not task.done():
        try:
            await agent.stop()
        except Exception as e:
            logger.error(f"Error stopping deep research agent: {e}")

        logger.info("Deep research stop signal sent.")
        return SuccessResponse(success=True, message="Research stopped")

    logger.warning("Stop requested but no active deep research task.")
    return SuccessResponse(success=False, message="No active research task")
