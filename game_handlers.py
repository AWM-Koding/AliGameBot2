from telebot import types
from config import POTION_PRICE, POTION_HEAL
from database import get_conn
from game_data import ITEMS
from services.player_service import (
    get_or_create_player,
    is_user_banned,
    get_total_stats,
    get_inventory,
    buy_item,
    equip_item,
    claim_daily_bonus,
)
from services.combat_service import start_battle, process_turn
from services.quest_service import get_quests_status, claim_quest


def main_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("⚔️ Ovga chiqish", "🐉 Boss Zindoni")
    kb.row("👤 Profil", "🎒 Inventar")
    kb.row("🏪 Do'kon", "📜 Kvestlar")
    kb.row("🎁 Kunlik bonus", "🏆 Reyting")
    return kb


def register_handlers(bot):
    @bot.message_handler(func=lambda m: is_user_banned(m.from_user.id))
    def blocked_user_msg(msg):
        bot.send_message(msg.chat.id, "🚫 Siz administrator tomonidan bloklangansiz.")

    @bot.message_handler(commands=["start"])
    def cmd_start(msg):
        p = get_or_create_player(msg.from_user.id, msg.from_user.first_name)
        bot.send_message(
            msg.chat.id,
            f"🏰 Qorong'u Qirollikka xush kelibsiz, **{p['name']}**!\nJang qilish va kuchayish uchun menyudan foydalaning.",
            parse_mode="Markdown",
            reply_markup=main_keyboard(),
        )

    @bot.message_handler(func=lambda m: m.text == "👤 Profil")
    def show_profile(msg):
        p = get_or_create_player(msg.from_user.id)
        atk, defense = get_total_stats(p)
        w_name = ITEMS[p["equipped_weapon"]]["name"] if p["equipped_weapon"] else "Yo'q"
        a_name = ITEMS[p["equipped_armor"]]["name"] if p["equipped_armor"] else "Yo'q"
        text = (
            f"👤 **{p['name']}** (Daraja {p['level']})\n"
            f"🆔 ID: `{p['user_id']}`\n"
            f"✨ Tajriba: {p['exp']}/{p['level']*100}\n"
            f"❤️ Jon (HP): {p['hp']}/{p['max_hp']}\n"
            f"🗡 Hujum: {atk} | 🛡 Himoya: {defense}\n"
            f"💰 Oltin: {p['gold']} | 💀 O'ldirilganlar: {p['kills']}\n\n"
            f"⚔️ Qurol: **{w_name}**\n"
            f"👕 Zirh: **{a_name}**"
        )
        bot.send_message(msg.chat.id, text, parse_mode="Markdown")

    @bot.message_handler(func=lambda m: m.text == "🎁 Kunlik bonus")
    def daily_bonus(msg):
        _, res = claim_daily_bonus(msg.from_user.id)
        bot.send_message(msg.chat.id, res, parse_mode="Markdown")

    @bot.message_handler(func=lambda m: m.text == "🏪 Do'kon")
    def show_shop(msg):
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton(
                f"🧪 Jon dorisi (+{POTION_HEAL} HP) — {POTION_PRICE} oltin",
                callback_data="buy_potion",
            )
        )
        for key, item in ITEMS.items():
            stat = f"+{item['atk']} ATK" if item["atk"] else f"+{item['def']} DEF"
            markup.add(
                types.InlineKeyboardButton(
                    f"{item['name']} ({stat}) — {item['price']} oltin",
                    callback_data=f"buy_{key}",
                )
            )
        bot.send_message(msg.chat.id, "🏪 **Savdogar do'koni:**", parse_mode="Markdown", reply_markup=markup)

    @bot.message_handler(func=lambda m: m.text == "🎒 Inventar")
    def show_inventory(msg):
        inv = get_inventory(msg.from_user.id)
        if not inv:
            bot.send_message(msg.chat.id, "🎒 Inventaringiz bo'sh.")
            return
        markup = types.InlineKeyboardMarkup(row_width=1)
        for key in inv:
            item = ITEMS[key]
            markup.add(types.InlineKeyboardButton(f"Jihozlash: {item['name']}", callback_data=f"equip_{key}"))
        bot.send_message(
            msg.chat.id,
            "🎒 **Buyumlaringiz (taqish uchun bosing):**",
            parse_mode="Markdown",
            reply_markup=markup,
        )

    @bot.message_handler(func=lambda m: m.text == "📜 Kvestlar")
    def show_quests(msg):
        quests = get_quests_status(msg.from_user.id)
        markup = types.InlineKeyboardMarkup(row_width=1)
        lines = ["📜 **Topshiriqlar (Kvestlar):**\n"]
        for q in quests:
            status = "✅ Olingan" if q["is_claimed"] else f"{min(q['current_kills'], q['target_kills'])}/{q['target_kills']}"
            lines.append(f"• **{q['title']}** [{status}] — 💰 {q['reward_gold']} | ✨ {q['reward_exp']} EXP")
            if q["can_claim"]:
                markup.add(types.InlineKeyboardButton(f"🎁 Mukofotni olish: {q['title']}", callback_data=f"quest_{q['id']}"))
        bot.send_message(msg.chat.id, "\n".join(lines), parse_mode="Markdown", reply_markup=markup)

    @bot.message_handler(func=lambda m: m.text == "🏆 Reyting")
    def show_top(msg):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT name, level, kills FROM players WHERE is_banned = 0 ORDER BY level DESC, kills DESC LIMIT 10")
        rows = cur.fetchall()
        conn.close()
        lines = ["🏆 **Eng kuchli 10 jangchi:**\n"]
        for idx, r in enumerate(rows, 1):
            lines.append(f"{idx}. **{r['name']}** — {r['level']}-daraja ({r['kills']} g'alaba)")
        bot.send_message(msg.chat.id, "\n".join(lines), parse_mode="Markdown")

    @bot.message_handler(func=lambda m: m.text in ["⚔️ Ovga chiqish", "🐉 Boss Zindoni"])
    def hunt(msg):
        is_boss = msg.text == "🐉 Boss Zindoni"
        monster, err = start_battle(msg.from_user.id, is_boss=is_boss)
        if err:
            bot.send_message(msg.chat.id, err, parse_mode="Markdown")
            return
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton("🗡 Zarba berish", callback_data="battle_attack"),
            types.InlineKeyboardButton("🏃 Qochish", callback_data="battle_run"),
        )
        bot.send_message(
            msg.chat.id,
            f"⚠️ Qarshingizdan **{monster['name']}** chiqdi!\n❤️ HP: {monster['hp']} | 🗡 ATK: {monster['atk']} | 🛡 DEF: {monster['def']}",
            parse_mode="Markdown",
            reply_markup=markup,
        )

    @bot.callback_query_handler(func=lambda c: not c.data.startswith("adm_"))
    def callbacks(call):
        uid = call.from_user.id
        if is_user_banned(uid):
            bot.answer_callback_query(call.id, "🚫 Siz bloklangansiz!", show_alert=True)
            return

        data = call.data

        if data == "buy_potion":
            p = get_or_create_player(uid)
            if p["gold"] < POTION_PRICE:
                bot.answer_callback_query(call.id, "Oltin yetarli emas!", show_alert=True)
                return
            if p["hp"] >= p["max_hp"]:
                bot.answer_callback_query(call.id, "Joningiz to'la!", show_alert=True)
                return
            new_hp = min(p["max_hp"], p["hp"] + POTION_HEAL)
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("UPDATE players SET gold = gold - ?, hp = ? WHERE user_id = ?", (POTION_PRICE, new_hp, uid))
            conn.commit()
            conn.close()
            bot.answer_callback_query(call.id, f"Dori ichildi! HP: {new_hp}/{p['max_hp']}")

        elif data.startswith("buy_"):
            item_key = data.replace("buy_", "")
            _, res_msg = buy_item(uid, item_key)
            bot.send_message(call.message.chat.id, res_msg, parse_mode="Markdown")
            bot.answer_callback_query(call.id)

        elif data.startswith("equip_"):
            item_key = data.replace("equip_", "")
            _, res_msg = equip_item(uid, item_key)
            bot.send_message(call.message.chat.id, res_msg, parse_mode="Markdown")
            bot.answer_callback_query(call.id)

        elif data.startswith("quest_"):
            quest_id = data.replace("quest_", "")
            _, res_msg = claim_quest(uid, quest_id)
            bot.send_message(call.message.chat.id, res_msg, parse_mode="Markdown")
            bot.answer_callback_query(call.id)

        elif data.startswith("battle_"):
            action = data.replace("battle_", "")
            status, text = process_turn(uid, action)
            if status == "ongoing":
                markup = types.InlineKeyboardMarkup()
                markup.add(
                    types.InlineKeyboardButton("🗡 Zarba berish", callback_data="battle_attack"),
                    types.InlineKeyboardButton("🏃 Qochish", callback_data="battle_run"),
                )
                bot.edit_message_text(
                    text,
                    call.message.chat.id,
                    call.message.message_id,
                    parse_mode="Markdown",
                    reply_markup=markup,
                )
            else:
                bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown")
            bot.answer_callback_query(call.id)
