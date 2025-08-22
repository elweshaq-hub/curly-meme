
# بوت باي - جميع التعليمات والوظائف من ملف "دا"
import telebot
import json
import re

TOKEN = "8322142454:AAEtMfaeg6h2-IS_D6XovcuC6iXy83ATRVY"
ADMIN_ID = 7011309417
DATA_FILE = "data.json"

bot = telebot.TeleBot(TOKEN)

# تحميل أو إنشاء قاعدة البيانات
try:
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        db = json.load(f)
except:
    db = {"users": {}, "prices": {"20": 0.16, "212": 0.17}}

def save_db():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

def get_user(user_id):
    user_id = str(user_id)
    if user_id not in db["users"]:
        db["users"][user_id] = {
            "user_id": int(user_id),
            "role": "user",

# اختيار كود الدولة من قائمة أزرار
            "balance": 0,
            "frozen_balance": 0,
            "tasks_done": [],
            "referrals": [],
            "leader_id": None,
            "withdraw_requests": []
        }
        save_db()
    return db["users"][user_id]

# فلترة الرسائل
def is_valid_phone(phone):
    return re.match(r"^\+\d{10,15}$", phone)

def is_valid_email(email):
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email)

def is_valid_code(code):
    return code.isdigit()


# اختيار اللغة عند الدخول
@bot.message_handler(commands=["start"])
def start(msg):
    user = get_user(msg.from_user.id)
    if msg.from_user.id == ADMIN_ID:
        admin_welcome = "👑 مرحباً بك أيها الأدمن!\nهذه لوحة تحكم الأدمن."
        send_admin_home(msg, admin_welcome)
        return
    if not user.get("lang"):
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        markup.row("العربية", "English")
        bot.send_message(msg.chat.id, "اختر اللغة / Choose language", reply_markup=markup)
        bot.register_next_step_handler_by_chat_id(msg.chat.id, set_language)
        return
    send_main_menu(msg, user)

    user = get_user(msg.from_user.id)
    if msg.text == "English":
        # زر إحصائيات المستخدم
        user["lang"] = "en"
    else:
        user["lang"] = "ar"
    save_db()
    send_main_menu(msg, user)

def send_main_menu(msg, user):
    text = (
        "<b>🎉 أهلاً بك في بوت المهمات 👋</b>\n"
        "<b>💵 أقل مبلغ للسحب:</b> <b>50 جنيه مصري (أو ما يعادله).</b>\n\n"
        "<b>📋 القائمة الرئيسية:</b>\n"
        "📝 المهمات\n"
        "💰 رصيدي\n"
        "💸 طلب سحب\n"
        "ℹ️ استعلام الحالة\n"
        "🆘 المساعدة\n"
        "👤 البروفايل\n"
        "📊 إحصائياتي"
    )
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("📝 المهمات")
    markup.row("💰 رصيدي", "💸 طلب سحب")
    markup.row("ℹ️ استعلام الحالة", "🆘 المساعدة")
    markup.row("👤 البروفايل", "📊 إحصائياتي")
    bot.send_message(msg.chat.id, text, reply_markup=markup, parse_mode="HTML")

# زر المهمات
@bot.message_handler(func=lambda m: m.text == "📝 المهمات")
def tasks_menu(msg):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("📱 مهمة واتساب")
    markup.row("📲 مهمة تليجرام (قريبًا)")
    markup.row("👤 مهمة فيسبوك (قريبًا)")
    markup.row("🔍 مهمة جوجل (قريبًا)")
    markup.row("⬅️ رجوع للقائمة الرئيسية")
    bot.send_message(msg.chat.id, "اختر نوع المهمة:", reply_markup=markup)

# زر رجوع للقائمة الرئيسية
@bot.message_handler(func=lambda m: m.text == "⬅️ رجوع للقائمة الرئيسية")
def back_to_main(msg):
    user = get_user(msg.from_user.id)
    send_main_menu(msg, user)

@bot.message_handler(func=lambda m: m.text in ["🆘 المساعدة", "🆘 Help"])
def help_cmd(msg):
    user = get_user(msg.from_user.id)
    lang = user.get("lang", "ar")
    if lang == "en":
        text = (
            "📘 Help\n\nHow to deliver a WhatsApp task?\n"
            "1) Enter country code (e.g. 20 for Egypt).\n2) Press Continue and enter phone (+2010xxxxxxx).\n3) Link the number with an email from @Tempmail_2FA_BOT.\n4) Enter the linked email only (e.g. Shusid@gmail.com).\n5) Log out and press 'Yes'.\n✔️ The code will come to the mail bot, and this bot will fetch it for you.\nEarnings are frozen until admin review. Min withdrawal: 50 EGP.\nSources: @OTPSUPPORT24BOT | @FluxSMSbot | @Seven1tel_Number_Bot"
        )
    else:
        text = (
            "📘 المساعدة\n\nإزاي تسلّم مهمة واتساب؟\n1) ✍️ اكتب رمز الدولة (مثال: 20 لمصر).\n2) اضغط متابعة وادخل رقم الهاتف (+2010xxxxxxx).\n3) اربط الرقم ببريد من بوت البريد: @Tempmail_2FA_BOT\n4) اكتب هنا 'البريد المربوط' فقط (مثال: Shusid@gmail.com).\n5) سجل خروج من الحساب واضغط 'نعم'.\n✔️ كود التحقق سيأتي على بوت البريد، البوت يجلبه ويعرضه لك تلقائياً.\nالأرباح تذهب مجمّدة لحين مراجعة الأدمن. أقل سحب: 50 جنيه.\nمصادر أرقام (اختياري): @OTPSUPPORT24BOT | @FluxSMSbot | @Seven1tel_Number_Bot"
        )
    bot.send_message(msg.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "💰 رصيدي")
