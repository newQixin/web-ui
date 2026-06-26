"""
Shared dependencies module — avoids circular imports between main.py and API routes.
Holds the global StateManager singleton.
"""

import logging

from src.server.state_manager import StateManager

logger = logging.getLogger(__name__)

# Global state manager instance (initialized on first access)
_state_manager: StateManager | None = None


def get_state() -> StateManager:
    """Get or create the global StateManager instance."""
    global _state_manager
    if _state_manager is None:
        _state_manager = StateManager()
        logger.info("StateManager created (lazy init).")
    return _state_manager


def init_state() -> StateManager:
    """Explicitly initialize the state manager (called at app startup)."""
    global _state_manager
    _state_manager = StateManager()
    logger.info("StateManager initialized.")
    return _state_manager
