import html
import logging

from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    filters,
    ContextTypes,
)

# ====== SOZLAMALAR ======
TOKEN = "8614093181:AAHSPdpOaBi1d99HLUpydpVA0F0ON0BAGK4"   # ← 1) BotFather bergan yangi token
GROUP_ID = -1005943583182                               # ← 2) Guruh ID si (masalan -1001234567890)

ABOUT_TEXT = (                             # ← 3) "Biz haqimizda" matni
    "🏫 <b>Olmazor ITMA Eco school</b>\n\n"
    "Bu yerga maktab haqida ma'lumot yozing: manzil, telefon, "
    "ish vaqti, ijtimoiy tarmoqlar va hokazo."
)
# ========================

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)  # tokenni terminalda yashiradi

ISM, SINF, TAKLIF = range(3)

BTN_TAKLIF = "📝 Takliflar"
BTN_ABOUT = "ℹ️ Biz haqimizda"

MENU = ReplyKeyboardMarkup([[BTN_TAKLIF, BTN_ABOUT]], resize_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    name = update.effective_user.first_name
    await update.message.reply_text(
        f"Salom, {name}! 👋\nQanday yordam bera olaman? Bo'limni tanlang:",
        reply_markup=MENU,
    )
    return ConversationHandler.END


async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ABOUT_TEXT, parse_mode="HTML", reply_markup=MENU)


async def takliflar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Siz <b>Olmazor ITMA Eco school</b> ga taklif yubormoqchisiz.\n\n"
        "Iltimos, <b>ism va familiyangizni</b> yozing:\n"
        "(Bekor qilish: /bekor)",
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ISM


async def get_ism(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["ism"] = update.message.text.strip()
    await update.message.reply_text(
        "Endi <b>sinfingizni</b> yozing (masalan: 9-A):", parse_mode="HTML"
    )
    return SINF


async def get_sinf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["sinf"] = update.message.text.strip()
    await update.message.reply_text(
        "Yaxshi. Endi <b>taklifingizni</b> yozing:", parse_mode="HTML"
    )
    return TAKLIF


async def get_taklif(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    ism = html.escape(context.user_data.get("ism", "—"))
    sinf = html.escape(context.user_data.get("sinf", "—"))
    taklif = html.escape(update.message.text.strip())

    username = f"@{html.escape(user.username)}" if user.username else "username yo'q"
    profil = f'<a href="tg://user?id={user.id}">Profilni ochish</a>'

    xabar = (
        "📩 <b>Yangi taklif</b>\n\n"
        f"👤 <b>Ism familiya:</b> {ism}\n"
        f"🎓 <b>Sinf:</b> {sinf}\n"
        f"✈️ <b>Telegram:</b> {username}\n"
        f"🆔 <b>User ID:</b> <code>{user.id}</code>\n"
        f"🔗 {profil}\n\n"
        f"💬 <b>Taklif:</b>\n{taklif}"
    )

    if not GROUP_ID:
        await update.message.reply_text(
            "⚠️ Bot hali guruhga ulanmagan. Administratorga xabar bering.",
            reply_markup=MENU,
        )
        return ConversationHandler.END

    try:
        await context.bot.send_message(chat_id=GROUP_ID, text=xabar, parse_mode="HTML")
        await update.message.reply_text("✅ Taklifingiz yuborildi. Rahmat!", reply_markup=MENU)
    except Exception as e:
        logging.error("Guruhga yuborib bo'lmadi: %s", e)
        await update.message.reply_text(
            "❌ Taklifni yuborishda xatolik bo'ldi. Keyinroq urinib ko'ring.",
            reply_markup=MENU,
        )

    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Bekor qilindi.", reply_markup=MENU)
    return ConversationHandler.END


async def chat_id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Chat ID: {update.effective_chat.id}")


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[
            CommandHandler("takliflar", takliflar),
            MessageHandler(filters.Regex(f"^{BTN_TAKLIF}$"), takliflar),
        ],
        states={
            ISM: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_ism)],
            SINF: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_sinf)],
            TAKLIF: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_taklif)],
        },
        fallbacks=[
            CommandHandler("bekor", cancel),
            CommandHandler("start", start),
        ],
    )

    app.add_handler(conv)
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bizhaqimizda", about))
    app.add_handler(MessageHandler(filters.Regex(f"^{BTN_ABOUT}$"), about))
    app.add_handler(CommandHandler("id", chat_id_command))

    print("Bot ishga tushdi. To'xtatish: Ctrl + C")
    app.run_polling()


if __name__ == "__main__":
    main()