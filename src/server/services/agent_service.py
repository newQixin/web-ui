"""
Core agent execution service — adapted from browser_use_agent_tab.py.
Replaces Gradio async generator (yield Dict[Component, Any]) with WebSocket push (await ws.send_json()).

Key changes:
- No Gradio Component references — all UI state sent via WebSocket JSON
- Settings received as plain dicts, not extracted from gr.components
- gr.update() status changes → {"type": "status", ...} WebSocket messages
- Browser screenshots → {"type": "screenshot", ...} WebSocket messages
- Help requests handled via WebSocket bidirectional comms
"""

import asyncio
import json
import logging
import os
import uuid
from typing import Any, Optional

from fastapi import WebSocket
from browser_use.agent.views import AgentHistoryList, AgentOutput
from browser_use.browser.browser import BrowserConfig
from browser_use.browser.context import BrowserContext, BrowserContextConfig
from browser_use.browser.views import BrowserState
from langchain_core.language_models.chat_models import BaseChatModel

from src.agent.browser_use.browser_use_agent import BrowserUseAgent
from src.browser.custom_browser import CustomBrowser
from src.controller.custom_controller import CustomController
from src.server.state_manager import StateManager
from src.utils import llm_provider

logger = logging.getLogger(__name__)


# --- LLM Initialization (unchanged from original) ---

async def _initialize_llm(
    provider: Optional[str],
    model_name: Optional[str],
    temperature: float,
    base_url: Optional[str],
    api_key: Optional[str],
    num_ctx: Optional[int] = None,
) -> Optional[BaseChatModel]:
    """Initializes the LLM based on settings. Returns None if provider/model is missing."""
    if not provider or not model_name:
        logger.info("LLM Provider or Model Name not specified, LLM will be None.")
        return None
    try:
        logger.info(f"Initializing LLM: Provider={provider}, Model={model_name}, Temp={temperature}")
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


# --- Agent Output Formatting (unchanged) ---

def _format_agent_output(model_output: AgentOutput) -> str:
    """Formats AgentOutput for display in chat using JSON."""
    content = ""
    if model_output:
        try:
            action_dump = [
                action.model_dump(exclude_none=True) for action in model_output.action
            ]
            state_dump = model_output.current_state.model_dump(exclude_none=True)
            model_output_dump = {
                "current_state": state_dump,
                "action": action_dump,
            }
            json_string = json.dumps(model_output_dump, indent=4, ensure_ascii=False)
            content = f"<pre><code class='language-json'>{json_string}</code></pre>"
        except Exception as e:
            logger.error(f"Error formatting agent output: {e}")
            content = f"<pre><code>Error formatting agent output.\nRaw output:\n{str(model_output)}</code></pre>"
    return content.strip()


# --- Callbacks (adapted for WebSocket) ---

async def _handle_new_step(
    state: StateManager, ws: WebSocket,
    browser_state: BrowserState, output: AgentOutput, step_num: int
):
    """Callback for each agent step — pushes chat message via WebSocket."""
    step_num -= 1
    logger.info(f"Step {step_num} completed.")

    # Screenshot handling
    screenshot_data = getattr(browser_state, "screenshot", None)
    screenshot_b64 = None
    if screenshot_data and isinstance(screenshot_data, str) and len(screenshot_data) > 100:
        screenshot_b64 = screenshot_data

    # Format agent output
    formatted_output = _format_agent_output(output)

    # Build chat message
    step_header = f"--- **Step {step_num}** ---"
    final_content = step_header + "\n" + formatted_output

    chat_message = {"role": "assistant", "content": final_content.strip()}
    state.bu_chat_history.append(chat_message)

    # Push via WebSocket
    await ws.send_json({
        "type": "step",
        "step_num": step_num,
        "message": chat_message,
        "screenshot": screenshot_b64,
    })

    await asyncio.sleep(0.05)


