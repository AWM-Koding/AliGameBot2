from database import get_conn
from game_data import QUESTS
from services.player_service import get_or_create_player


def get_quests_status(user_id: int):
    player = get_or_create_player(user_id)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT quest_id FROM claimed_quests WHERE user_id = ?", (user_id,))
    claimed = {r["quest_id"] for r in cur.fetchall()}
    conn.close()

    result = []
    for q in QUESTS:
        is_claimed = q["id"] in claimed
        can_claim = (not is_claimed) and (player["kills"] >= q["target_kills"])
        result.append({
            **q,
            "current_kills": player["kills"],
            "is_claimed": is_claimed,
            "can_claim": can_claim,
        })
    return result


def claim_quest(user_id: int, quest_id: str):
    statuses = get_quests_status(user_id)
    target = next((q for q in statuses if q["id"] == quest_id), None)
    if not target:
        return False, "Kvest topilmadi."
    if target["is_claimed"]:
        return False, "Bu kvest mukofoti allaqachon olingan!"
    if not target["can_claim"]:
        return False, f"Kvest hali bajarilmagan ({target['current_kills']}/{target['target_kills']})."

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO claimed_quests (user_id, quest_id) VALUES (?, ?)", (user_id, quest_id))
    cur.execute(
        "UPDATE players SET gold = gold + ?, exp = exp + ? WHERE user_id = ?",
        (target["reward_gold"], target["reward_exp"], user_id),
    )
    conn.commit()
    conn.close()
    return True, f"🎁 Kvest mukofoti olindi: +{target['reward_gold']} oltin va +{target['reward_exp']} EXP!"
