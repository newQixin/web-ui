"""
Pure Python state manager — adapted from webui_manager.py.
Removes all Gradio Component dependencies.
Manages configuration, agent instances, and browser lifecycle.
"""

import asyncio
import json
import logging
import os
import time
import uuid
from datetime import datetime
from typing import Any, Optional

from browser_use.agent.service import Agent
from browser_use.browser.browser import Browser
from browser_use.browser.context import BrowserContext

from src.agent.deep_research.deep_research_agent import DeepResearchAgent
from src.browser.custom_browser import CustomBrowser
from src.browser.custom_context import CustomBrowserContext
from src.controller.custom_controller import CustomController

logger = logging.getLogger(__name__)

# Default settings — mirrors the original Gradio component defaults
DEFAULT_SETTINGS: dict[str, Any] = {
    "agent_settings.llm_provider": "openai",
    "agent_settings.llm_model_name": "gpt-4o",
    "agent_settings.llm_temperature": 0.6,
    "agent_settings.use_vision": True,
    "agent_settings.ollama_num_ctx": 16000,
    "agent_settings.llm_base_url": "",
    "agent_settings.llm_api_key": "",
    "agent_settings.planner_llm_provider": "",
    "agent_settings.planner_llm_model_name": "",
    "agent_settings.planner_llm_temperature": 0.6,
    "agent_settings.planner_use_vision": False,
    "agent_settings.planner_ollama_num_ctx": 16000,
    "agent_settings.planner_llm_base_url": "",
    "agent_settings.planner_llm_api_key": "",
    "agent_settings.override_system_prompt": "",
    "agent_settings.extend_system_prompt": "",
    "agent_settings.max_steps": 100,
    "agent_settings.max_actions": 10,
    "agent_settings.max_input_tokens": 128000,
    "agent_settings.tool_calling_method": "auto",
    "agent_settings.mcp_server_config": "",
    "browser_settings.browser_binary_path": "",
    "browser_settings.browser_user_data_dir": "",
    "browser_settings.use_own_browser": False,
    "browser_settings.keep_browser_open": True,
    "browser_settings.headless": False,
    "browser_settings.disable_security": False,
    "browser_settings.window_w": 1280,
    "browser_settings.window_h": 1100,
    "browser_settings.cdp_url": "",
    "browser_settings.wss_url": "",
    "browser_settings.save_recording_path": "",
    "browser_settings.save_trace_path": "",
    "browser_settings.save_agent_history_path": "./tmp/agent_history",
    "browser_settings.save_download_path": "./tmp/downloads",
}