def my_balance(msg):
    user = get_user(msg.from_user.id)
    text = (
        f"<b>💰 رصيدك المتاح:</b> <code>{user['balance']}</code> جنيه\n"
        f"<b>🔒 رصيدك المجمد:</b> <code>{user['frozen_balance']}</code> جنيه"
    )
    bot.send_message(msg.chat.id, text, parse_mode="HTML")

@bot.message_handler(func=lambda m: m.text == "ℹ️ استعلام الحالة")
def status_inquiry(msg):
    user = get_user(msg.from_user.id)
    # عرض آخر 5 طلبات أو طلب إدخال رقم/بريد
    if user["tasks_done"]:
        last = user["tasks_done"][-5:]
        text = "آخر 5 حسابات: " + "\n".join(last)
    else:
        text = "لا يوجد حسابات سابقة. أرسل رقم أو بريد للاستعلام."
    bot.send_message(msg.chat.id, text)


# زر السحب: يطلب وسيلة الدفع ثم رقم المحفظة/بايير ثم المبلغ
@bot.message_handler(func=lambda m: m.text in ["💸 طلب سحب", "💸 Withdraw"])
def withdraw_request(msg):
    user = get_user(msg.from_user.id)
    if user["balance"] < 50:
        bot.send_message(msg.chat.id, "الحد الأدنى للسحب هو 50 جنيه." if user.get("lang", "ar") == "ar" else "Minimum withdrawal is 50 EGP.")
        return
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("فودافون كاش", "بايير")
            "<b>🎉 أهلاً بك في بوت المهمات 👋</b>\n"
            "<b>💵 أقل مبلغ للسحب:</b> <code>50</code> جنيه مصري (أو ما يعادله).\n\n"
            "<b>📋 القائمة الرئيسية:</b>\n"
            "📝 المهمات\n"
            "💰 رصيدي\n"
            "💸 طلب سحب\n"
            "ℹ️ استعلام الحالة\n"
            "🆘 المساعدة\n"
            "👤 البروفايل\n"
            "📊 إحصائياتي"
        msg1 = bot.send_message(msg.chat.id, "ادخل رقم فودافون كاش:" if user.get("lang", "ar") == "ar" else "Enter Vodafone Cash number:")
        bot.register_next_step_handler(msg1, process_withdraw_wallet)
    elif method == "بايير" or method == "Payeer":
        msg1 = bot.send_message(msg.chat.id, "ادخل رقم حساب بايير (مثال: P123456):" if user.get("lang", "ar") == "ar" else "Enter Payeer ID (e.g. P123456):")
        bot.register_next_step_handler(msg1, process_withdraw_wallet)
    else:
        bot.send_message(msg.chat.id, "يرجى اختيار وسيلة صحيحة.")

def process_withdraw_wallet(msg):
    user = get_user(msg.from_user.id)
    wallet = msg.text.strip()
    user["withdraw_wallet"] = wallet
    save_db()
    msg2 = bot.send_message(msg.chat.id, "ادخل قيمة السحب:" if user.get("lang", "ar") == "ar" else "Enter withdrawal amount:")
    bot.register_next_step_handler(msg2, process_withdraw_amount)

def process_withdraw_amount(msg):
    user = get_user(msg.from_user.id)
    try:
        amount = float(msg.text.strip())
    except:
        bot.send_message(msg.chat.id, "من فضلك أدخل رقم صحيح." if user.get("lang", "ar") == "ar" else "Please enter a valid number.")
        return
    if amount < 50 or amount > user["balance"]:
        bot.send_message(msg.chat.id, "القيمة غير صحيحة أو أكبر من رصيدك." if user.get("lang", "ar") == "ar" else "Invalid amount or exceeds your balance.")
        return
    user["withdraw_requests"].append({"amount": amount, "wallet": user.get("withdraw_wallet"), "status": "pending", "method": user.get("withdraw_method")})
    save_db()
    bot.send_message(msg.chat.id, "تم إرسال طلب السحب للمراجعة." if user.get("lang", "ar") == "ar" else "Withdrawal request sent for review.")
