import json
import os
import random
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# ========= CONFIG =========
BOT_TOKEN = os.environ.get("8470456630:AAFXFd6Rqz3MQC44gwfPf-uV0XuBZFzLgrA")  # from Koyeb env
OWNER_ID = 6039931767

REPLIES_FILE = "replies.json"
STATE_FILE = "state.json"
USERS_FILE = "users.json"
# ==========================

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable not set")

# ---------- JSON HELPERS ----------

def load_json(file, default):
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

REPLIES = load_json(REPLIES_FILE, [])
STATE = load_json(STATE_FILE, {"enabled": False})
ALLOWED_USERS = load_json(USERS_FILE, [OWNER_ID])

# ---------- ACCESS ----------

def is_owner(update: Update):
    return update.effective_user.id == OWNER_ID

def is_allowed(update: Update):
    return update.effective_user.id in ALLOWED_USERS

async def access_denied(update: Update):
    await update.message.reply_text("⛔ Access Denied")

# ---------- STARTUP ----------

async def on_startup(app):
    await app.bot.send_message(
        chat_id=OWNER_ID,
        text="🚀 Bot Started Successfully on Koyeb"
    )

# ---------- COMMANDS ----------

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return await access_denied(update)

    STATE["enabled"] = True
    save_json(STATE_FILE, STATE)
    await update.message.reply_text("▶️ Auto reply STARTED")

async def stop_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return await access_denied(update)

    STATE["enabled"] = False
    save_json(STATE_FILE, STATE)
    await update.message.reply_text("⏸ Auto reply STOPPED")

async def addreply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return await access_denied(update)

    if not context.args:
        return await update.message.reply_text("❌ /addreply <text>")

    REPLIES.append(" ".join(context.args))
    save_json(REPLIES_FILE, REPLIES)
    await update.message.reply_text("✅ Reply added")

async def auto_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or update.message.text.startswith("/"):
        return
    if update.effective_user.id == OWNER_ID:
        return
    if not STATE.get("enabled") or not REPLIES:
        return

    await update.message.reply_text(random.choice(REPLIES))

# ---------- RUN BOT ----------

app = (
    ApplicationBuilder()
    .token(BOT_TOKEN)
    .post_init(on_startup)
    .build()
)

app.add_handler(CommandHandler("start", start_cmd))
app.add_handler(CommandHandler("stop", stop_cmd))
app.add_handler(CommandHandler("addreply", addreply))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto_reply))

print("🤖 Bot running on Koyeb...")
app.run_polling(drop_pending_updates=True)