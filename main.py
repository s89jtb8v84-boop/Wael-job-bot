import os
import requests
from flask import Flask, request, jsonify
from urllib.parse import quote

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBHOOK_URL = os.getenv("RENDER_EXTERNAL_URL", "") + "/webhook"

flask_app = Flask(__name__)

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": chat_id, "text": text, "disable_web_page_preview": False}, timeout=15)

def linkedin_link(keywords, location):
    return f"https://www.linkedin.com/jobs/search/?keywords={quote(keywords)}&location={quote(location)}&f_TPR=r86400&f_JT=F&f_WT=1"

def get_my_jobs():
    jobs = [
        ("💰 محلل مالي - الرياض", "Financial Analyst", "Riyadh, Saudi Arabia"),
        ("📊 محاسب - الرياض", "Accountant", "Riyadh, Saudi Arabia"),
        ("🏦 وظائف بنوك - الرياض", "Banking", "Riyadh, Saudi Arabia"),
        ("📞 تحصيل ديون - الرياض", "Debt Collection", "Riyadh, Saudi Arabia"),
        ("💰 محلل مالي - الدمام / الخبر", "Financial Analyst", "Dammam, Saudi Arabia"),
        ("📊 محاسب - الدمام / الخبر", "Accountant", "Khobar, Saudi Arabia"),
        ("📞 تحصيل ديون - الدمام", "Debt Collection Specialist", "Dammam, Saudi Arabia"),
        ("🏦 وظائف بنوك - الجبيل", "Banking", "Jubail, Saudi Arabia"),
        ("🎓 برامج خريجين / تمهير", "Graduate Program Finance", "Saudi Arabia"),
    ]
    text = "📌 وظائف مناسبة لك اليوم من LinkedIn:\nوظائف آخر 24 ساعة - دوام كامل - حضوري\n\n"
    for title, kw, loc in jobs:
        link = linkedin_link(kw, loc)
        text += f"{title}\n🔗 {link}\n\n"
    text += "اضغط الرابط وقدم مباشرة من لينكدإن 👆"
    return text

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
        send_message(chat_id, "هلا وائل 👋\nبوتك صار يجيب لك وظائف لينكدإن المناسبة لك:\n\n✅ مالية - محاسبة - بنوك - تحصيل ديون\n✅ الرياض - الدمام - الخبر - الجبيل\n✅ دوام كامل - حضوري\n\nارسل /jobs عشان تشوف وظائف اليوم")
    elif text.startswith("/jobs"):
        send_message(chat_id, get_my_jobs())
    else:
        send_message(chat_id, "جرب /jobs")
    return jsonify({"ok": True})

@flask_app.route("/setwebhook")
def setwebhook():
    r = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook?url={WEBHOOK_URL}", timeout=15)
    return r.text

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    flask_app.run(host="0.0.0.0", port=port)