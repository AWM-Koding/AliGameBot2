import os

# Set BOT_TOKEN in the hosting provider's environment/secrets settings.
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

_admin_ids = os.getenv("ADMIN_IDS", "8480810553")
try:
    ADMIN_IDS = [int(value.strip()) for value in _admin_ids.split(",") if value.strip()]
except ValueError as exc:
    raise ValueError("ADMIN_IDS must be a comma-separated list of Telegram numeric IDs") from exc

DB_NAME = os.getenv("DB_NAME", "rpg_world.db")

START_HP = 100
START_ATK = 10
START_DEF = 2
START_GOLD = 120
POTION_PRICE = 25
POTION_HEAL = 50
DAILY_REWARD_GOLD = 75
DAILY_COOLDOWN_SEC = 86400
