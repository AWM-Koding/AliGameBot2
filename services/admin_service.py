"""Expose the root-level admin service through the services package."""
from admin_service import (
    admin_add_gold,
    admin_add_levels,
    admin_set_ban,
    get_all_active_user_ids,
    get_player_info,
    get_server_stats,
)

__all__ = [
    "admin_add_gold",
    "admin_add_levels",
    "admin_set_ban",
    "get_all_active_user_ids",
    "get_player_info",
    "get_server_stats",
]
