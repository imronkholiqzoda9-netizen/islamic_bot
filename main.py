import telebot
from telebot import types
import random
import os
from flask import Flask
from threading import Thread

# Ворид кардани файлҳои дигар
from duas import DUAS, SALAWAT
from qibla import calculate_qibla, get_prayer_times

# --- ИНИЦИАЛИЗАЦИЯИ БОТ ---
BOT_TOKEN = "8720388898:AAFfw5Z8fL70De2VhijhC1rmfVkHRUNFtyU"
bot = telebot.TeleBot(BOT_TOKEN)

# --- ВЕБ-СЕРВЕР БАРОИ RENDER (FREE 24/7) ---
app = Flask('')

@app.route('/')
def home():
    return "Islamic Bot is Online!"

def run():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- МЕНЮИ АСОСӢ ---
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_dua = types.KeyboardButton("🤲 Маҷмӯи Дуоҳо")
    btn_salawat = types.KeyboardButton("📿 Салавотҳо")
    btn_qibla = types.KeyboardButton("🧭 Самти Қибла", request_location=True)
    btn_namaz = types.KeyboardButton("🕌 Вақтҳои Намоз")
    markup.add(btn_dua, btn_salawat, btn_qibla, btn_namaz)
    return markup

# --- САРФЕҲА (/start) ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_name = message.from_user.first_name
    text = (
        f"Ассалому алайкум ва раҳматуллоҳи ва баракотуҳ, {user_name}! 🌙\n\n"
        f"Ба боти исломии **\"Нури Имон\"** хуш омадед.\n"
        f"Аз менюи зер бахши дилхоҳро интихоб кунед:"
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=main_menu())

# --- КОР ИШКAЛҲО ВА ТУГМАҲО ---
@bot.message_handler(content_types=['text', 'location'])
def handle_messages(message):
    
    # 1. Агар корбар Геолокация (локатсия) фиристад
    if message.location:
        lat = message.location.latitude
        lon = message.location.longitude
        degree = calculate_qibla(lat, lon)
        
        reply_text = (
            f"📍 **Координатҳои шумо қабул шуданд!**\n\n"
            f"🧭 **Самти аниқи Қибла:** `{degree:.1f}°` нисбат ба Шимол.\n\n"
            f"💡 *Тарзи истифода:* Компаси телефонро кушоед, телефони худро ба сӯи Шимол (0°) нигоҳ дошта, "
            f"сипас онро `{degree:.1f}°` ба тарафи соат гардонед. Он самти Каъба мебошад."
        )
        bot.send_message(message.chat.id, reply_text, parse_mode="Markdown")
        return

    text = message.text

    # 2. Бахши Дуоҳо
    if text == "🤲 Маҷмӯи Дуоҳо":
        dua = random.choice(DUAS)
        msg = (
            f"📖 **{dua['title']}**\n\n"
            f"Arabic: `{dua['arabic']}`\n\n"
            f"📝 **Тарҷума:** {dua['translation']}"
        )
        markup = types.InlineKeyboardMarkup()
        btn_next = types.InlineKeyboardButton("🔄 Дуои дигар", callback_data="next_dua")
        markup.add(btn_next)
        bot.send_message(message.chat.id, msg, parse_mode="Markdown", reply_markup=markup)

    # 3. Бахши Салавотҳо
    elif text == "📿 Салавотҳо":
        salawat = random.choice(SALAWAT)
        msg = (
            f"✨ **{salawat['title']}**\n\n"
            f"Arabic: `{salawat['text']}`\n\n"
            f"📝 **Тарҷума:** {salawat['translation']}"
        )
        markup = types.InlineKeyboardMarkup()
        btn_next = types.InlineKeyboardButton("🔄 Салавоти дигар", callback_data="next_salawat")
        markup.add(btn_next)
        bot.send_message(message.chat.id, msg, parse_mode="Markdown", reply_markup=markup)

    # 4. Бахши Вақтҳои Намоз
    elif text == "🕌 Вақтҳои Намоз":
        timings = get_prayer_times()
        if timings:
            msg = (
                f"🕌 **Вақтҳои Намоз (барои шаҳри Душанбе):**\n\n"
                f"🌆 **Бамдод (Fajr):** {timings['Fajr']}\n"
                f"☀️ **Офтоббаро (Sunrise):** {timings['Sunrise']}\n"
                f"Пешшин (Dhuhr):** {timings['Dhuhr']}\n"
                f"🌤 **Аср (Asr):** {timings['Asr']}\n"
                f"Ҷом/Шом (Maghrib):** {timings['Maghrib']}\n"
                f"🌌 **Хуфтан (Isha):** {timings['Isha']}\n"
            )
        else:
            msg = "Мутаассифона, вақтҳои намозро пайдо карда нашуд. Лутфан баъдтар кӯшиш кунед."
        
        bot.send_message(message.chat.id, msg, parse_mode="Markdown")

# --- ИНЛАЙН ТУГМАҲО (Интерактиви пайваст) ---
@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    if call.data == "next_dua":
        dua = random.choice(DUAS)
        msg = f"📖 **{dua['title']}**\n\nArabic: `{dua['arabic']}`\n\n📝 **Тарҷума:** {dua['translation']}"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔄 Дуои дигар", callback_data="next_dua"))
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=msg, parse_mode="Markdown", reply_markup=markup)

    elif call.data == "next_salawat":
        salawat = random.choice(SALAWAT)
        msg = f"✨ **{salawat['title']}**\n\nArabic: `{salawat['text']}`\n\n📝 **Тарҷума:** {salawat['translation']}"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🔄 Салавоти дигар", callback_data="next_salawat"))
        bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=msg, parse_mode="Markdown", reply_markup=markup)

if __name__ == '__main__':
    keep_alive()
    print("Боти исломӣ фаъол шуд...")
    bot.polling(none_stop=True)