def run_bot():
    try:
        print("Bot starting...", flush=True)
        # امسح أي Webhook قديم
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