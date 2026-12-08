import random
from database import get_conn
from game_data import MONSTERS, BOSSES
from services.player_service import get_or_create_player, get_total_stats


def start_battle(user_id: int, is_boss: bool = False):
    player = get_or_create_player(user_id)
    if player["hp"] <= 0:
        return None, "💀 Joningiz qolmagan! Avval do'kondan dori iching."

    pool = BOSSES if is_boss else MONSTERS
    available = [m for m in pool if m["min_lvl"] <= player["level"]]
    if not available:
        return None, "🔒 Boss zindoniga kirish uchun kamida **3-daraja** bo'lishingiz kerak!"

    monster = random.choice(available)

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR REPLACE INTO active_battles
        (user_id, monster_id, monster_name, monster_hp, monster_atk, monster_def, exp_reward, gold_reward)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            monster["id"],
            monster["name"],
            monster["hp"],
            monster["atk"],
            monster["def"],
            monster["exp"],
            monster["gold"],
        ),
    )
    conn.commit()
    conn.close()
    return monster, None


def process_turn(user_id: int, action: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM active_battles WHERE user_id = ?", (user_id,))
    battle = cur.fetchone()
    if not battle:
        conn.close()
        return "ended", "Faol jang topilmadi."

    if action == "run":
        cur.execute("DELETE FROM active_battles WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()
        return "ended", "🏃 Jangdan muvaffaqiyatli qochdingiz."

    player = get_or_create_player(user_id)
    p_atk, p_def = get_total_stats(player)

    is_crit = random.random() < 0.20
    raw_dmg = max(1, p_atk - battle["monster_def"] + random.randint(-2, 3))
    dmg_to_monster = int(raw_dmg * 1.5) if is_crit else raw_dmg
    new_m_hp = battle["monster_hp"] - dmg_to_monster

    if new_m_hp <= 0:
        new_exp = player["exp"] + battle["exp_reward"]
        new_lvl = player["level"]
        max_hp = player["max_hp"]
        base_atk = player["base_atk"]
        base_def = player["base_def"]
        hp = player["hp"]
        lvl_msg = ""

        while new_exp >= new_lvl * 100:
            new_exp -= new_lvl * 100
            new_lvl += 1
            max_hp += 25
            hp = max_hp
            base_atk += 4
            base_def += 1
            lvl_msg = f"\n🎉 **YANGI DARAJA: {new_lvl}!** Barcha kuchlar oshdi va jon to'ldi!"

        cur.execute(
            """
            UPDATE players SET level=?, exp=?, hp=?, max_hp=?, base_atk=?, base_def=?,
            gold = gold + ?, kills = kills + 1 WHERE user_id=?
            """,
            (new_lvl, new_exp, hp, max_hp, base_atk, base_def, battle["gold_reward"], user_id),
        )
        cur.execute("DELETE FROM active_battles WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()
        return "ended", (
            f"🏆 **{battle['monster_name']}** mag'lub etildi!\n"
            f"✨ +{battle['exp_reward']} EXP | 💰 +{battle['gold_reward']} oltin{lvl_msg}"
        )

    dmg_to_player = max(1, battle["monster_atk"] - p_def + random.randint(-2, 2))
    new_p_hp = max(0, player["hp"] - dmg_to_player)

    if new_p_hp == 0:
        cur.execute("UPDATE players SET hp = 15 WHERE user_id = ?", (user_id,))
        cur.execute("DELETE FROM active_battles WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()
        return "ended", f"💀 **{battle['monster_name']}** sizni yengdi! Shahar tabiblari sizni 15 HP bilan qutqarib qoldi."

    cur.execute("UPDATE players SET hp = ? WHERE user_id = ?", (new_p_hp, user_id))
    cur.execute("UPDATE active_battles SET monster_hp = ? WHERE user_id = ?", (new_m_hp, user_id))
    conn.commit()
    conn.close()

    crit_txt = " (KRITIK!)" if is_crit else ""
    text = (
        f"⚔️ Siz **{battle['monster_name']}**ga **{dmg_to_monster}**{crit_txt} zarar berdingiz.\n"
        f"💥 Dushman sizga **{dmg_to_player}** zarar yetkazdi.\n\n"
        f"❤️ Sizning HP: **{new_p_hp}/{player['max_hp']}**\n"
        f"👹 {battle['monster_name']} HP: **{new_m_hp}**"
    )
    return "ongoing", text
