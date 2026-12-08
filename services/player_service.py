"""Expose the root-level player service through the services package."""
from player_service import (
    buy_item,
    claim_daily_bonus,
    equip_item,
    get_inventory,
    get_or_create_player,
    get_total_stats,
    is_user_banned,
)

__all__ = [
    "buy_item",
    "claim_daily_bonus",
    "equip_item",
    "get_inventory",
    "get_or_create_player",
    "get_total_stats",
    "is_user_banned",
]
