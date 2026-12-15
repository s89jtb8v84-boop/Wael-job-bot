import os
import requests
from flask import Flask, request, jsonify

BOT_TOKEN = os.getenv("BOT_TOKEN")
APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")
WEBHOOK_URL = os.getenv("RENDER_EXTERNAL_URL", "") + "/webhook"

flask_app = Flask(__name__)

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": chat_id, "text": text}, timeout=15)

def get_jobs(query="وظائف", location="Riyadh"):
    url = "https://api.adzuna.com/v1/api/jobs/sa/search/1"
    if query.strip() in ["وظائف", "وظيفة", "jobs", "/jobs", ""]:
        what = ""
    else:
        what = query
    params = {"app_id": APP_ID, "app_key": APP_KEY, "results_per_page": 5, "what": what, "where": location}
    try:
        r = requests.get(url, params=params, timeout=15)
        jobs = r.json().get("results", [])
        if not jobs:
            params.pop("where", None)
            r = requests.get(url, params=params, timeout=15)
            jobs = r.json().get("results", [])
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

@flask_app.route("/")
def home():
    return "Bot is running!"

@flask_app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(force=True, silent=True) or {}
    msg = data.get("message", {})
    chat_id = msg.get("chat", {}).get("id")
    text = msg.get("text", "")
    if not chat_id or not text:
        return jsonify({"ok": True})
    if text.startswith("/start"):
        send_message(chat_id, "هلا وائل 👋\nبوت الوظائف شغال بوظائف حقيقية من Adzuna\n\nجرب:\n/jobs - وظائف الرياض\n/jobs جدة\n/jobs محاسب")
    elif text.startswith("/jobs"):
        query = text.replace("/jobs", "").strip() or "وظائف"
        location = "Riyadh"
        if "جدة" in query or "Jeddah" in query:
            location = "Jeddah"
        if "الدمام" in query or "Dammam" in query:
            location = "Dammam"
        send_message(chat_id, "جاري البحث... 🔍")
        send_message(chat_id, get_jobs(query, location))
    else:
        send_message(chat_id, "جرب /jobs أو /start")
    return jsonify({"ok": True})

@flask_app.route("/setwebhook")
def setwebhook():
    r = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook?url={WEBHOOK_URL}", timeout=15)
    return r.text

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    flask_app.run(host="0.0.0.0", port=port)