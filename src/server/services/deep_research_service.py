"""
Deep Research agent execution service — adapted from deep_research_agent_tab.py.
Replaces Gradio async generator with WebSocket push.
"""

import asyncio
import json
import logging
import os
from typing import Any, Optional

from fastapi import WebSocket

from src.server.state_manager import StateManager
from src.utils import llm_provider
from src.agent.deep_research.deep_research_agent import DeepResearchAgent

logger = logging.getLogger(__name__)


def _read_file_safe(file_path: str) -> Optional[str]:
    """Safely read a file, returning None if it doesn't exist or on error."""
    if not os.path.exists(file_path):
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {e}")
        return None


async def _initialize_llm(
    provider: Optional[str],
    model_name: Optional[str],
    temperature: float,
    base_url: Optional[str],
    api_key: Optional[str],
    num_ctx: Optional[int] = None,
):
    """Initializes the LLM based on settings."""
    if not provider or not model_name:
        logger.info("LLM Provider or Model Name not specified.")
        return None
    try:
        llm = llm_provider.get_llm_model(
            provider=provider,
            model_name=model_name,
            temperature=temperature,
            base_url=base_url or None,
            api_key=api_key or None,
            num_ctx=num_ctx if provider == "ollama" else None,
        )
        return llm
    except Exception as e:
        logger.error(f"Failed to initialize LLM: {e}", exc_info=True)
        return None


async def run_deep_research(
    state: StateManager,
    topic: str,
    agent_settings: dict[str, Any],
    browser_settings: dict[str, Any],
    resume_task_id: Optional[str],
    parallel_num: int,
    save_dir: str,
    mcp_config: Optional[dict[str, Any]],
    ws: WebSocket,
) -> None:
    """Run the deep research agent, pushing progress via WebSocket."""

    if not topic.strip():
        await ws.send_json({"type": "error", "message": "Please enter a research task."})
        return

    # Validate save directory
    safe_root_dir = os.path.abspath("./tmp/deep_research")
    normalized_dir = os.path.abspath(os.path.normpath(save_dir))
    if os.path.commonpath([normalized_dir, safe_root_dir]) != safe_root_dir:
        normalized_dir = safe_root_dir
        logger.warning(f"Unsafe save_dir, using default: {safe_root_dir}")

    state.dr_save_dir = normalized_dir
    os.makedirs(normalized_dir, exist_ok=True)

    await ws.send_json({
        "type": "progress",
        "content": "Starting research...",
        "task_id": resume_task_id,
    })

    # Helper to get settings
    def _gs(key: str, default=None):
        val = agent_settings.get(key)
        return val if val is not None else state.get_setting(f"agent_settings.{key}", default)

    def _gbs(key: str, default=None):
        val = browser_settings.get(key)
        return val if val is not None else state.get_setting(f"browser_settings.{key}", default)

    agent_task = None
    running_task_id = None
    plan_file_path = None
    report_file_path = None
    last_plan_content = None
    last_plan_mtime = 0

    try:
        # Initialize LLM
        llm = await _initialize_llm(
            _gs("llm_provider"), _gs("llm_model_name"),
            max(float(_gs("llm_temperature", 0.5)), 0.5),
            _gs("llm_base_url"), _gs("llm_api_key"),
            int(_gs("ollama_num_ctx", 16000)) if _gs("llm_provider") == "ollama" else None,
        )
        if not llm:
            raise ValueError("LLM Initialization failed. Please check Agent Settings.")

        # Browser config
        browser_config_dict = {
            "headless": str(_gbs("headless", "false")).lower() in ("true", "1", "yes"),
            "disable_security": str(_gbs("disable_security", "false")).lower() in ("true", "1", "yes"),
            "browser_binary_path": _gbs("browser_binary_path"),
            "user_data_dir": _gbs("browser_user_data_dir"),
            "window_width": int(_gbs("window_w", 1280)),
            "window_height": int(_gbs("window_h", 1100)),
        }

        # Initialize agent
        if not state.dr_agent:
            state.dr_agent = DeepResearchAgent(
                llm=llm,
                browser_config=browser_config_dict,
                mcp_server_config=mcp_config,
            )
            logger.info("DeepResearchAgent initialized.")

        # Start agent
        agent_run_coro = state.dr_agent.run(
            topic=topic,
            task_id=resume_task_id,
            save_dir=normalized_dir,
            max_parallel_browsers=parallel_num,
        )
        agent_task = asyncio.create_task(agent_run_coro)
        state.dr_current_task = agent_task

        await asyncio.sleep(1.0)

        # Determine task ID
        running_task_id = state.dr_agent.current_task_id or resume_task_id
        if not running_task_id:
            logger.warning("Could not determine running task ID immediately.")

        state.dr_task_id = running_task_id

        # Monitor progress
        if running_task_id:
            task_dir = os.path.join(normalized_dir, str(running_task_id))
            plan_file_path = os.path.join(task_dir, "research_plan.md")
            report_file_path = os.path.join(task_dir, "report.md")

        while not agent_task.done():
            agent_stopped = getattr(state.dr_agent, 'stopped', False)
            if agent_stopped:
                break

            # Check for updated plan
            if plan_file_path:
                try:
                    current_mtime = os.path.getmtime(plan_file_path) if os.path.exists(plan_file_path) else 0
                    if current_mtime > last_plan_mtime:
                        plan_content = _read_file_safe(plan_file_path)
                        if plan_content is not None and plan_content != last_plan_content:
                            await ws.send_json({
                                "type": "progress",
                                "content": plan_content,
                                "task_id": running_task_id,
                            })
                            last_plan_content = plan_content
                            last_plan_mtime = current_mtime
                except Exception as e:
                    logger.warning(f"Error monitoring plan file: {e}")
                    await asyncio.sleep(2.0)

            await asyncio.sleep(1.0)

        # Finalization
        logger.info("Deep research task processing finished.")
        final_result_dict = await agent_task
        logger.info(f"Deep research completed. Result keys: {final_result_dict.keys() if final_result_dict else 'None'}")

        if not running_task_id and final_result_dict and 'task_id' in final_result_dict:
            running_task_id = final_result_dict['task_id']
            state.dr_task_id = running_task_id

        if report_file_path and os.path.exists(report_file_path):
            report_content = _read_file_safe(report_file_path)
            if report_content:
                await ws.send_json({
                    "type": "done",
                    "content": report_content,
                    "task_id": running_task_id,
                    "report_file": report_file_path,
                })
            else:
                await ws.send_json({"type": "error", "message": "Error reading final report."})
        elif final_result_dict and 'report' in final_result_dict:
            await ws.send_json({
                "type": "done",
                "content": final_result_dict['report'],
                "task_id": running_task_id,
            })
        else:
            await ws.send_json({"type": "error", "message": "Final report not found."})

    except Exception as e:
        logger.error(f"Error during Deep Research: {e}", exc_info=True)
        await ws.send_json({
            "type": "error",
            "message": f"Research failed: {e}",
        })

    finally:
        state.dr_current_task = None
        state.dr_task_id = None