# زر البروفايل
@bot.message_handler(func=lambda m: m.text in ["👤 البروفايل", "👤 Profile"])
def profile_menu(msg):
    user = get_user(msg.from_user.id)
    lang = user.get("lang", "ar")
    username = msg.from_user.username or "غير متوفر"
    text = (
        "<b>👤 ملفك الشخصي</b>\n"
        "━━━━━━━━━━━━━━\n"
        f"👤 <b>الاسم:</b> {msg.from_user.first_name} {msg.from_user.last_name or ''}\n"
        f"🔗 <b>اسم المستخدم:</b> @{username}\n"
        f"🆔 <b>ID:</b> <code>{msg.from_user.id}</code>\n"
        f"🌐 <b>اللغة:</b> {'العربية' if lang == 'ar' else 'English'}\n"
        f"💳 <b>وسيلة الدفع:</b> {user.get('withdraw_method', 'غير محددة')}\n"
        f"💼 <b>رقم المحفظة/بايير:</b> {user.get('withdraw_wallet', 'غير محدد')}\n"
        f"💰 <b>رصيدك:</b> <b>{user['balance']} جنيه</b>\n"
        f"🔒 <b>رصيدك المجمد:</b> <b>{user['frozen_balance']} جنيه</b>\n"
        f"📝 <b>عدد المهام المنجزة:</b> <b>{len(user['tasks_done'])}</b>\n"
        "━━━━━━━━━━━━━━\n"
        "<i>يمكنك تعديل بياناتك من الأزرار بالأسفل 👇</i>"
    )
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("تغيير اللغة")
    markup.row("تغيير وسيلة الدفع")
    markup.row("تغيير رقم المحفظة")
    markup.row("رجوع")
    bot.send_message(msg.chat.id, text, reply_markup=markup, parse_mode="HTML")
    bot.register_next_step_handler(msg, profile_edit)

# زر إحصائيات المستخدم
@bot.message_handler(func=lambda m: m.text in ["📊 إحصائياتي", "📊 My Stats"])
def user_stats(msg):
    user = get_user(msg.from_user.id)
    total_tasks = len(user["tasks_done"])
    total_withdraws = len(user["withdraw_requests"])
    total_accepted = sum(1 for w in user["withdraw_requests"] if w["status"] == "done")
    total_pending = sum(1 for w in user["withdraw_requests"] if w["status"] == "pending")
    text = (
        "<b>📊 لوحة إحصائياتك الشخصية</b>\n"
        "━━━━━━━━━━━━━━\n"
        f"📝 <b>المهام المنجزة:</b> <b>{total_tasks}</b>\n"
        f"💸 <b>طلبات السحب:</b> <b>{total_withdraws}</b>\n"
        f"✅ <b>طلبات مقبولة:</b> <b>{total_accepted}</b>\n"
        f"⏳ <b>طلبات قيد الانتظار:</b> <b>{total_pending}</b>\n"
        f"💰 <b>رصيدك الحالي:</b> <b>{user['balance']} جنيه</b>\n"
        f"🔒 <b>رصيدك المجمد:</b> <b>{user['frozen_balance']} جنيه</b>\n"
        f"🆔 <b>ID الخاص بك:</b> <code>{msg.from_user.id}</code>\n"
        "━━━━━━━━━━━━━━\n"
        "<i>تابع تقدمك وحقق المزيد من الأرباح!</i>"
    )
    bot.send_message(msg.chat.id, text, parse_mode="HTML")

def profile_edit(msg):
    user = get_user(msg.from_user.id)
    lang = user.get("lang", "ar")
    if msg.text in ["تغيير اللغة", "Change language"]:
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        markup.row("العربية", "English")
        bot.send_message(msg.chat.id, "اختر اللغة / Choose language", reply_markup=markup)
        bot.register_next_step_handler(msg, set_language)
    elif msg.text in ["تغيير وسيلة الدفع", "Change withdraw method"]:
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        markup.row("فودافون كاش", "بايير")
        bot.send_message(msg.chat.id, "اختر وسيلة الدفع:" if lang=="ar" else "Choose withdraw method:", reply_markup=markup)
        bot.register_next_step_handler(msg, profile_set_method)
    elif msg.text in ["تغيير رقم المحفظة", "Change wallet number"]:
        bot.send_message(msg.chat.id, "ادخل رقم المحفظة/بايير الجديد:" if lang=="ar" else "Enter new wallet/Pay ID:")
        bot.register_next_step_handler(msg, profile_set_wallet)
    else:
        send_main_menu(msg, user)

def profile_set_method(msg):
    user = get_user(msg.from_user.id)
    user["withdraw_method"] = msg.text
    save_db()
    bot.send_message(msg.chat.id, "تم التحديث!" if user.get("lang", "ar") == "ar" else "Updated!")
    profile_menu(msg)

def profile_set_wallet(msg):
    user = get_user(msg.from_user.id)
    user["withdraw_wallet"] = msg.text.strip()
    save_db()
    bot.send_message(msg.chat.id, "تم التحديث!" if user.get("lang", "ar") == "ar" else "Updated!")
    profile_menu(msg)


