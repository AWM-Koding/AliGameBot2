import time
from database import get_conn
from game_data import ITEMS
from config import DAILY_REWARD_GOLD, DAILY_COOLDOWN_SEC


def get_or_create_player(user_id: int, name: str = "Jangchi"):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM players WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    if not row:
        cur.execute("INSERT INTO players (user_id, name) VALUES (?, ?)", (user_id, name))
        conn.commit()
        cur.execute("SELECT * FROM players WHERE user_id = ?", (user_id,))
        row = cur.fetchone()
    conn.close()
    return dict(row)


def is_user_banned(user_id: int) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT is_banned FROM players WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return bool(row and row["is_banned"])


def get_total_stats(player: dict):
    atk = player["base_atk"]
    defense = player["base_def"]
    if player["equipped_weapon"] in ITEMS:
        w = ITEMS[player["equipped_weapon"]]
        atk += w["atk"]
        defense += w["def"]
    if player["equipped_armor"] in ITEMS:
        a = ITEMS[player["equipped_armor"]]
        atk += a["atk"]
        defense += a["def"]
    return atk, defense


def get_inventory(user_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT item_key FROM inventory WHERE user_id = ?", (user_id,))
    items = [r["item_key"] for r in cur.fetchall()]
    conn.close()
    return items


def buy_item(user_id: int, item_key: str):
    if item_key not in ITEMS:
        return False, "Bunday buyum mavjud emas."
    player = get_or_create_player(user_id)
    item = ITEMS[item_key]
    inv = get_inventory(user_id)

    if item_key in inv:
        return False, "Sizda bu buyum allaqachon bor!"
    if player["gold"] < item["price"]:
        return False, f"Oltin yetarli emas! ({item['price']} oltin kerak)"

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE players SET gold = gold - ? WHERE user_id = ?", (item["price"], user_id))
    cur.execute("INSERT INTO inventory (user_id, item_key) VALUES (?, ?)", (user_id, item_key))
    conn.commit()
    conn.close()
    return True, f"✅ **{item['name']}** sotib olindi va inventarga qo'shildi!"


def equip_item(user_id: int, item_key: str):
    inv = get_inventory(user_id)
    if item_key not in inv or item_key not in ITEMS:
        return False, "Bu buyum inventaringizda yo'q."
    item = ITEMS[item_key]
    col = "equipped_weapon" if item["type"] == "weapon" else "equipped_armor"
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(f"UPDATE players SET {col} = ? WHERE user_id = ?", (item_key, user_id))
    conn.commit()
    conn.close()
    return True, f"🛡 **{item['name']}** jihozlandi!"


def claim_daily_bonus(user_id: int):
    player = get_or_create_player(user_id)
    now = int(time.time())
    elapsed = now - (player.get("last_daily") or 0)
    if elapsed < DAILY_COOLDOWN_SEC:
        rem = DAILY_COOLDOWN_SEC - elapsed
        hours = rem // 3600
        mins = (rem % 3600) // 60
        return False, f"⏳ Kunlik bonusni olish uchun yana **{hours} soat {mins} daqiqa** kuting."

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE players SET gold = gold + ?, hp = max_hp, last_daily = ? WHERE user_id = ?",
        (DAILY_REWARD_GOLD, now, user_id),
    )
    conn.commit()
    conn.close()
    return True, f"🎁 Kunlik bonus olindi: **+{DAILY_REWARD_GOLD} oltin** va joningiz to'liq tiklandi!"
