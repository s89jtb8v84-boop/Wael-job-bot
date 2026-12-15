import os
import requests
from flask import Flask, request, jsonify
from urllib.parse import quote

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBHOOK_URL = os.getenv("RENDER_EXTERNAL_URL", "") + "/webhook"

flask_app = Flask(__name__)

users = {}
sent_jobs = set()

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": chat_id, "text": text}, timeout=15)

def linkedin_link(keywords, location):
    return f"https://www.linkedin.com/jobs/search/?keywords={quote(keywords)}&location={quote(location)}&f_TPR=r21600&f_JT=F&f_WT=1"

def build_jobs(user):
    want = user.get("want_job", user.get("spec", "Finance"))
    city = user.get("city", "Saudi Arabia")
    name = user.get("name", "")
    links = [
        (f"💼 {want} - {city}", want, city),
        (f"📊 {want} - توه نازل", want + " entry level", city),
        (f"🏦 {want} - بالسعودية", want, "Saudi Arabia"),
    ]
    text = f"هلا والله {name} 👋 انا وائل، جبت لك وظايف جديدة توها نازلة، شفها بسرعة قبل ما تطير:\n\n"
    new_count = 0
    for title, kw, loc in links:
        link = linkedin_link(kw, loc)
        key = f"{kw}-{loc}"
        if key in sent_jobs:
            continue
        sent_jobs.add(key)
        new_count += 1
        text += f"{title}\n🔗 {link}\n\n"
    if new_count == 0:
        sent_jobs.clear()
        text = f"هلا {name} 👋 انا وائل، تحديث جديد وصل:\n\n"
        for title, kw, loc in links:
            text += f"{title}\n🔗 {linkedin_link(kw, loc)}\n\n"
    text += "عجبتك وحدة؟ علمني وأنا أقولك كيف تقدم عليها صح 👌"
    return text

def chat(text, chat_id):
    t = text.strip()
    tl = t.lower()
    user = users.get(chat_id, {"step": "name"})

    outside = ["مباراة", "فيلم", "اغنية", "لعبة", "طبخ", "حب", "سياسة", "نكتة", "طقس"]
    if any(w in tl for w in outside):
        return "ههههه لا لا، انا وائل حق وظايف بس يا بعدي 😅\nخلنا في الوظايف، وش رايك أجيب لك وظايف اليوم؟ ارسل /jobs"

    if tl.startswith("/start"):
        users[chat_id] = {"step": "name"}
        return "هلا والله 👋 نورت\n\nانا وائل، مستشارك التوظيفي، بجيب لك وظايف كل 6 ساعات ولا أكرر عليك شي.\n\nبس قبل كل شي، علمني وش اسمك الكريم؟"

    if user.get("step") == "name":
        user["name"] = t
        user["step"] = "spec"
        users[chat_id] = user
        return f"والله ونعم فيك يا {t} 🤝 تشرفت فيك\n\nطيب علمني، وش تخصصك؟\n1 - محاسبة\n2 - مالية\n3 - إدارة أعمال\n4 - غيره، اكتبه لي"

    if user.get("step") == "spec":
        user["spec"] = t
        user["step"] = "want"
        users[chat_id] = user
        return f"ممتاز، تخصصك {t}، تخصص كفو والله 👌\n\nطيب وش الوظيفة اللي ودك تصير تشتغلها صدق؟\nيعني وش تشوف نفسك فيه؟ محاسب؟ محلل مالي؟ موظف بنك؟ تحصيل ديون؟ ولا أي شي؟ علمني"

    if user.get("step") == "want":
        user["want_job"] = t
        user["step"] = "city"
        users[chat_id] = user
        return f"يا سلام، ودك تصير {t} 🔥 والله تستاهلها\n\nطيب وين ودك تداوم؟\n1 - الرياض\n2 - الدمام\n3 - الخبر\n4 - الجبيل\n5 - أي مكان، وين ما تجي"

    if user.get("step") == "city":
        city_map = {"1": "Riyadh, Saudi Arabia", "2": "Dammam, Saudi Arabia", "3": "Khobar, Saudi Arabia", "4": "Jubail, Saudi Arabia", "5": "Saudi Arabia"}
        city = city_map.get(t, t)
        if "رياض" in tl: city = "Riyadh, Saudi Arabia"
        if "دمام" in tl: city = "Dammam, Saudi Arabia"
        if "خبر" in tl: city = "Khobar, Saudi Arabia"
        if "جبيل" in tl: city = "Jubail, Saudi Arabia"
        if "اي" in tl or "كل" in tl: city = "Saudi Arabia"
        user["city"] = city
        user["step"] = "done"
        users[chat_id] = user
        return f"أبشر يا {user['name']}، انا وائل حفظت كل شي عندي ✅\n\n👤 اسمك: {user['name']}\n🎓 تخصصك: {user['spec']}\n💼 ودك تصير: {user['want_job']}\n📍 مدينتك: {city}\n\nخلاص الحين أنا عرفتك، بجيب لك وظايف كل 6 ساعات على حسب ذوقك.\n\nجرب الحين ارسل /jobs وشوف وش جبت لك"

    if tl.startswith("/jobs") or "وظيفة" in tl or "وظايف" in tl:
        return build_jobs(user)

    if "دورة" in tl or "دورات" in tl:
        return f"اسمع يا {user.get('name','')}، دام ودك تصير {user.get('want_job','')}، هذي الدورات اللي بتفرق معك صدق:\n\n1. Excel متقدم + Power BI - هذي لازم\n2. SOCPA ولا CMA على حسب تخصصك\n3. دورة تفاوض وتواصل، ترا هذي اللي تفرقك عن غيرك بالمقابلة\n\nابدأ بوحدة ولا تشتت نفسك، وش رايك نبدأ بـ Excel؟"

    if "cv" in tl or "سيرة" in tl:
        return f"طيب يا {user.get('name','')}، خليني أعلمك حركة الـ CV:\n\nحط فوق كذا: {user.get('want_job','')} - خريج {user.get('spec','')}\nولا تحط كلام طويل، حط أرقام: تابعت كذا عميل، خلصت كذا تقرير\nوضف هالكلمات: Excel, SAP, Financial Analysis\n\nتبي ترسل لي CV حقك وأنا أشيك عليه؟"

    if "مقابلة" in tl:
        return "المقابلة لا تخاف منها، تراها سواليف بس 😎\n\nبيسألونك:\n1. عرف بنفسك؟ لا تطول، دقيقة بس\n2. ليش ودك هالوظيفة؟ قل لهم لأنك تشوف نفسك فيها\n3. كيف تتعامل مع الضغط؟ اعطهم مثال حقيقي\n\nأهم شي لا تتوتر، خلك واثق، انت كفو."

    return f"هلا والله {user.get('name','')} 👋 انا وائل\n\nوش رايك؟\n• تبي وظايف؟ ارسل /jobs\n• تبي دورات؟ قل: وش الدورات اللي تنفعني؟\n• تبي تظبط CV؟ قل: كيف أعدل CV حقي؟\n• عندك مقابلة؟ قل: علمني أسئلة المقابلة"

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
    send_message(chat_id, chat(text, chat_id))
    return jsonify({"ok": True})

@flask_app.route("/send_daily")
def send_daily():
    count = 0
    for chat_id, user in list(users.items()):
        if user.get("step") == "done":
            send_message(chat_id, build_jobs(user))
            count += 1
    return f"Sent to {count} users"

@flask_app.route("/setwebhook")
def setwebhook():
    r = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook?url={WEBHOOK_URL}", timeout=15)
    return r.text

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    flask_app.run(host="0.0.0.0", port=port)