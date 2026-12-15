import os
import asyncio
from threading import Thread
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return "Bot is running!"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("هلا وائل 👋\nبوت الوظايف حقك شغال 24 ساعة\n\nبدور لك على:\n✅ دوام كامل - حضوري\n✅ الرياض - الدمام - الخبر - الجبيل\n✅ مالية - محاسبة - بنوك - تحصيل ديون\n\nارسل /jobs عشان تشوف وظايف تجريبية")

async def jobs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("وظايف مناسبة لك:\n\n1. Financial Analyst - الرياض\nhttps://www.linkedin.com/jobs\n\n2. Accountant - الدمام\nhttps://www.linkedin.com/jobs\n\n3. Debt Collection - الخبر\nhttps://www.linkedin.com/jobs")

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port, use_reloader=False)

def main():
    # هذا السطر هو الإصلاح - ينشئ Event Loop قبل ما يشتغل أي Thread
    asyncio.set_event_loop(asyncio.new_event_loop())
    Thread(target=run_flask, daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("jobs", jobs))
    app.run_polling()

if __name__ == "__main__":
    main()