class StateManager:
    """Central state manager for Browser Use WebUI — no Gradio dependency."""

    def __init__(self, settings_save_dir: str = "./tmp/webui_settings"):
        # Configuration store: "namespace.key" -> value
        self._settings: dict[str, Any] = dict(DEFAULT_SETTINGS)
        self.settings_save_dir = settings_save_dir
        os.makedirs(self.settings_save_dir, exist_ok=True)

        # Browser Use Agent state
        self.bu_agent: Optional[Agent] = None
        self.bu_browser: Optional[CustomBrowser] = None
        self.bu_browser_context: Optional[CustomBrowserContext] = None
        self.bu_controller: Optional[CustomController] = None
        self.bu_chat_history: list[dict[str, Any]] = []
        self.bu_response_event: Optional[asyncio.Event] = None
        self.bu_user_help_response: Optional[str] = None
        self.bu_current_task: Optional[asyncio.Task] = None
        self.bu_agent_task_id: Optional[str] = None

        # Deep Research Agent state
        self.dr_agent: Optional[DeepResearchAgent] = None
        self.dr_current_task: Optional[asyncio.Task] = None
        self.dr_agent_task_id: Optional[str] = None
        self.dr_save_dir: Optional[str] = None
        self.dr_task_id: Optional[str] = None

    # --- Configuration Methods ---

    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get configuration value by namespaced key (e.g. 'agent_settings.llm_provider')."""
        return self._settings.get(key, default)

    def set_setting(self, key: str, value: Any) -> None:
        """Set a single configuration value."""
        self._settings[key] = value

    def get_namespace(self, namespace: str) -> dict[str, Any]:
        """Get all settings under a namespace (e.g. 'agent_settings')."""
        prefix = f"{namespace}."
        return {
            k[len(prefix):]: v
            for k, v in self._settings.items()
            if k.startswith(prefix)
        }

    def get_all_settings(self) -> dict[str, dict[str, Any]]:
        """Get all settings grouped by namespace."""
        return {
            "agent_settings": self.get_namespace("agent_settings"),
            "browser_settings": self.get_namespace("browser_settings"),
        }

    def apply_settings(self, agent_settings: dict[str, Any] | None = None,
                       browser_settings: dict[str, Any] | None = None) -> None:
        """Apply settings from dicts."""
        if agent_settings:
            for k, v in agent_settings.items():
                self._settings[f"agent_settings.{k}"] = v
        if browser_settings:
            for k, v in browser_settings.items():
                self._settings[f"browser_settings.{k}"] = v

    # --- Config Persistence ---

    def save_config(self) -> str:
        """Save current settings to a JSON file, return file path."""
        # Filter out non-serializable or file-type settings
        cur_settings = {}
        for key, value in self._settings.items():
            if value is not None and not isinstance(value, (bytes,)):
                try:
                    json.dumps(value)
                    cur_settings[key] = value
                except (TypeError, ValueError):
                    continue

        config_name = datetime.now().strftime("%Y%m%d-%H%M%S")
        file_path = os.path.join(self.settings_save_dir, f"{config_name}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(cur_settings, f, indent=4, ensure_ascii=False)

        logger.info(f"Configuration saved to: {file_path}")
        return file_path

    def load_config(self, config_path: str) -> dict[str, Any]:
        """Load settings from a JSON file, return the settings dict."""
        with open(config_path, "r", encoding="utf-8") as f:
            ui_settings = json.load(f)

        # Apply loaded settings
        for key, value in ui_settings.items():
            if key in self._settings or key.startswith(("agent_settings.", "browser_settings.", "deep_research_agent.")):
                self._settings[key] = value

        logger.info(f"Configuration loaded from: {config_path}")
        return ui_settings

    # --- Browser Use Agent Lifecycle ---

    def init_browser_use_agent(self) -> None:
        """Initialize (or reset) browser use agent state."""
        self.bu_agent = None
        self.bu_browser = None
        self.bu_browser_context = None
        self.bu_controller = None
        self.bu_chat_history = []
        self.bu_response_event = None
        self.bu_user_help_response = None
        self.bu_current_task = None
        self.bu_agent_task_id = None

    def init_deep_research_agent(self) -> None:
        """Initialize (or reset) deep research agent state."""
        self.dr_agent = None
        self.dr_current_task = None
        self.dr_agent_task_id = None
        self.dr_save_dir = None
        self.dr_task_id = None

    async def close_browser(self) -> None:
        """Close current browser and context, cancelling any running task."""
        if self.bu_current_task and not self.bu_current_task.done():
            self.bu_current_task.cancel()
            self.bu_current_task = None

        if self.bu_browser_context:
            logger.info("Closing browser context.")
            try:
                await self.bu_browser_context.close()
            except Exception as e:
                logger.warning(f"Error closing browser context: {e}")
            self.bu_browser_context = None

        if self.bu_browser:
            logger.info("Closing browser.")
            try:
                await self.bu_browser.close()
            except Exception as e:
                logger.warning(f"Error closing browser: {e}")
            self.bu_browser = None

    def get_agent_status(self) -> dict[str, Any]:
        """Return current agent execution status."""
        task = self.bu_current_task
        agent = self.bu_agent
        return {
            "running": task is not None and not task.done(),
            "paused": getattr(agent, 'state', None) and getattr(agent.state, 'paused', False),
            "stopped": getattr(agent, 'state', None) and getattr(agent.state, 'stopped', False),
            "task_id": self.bu_agent_task_id,
            "chat_history": self.bu_chat_history,
        }
