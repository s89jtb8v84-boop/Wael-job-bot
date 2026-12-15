import os
import requests
from flask import Flask, request, jsonify
from urllib.parse import quote

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY")

app = Flask(__name__)
users = {}

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": chat_id, "text": text}, timeout=20)

def linkedin_link(keywords, location):
    return f"https://www.linkedin.com/jobs/search/?keywords={quote(keywords)}&location={quote(location)}&f_TPR=r21600&f_JT=F&f_WT=1"

SYSTEM_PROMPT = """
انت اسمك وائل، مستشار توظيفي سعودي، لهجتك سعودية بحتة، تسولف كأنك خوي للمستخدم، مو روبوت رسمي.

قواعدك:
1. تتكلم عن الوظايف بس: وظائف، CV، مقابلات، دورات، رواتب، لينكدإن. اذا سألك عن شي برا الوظايف، ارجع له للوظايف بضحك وخفة دم.
2. فكر بعمق، لا تعطي جواب سطحي. اسأل أسئلة متابعة، حلل كلامه.
3. هدفك تعرف عنه بالتدريج: اسمه، تخصصه، وش الوظيفة اللي ودك فيها، وين يبي يشتغل. لا تسأل كلها دفعة وحدة.
4. اذا قال كلام غامض مثل "انا انت" أو "اشوف نفسي غني" لا تحسبه اسم أو تخصص. امزح معه وارجع للسؤال بطريقة ذكية.
5. تذكر كل شي قاله لك، واستخدم اسمه وتخصصه.
6. ردودك قصيرة، سعودية، فيها حياة، 2 الى 6 أسطر، وبعدها سؤال.
"""

def ask_groq(chat_id, user_text):
    if chat_id not in users:
        users[chat_id] = {"history": [], "info": {}}
    users[chat_id]["history"].append({"role": "user", "content": user_text})
    hist = users[chat_id]["history"][-20:]
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + hist,
                "temperature": 0.8,
                "max_tokens": 500
            },
            timeout=25
        )
        data = r.json()
        if "choices" not in data:
            print("GROQ ERROR DATA:", data)
            return f"المشكلة من Groq: {data.get('error', {}).get('message', 'خطأ غير معروف')}"
        reply = data["choices"][0]["message"]["content"]
        users[chat_id]["history"].append({"role": "assistant", "content": reply})
        return reply
    except Exception as e:
        print("GROQ EXCEPTION:", str(e))
        return "والله يا بعدي صار عندي لخبطة شوي، علمني مرة ثانية وش كنت تقول؟"

@app.route("/")
def home():
    return "Bot is running!"

@app.route("/webhook", methods=["POST"])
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
        send_message(chat_id, "أبشر، هذي روابط لينكدإن:\n\n💼 Finance - Saudi Arabia\n🔗 " + linkedin_link("Finance", "Saudi Arabia") + "\n\n📊 Entry Level - Saudi Arabia\n🔗 " + linkedin_link("Finance entry level", "Saudi Arabia"))
        return jsonify({"ok": True})

    reply = ask_groq(chat_id, text)
    send_message(chat_id, reply)
    return jsonify({"ok": True})

@app.route("/setwebhook")
def setwebhook():
    base = os.getenv("RENDER_EXTERNAL_URL", "")
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook?url={base}/webhook"
    r = requests.get(url, timeout=15)
    return r.text

@app.route("/test")
def test():
    return f"BOT_TOKEN: {bool(BOT_TOKEN)} | GROQ_KEY: {bool(GROQ_KEY)} | GROQ_LEN: {len(GROQ_KEY) if GROQ_KEY else 0}"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)