"""Expose the root-level combat service through the services package."""
from combat_service import process_turn, start_battle

__all__ = ["process_turn", "start_battle"]
