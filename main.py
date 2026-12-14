import os
import logging
import threading
import http.server

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    WebAppInfo,
)
from telegram.error import TelegramError
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

CHANNEL_USERNAME = "@etehodrop"
CHANNEL_URL = "https://t.me/etehodrop"
SITE_URL = "https://etehodropp.netlify.app"

SUPPORT_USER = "@eteho"
DEPOSIT_USER = "@eteho"

logging.basicConfig(level=logging.INFO)

TEXTS = {
    "ru": {
        "choose": "🌍 Выберите язык:",
        "subscribe": "👋 Добро пожаловать!\n\nЧтобы продолжить, подпишитесь на наш канал.",
        "subscribe_btn": "📢 Подписаться",
        "check_btn": "✅ Я подписался",
        "not_sub": "❌ Подписка пока не обнаружена. Попробуйте ещё раз.",
        "error": "⚠️ Не удалось проверить подписку.",
        "success": "✅ Подписка подтверждена!\n\nТеперь нажмите на профиль бота, чтобы перейти в приложение, а затем нажмите кнопку «Открыть приложение».",
        "open": "🚀 Открыть приложение",
        "main": "Добро пожаловать в Eteho Drop!\n\nПоддержка: {support}\nВыводы: {support}\nПополнение: {deposit}",
    },
    "en": {
        "choose": "🌍 Choose your language:",
        "subscribe": "👋 Welcome!\n\nSubscribe to our channel to continue.",
        "subscribe_btn": "📢 Subscribe",
        "check_btn": "✅ I subscribed",
        "not_sub": "❌ Subscription not found. Try again.",
        "error": "⚠️ Could not check subscription.",
        "success": "✅ Subscription confirmed!\n\nTap the bot's profile to enter the app, then press Open App.",
        "open": "🚀 Open App",
        "main": "Welcome to Eteho Drop!\n\nSupport: {support}\nWithdrawals: {support}\nDeposits: {deposit}",
    },
    "hi": {
        "choose": "🌍 अपनी भाषा चुनें:",
        "subscribe": "👋 स्वागत है!\n\nआगे बढ़ने के लिए हमारे चैनल को सब्सक्राइब करें।",
        "subscribe_btn": "📢 सब्सक्राइब करें",
        "check_btn": "✅ मैंने सब्सक्राइब किया",
        "not_sub": "❌ सदस्यता नहीं मिली। फिर कोशिश करें।",
        "error": "⚠️ सदस्यता की जाँच नहीं हो सकी।",
        "success": "✅ सदस्यता की पुष्टि हुई!\n\nऐप में जाने के लिए बॉट की प्रोफ़ाइल पर टैप करें और फिर Open App दबाएँ।",
        "open": "🚀 ऐप खोलें",
        "main": "Eteho Drop में आपका स्वागत है!\n\nसहायता: {support}\nनिकासी: {support}\nजमा: {deposit}",
    },
    "zh": {
        "choose": "🌍 请选择语言：",
        "subscribe": "👋 欢迎！\n\n请先订阅我们的频道以继续。",
        "subscribe_btn": "📢 订阅频道",
        "check_btn": "✅ 我已订阅",
        "not_sub": "❌ 尚未检测到订阅，请重试。",
        "error": "⚠️ 无法检查订阅状态。",
        "success": "✅ 订阅成功！\n\n点击机器人头像进入应用，然后点击“打开应用”。",
        "open": "🚀 打开应用",
        "main": "欢迎使用 Eteho Drop！\n\n客服：{support}\n提现：{support}\n充值：{deposit}",
    }
}


def language_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        ],
        [
            InlineKeyboardButton("🇮🇳 हिन्दी", callback_data="lang_hi"),
            InlineKeyboardButton("🇨🇳 中文", callback_data="lang_zh"),
        ]
    ])


def subscription_keyboard(lang):
    t = TEXTS[lang]

    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            t["subscribe_btn"],
            url=CHANNEL_URL
        )],
        [InlineKeyboardButton(
            t["check_btn"],
            callback_data="check_subscription"
        )]
    ])


def app_keyboard(lang):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            TEXTS[lang]["open"],
            web_app=WebAppInfo(url=SITE_URL)
        )]
    ])


async def is_subscribed(user_id, context):
    try:
        member = await context.bot.get_chat_member(
            CHANNEL_USERNAME,
            user_id
        )

        return member.status in (
            "creator",
            "administrator",
            "member") or (
            member.status == "restricted"
            and member.is_member
        )

    except TelegramError:
        logging.exception("Subscription check failed")
        return None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌍 Выберите язык / Choose language / भाषा चुनें / 选择语言",
        reply_markup=language_keyboard()
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if query.data.startswith("lang_"):
        lang = query.data.replace("lang_", "")
        context.user_data["lang"] = lang

        await query.message.reply_text(
            TEXTS[lang]["subscribe"],
            reply_markup=subscription_keyboard(lang)
        )
        return

    if query.data == "check_subscription":
        lang = context.user_data.get("lang", "ru")
        t = TEXTS[lang]

        subscribed = await is_subscribed(user_id, context)

        if subscribed is True:
            await query.message.reply_text(
                t["success"],
                reply_markup=app_keyboard(lang)
            )

            await query.message.reply_text(
                t["main"].format(
                    support=SUPPORT_USER,
                    deposit=DEPOSIT_USER
                )
            )

        elif subscribed is False:
            await query.message.reply_text(
                t["not_sub"],
                reply_markup=subscription_keyboard(lang)
            )

        else:
            await query.message.reply_text(t["error"])


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "ru")
    await update.message.reply_text(TEXTS[lang]["main"].format(
        support=SUPPORT_USER,
        deposit=DEPOSIT_USER
    ))


async def site_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(SITE_URL)


async def support_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(SUPPORT_USER)


async def withdraw_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(SUPPORT_USER)


async def topup_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(DEPOSIT_USER)


class _Health(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    do_HEAD = do_GET

    def log_message(self, *args):
        pass


def keep_alive():
    port = int(os.getenv("PORT", "10000"))
    http.server.ThreadingHTTPServer(("0.0.0.0", port), _Health).serve_forever()


def main():
    if not BOT_TOKEN:
        raise RuntimeError("Установите переменную окружения BOT_TOKEN")

    threading.Thread(target=keep_alive, daemon=True).start()

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("site", site_command))
    app.add_handler(CommandHandler("support", support_command))
    app.add_handler(CommandHandler("withdraw", withdraw_command))
    app.add_handler(CommandHandler("topup", topup_command))
    app.add_handler(CallbackQueryHandler(button_handler))

    logging.info("Eteho Drop bot started")

    app.run_polling()


if __name__ == "__main__":
    main()
