import asyncio
import os
from telegram import Update, WebAppInfo, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import sympy as sp
from aiohttp import web

# === CONFIGURATION ===
BOT_TOKEN = os.environ.get("BOT_TOKEN", "8000244965:AAHnUWrswXDfe7BfO9yZrgAKmdy6P33OC_U")
ADMIN_ID = os.environ.get("ADMIN_ID",6706183158)  # optional

# === START COMMAND ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(
            "Open Calculator",
            web_app=WebAppInfo(url="https://anonymouzbtc.github.io/My-calculate/")
        )]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "👋 Welcome! Tap below to open the scientific calculator mini app.",
        reply_markup=reply_markup
    )

# === CALC COMMAND ===
async def calc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        expression = " ".join(context.args)
        if not expression:
            await update.message.reply_text("❌ Please type something after /calc")
            return
        result = sp.sympify(expression)
        await update.message.reply_text(f"✅ Result: `{result}`", parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

# === ADVANCED COMMAND ===
async def advanced(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "⚠️ Usage: /advanced <expression>\nExample: /advanced sin(pi/2) + log(10)"
        )
        return
    expression = " ".join(context.args)
    try:
        expr = sp.sympify(expression, evaluate=True)
        simplified = sp.simplify(expr)
        await update.message.reply_text(f"🧮 Result: `{simplified}`", parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

# === HANDLE MINI APP DATA ===
async def handle_webapp_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if update.message.web_app_data:
            data = update.message.web_app_data.data
            await update.message.reply_text(f"🧮 Calculator result: `{data}`", parse_mode="Markdown")
    except Exception as e:
        print(f"Error handling WebAppData: {e}")

# === TINY WEB SERVER FOR UPTIME ROBOT ===
async def handle(request):
    return web.Response(text="Bot is alive!")

def run_web_server():
    app_server = web.Application()
    app_server.router.add_get('/', handle)
    loop = asyncio.get_event_loop()
    loop.create_task(web._run_app(app_server, port=int(os.environ.get("PORT", 8080))))

# === MAIN FUNCTION ===
async def main():
    run_web_server()  # start tiny web server for uptime pings

    app = Application.builder().token(BOT_TOKEN).build()

    # Add handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("calc", calc))
    app.add_handler(CommandHandler("advanced", advanced))
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, handle_webapp_data))

    print("🤖 Bot is running... (Press CTRL + C to stop)")
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()  # keeps it running

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(main())
