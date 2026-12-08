import sqlite3
from config import DB_NAME, START_HP, START_ATK, START_DEF, START_GOLD


def get_conn():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS players (
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            level INTEGER DEFAULT 1,
            exp INTEGER DEFAULT 0,
            hp INTEGER DEFAULT ?,
            max_hp INTEGER DEFAULT ?,
            base_atk INTEGER DEFAULT ?,
            base_def INTEGER DEFAULT ?,
            gold INTEGER DEFAULT ?,
            equipped_weapon TEXT DEFAULT NULL,
            equipped_armor TEXT DEFAULT NULL,
            kills INTEGER DEFAULT 0,
            last_daily INTEGER DEFAULT 0,
            is_banned INTEGER DEFAULT 0
        )
        """,
        (START_HP, START_HP, START_ATK, START_DEF, START_GOLD),
    )

    try:
        cur.execute("ALTER TABLE players ADD COLUMN is_banned INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            item_key TEXT,
            UNIQUE(user_id, item_key)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS claimed_quests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            quest_id TEXT,
            UNIQUE(user_id, quest_id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS active_battles (
            user_id INTEGER PRIMARY KEY,
            monster_id TEXT,
            monster_name TEXT,
            monster_hp INTEGER,
            monster_atk INTEGER,
            monster_def INTEGER,
            exp_reward INTEGER,
            gold_reward INTEGER
        )
        """
    )
    conn.commit()
    conn.close()
