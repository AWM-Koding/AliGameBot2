from telebot import types
from config import ADMIN_IDS
from services.admin_service import (
    get_server_stats,
    get_player_info,
    admin_add_gold,
    admin_add_levels,
    admin_set_ban,
    get_all_active_user_ids,
)


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def admin_menu_markup():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("📊 Statistika", callback_data="adm_stats"),
        types.InlineKeyboardButton("🔍 O'yinchi info", callback_data="adm_lookup"),
    )
    kb.add(
        types.InlineKeyboardButton("💰 Oltin berish", callback_data="adm_gold"),
        types.InlineKeyboardButton("⭐ Daraja berish", callback_data="adm_level"),
    )
    kb.add(
        types.InlineKeyboardButton("🚫 Ban qilish", callback_data="adm_ban"),
        types.InlineKeyboardButton("✅ Bandan ochish", callback_data="adm_unban"),
    )
    kb.add(types.InlineKeyboardButton("📢 Rassilka (Xabar yuborish)", callback_data="adm_broadcast"))
    return kb


def cancel_markup():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("❌ Bekor qilish", callback_data="adm_cancel"))
    return kb


def register_admin_handlers(bot):
    @bot.message_handler(commands=["admin"])
    def cmd_admin(msg):
        if not is_admin(msg.from_user.id):
            bot.reply_to(msg, "⛔ Sizda admin huquqi yo'q.")
            return
        bot.send_message(
            msg.chat.id,
            "🛠 **Admin Boshqaruv Paneli**\nKerakli bo'limni tanlang:",
            parse_mode="Markdown",
            reply_markup=admin_menu_markup(),
        )

    def step_lookup(msg):
        if not is_admin(msg.from_user.id):
            return
        try:
            uid = int(msg.text.strip())
        except (ValueError, AttributeError):
            bot.send_message(msg.chat.id, "❌ Noto'g'ri ID. Raqam kiriting.", reply_markup=admin_menu_markup())
            return
        p = get_player_info(uid)
        if not p:
            bot.send_message(
                msg.chat.id,
                f"❌ `{uid}` ID li o'yinchi topilmadi.",
                parse_mode="Markdown",
                reply_markup=admin_menu_markup(),
            )
            return
        ban_status = "🚫 Bloklangan" if p["is_banned"] else "✅ Faol"
        text = (
            f"🔍 **O'yinchi ma'lumotlari:**\n"
            f"• ID: `{p['user_id']}`\n"
            f"• Ism: **{p['name']}**\n"
            f"• Holat: {ban_status}\n"
            f"• Daraja: {p['level']} (EXP: {p['exp']})\n"
            f"• HP: {p['hp']}/{p['max_hp']} | ATK: {p['base_atk']} | DEF: {p['base_def']}\n"
            f"• Oltin: {p['gold']} | G'alabalar: {p['kills']}"
        )
        bot.send_message(msg.chat.id, text, parse_mode="Markdown", reply_markup=admin_menu_markup())

    def step_gold(msg):
        if not is_admin(msg.from_user.id):
            return
        try:
            parts = msg.text.strip().split()
            uid = int(parts[0])
            amount = int(parts[1])
        except (ValueError, IndexError, AttributeError):
            bot.send_message(
                msg.chat.id,
                "❌ Format xato. Misol: `123456789 500`",
                parse_mode="Markdown",
                reply_markup=admin_menu_markup(),
            )
            return
        _, res = admin_add_gold(uid, amount)
        bot.send_message(msg.chat.id, res, parse_mode="Markdown", reply_markup=admin_menu_markup())

    def step_level(msg):
        if not is_admin(msg.from_user.id):
            return
        try:
            parts = msg.text.strip().split()
            uid = int(parts[0])
            lvls = int(parts[1])
        except (ValueError, IndexError, AttributeError):
            bot.send_message(
                msg.chat.id,
                "❌ Format xato. Misol: `123456789 3`",
                parse_mode="Markdown",
                reply_markup=admin_menu_markup(),
            )
            return
        _, res = admin_add_levels(uid, lvls)
        bot.send_message(msg.chat.id, res, parse_mode="Markdown", reply_markup=admin_menu_markup())

    def step_ban(msg, ban_flag: bool):
        if not is_admin(msg.from_user.id):
            return
        try:
            uid = int(msg.text.strip())
        except (ValueError, AttributeError):
            bot.send_message(msg.chat.id, "❌ Noto'g'ri ID. Raqam kiriting.", reply_markup=admin_menu_markup())
            return
        if uid in ADMIN_IDS and ban_flag:
            bot.send_message(msg.chat.id, "⛔ Adminni ban qilib bo'lmaydi!", reply_markup=admin_menu_markup())
            return
        _, res = admin_set_ban(uid, ban_flag)
        bot.send_message(msg.chat.id, res, parse_mode="Markdown", reply_markup=admin_menu_markup())

    def step_broadcast(msg):
        if not is_admin(msg.from_user.id):
            return
        user_ids = get_all_active_user_ids()
        sent = 0
        failed = 0
        for uid in user_ids:
            try:
                bot.copy_message(uid, msg.chat.id, msg.message_id)
                sent += 1
            except Exception:
                failed += 1
        bot.send_message(
            msg.chat.id,
            f"📢 **Rassilka yakunlandi:**\n✅ Yuborildi: {sent}\n❌ Yetib bormadi: {failed}",
            parse_mode="Markdown",
            reply_markup=admin_menu_markup(),
        )

    @bot.callback_query_handler(func=lambda c: c.data.startswith("adm_"))
    def admin_callbacks(call):
        uid = call.from_user.id
        if not is_admin(uid):
            bot.answer_callback_query(call.id, "⛔ Ruxsat yo'q!", show_alert=True)
            return

        data = call.data
        bot.clear_step_handler_by_chat_id(call.message.chat.id)

        if data == "adm_cancel":
            bot.edit_message_text(
                "🛠 **Admin Boshqaruv Paneli**\nKerakli bo'limni tanlang:",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="Markdown",
                reply_markup=admin_menu_markup(),
            )
            bot.answer_callback_query(call.id, "Bekor qilindi")

        elif data == "adm_stats":
            s = get_server_stats()
            top_txt = f"{s['top_player']['name']} ({s['top_player']['level']}-lvl)" if s["top_player"] else "Yo'q"
            text = (
                "📊 **Server Statistikasi:**\n\n"
                f"👥 Jami o'yinchilar: **{s['total_users']}**\n"
                f"🚫 Bloklanganlar: **{s['banned_users']}**\n"
                f"⚔️ Faol janglar: **{s['active_battles']}**\n"
                f"💰 Jami aylanmadagi oltin: **{s['total_gold']}**\n"
                f"💀 Jami o'ldirilgan monsterlar: **{s['total_kills']}**\n"
                f"👑 Eng kuchli o'yinchi: **{top_txt}**"
            )
            bot.edit_message_text(
                text,
                call.message.chat.id,
                call.message.message_id,
                parse_mode="Markdown",
                reply_markup=admin_menu_markup(),
            )
            bot.answer_callback_query(call.id)

        elif data == "adm_lookup":
            sent = bot.send_message(
                call.message.chat.id,
                "🔍 O'yinchining Telegram ID raqamini yuboring:",
                reply_markup=cancel_markup(),
            )
            bot.register_next_step_handler(sent, step_lookup)
            bot.answer_callback_query(call.id)

        elif data == "adm_gold":
            sent = bot.send_message(
                call.message.chat.id,
                "💰 O'yinchi ID va oltin miqdorini bo'sh joy bilan yuboring.\nMisol: `123456789 500` (ayirish uchun `-200`)",
                parse_mode="Markdown",
                reply_markup=cancel_markup(),
            )
            bot.register_next_step_handler(sent, step_gold)
            bot.answer_callback_query(call.id)

        elif data == "adm_level":
            sent = bot.send_message(
                call.message.chat.id,
                "⭐ O'yinchi ID va qo'shiladigan daraja sonini yuboring.\nMisol: `123456789 2`",
                parse_mode="Markdown",
                reply_markup=cancel_markup(),
            )
            bot.register_next_step_handler(sent, step_level)
            bot.answer_callback_query(call.id)

        elif data == "adm_ban":
            sent = bot.send_message(
                call.message.chat.id,
                "🚫 Bloklanadigan o'yinchi ID raqamini yuboring:",
                reply_markup=cancel_markup(),
            )
            bot.register_next_step_handler(sent, lambda m: step_ban(m, True))
            bot.answer_callback_query(call.id)

        elif data == "adm_unban":
            sent = bot.send_message(
                call.message.chat.id,
                "✅ Blokdan chiqariladigan o'yinchi ID raqamini yuboring:",
                reply_markup=cancel_markup(),
            )
            bot.register_next_step_handler(sent, lambda m: step_ban(m, False))
            bot.answer_callback_query(call.id)

        elif data == "adm_broadcast":
            sent = bot.send_message(
                call.message.chat.id,
                "📢 Barcha o'yinchilarga yuboriladigan xabarni (matn, rasm yoki video) yuboring:",
                reply_markup=cancel_markup(),
            )
            bot.register_next_step_handler(sent, step_broadcast)
            bot.answer_callback_query(call.id)
