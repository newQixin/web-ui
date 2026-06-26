"""Agent control REST API endpoints."""

import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from src.server.dependencies import get_state
from src.server.schemas import (
    AgentRunResponse,
    AgentStatusResponse,
    AgentActionResponse,
    PauseResumeResponse,
    HelpResponseRequest,
    SuccessResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/agent/status", response_model=AgentStatusResponse)
async def get_agent_status():
    """Get current agent execution status."""
    state = get_state()
    status = state.get_agent_status()
    return AgentStatusResponse(
        running=status["running"],
        paused=status.get("paused", False),
        task_id=status.get("task_id"),
        chat_history=status.get("chat_history", []),
    )


@router.post("/agent/stop", response_model=AgentActionResponse)
async def stop_agent():
    """Signal the agent to stop. Does not block."""
    state = get_state()
    agent = state.bu_agent
    task = state.bu_current_task

    if agent and task and not task.done():
        agent.state.stopped = True
        agent.state.paused = False
        logger.info("Stop signal sent to agent.")
        return AgentActionResponse(success=True, message="Stop signal sent")

    logger.warning("Stop requested but agent is not running.")
    return AgentActionResponse(success=False, message="Agent is not running")


@router.post("/agent/pause", response_model=PauseResumeResponse)
async def pause_agent():
    """Pause the currently running agent."""
    state = get_state()
    agent = state.bu_agent
    task = state.bu_current_task

    if agent and task and not task.done() and not agent.state.paused:
        agent.pause()
        logger.info("Agent paused.")
        return PauseResumeResponse(success=True, paused=True)

    logger.warning("Pause requested but agent is not running or already paused.")
    return PauseResumeResponse(success=False, paused=getattr(agent, 'state', None) and getattr(agent.state, 'paused', False) if agent else False)


@router.post("/agent/resume", response_model=PauseResumeResponse)
async def resume_agent():
    """Resume a paused agent."""
    state = get_state()
    agent = state.bu_agent
    task = state.bu_current_task

    if agent and task and not task.done() and agent.state.paused:
        agent.resume()
        logger.info("Agent resumed.")
        return PauseResumeResponse(success=True, paused=False)

    logger.warning("Resume requested but agent is not paused.")
    return PauseResumeResponse(success=False, paused=getattr(agent, 'state', None) and getattr(agent.state, 'paused', False) if agent else False)


@router.post("/agent/clear", response_model=SuccessResponse)
async def clear_agent():
    """Clear all agent state and close browser resources."""
    state = get_state()

    # Cancel any running task
    if state.bu_current_task and not state.bu_current_task.done():
        if state.bu_agent:
            state.bu_agent.stop()
        state.bu_current_task.cancel()
        state.bu_current_task = None

    # Close MCP controller
    if state.bu_controller:
        try:
            await state.bu_controller.close_mcp_client()
        except Exception as e:
            logger.warning(f"Error closing MCP client: {e}")
        state.bu_controller = None

    # Close browser resources
    await state.close_browser()

    # Reset all agent state
    state.bu_agent = None
    state.bu_chat_history = []
    state.bu_response_event = None
    state.bu_user_help_response = None
    state.bu_agent_task_id = None

    logger.info("Agent state cleared.")
    return SuccessResponse(success=True, message="Agent state cleared")


@router.post("/agent/help-response", response_model=SuccessResponse)
async def submit_help_response(req: HelpResponseRequest):
    """Submit a response to an agent help request (human-in-the-loop)."""
    state = get_state()

    if state.bu_response_event and not state.bu_response_event.is_set():
        state.bu_user_help_response = req.response or "User provided no text response."
        state.bu_response_event.set()
        logger.info(f"Help response submitted: {req.response[:100]}")
        return SuccessResponse(success=True, message="Response submitted")

    logger.warning("Help response submitted but agent is not waiting for help.")
    return SuccessResponse(success=False, message="Agent is not waiting for help")


@router.post("/browser/reset", response_model=SuccessResponse)
async def reset_browser():
    """Close the current browser instance (e.g., after settings change)."""
    state = get_state()
    await state.close_browser()
    return SuccessResponse(success=True, message="Browser closed")