# قائمة أكواد الدول مع الأعلام
COUNTRIES = [
    ("20", "مصر 🇪🇬"),
    ("212", "المغرب 🇲🇦"),
    ("216", "تونس 🇹🇳"),
    ("218", "ليبيا 🇱🇾"),
    ("966", "السعودية 🇸🇦"),
    ("971", "الإمارات 🇦🇪"),
    ("965", "الكويت 🇰🇼"),
    ("964", "العراق 🇮🇶"),
    ("963", "سوريا 🇸🇾"),
    ("962", "الأردن 🇯🇴"),
    ("974", "قطر 🇶🇦"),
    ("973", "البحرين 🇧🇭"),
    ("968", "عمان 🇴🇲"),
    ("90", "تركيا 🇹🇷"),
    ("1", "أمريكا 🇺🇸"),
    ("7", "روسيا 🇷🇺"),
    ("49", "ألمانيا 🇩🇪"),
    ("33", "فرنسا 🇫🇷"),
    ("39", "إيطاليا 🇮🇹"),
    ("44", "بريطانيا 🇬🇧"),
    ("34", "إسبانيا 🇪🇸"),
    ("380", "أوكرانيا 🇺🇦"),
    ("91", "الهند 🇮🇳"),
    ("81", "اليابان 🇯🇵"),
    ("86", "الصين 🇨🇳"),
    ("62", "إندونيسيا 🇮🇩"),
    ("84", "فيتنام 🇻🇳"),
    ("82", "كوريا الجنوبية 🇰🇷"),
    ("351", "البرتغال 🇵🇹"),
    ("46", "السويد 🇸🇪"),
    ("31", "هولندا 🇳🇱"),
    ("43", "النمسا 🇦🇹"),
    ("420", "التشيك 🇨🇿"),
    ("48", "بولندا 🇵🇱"),
    ("380", "أوكرانيا 🇺🇦"),
    ("61", "أستراليا 🇦🇺"),
    ("351", "البرتغال 🇵🇹"),
    ("1", "كندا 🇨🇦"),
    ("52", "المكسيك 🇲🇽"),
    ("55", "البرازيل 🇧🇷"),
    ("27", "جنوب أفريقيا 🇿🇦"),
    ("234", "نيجيريا 🇳🇬"),
    ("213", "الجزائر 🇩🇿"),
    ("221", "السنغال 🇸🇳"),
    ("249", "السودان 🇸🇩"),
    ("963", "سوريا 🇸🇾"),
    ("998", "أوزبكستان 🇺🇿"),
    ("994", "أذربيجان 🇦🇿"),
    ("380", "أوكرانيا 🇺🇦"),
    ("373", "مولدوفا 🇲🇩"),
    ("995", "جورجيا 🇬🇪"),
    ("374", "أرمينيا 🇦🇲"),
    ("375", "بيلاروسيا 🇧🇾"),
    ("381", "صربيا 🇷🇸"),
    ("382", "الجبل الأسود 🇲🇪"),
    ("383", "كوسوفو 🇽🇰"),
    ("385", "كرواتيا 🇭🇷"),
    ("386", "سلوفينيا 🇸🇮"),
    ("387", "البوسنة 🇧🇦"),
    ("389", "مقدونيا 🇲🇰"),
    ("420", "التشيك 🇨🇿"),
    ("421", "سلوفاكيا 🇸🇰"),
    ("423", "ليختنشتاين 🇱🇮"),
    ("370", "ليتوانيا 🇱🇹"),
    ("371", "لاتفيا 🇱🇻"),
    ("372", "إستونيا 🇪🇪"),
    ("373", "مولدوفا 🇲🇩"),
    ("374", "أرمينيا 🇦🇲"),
    ("375", "بيلاروسيا 🇧🇾"),
    ("376", "أندورا 🇦🇩"),
    ("377", "موناكو 🇲🇨"),
    ("378", "سان مارينو 🇸🇲"),
    ("379", "الفاتيكان 🇻🇦"),
    ("380", "أوكرانيا 🇺🇦"),
    ("381", "صربيا 🇷🇸"),
    ("382", "الجبل الأسود 🇲🇪"),
    ("383", "كوسوفو 🇽🇰"),
    ("385", "كرواتيا 🇭🇷"),
    ("386", "سلوفينيا 🇸🇮"),
    ("387", "البوسنة 🇧🇦"),
    ("389", "مقدونيا 🇲🇰"),
]

@bot.message_handler(func=lambda m: m.text == "📱 مهمة واتساب")
def whatsapp_task(msg):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    for i in range(0, len(COUNTRIES), 2):
        row = []
        for j in range(2):
            if i + j < len(COUNTRIES):
                code, name = COUNTRIES[i + j]
                row.append(f"{name} ({code})")
        markup.row(*row)
    markup.row("⬅️ رجوع للقائمة الرئيسية")
    bot.send_message(msg.chat.id, "🌍 اختر الدولة من القائمة:", reply_markup=markup)
    bot.register_next_step_handler(msg, process_country_code_button)

