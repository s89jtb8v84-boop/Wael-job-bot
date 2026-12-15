import os
import asyncio
import threading
import requests
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")
APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

flask_app = Flask(__name__)

@flask_app.route("/")
def home():
    return "Bot is running!"

def get_jobs(query="وظائف", location="Riyadh"):
    url = "https://api.adzuna.com/v1/api/jobs/sa/search/1"
    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": 5,
        "what": query,
        "where": location,
    }
    try:
        r = requests.get(url, params=params, timeout=15)
        data = r.json()
        jobs = data.get("results", [])
        if not jobs:
            return "ما لقيت وظائف الحين، جرب كلمة ثانية."
        text = f"📌 وظائف {query} في {location}:\n\n"
        for j in jobs:
            title = j.get("title", "بدون عنوان")
            company = j.get("company", {}).get("display_name", "شركة غير معروفة")
            loc = j.get("location", {}).get("display_name", "")
            link = j.get("redirect_url", "")
            text += f"• {title}\n{company} - {loc}\n🔗 {link}\n\n"
        return text
    except Exception as e:
        return f"صار خطأ: {e}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "هلا وائل 👋\nبوت الوظائف شغال بوظائف حقيقية من Adzuna\n\nجرب:\n/jobs - وظائف الرياض\n/jobs جدة\n/jobs محاسب"
    )

async def jobs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args) if context.args else "وظائف"
    location = "Riyadh"
    if "جدة" in query or "Jeddah" in query:
        location = "Jeddah"
    if "الدمام" in query or "Dammam" in query:
        location = "Dammam"
    await update.message.reply_text("جاري البحث... 🔍")
    text = get_jobs(query, location)
    await update.message.reply_text(text)

def run_bot():
    try:
        print("Bot starting...", flush=True)
        requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/deleteWebhook?drop_pending_updates=true", timeout=10)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        app = ApplicationBuilder().token(BOT_TOKEN).build()
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("jobs", jobs))
        print("Bot started...", flush=True)
        app.run_polling()
    except Exception as e:
        print(f"BOT ERROR: {e}", flush=True)

if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get("PORT", 10000))
    flask_app.run(host="0.0.0.0", port=port)