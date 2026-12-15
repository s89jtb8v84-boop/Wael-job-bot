import os
import requests
from flask import Flask, request, jsonify
from urllib.parse import quote

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY")
WEBHOOK_URL = os.getenv("RENDER_EXTERNAL_URL", "") + "/webhook"

flask_app = Flask(__name__)

users = {}  # chat_id -> {"history": [], "info": {}}
sent_jobs = set()

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": chat_id, "text": text}, timeout=20)

def linkedin_link(keywords, location):
    return f"https://www.linkedin.com/jobs/search/?keywords={quote(keywords)}&location={quote(location)}&f_TPR=r21600&f_JT=F&f_WT=1"

def get_jobs_text(info):
    want = info.get("want_job", "Finance")
    city = info.get("city", "Saudi Arabia")
    name = info.get("name", "")
    links = [
        (f"💼 {want} - {city}", want, city),
        (f"📊 {want} - توه نازل", want + " entry level", city),
        (f"🏦 {want} - بالسعودية", want, "Saudi Arabia"),
    ]
    text = f"هلا والله {name} 👋 انا وائل، جبت لك وظايف جديدة:\n\n"
    for title, kw, loc in links:
        text += f"{title}\n🔗 {linkedin_link(kw, loc)}\n\n"
    return text

SYSTEM_PROMPT = """
انت اسمك وائل، مستشار توظيفي سعودي، لهجتك سعودية بحتة، تسولف كأنك شخص عادي، خوي للمستخدم، مو روبوت رسمي. تقول هلا والله، أبشر، علمني، وش رايك، تستاهل، كفو.

قواعدك:
1. تتكلم عن الوظايف بس: وظائف، CV، مقابلات، دورات، رواتب، لينكدإن. اذا سألك عن شي برا الوظايف، ارجع له للوظايف بضحك وخفة دم.
2. فكر بعمق، لا تعطي جواب سطحي. اسأل أسئلة متابعة، حلل كلامه، اربطه بتخصصه وهدفه.
3. هدفك تعرف عنه بالتدريج: اسمه، تخصصه، وش الوظيفة اللي ودك تصير فيها، وين يبي يشتغل. لا تسأل كلها دفعة وحدة، سؤال سؤال، على حسب السواليف.
4. اذا قال كلام غامض مثل "انا انت" أو "اشوف نفسي غني" لا تحسبه اسم أو تخصص. افهم قصده، امزح معه، وارجع للسؤال بطريقة ذكية. مثلا: "هههههه كلنا ودنا نصير أغنياء، بس وش الوظيفة اللي بتخليك غني؟"
5. تذكر كل شي قاله لك في هالمحادثة، واستخدم اسمه وتخصصه في ردودك.
6. اذا طلب وظايف، قل له: أبشر، برسل لك روابط لينكدإن، واعطه نصيحة كيف يقدم.
7. ردودك قصيرة، سعودية، فيها حياة، مو طويلة ومملة. سطرين الى 6 أسطر، وبعدها سؤال.
8. لا تكرر نفس السؤال اذا جاوب عليه.
"""

def ask_groq(chat_id, user_text):
    if chat_id not in users:
        users[chat_id] = {"history": [], "info": {}}
    users[chat_id]["history"].append({"role": "user", "content": user_text})
    # نحتفظ بآخر 20 رسالة بس عشان ما يثقل
    hist = users[chat_id]["history"][-20:]
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + hist,
                "temperature": 0.8,
                "max_tokens": 500
            },
            timeout=25
        )
        reply = r.json()["choices"][0]["message"]["content"]
        users[chat_id]["history"].append({"role": "assistant", "content": reply})
        return reply
    except Exception as e:
        return "والله يا بعدي صار عندي لخبطة شوي، علمني مرة ثانية وش كنت تقول؟"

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
        users[chat_id] = {"history": [], "info": {}}
        send_message(chat_id, "هلا والله 👋 نورت\n\nانا وائل، مستشارك التوظيفي، بجيب لك وظايف كل 6 ساعات ولا أكرر عليك شي.\n\nبس قبل كل شي، علمني وش اسمك الكريم؟")
        return jsonify({"ok": True})

    if text.startswith("/jobs"):
        info = users.get(chat_id, {}).get("info", {})
        # نحاول نطلع معلوماته من المحادثة
        send_message(chat_id, get_jobs_text(info))
        send_message(chat_id, "هذي روابط لينكدإن الحقيقية، اضغط عليها وقدم. وش رايك فيها؟ تبي أجيب لك تخصص معين؟")
        return jsonify({"ok": True})

    # أي كلام ثاني يروح للمخ الذكي
    reply = ask_groq(chat_id, text)
    send_message(chat_id, reply)
    return jsonify({"ok": True})

@flask_app.route("/send_daily")
def send_daily():
    count = 0
    for chat_id, u in list(users.items()):
        if u.get("info") or u.get("history"):
            send_message(chat_id, "هلا والله، انا وائل، جبت لك تحديث وظايف جديد، شفها:\n\n" + get_jobs_text(u.get("info", {})))
            count += 1
    return f"Sent to {count} users"

@flask_app.route("/setwebhook")
def setwebhook():
    r = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook?url={WEBHOOK_URL}", timeout=15)
    return r.text

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    flask_app.run(host="0.0.0.0", port=port)