# معالجة اختيار الدولة من الزر
def process_country_code_button(msg):
    if msg.text == "⬅️ رجوع للقائمة الرئيسية":
        user = get_user(msg.from_user.id)
        send_main_menu(msg, user)
        return
    # استخراج الكود من النص
    import re
    match = re.search(r"\((\d+)\)$", msg.text)
    if not match:
        bot.send_message(msg.chat.id, "⚠️ الصيغة غير صحيحة، اختر من القائمة.")
        return
    code = match.group(1)
    price = db["prices"].get(code, 0.16)
    text = f"✅ تم اختيار الدولة: {msg.text}\n💵 <b>سعر المهمة:</b> <b>{price}</b> جنيه"
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("متابعة", "إلغاء")
    bot.send_message(msg.chat.id, text, reply_markup=markup, parse_mode="HTML")
    bot.register_next_step_handler(msg, process_task_continue, code, price)

def process_country_code(message):
    code = message.text.strip()
    if not is_valid_code(code):
        bot.send_message(message.chat.id, "⚠️ الصيغة غير صحيحة، حاول مرة أخرى باستخدام الشكل المطلوب.")
        return
    price = db["prices"].get(code, 0.16)
    text = f"✅ تم اختيار الدولة: ({code})\n💵 سعر المهمة: {price} جنيه\n\n➡️ اضغط [متابعة] للاستمرار أو [إلغاء] للرجوع."
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("متابعة", "إلغاء")
    msg2 = bot.send_message(message.chat.id, text, reply_markup=markup)
    bot.register_next_step_handler(msg2, process_task_continue, code, price)

def process_task_continue(message, code, price):
    if message.text == "إلغاء":
        bot.send_message(message.chat.id, "تم الإلغاء.")
        return
    msg3 = bot.send_message(message.chat.id, "📞 اكتب رقم الهاتف بصيغة دولية (مثال: +2010xxxxxxx)")
    bot.register_next_step_handler(msg3, process_phone, code, price)

def process_phone(message, code, price):
    phone = message.text.strip()
    if not is_valid_phone(phone):
        bot.send_message(message.chat.id, "⚠️ الصيغة غير صحيحة، حاول مرة أخرى باستخدام الشكل المطلوب.")
        return
    msg4 = bot.send_message(message.chat.id, "📩 اربط الرقم ببريد من هذا البوت: @Tempmail_2FA_BOT\n✉️ اكتب هنا 'البريد المربوط' بالضبط")
    bot.register_next_step_handler(msg4, process_email, code, price, phone)

def process_email(message, code, price, phone):
    email = message.text.strip()
    if not is_valid_email(email):
        bot.send_message(message.chat.id, "⚠️ الصيغة غير صحيحة، حاول مرة أخرى باستخدام الشكل المطلوب.")
        return
    msg5 = bot.send_message(message.chat.id, "✅ تمام. سجل خروج من الحساب الآن.\n[✅ نعم سجلت خروج]  [❌ إلغاء")
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("✅ نعم سجلت خروج", "❌ إلغاء")
    bot.register_next_step_handler(msg5, process_logout, code, price, phone, email)


def process_logout(message, code, price, phone, email):
    if message.text == "❌ إلغاء":
        bot.send_message(message.chat.id, "تم الإلغاء.")
        return
    user = get_user(message.from_user.id)
    user["tasks_done"].append(f"whatsapp:{phone}")
    user["frozen_balance"] += price
    save_db()
    # إشعار الأدمن كل 100 حساب
    if len(user["tasks_done"]) % 100 == 0:
        bot.send_message(ADMIN_ID, f"تم تسليم 100 حساب جديد من المستخدم {message.from_user.id}")
    bot.send_message(message.chat.id, "✅ سيتم إضافة الأرباح لك قريبًا.\n[تسليم حساب آخر من نفس الدولة]  [اختيار دولة أخرى]", reply_markup=None)


# إزالة التكرار في نهاية الملف
if __name__ == "__main__":
    bot.infinity_polling()


# --------------------
# أوامر الليدر
@bot.message_handler(func=lambda m: get_user(m.from_user.id)["role"] == "leader" and m.text == "🏠 الرئيسية")
def leader_home(msg):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("👥 المستخدمين بتوعي", "📊 أرصدة المستخدمين")
    markup.row("📈 نسبة الليدر", "🔗 رابط الدعوة")
    markup.row("💵 طلب سحب", "📝 رسالة جماعية")
    bot.send_message(msg.chat.id, "لوحة الليدر:", reply_markup=markup)