def _handle_done(state: StateManager, ws: WebSocket, history: AgentHistoryList):
    """Callback when agent finishes — captures summary for later push."""
    logger.info(
        f"Agent task finished. Duration: {history.total_duration_seconds():.2f}s, "
        f"Tokens: {history.total_input_tokens()}"
    )
    final_summary = "**Task Completed**\n"
    final_summary += f"- Duration: {history.total_duration_seconds():.2f} seconds\n"
    final_summary += f"- Total Input Tokens: {history.total_input_tokens()}\n"

    final_result = history.final_result()
    if final_result:
        final_summary += f"- Final Result: {final_result}\n"

    errors = history.errors()
    if errors and any(errors):
        final_summary += f"- **Errors:**\n```\n{errors}\n```\n"
    else:
        final_summary += "- Status: Success\n"

    state.bu_chat_history.append({"role": "assistant", "content": final_summary})


async def _ask_assistant_callback(
    state: StateManager, ws: WebSocket,
    query: str, browser_context: BrowserContext
) -> dict[str, Any]:
    """Callback triggered by agent's ask_for_assistant action."""
    logger.info("Agent requires assistance. Waiting for user input.")

    state.bu_chat_history.append({
        "role": "assistant",
        "content": f"**Need Help:** {query}\nPlease provide information or perform the required action, then type your response below.",
    })

    # Notify frontend via WebSocket
    await ws.send_json({
        "type": "help_request",
        "query": query,
    })

    # Wait for user response
    state.bu_response_event = asyncio.Event()
    state.bu_user_help_response = None

    try:
        logger.info("Waiting for user response event...")
        await asyncio.wait_for(state.bu_response_event.wait(), timeout=3600.0)
        logger.info("User response event received.")
    except asyncio.TimeoutError:
        logger.warning("Timeout waiting for user assistance.")
        state.bu_chat_history.append({
            "role": "assistant",
            "content": "**Timeout:** No response received. Trying to proceed.",
        })
        state.bu_response_event = None
        return {"response": "Timeout: User did not respond."}

    response = state.bu_user_help_response
    state.bu_chat_history.append({"role": "user", "content": response})
    state.bu_response_event = None
    return {"response": response}


# --- Core Agent Execution (adapted from run_agent_task) ---

