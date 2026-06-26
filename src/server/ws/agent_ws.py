"""
WebSocket handler for agent execution streaming (/ws/agent/run).
Replaces the Gradio async generator pattern with WebSocket push.
"""

import asyncio
import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from src.server.dependencies import get_state
from src.server.services.agent_service import run_agent_task

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws/agent/run")
async def agent_run_websocket(ws: WebSocket):
    """WebSocket endpoint for agent execution with bidirectional streaming."""
    await ws.accept()
    state = get_state()

    # Track if agent is running so we can handle cleanup
    agent_task: asyncio.Task | None = None

    try:
        while True:
            # Wait for messages from client
            raw = await ws.receive_text()
            msg = json.loads(raw)
            msg_type = msg.get("type", "")

            if msg_type == "start":
                # Start a new agent task
                task_text = msg.get("task", "").strip()
                if not task_text:
                    await ws.send_json({"type": "error", "message": "Please provide a task."})
                    continue

                agent_settings = msg.get("agent_settings", {})
                browser_settings = msg.get("browser_settings", {})

                # Normalize keys (frontend sends camelCase, backend uses snake_case)
                if "llmProvider" in agent_settings:
                    agent_settings = _normalize_agent_settings(agent_settings)
                if "headless" in browser_settings:
                    browser_settings = _normalize_browser_settings(browser_settings)

                # Apply settings to state manager
                state.apply_settings(agent_settings, browser_settings)

                # Run agent in background, push results through WebSocket
                agent_task = asyncio.create_task(
                    run_agent_task(state, task_text, agent_settings, browser_settings, ws)
                )

            elif msg_type in ("stop", "pause", "resume"):
                # Control commands
                agent = state.bu_agent
                if agent:
                    if msg_type == "stop":
                        agent.state.stopped = True
                        agent.state.paused = False
                        logger.info("Stop signal received via WebSocket.")
                    elif msg_type == "pause":
                        agent.pause()
                        logger.info("Pause signal received via WebSocket.")
                    elif msg_type == "resume":
                        agent.resume()
                        logger.info("Resume signal received via WebSocket.")

            elif msg_type == "help_response":
                # User submitted response to help request
                response = msg.get("response", "")
                if state.bu_response_event and not state.bu_response_event.is_set():
                    state.bu_user_help_response = response if response else "User provided no text response."
                    state.bu_response_event.set()
                    logger.info(f"Help response received via WebSocket: {response[:100]}")

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected. Stopping agent task.")
        # Gracefully stop on disconnect
        if state.bu_agent:
            state.bu_agent.state.stopped = True
            state.bu_agent.state.paused = False
        if agent_task and not agent_task.done():
            agent_task.cancel()
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        try:
            await ws.send_json({"type": "error", "message": f"Server error: {e}"})
        except Exception:
            pass
    finally:
        if agent_task and not agent_task.done():
            agent_task.cancel()


def _normalize_agent_settings(settings: dict) -> dict:
    """Convert camelCase frontend keys to snake_case backend keys."""
    mapping = {
        "llmProvider": "llm_provider",
        "llmModelName": "llm_model_name",
        "llmTemperature": "llm_temperature",
        "useVision": "use_vision",
        "ollamaNumCtx": "ollama_num_ctx",
        "llmBaseUrl": "llm_base_url",
        "llmApiKey": "llm_api_key",
        "plannerLlmProvider": "planner_llm_provider",
        "plannerLlmModelName": "planner_llm_model_name",
        "plannerLlmTemperature": "planner_llm_temperature",
        "plannerUseVision": "planner_use_vision",
        "plannerOllamaNumCtx": "planner_ollama_num_ctx",
        "plannerLlmBaseUrl": "planner_llm_base_url",
        "plannerLlmApiKey": "planner_llm_api_key",
        "overrideSystemPrompt": "override_system_prompt",
        "extendSystemPrompt": "extend_system_prompt",
        "maxSteps": "max_steps",
        "maxActions": "max_actions",
        "maxInputTokens": "max_input_tokens",
        "toolCallingMethod": "tool_calling_method",
        "mcpServerConfig": "mcp_server_config",
    }
    return {mapping.get(k, k): v for k, v in settings.items()}


def _normalize_browser_settings(settings: dict) -> dict:
    """Convert camelCase frontend keys to snake_case backend keys."""
    mapping = {
        "browserBinaryPath": "browser_binary_path",
        "browserUserDataDir": "browser_user_data_dir",
        "useOwnBrowser": "use_own_browser",
        "keepBrowserOpen": "keep_browser_open",
        "headless": "headless",
        "disableSecurity": "disable_security",
        "windowW": "window_w",
        "windowH": "window_h",
        "cdpUrl": "cdp_url",
        "wssUrl": "wss_url",
        "saveRecordingPath": "save_recording_path",
        "saveTracePath": "save_trace_path",
        "saveAgentHistoryPath": "save_agent_history_path",
        "saveDownloadPath": "save_download_path",
    }
    return {mapping.get(k, k): v for k, v in settings.items()}