@bot.message_handler(func=lambda m: get_user(m.from_user.id)["role"] == "leader" and m.text == "👥 المستخدمين بتوعي")
def leader_users(msg):
    user = get_user(msg.from_user.id)
    users = [u for u in db["users"].values() if u.get("leader_id") == user["user_id"]]
    if users:
        text = "قائمة المستخدمين:\n" + "\n".join(str(u["user_id"]) for u in users)
    else:
        text = "لا يوجد مستخدمين تحتك."
    bot.send_message(msg.chat.id, text)

@bot.message_handler(func=lambda m: get_user(m.from_user.id)["role"] == "leader" and m.text == "📊 أرصدة المستخدمين")
def leader_balances(msg):
    user = get_user(msg.from_user.id)
    users = [u for u in db["users"].values() if u.get("leader_id") == user["user_id"]]
    if users:
        text = "أرصدة المستخدمين:\n" + "\n".join(f"{u['user_id']}: {u['balance']} جنيه" for u in users)
    else:
        text = "لا يوجد مستخدمين تحتك."
    bot.send_message(msg.chat.id, text)

@bot.message_handler(func=lambda m: get_user(m.from_user.id)["role"] == "leader" and m.text == "📈 نسبة الليدر")
def leader_percent(msg):
    user = get_user(msg.from_user.id)
    percent = user.get("leader_percent", 0)
    bot.send_message(msg.chat.id, f"نسبتك: {percent} جنيه لكل 10 حسابات")

@bot.message_handler(func=lambda m: get_user(m.from_user.id)["role"] == "leader" and m.text == "🔗 رابط الدعوة")
def leader_invite(msg):
    user = get_user(msg.from_user.id)
    link = f"https://t.me/YourBot?start={user['user_id']}"
    bot.send_message(msg.chat.id, f"رابط الإحالة الخاص بك:\n{link}")

@bot.message_handler(func=lambda m: get_user(m.from_user.id)["role"] == "leader" and m.text == "📝 رسالة جماعية")
def leader_broadcast(msg):
    user = get_user(msg.from_user.id)
    users = [u for u in db["users"].values() if u.get("leader_id") == user["user_id"]]
    if not users:
        bot.send_message(msg.chat.id, "لا يوجد مستخدمين تحتك.")
        return
    msg1 = bot.send_message(msg.chat.id, "اكتب الرسالة لإرسالها لكل المستخدمين تحتك:")
    bot.register_next_step_handler(msg1, lambda m: do_leader_broadcast(m, users))

def do_leader_broadcast(msg, users):
    for u in users:
        try:
            bot.send_message(u["user_id"], msg.text)
        except:
            pass
    bot.send_message(msg.chat.id, "تم الإرسال.")


# --------------------
# أوامر الأدمن (موسعة)
def send_admin_home(msg, welcome=None):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("👥 إدارة المستخدمين", "📊 تعديل الأسعار")
    markup.row("📌 مراجعة الحسابات", "💰 طلبات السحب")
    markup.row("📋 جدول الحسابات", "📝 رسالة جماعية")
    markup.row("➕ إضافة ليدر", "✏️ تعديل نسبة الليدر")
    markup.row("🔗 روابط دعوة الليدرز", "📊 إحصائيات الليدرز")
    markup.row("📑 قائمة الأسعار", "📈 نسبة الأدمن")
    markup.row("📊 احصائيات البوت الشاملة", "➕ إضافة رصيد")
    if welcome:
        bot.send_message(msg.chat.id, welcome, reply_markup=markup)
    else:
        bot.send_message(msg.chat.id, "لوحة الأدمن:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "🏠 الرئيسية")
def admin_home(msg):
    send_admin_home(msg)

# زر احصائيات البوت الشاملة
@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "📊 احصائيات البوت الشاملة")
def admin_bot_stats(msg):
    total_users = len(db["users"])
    total_tasks = sum(len(u["tasks_done"]) for u in db["users"].values())
    total_withdraws = sum(len(u["withdraw_requests"]) for u in db["users"].values())
    total_balance = sum(u["balance"] for u in db["users"].values())
    total_frozen = sum(u["frozen_balance"] for u in db["users"].values())
    text = (
        f"📊 احصائيات البوت الشاملة:\n"
        f"👥 عدد المستخدمين: {total_users}\n"
        f"📝 عدد المهمات المنجزة: {total_tasks}\n"
        f"💸 عدد طلبات السحب: {total_withdraws}\n"
        f"💰 إجمالي الرصيد: {total_balance} جنيه\n"
        f"🔒 إجمالي الرصيد المجمد: {total_frozen} جنيه"
    )
    bot.send_message(msg.chat.id, text)

# زر إضافة رصيد من الأدمن
@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "➕ إضافة رصيد")
def admin_add_balance(msg):
    msg1 = bot.send_message(msg.chat.id, "أدخل ID المستخدم الذي تريد إضافة رصيد له:")
    bot.register_next_step_handler(msg1, admin_add_balance_step2)

