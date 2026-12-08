from database import get_conn


def get_server_stats():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS cnt FROM players")
    total_users = cur.fetchone()["cnt"]

    cur.execute("SELECT COUNT(*) AS cnt FROM players WHERE is_banned = 1")
    banned_users = cur.fetchone()["cnt"]

    cur.execute("SELECT COALESCE(SUM(gold), 0) AS total_gold, COALESCE(SUM(kills), 0) AS total_kills FROM players")
    agg = cur.fetchone()

    cur.execute("SELECT COUNT(*) AS cnt FROM active_battles")
    active_battles = cur.fetchone()["cnt"]

    cur.execute("SELECT user_id, name, level FROM players ORDER BY level DESC, kills DESC LIMIT 1")
    top_player = cur.fetchone()
    conn.close()

    return {
        "total_users": total_users,
        "banned_users": banned_users,
        "total_gold": agg["total_gold"],
        "total_kills": agg["total_kills"],
        "active_battles": active_battles,
        "top_player": dict(top_player) if top_player else None,
    }


def get_player_info(target_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM players WHERE user_id = ?", (target_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def admin_add_gold(target_id: int, amount: int):
    player = get_player_info(target_id)
    if not player:
        return False, f"❌ ID `{target_id}` bo'yicha o'yinchi topilmadi."
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE players SET gold = MAX(0, gold + ?) WHERE user_id = ?", (amount, target_id))
    conn.commit()
    conn.close()
    return True, f"✅ **{player['name']}** (`{target_id}`) hisobiga **{amount:+d} oltin** qo'shildi."


def admin_add_levels(target_id: int, levels: int):
    player = get_player_info(target_id)
    if not player:
        return False, f"❌ ID `{target_id}` bo'yicha o'yinchi topilmadi."
    new_lvl = max(1, player["level"] + levels)
    diff = new_lvl - player["level"]
    new_max_hp = max(100, player["max_hp"] + diff * 25)
    new_atk = max(10, player["base_atk"] + diff * 4)
    new_def = max(2, player["base_def"] + diff * 1)

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE players SET level = ?, max_hp = ?, hp = ?, base_atk = ?, base_def = ? WHERE user_id = ?",
        (new_lvl, new_max_hp, new_max_hp, new_atk, new_def, target_id),
    )
    conn.commit()
    conn.close()
    return True, f"✅ **{player['name']}** (`{target_id}`) yangi darajasi: **{new_lvl}**."


def admin_set_ban(target_id: int, ban: bool):
    player = get_player_info(target_id)
    if not player:
        return False, f"❌ ID `{target_id}` bo'yicha o'yinchi topilmadi."
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE players SET is_banned = ? WHERE user_id = ?", (1 if ban else 0, target_id))
    if ban:
        cur.execute("DELETE FROM active_battles WHERE user_id = ?", (target_id,))
    conn.commit()
    conn.close()
    status_txt = "bloklandi (BAN)" if ban else "blokdan chiqarildi (UNBAN)"
    return True, f"✅ **{player['name']}** (`{target_id}`) {status_txt}."


def get_all_active_user_ids():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM players WHERE is_banned = 0")
    ids = [r["user_id"] for r in cur.fetchall()]
    conn.close()
    return ids
