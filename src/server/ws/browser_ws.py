"""
WebSocket handler for browser screenshot streaming (/ws/browser/screenshot).
Provides a low-frequency screenshot feed for headless mode browser view.
"""

import asyncio
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from src.server.dependencies import get_state

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws/browser/screenshot")
async def browser_screenshot_websocket(ws: WebSocket):
    """WebSocket endpoint for continuous browser screenshot streaming (~2 fps)."""
    await ws.accept()
    state = get_state()

    try:
        while True:
            # Check for control messages from client (non-blocking)
            try:
                raw = await asyncio.wait_for(ws.receive_text(), timeout=0.5)
                # If client sends anything, it's a disconnect signal essentially
                if raw:
                    break
            except asyncio.TimeoutError:
                pass  # No message received, continue streaming

            # Capture screenshot if browser context is available
            if state.bu_browser_context:
                try:
                    screenshot_b64 = await state.bu_browser_context.take_screenshot()
                    if screenshot_b64:
                        await ws.send_json({
                            "type": "frame",
                            "data": screenshot_b64,
                            "format": "jpeg",
                            "timestamp": asyncio.get_event_loop().time(),
                        })
                except Exception as e:
                    logger.debug(f"Screenshot capture failed: {e}")

            # Throttle to ~2 fps
            await asyncio.sleep(0.5)

    except WebSocketDisconnect:
        logger.info("Browser screenshot WebSocket disconnected.")
    except Exception as e:
        logger.error(f"Browser screenshot WebSocket error: {e}")