def admin_add_balance_step2(msg):
    try:
        uid = int(msg.text)
        user = get_user(uid)
        msg2 = bot.send_message(msg.chat.id, f"أدخل قيمة الرصيد بالجنيه لإضافتها للمستخدم {uid}:")
        bot.register_next_step_handler(msg2, lambda m: admin_add_balance_step3(m, user))
    except:
        bot.send_message(msg.chat.id, "⚠️ الصيغة غير صحيحة، حاول مرة أخرى باستخدام الشكل المطلوب.")

def admin_add_balance_step3(msg, user):
    try:
        amount = float(msg.text)
        user["balance"] += amount
        save_db()
        bot.send_message(msg.chat.id, f"✅ تم إضافة {amount} جنيه لرصيد المستخدم {user['user_id']}.")
        bot.send_message(user["user_id"], f"💰 تم إضافة {amount} جنيه لرصيدك من الأدمن.")
    except:
        bot.send_message(msg.chat.id, "⚠️ الصيغة غير صحيحة، حاول مرة أخرى باستخدام الشكل المطلوب.")

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "👥 إدارة المستخدمين")
def admin_manage_users(msg):
    bot.send_message(msg.chat.id, "أرسل ID المستخدم لإضافة ليدر أو حذف/ترقية مستخدم.")

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "➕ إضافة ليدر")
def admin_add_leader(msg):
    msg1 = bot.send_message(msg.chat.id, "أرسل user_id أو @username لليدر الجديد:")
    bot.register_next_step_handler(msg1, do_add_leader)

def do_add_leader(msg):
    try:
        uid = int(msg.text.replace('@',''))
        user = get_user(uid)
        user["role"] = "leader"
        user["leader_percent"] = 2
        save_db()
        bot.send_message(msg.chat.id, f"تم تعيين {uid} كليدر.")
    except:
        bot.send_message(msg.chat.id, "تعذر إضافة الليدر.")

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "✏️ تعديل نسبة الليدر")
def admin_edit_leader_percent(msg):
    msg1 = bot.send_message(msg.chat.id, "أرسل user_id الخاص بالليدر:")
    bot.register_next_step_handler(msg1, do_edit_leader_percent)

def do_edit_leader_percent(msg):
    try:
        uid = int(msg.text)
        user = get_user(uid)
        if user["role"] != "leader":
            bot.send_message(msg.chat.id, "هذا المستخدم ليس ليدر.")
            return
        msg2 = bot.send_message(msg.chat.id, "أرسل النسبة الجديدة (مثلاً: 3)")
        bot.register_next_step_handler(msg2, lambda m: set_leader_percent(m, user))
    except:
        bot.send_message(msg.chat.id, "تعذر تعديل النسبة.")

def set_leader_percent(msg, user):
    try:
        percent = float(msg.text)
        user["leader_percent"] = percent
        save_db()
        bot.send_message(msg.chat.id, "تم التعديل.")
    except:
        bot.send_message(msg.chat.id, "تعذر التعديل.")

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "� روابط دعوة الليدرز")
def admin_leader_links(msg):
    leaders = [u for u in db["users"].values() if u["role"] == "leader"]
    if not leaders:
        bot.send_message(msg.chat.id, "لا يوجد ليدرز.")
        return
    text = "روابط دعوة الليدرز:\n" + "\n".join(f"{u['user_id']}: https://t.me/YourBot?start={u['user_id']}" for u in leaders)
    bot.send_message(msg.chat.id, text)

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "�📊 إحصائيات الليدرز")
def admin_leader_stats(msg):
    leaders = [u for u in db["users"].values() if u["role"] == "leader"]
    if not leaders:
        bot.send_message(msg.chat.id, "لا يوجد ليدرز.")
        return
    text = "إحصائيات الليدرز:\n"
    for u in leaders:
        count = sum(1 for uu in db["users"].values() if uu.get("leader_id") == u["user_id"])
        text += f"{u['user_id']}: {count} مستخدم\n"
    bot.send_message(msg.chat.id, text)

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "📊 تعديل الأسعار")
def admin_edit_prices(msg):
    msg1 = bot.send_message(msg.chat.id, "أرسل كود الدولة والسعر الجديد (مثال: 20 0.2)")
    bot.register_next_step_handler(msg1, do_edit_price)

def do_edit_price(msg):
    try:
        code, price = msg.text.strip().split()
        db["prices"][code] = float(price)
        save_db()
        bot.send_message(msg.chat.id, "تم التعديل.")
    except:
        bot.send_message(msg.chat.id, "تعذر التعديل.")

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "� قائمة الأسعار")
def admin_price_list(msg):
    text = "قائمة الأسعار:\n" + "\n".join(f"{k}: {v} جنيه" for k,v in db["prices"].items())
    bot.send_message(msg.chat.id, text)

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "📋 جدول الحسابات")
def admin_accounts_table(msg):
    text = "جدول الحسابات:\n"
    for u in db["users"].values():
        text += f"{u['user_id']}, {u['balance']}, {u['frozen_balance']}, {u['role']}\n"
    bot.send_message(msg.chat.id, text)

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "📌 مراجعة الحسابات")
def admin_review_accounts(msg):
    pending = [(u["user_id"], t) for u in db["users"].values() for t in u["tasks_done"] if u["frozen_balance"] > 0]
    if not pending:
        bot.send_message(msg.chat.id, "لا يوجد حسابات معلقة.")
        return
    text = "الحسابات المعلقة:\n" + "\n".join(f"{uid}: {task}" for uid, task in pending)
    bot.send_message(msg.chat.id, text)
    msg1 = bot.send_message(msg.chat.id, "أرسل ID المستخدم لقبول أو رفض الحساب، أو أرسل قائمة أرقام لقبول دفعة.")
    bot.register_next_step_handler(msg1, do_accept_or_reject)

