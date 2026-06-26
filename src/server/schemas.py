"""Pydantic schemas for FastAPI request/response models."""

from typing import Any, Optional
from pydantic import BaseModel, Field


# --- Settings ---

class SettingsUpdateRequest(BaseModel):
    tab: str
    key: str
    value: Any


class SettingsBatchUpdateRequest(BaseModel):
    agent_settings: Optional[dict[str, Any]] = None
    browser_settings: Optional[dict[str, Any]] = None


class SettingsResponse(BaseModel):
    agent_settings: dict[str, Any]
    browser_settings: dict[str, Any]


class ModelChoiceResponse(BaseModel):
    provider: str
    choices: list[str]
    default: str


# --- Agent ---

class AgentRunRequest(BaseModel):
    task: str
    agent_settings: dict[str, Any]
    browser_settings: dict[str, Any]


class AgentRunResponse(BaseModel):
    task_id: str


class AgentStatusResponse(BaseModel):
    running: bool
    paused: bool
    task_id: Optional[str] = None
    chat_history: list[dict[str, Any]] = []


class AgentActionResponse(BaseModel):
    success: bool
    message: str = ""


class PauseResumeResponse(BaseModel):
    success: bool
    paused: bool


class HelpResponseRequest(BaseModel):
    response: str


# --- Deep Research ---

class DeepResearchRunRequest(BaseModel):
    topic: str
    resume_task_id: Optional[str] = None
    parallel_num: int = 1
    save_dir: str = "./tmp/deep_research"
    agent_settings: dict[str, Any]
    browser_settings: dict[str, Any]
    mcp_server_config: Optional[str] = None


class DeepResearchRunResponse(BaseModel):
    task_id: str


class DeepResearchStatusResponse(BaseModel):
    running: bool
    task_id: Optional[str] = None
    report_ready: bool = False
    markdown_content: str = ""


# --- Config I/O ---

class ConfigSaveResponse(BaseModel):
    filename: str
    path: str


class ConfigLoadResponse(BaseModel):
    settings: dict[str, Any]


# --- MCP ---

class McpParseResponse(BaseModel):
    config: dict[str, Any]


# --- Common ---

class SuccessResponse(BaseModel):
    success: bool
    message: str = ""


# --- WebSocket Messages ---

class WsStartMessage(BaseModel):
    type: str = "start"
    task: str
    agent_settings: dict[str, Any] = {}
    browser_settings: dict[str, Any] = {}


class WsControlMessage(BaseModel):
    type: str  # "stop", "pause", "resume", "help_response"
    response: Optional[str] = None
