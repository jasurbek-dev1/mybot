import telebot
from telebot import types

# 🔑 Token va guruh chat ID
TOKEN = "8155550899:AAGsvEalQLs--Y-Ki4OGRBI8X4MqhPQ5Suk"
GROUP_CHAT_ID = -1003074691968   # Sizning guruh chat ID'ingiz

bot = telebot.TeleBot(TOKEN, threaded=False)

# Foydalanuvchi holatini saqlash
user_states = {}

# 🔹 Asosiy menyu
def main_menu(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("📍 Filiallar"))
    markup.add(types.KeyboardButton("ℹ️ Restoran haqida"))
    markup.add(types.KeyboardButton("📞 Call Center"))
    bot.send_message(
        chat_id,
        "🍽 Xush kelibsiz! Sora restoranining rasmiy botiga hush kelibsiz.\n"
        "Quyidagilardan birini tanlang:",
        reply_markup=markup
    )

# /start komandasi
@bot.message_handler(commands=['start'])
def send_welcome(message):
    main_menu(message.chat.id)

# 📍 Filiallar
@bot.message_handler(func=lambda message: message.text == "📍 Filiallar")
def show_filials(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(types.KeyboardButton("🏢 Filial 1"), types.KeyboardButton("🏢 Filial 2"))
    markup.row(types.KeyboardButton("🏢 Filial 3"), types.KeyboardButton("🏢 Filial 4"))
    markup.add(types.KeyboardButton("🏠 Asosiy menyuga qaytish"))
    bot.send_message(message.chat.id, "📍 Filiallardan birini tanlang:", reply_markup=markup)

# 🏢 Filial tanlanganda
@bot.message_handler(func=lambda message: message.text.startswith("🏢 Filial"))
def filial_info(message):
    user_states[message.from_user.id] = {'filial': message.text, 'step': None}
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("❗ Shikoyat"), types.KeyboardButton("💡 Taklif"))
    markup.add(types.KeyboardButton("🏠 Asosiy menyuga qaytish"))
    bot.send_message(
        message.chat.id,
        f"{message.text} manzili:\n📌 Ko'cha: Mustaqillik 10, Toshkent\n🕒 Ish vaqti: 10:00 - 23:00",
        reply_markup=markup
    )

# ❗ Shikoyat yoki 💡 Taklif
@bot.message_handler(func=lambda message: message.text in ["❗ Shikoyat", "💡 Taklif"])
def ask_feedback(message):
    if message.from_user.id in user_states:
        user_states[message.from_user.id]['step'] = message.text
        bot.send_message(message.chat.id, f"{message.text}ingizni yozib yuboring. ✍️")

# 📥 Fikr qabul qilish
@bot.message_handler(
    func=lambda message: (
        message.from_user.id in user_states and 
        user_states[message.from_user.id].get('step') in ["❗ Shikoyat", "💡 Taklif"]
    )
)
def receive_feedback(message):
    info = user_states.pop(message.from_user.id)
    kind = info['step']
    filial = info.get('filial', 'Nomaʼlum filial')
    user = message.from_user
    username = f"@{user.username}" if user.username else user.first_name

    final_text = f"""
📥 Yangi {kind.lower()} kelib tushdi!

👤 Foydalanuvchi: {username}
🏢 Filial: {filial}
💬 Xabar:
{message.text}
    """.strip()

    try:
        bot.send_message(GROUP_CHAT_ID, final_text)  # Guruhga yuboradi
        bot.send_message(message.chat.id, "✅ Xabaringiz muvaffaqiyatli yuborildi! Rahmat. 😊")
        main_menu(message.chat.id)  # Yana bosh menyuga qaytaradi
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Xabar yuborishda xato: {e}")

# ℹ️ Restoran haqida
@bot.message_handler(func=lambda message: message.text == "ℹ️ Restoran haqida")
def about_restaurant(message):
    bot.send_message(
        message.chat.id,
        "ℹ️ *Sora Restorani haqida*\n\n"
        "🍴 Milliy va xalqaro taomlar\n"
        "👨‍👩‍👧‍👦 Oilaviy muhit\n"
        "🎶 Yoqumli musiqa\n"
        "📍 Toshkent bo'ylab bir nechta filiallar\n\n"
        "✅ Sizning quvonchingiz biz uchun eng katta baxt!",
        parse_mode="Markdown"
    )

# 📞 Call Center
@bot.message_handler(func=lambda message: message.text == "📞 Call Center")
def call_center(message):
    bot.send_message(
        message.chat.id,
        "📞 Call Center: +998 90 123 45 67\n"
        "Savollaringiz bo‘lsa ushbu raqamga murojaat qiling."
    )

# 🏠 Asosiy menyuga qaytish
@bot.message_handler(func=lambda message: message.text == "🏠 Asosiy menyuga qaytish")
def back_to_main(message):
    main_menu(message.chat.id)

print("✅ Bot ishga tushdi...")
bot.polling(none_stop=True)