def do_accept_or_reject(msg):
    try:
        ids = [int(i) for i in msg.text.replace(',', ' ').split() if i.isdigit()]
        for uid in ids:
            user = get_user(uid)
            if user["frozen_balance"] > 0:
                user["balance"] += user["frozen_balance"]
                user["frozen_balance"] = 0
                save_db()
                bot.send_message(uid, "✅ تم قبول حسابك... تم تحويل رصيدك.")
        bot.send_message(msg.chat.id, "تم قبول الحسابات.")
    except:
        bot.send_message(msg.chat.id, "تعذر التنفيذ.")

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "💰 طلبات السحب")
def admin_withdraws(msg):
    requests = [(u["user_id"], w) for u in db["users"].values() for w in u["withdraw_requests"] if w["status"] == "pending"]
    if not requests:
        bot.send_message(msg.chat.id, "لا يوجد طلبات سحب معلقة.")
        return
    for uid, w in requests:
        text = f"{uid}: {w['amount']} جنيه إلى {w['wallet']}"
        markup = telebot.types.InlineKeyboardMarkup()
        markup.add(telebot.types.InlineKeyboardButton("تم الدفع", callback_data=f"paid_{uid}_{w['wallet']}_{w['amount']}"))
        markup.add(telebot.types.InlineKeyboardButton("رفض", callback_data=f"reject_{uid}_{w['wallet']}_{w['amount']}"))
        bot.send_message(msg.chat.id, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("paid_"))
def paid_callback(call):
    _, uid, wallet, amount = call.data.split('_', 3)
    uid = int(uid)
    user = get_user(uid)
    for w in user["withdraw_requests"]:
        if w["wallet"] == wallet and w["amount"] == float(amount) and w["status"] == "pending":
            w["status"] = "done"
            user["balance"] -= float(amount)
            save_db()
            msg1 = bot.send_message(call.message.chat.id, "ارفع صورة إثبات التحويل:")
            bot.register_next_step_handler(msg1, lambda m: send_payment_proof(m, uid, amount, wallet))
            break

def send_payment_proof(msg, uid, amount, wallet):
    if msg.content_type == 'photo':
        bot.send_message(uid, f"✅ تم تحويل مبلغ {amount} جنيه إلى {wallet}. مرفق: (صورة الإثبات).")
        bot.send_photo(uid, msg.photo[-1].file_id)
        bot.send_message(msg.chat.id, "تم الإرسال.")
    else:
        bot.send_message(msg.chat.id, "أرسل صورة فقط.")

@bot.callback_query_handler(func=lambda call: call.data.startswith("reject_"))
def reject_callback(call):
    _, uid, wallet, amount = call.data.split('_', 3)
    uid = int(uid)
    user = get_user(uid)
    for w in user["withdraw_requests"]:
        if w["wallet"] == wallet and w["amount"] == float(amount) and w["status"] == "pending":
            w["status"] = "rejected"
            save_db()
            bot.send_message(uid, f"❌ تم رفض طلب السحب {amount} جنيه.")
            bot.send_message(call.message.chat.id, "تم الرفض.")
            break

@bot.message_handler(func=lambda m: m.from_user.id == ADMIN_ID and m.text == "📈 نسبة الأدمن")
def admin_percent(msg):
    bot.send_message(msg.chat.id, "حدد نسبتك في المهام (غير مفعلة برمجيًا)")

# --------------------
# أوامر المستخدم: أزرار المهام الأخرى
@bot.message_handler(func=lambda m: m.text in ["📲 مهمة تليجرام (قريبًا)", "👤 مهمة فيسبوك (قريبًا)", "🔍 مهمة جوجل (قريبًا)", "📌 مهام أخرى (قريبًا)", "مهام إنستجرام (قريبًا)"])
def other_tasks(msg):
    bot.send_message(msg.chat.id, "قريباً.")

# فلترة تلقائية لأي رسالة غير متوقعة
# تحسين الرد على أي رسالة غير متوقعة
@bot.message_handler(func=lambda m: True)
def fallback(msg):
    bot.send_message(msg.chat.id, "⚠️ الصيغة غير صحيحة، حاول مرة أخرى باستخدام الشكل المطلوب.")

if __name__ == "__main__":
    bot.infinity_polling()
