"""Expose the root-level quest service through the services package."""
from quest_service import claim_quest, get_quests_status

__all__ = ["claim_quest", "get_quests_status"]
