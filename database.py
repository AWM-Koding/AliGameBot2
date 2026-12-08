import sqlite3
from config import DB_NAME, START_HP, START_ATK, START_DEF, START_GOLD


def get_conn():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create the game tables and apply safe migrations for existing databases."""
    conn = get_conn()
    try:
        cur = conn.cursor()

        # SQLite does not allow bind parameters in DDL DEFAULT expressions.
        # These values are trusted integer constants from config.py.
        cur.execute(
            f"""
            CREATE TABLE IF NOT EXISTS players (
                user_id INTEGER PRIMARY KEY,
                name TEXT,
                level INTEGER NOT NULL DEFAULT 1,
                exp INTEGER NOT NULL DEFAULT 0,
                hp INTEGER NOT NULL DEFAULT {int(START_HP)},
                max_hp INTEGER NOT NULL DEFAULT {int(START_HP)},
                base_atk INTEGER NOT NULL DEFAULT {int(START_ATK)},
                base_def INTEGER NOT NULL DEFAULT {int(START_DEF)},
                gold INTEGER NOT NULL DEFAULT {int(START_GOLD)},
                equipped_weapon TEXT DEFAULT NULL,
                equipped_armor TEXT DEFAULT NULL,
                kills INTEGER NOT NULL DEFAULT 0,
                last_daily INTEGER NOT NULL DEFAULT 0,
                is_banned INTEGER NOT NULL DEFAULT 0
            )
            """
        )

        # Upgrade databases created before is_banned was added.
        player_columns = {row[1] for row in cur.execute("PRAGMA table_info(players)")}
        if "is_banned" not in player_columns:
            cur.execute("ALTER TABLE players ADD COLUMN is_banned INTEGER NOT NULL DEFAULT 0")

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                item_key TEXT NOT NULL,
                UNIQUE(user_id, item_key)
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS claimed_quests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                quest_id TEXT NOT NULL,
                UNIQUE(user_id, quest_id)
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS active_battles (
                user_id INTEGER PRIMARY KEY,
                monster_id TEXT NOT NULL,
                monster_name TEXT NOT NULL,
                monster_hp INTEGER NOT NULL,
                monster_atk INTEGER NOT NULL,
                monster_def INTEGER NOT NULL,
                exp_reward INTEGER NOT NULL,
                gold_reward INTEGER NOT NULL
            )
            """
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