async def run_agent_task(
    state: StateManager,
    task: str,
    agent_settings: dict[str, Any],
    browser_settings: dict[str, Any],
    ws: WebSocket,
) -> None:
    """Handles the entire lifecycle of initializing and running the agent.
    Pushes all updates via WebSocket instead of yielding Gradio updates."""

    # --- 1. Validate Task ---
    if not task.strip():
        await ws.send_json({"type": "error", "message": "Please enter a task."})
        return

    state.bu_chat_history.append({"role": "user", "content": task})

    await ws.send_json({
        "type": "status",
        "running": True,
        "paused": False,
        "stopped": False,
    })

    # --- 2. Extract Settings ---
    def _gs(key: str, default=None):
        """Get a setting with fallback to state manager defaults."""
        val = agent_settings.get(key)
        if val is None or val == "":
            val = state.get_setting(f"agent_settings.{key}", default)
        return val

    def _gbs(key: str, default=None):
        """Get a browser setting."""
        val = browser_settings.get(key)
        if val is None or val == "":
            val = state.get_setting(f"browser_settings.{key}", default)
        return val

    # Agent settings
    override_system_prompt = _gs("override_system_prompt") or None
    extend_system_prompt = _gs("extend_system_prompt") or None
    llm_provider_name = _gs("llm_provider", "openai")
    llm_model_name = _gs("llm_model_name", "gpt-4o")
    llm_temperature = float(_gs("llm_temperature", 0.6))
    use_vision = _gs("use_vision", True)
    ollama_num_ctx = int(_gs("ollama_num_ctx", 16000))
    llm_base_url = _gs("llm_base_url") or None
    llm_api_key = _gs("llm_api_key") or None
    max_steps = int(_gs("max_steps", 100))
    max_actions = int(_gs("max_actions", 10))
    max_input_tokens = int(_gs("max_input_tokens", 128000))
    tool_calling_str = _gs("tool_calling_method", "auto")
    tool_calling_method = tool_calling_str if tool_calling_str != "None" else None
    mcp_server_config_str = _gs("mcp_server_config") or None
    mcp_server_config = json.loads(mcp_server_config_str) if mcp_server_config_str else None

    # Planner LLM settings
    planner_llm_provider_name = _gs("planner_llm_provider") or None
    planner_llm = None
    planner_use_vision = False
    if planner_llm_provider_name:
        planner_llm_model_name = _gs("planner_llm_model_name")
        planner_llm_temperature = float(_gs("planner_llm_temperature", 0.6))
        planner_ollama_num_ctx = int(_gs("planner_ollama_num_ctx", 16000))
        planner_llm_base_url = _gs("planner_llm_base_url") or None
        planner_llm_api_key = _gs("planner_llm_api_key") or None
        planner_use_vision = _gs("planner_use_vision", False)
        planner_llm = await _initialize_llm(
            planner_llm_provider_name, planner_llm_model_name,
            planner_llm_temperature, planner_llm_base_url, planner_llm_api_key,
            planner_ollama_num_ctx if planner_llm_provider_name == "ollama" else None,
        )

    # Browser settings
    browser_binary_path = _gbs("browser_binary_path") or None
    browser_user_data_dir = _gbs("browser_user_data_dir") or None
    use_own_browser = str(_gbs("use_own_browser", "false")).lower() in ("true", "1", "yes")
    keep_browser_open = str(_gbs("keep_browser_open", "true")).lower() in ("true", "1", "yes")
    headless = str(_gbs("headless", "false")).lower() in ("true", "1", "yes")
    disable_security = str(_gbs("disable_security", "false")).lower() in ("true", "1", "yes")
    window_w = int(_gbs("window_w", 1280))
    window_h = int(_gbs("window_h", 1100))
    cdp_url = _gbs("cdp_url") or None
    wss_url = _gbs("wss_url") or None
    save_recording_path = _gbs("save_recording_path") or None
    save_trace_path = _gbs("save_trace_path") or None
    save_agent_history_path = _gbs("save_agent_history_path", "./tmp/agent_history")
    save_download_path = _gbs("save_download_path", "./tmp/downloads")

    # Ensure directories exist
    for path in [save_agent_history_path, save_recording_path, save_trace_path, save_download_path]:
        if path:
            os.makedirs(path, exist_ok=True)

    # --- 3. Initialize LLM ---
    main_llm = await _initialize_llm(
        llm_provider_name, llm_model_name, llm_temperature,
        llm_base_url, llm_api_key,
        ollama_num_ctx if llm_provider_name == "ollama" else None,
    )

    # --- 4. Setup Callbacks ---
    async def step_callback_wrapper(browser_state: BrowserState, output: AgentOutput, step_num: int):
        await _handle_new_step(state, ws, browser_state, output, step_num)

    def done_callback_wrapper(history: AgentHistoryList):
        _handle_done(state, ws, history)

    async def ask_callback_wrapper(query: str, browser_context: BrowserContext) -> dict[str, Any]:
        return await _ask_assistant_callback(state, ws, query, browser_context)

    # --- 5. Initialize Controller ---
    if not state.bu_controller:
        state.bu_controller = CustomController(ask_assistant_callback=ask_callback_wrapper)
        await state.bu_controller.setup_mcp_client(mcp_server_config)

    # --- 6. Initialize Browser and Context ---
    should_close_browser_on_finish = not keep_browser_open

    try:
        # Close existing resources if not keeping open
        if not keep_browser_open:
            if state.bu_browser_context:
                logger.info("Closing previous browser context.")
                await state.bu_browser_context.close()
                state.bu_browser_context = None
            if state.bu_browser:
                logger.info("Closing previous browser.")
                await state.bu_browser.close()
                state.bu_browser = None

        # Create Browser if needed
        if not state.bu_browser:
            logger.info("Launching new browser instance.")
            extra_args = []
            if use_own_browser:
                browser_binary_path = os.getenv("BROWSER_PATH", None) or browser_binary_path
                if browser_binary_path == "":
                    browser_binary_path = None
                browser_user_data = browser_user_data_dir or os.getenv("BROWSER_USER_DATA", None)
                if browser_user_data:
                    extra_args += [f"--user-data-dir={browser_user_data}"]
            else:
                browser_binary_path = None

            state.bu_browser = CustomBrowser(
                config=BrowserConfig(
                    headless=headless,
                    disable_security=disable_security,
                    browser_binary_path=browser_binary_path,
                    extra_browser_args=extra_args,
                    wss_url=wss_url,
                    cdp_url=cdp_url,
                    new_context_config=BrowserContextConfig(
                        window_width=window_w,
                        window_height=window_h,
                    ),
                )
            )

        # Create Context if needed
        if not state.bu_browser_context:
            logger.info("Creating new browser context.")
            context_config = BrowserContextConfig(
                trace_path=save_trace_path if save_trace_path else None,
                save_recording_path=save_recording_path if save_recording_path else None,
                save_downloads_path=save_download_path if save_download_path else None,
                window_height=window_h,
                window_width=window_w,
            )
            if not state.bu_browser:
                raise ValueError("Browser not initialized, cannot create context.")
            state.bu_browser_context = await state.bu_browser.new_context(config=context_config)

        # --- 7. Initialize or Update Agent ---
        state.bu_agent_task_id = str(uuid.uuid4())
        task_history_dir = os.path.join(save_agent_history_path, state.bu_agent_task_id)
        os.makedirs(task_history_dir, exist_ok=True)
        history_file = os.path.join(task_history_dir, f"{state.bu_agent_task_id}.json")
        gif_path = os.path.join(task_history_dir, f"{state.bu_agent_task_id}.gif")

        if not state.bu_agent:
            logger.info(f"Initializing new agent for task: {task}")
            state.bu_agent = BrowserUseAgent(
                task=task,
                llm=main_llm,
                browser=state.bu_browser,
                browser_context=state.bu_browser_context,
                controller=state.bu_controller,
                register_new_step_callback=step_callback_wrapper,
                register_done_callback=done_callback_wrapper,
                use_vision=use_vision,
                override_system_message=override_system_prompt,
                extend_system_message=extend_system_prompt,
                max_input_tokens=max_input_tokens,
                max_actions_per_step=max_actions,
                tool_calling_method=tool_calling_method,
                planner_llm=planner_llm,
                use_vision_for_planner=planner_use_vision if planner_llm else False,
                source="webui",
            )
            state.bu_agent.state.agent_id = state.bu_agent_task_id
            state.bu_agent.settings.generate_gif = gif_path
        else:
            state.bu_agent.state.agent_id = state.bu_agent_task_id
            state.bu_agent.add_new_task(task)
            state.bu_agent.settings.generate_gif = gif_path
            state.bu_agent.browser = state.bu_browser
            state.bu_agent.browser_context = state.bu_browser_context
            state.bu_agent.controller = state.bu_controller

        # --- 8. Run Agent and Stream Updates ---
        agent_run_coro = state.bu_agent.run(max_steps=max_steps)
        agent_task = asyncio.create_task(agent_run_coro)
        state.bu_current_task = agent_task

        last_chat_len = len(state.bu_chat_history)

        while not agent_task.done():
            is_paused = state.bu_agent.state.paused
            is_stopped = state.bu_agent.state.stopped

            # Handle pause
            if is_paused:
                await ws.send_json({
                    "type": "status",
                    "running": True,
                    "paused": True,
                    "stopped": False,
                })

                while is_paused and not agent_task.done():
                    is_paused = state.bu_agent.state.paused
                    is_stopped = state.bu_agent.state.stopped
                    if is_stopped:
                        break
                    await asyncio.sleep(0.2)

                if agent_task.done() or is_stopped:
                    break

                # Resumed
                await ws.send_json({
                    "type": "status",
                    "running": True,
                    "paused": False,
                    "stopped": False,
                })

            # Handle stop
            if is_stopped:
                logger.info("Agent has stopped.")
                if not agent_task.done():
                    try:
                        await asyncio.wait_for(agent_task, timeout=1.0)
                    except asyncio.TimeoutError:
                        agent_task.cancel()
                    except Exception:
                        pass
                break

            # Handle help request
            if state.bu_response_event is not None:
                await ws.send_json({
                    "type": "status",
                    "running": True,
                    "paused": True,  # Effectively paused while waiting for help
                    "stopped": False,
                })
                await state.bu_response_event.wait()

                if not agent_task.done():
                    await ws.send_json({
                        "type": "status",
                        "running": True,
                        "paused": False,
                        "stopped": False,
                    })
                else:
                    break

            # Push chat updates
            if len(state.bu_chat_history) > last_chat_len:
                last_chat_len = len(state.bu_chat_history)

            # Push browser screenshot (headless mode)
            if headless and state.bu_browser_context:
                try:
                    screenshot_b64 = await state.bu_browser_context.take_screenshot()
                    if screenshot_b64:
                        await ws.send_json({
                            "type": "screenshot",
                            "data": screenshot_b64,
                            "format": "jpeg",
                        })
                except Exception as e:
                    logger.debug(f"Screenshot capture error (non-critical): {e}")

            await asyncio.sleep(0.1)  # Polling interval

        # --- 9. Task Finalization ---
        state.bu_agent.state.paused = False
        state.bu_agent.state.stopped = False

        try:
            logger.info("Agent task completing...")
            if not agent_task.done():
                await agent_task
            elif agent_task.exception():
                agent_task.result()

            logger.info(f"Saving agent history to: {history_file}")
            state.bu_agent.save_history(history_file)

            final_data = {
                "type": "done",
                "summary": state.bu_chat_history[-1]["content"] if state.bu_chat_history else "",
                "history_file": history_file if os.path.exists(history_file) else None,
                "gif_file": gif_path if os.path.exists(gif_path) else None,
            }
            await ws.send_json(final_data)

        except asyncio.CancelledError:
            logger.info("Agent task was cancelled.")
            state.bu_chat_history.append({"role": "assistant", "content": "**Task Cancelled**."})
            await ws.send_json({
                "type": "error",
                "message": "**Task Cancelled**.",
            })
        except Exception as e:
            logger.error(f"Error during agent execution: {e}", exc_info=True)
            error_message = f"**Agent Execution Error:**\n```\n{type(e).__name__}: {e}\n```"
            state.bu_chat_history.append({"role": "assistant", "content": error_message})
            await ws.send_json({
                "type": "error",
                "message": error_message,
            })

        finally:
            state.bu_current_task = None

            # Close browser/context if requested
            if should_close_browser_on_finish:
                if state.bu_browser_context:
                    logger.info("Closing browser context after task.")
                    await state.bu_browser_context.close()
                    state.bu_browser_context = None
                if state.bu_browser:
                    logger.info("Closing browser after task.")
                    await state.bu_browser.close()
                    state.bu_browser = None

            # Final status
            await ws.send_json({
                "type": "status",
                "running": False,
                "paused": False,
                "stopped": False,
            })

    except Exception as e:
        logger.error(f"Error setting up agent task: {e}", exc_info=True)
        state.bu_current_task = None
        await ws.send_json({
            "type": "error",
            "message": f"**Setup Error:** {e}",
        })
        await ws.send_json({
            "type": "status",
            "running": False,
            "paused": False,
            "stopped": False,
        })
