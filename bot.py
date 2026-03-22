import telebot
from telebot import types
import json
import os
from datetime import datetime

TOKEN = "8661818179:AAESTJuXY4YRidh9fahZIExWa3xP535VgrM"
bot = telebot.TeleBot(TOKEN)

DATA_FILE = "apps.json"
user_data = {}

def load_apps():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_apps(apps):
    with open(DATA_FILE, "w") as f:
        json.dump(apps, f)

@bot.message_handler(commands=['start'])
def start(message):
    chat_id = message.chat.id
    user_data[chat_id] = {"step": 0}
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("📝 Подать заявку", "🔍 Проверить статус")
    kb.row("👑 Админ панель")
    text = "🇷🇺 СЛУЖИМ РОССИИ РФ\n\nМинистерство обороны РФ.\n\nСлужба по контракту. Африканский корпус.\nРабота на территории России и за рубежом.\nСтабильная зарплата, соцпакет, военная ипотека.\n\n📞 Горячая линия: 8-800-201-20-07"
    bot.send_message(chat_id, text, reply_markup=kb)

@bot.message_handler(func=lambda m: True)
def handle(message):
    chat_id = message.chat.id
    text = message.text
    
    if chat_id not in user_data:
        user_data[chat_id] = {"step": 0}
    
    step = user_data[chat_id].get("step", 0)
    
    if step == 0:
        if text == "📝 Подать заявку":
            user_data[chat_id] = {"step": 1, "data": {}}
            bot.send_message(chat_id, "Введите ваше ФИО полностью:")
        elif text == "🔍 Проверить статус":
            user_data[chat_id] = {"step": 99}
            bot.send_message(chat_id, "Введите номер телефона:")
        elif text == "👑 Админ панель":
            user_data[chat_id] = {"step": 100}
            bot.send_message(chat_id, "🔐 Введите пароль:")
        else:
            bot.send_message(chat_id, "Используйте кнопки меню")
    
    elif step == 1:
        user_data[chat_id]["data"]["fio"] = text
        user_data[chat_id]["step"] = 2
        kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        kb.row("Есть", "Нет")
        bot.send_message(chat_id, "Наличие военного билета?", reply_markup=kb)
    
    elif step == 2:
        user_data[chat_id]["data"]["voenniy"] = text
        user_data[chat_id]["step"] = 3
        bot.send_message(chat_id, "Город вылета:")
    
    elif step == 3:
        user_data[chat_id]["data"]["gorod"] = text
        user_data[chat_id]["step"] = 4
        bot.send_message(chat_id, "Дата вылета (ДД.ММ.ГГГГ):")
    
    elif step == 4:
        user_data[chat_id]["data"]["data"] = text
        user_data[chat_id]["step"] = 5
        bot.send_message(chat_id, "Ваш номер телефона:")
    
    elif step == 5:
        user_data[chat_id]["data"]["phone"] = text
        user_data[chat_id]["step"] = 6
        bot.send_message(chat_id, "📸 Отправьте фото паспорта:")
    
    elif step == 6:
        if message.photo:
            user_data[chat_id]["data"]["passport"] = "ok"
            user_data[chat_id]["step"] = 7
            bot.send_message(chat_id, "📸 Отправьте фото прописки:")
        else:
            bot.send_message(chat_id, "Отправьте фото")
    
    elif step == 7:
        if message.photo:
            user_data[chat_id]["data"]["propiska"] = "ok"
            user_data[chat_id]["step"] = 8
            bot.send_message(chat_id, "📸 Отправьте фото СНИЛС:")
        else:
            bot.send_message(chat_id, "Отправьте фото")
    
    elif step == 8:
        if message.photo:
            user_data[chat_id]["data"]["snils"] = "ok"
            apps = load_apps()
            app_id = len(apps) + 1
            apps.append({
                "id": app_id,
                "fio": user_data[chat_id]["data"].get("fio"),
                "voenniy": user_data[chat_id]["data"].get("voenniy"),
                "gorod": user_data[chat_id]["data"].get("gorod"),
                "data": user_data[chat_id]["data"].get("data"),
                "phone": user_data[chat_id]["data"].get("phone"),
                "status": "На рассмотрении",
                "date": datetime.now().strftime("%d.%m.%Y")
            })
            save_apps(apps)
            user_data[chat_id] = {"step": 0}
            kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
            kb.row("📝 Подать заявку", "🔍 Проверить статус")
            kb.row("👑 Админ панель")
            bot.send_message(chat_id, f"✅ ЗАЯВКА ПРИНЯТА!\n\nНомер: {app_id}\nСтатус: На рассмотрении", reply_markup=kb)
        else:
            bot.send_message(chat_id, "Отправьте фото")
    
    elif step == 99:
        apps = load_apps()
        found = None
        for a in apps:
            if a.get("phone") == text:
                found = a
                break
        if found:
            bot.send_message(chat_id, f"📋 ВАША ЗАЯВКА\n\nФИО: {found['fio']}\nСтатус: {found['status']}")
        else:
            bot.send_message(chat_id, "❌ Заявка не найдена")
        user_data[chat_id] = {"step": 0}
        kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
        kb.row("📝 Подать заявку", "🔍 Проверить статус")
        kb.row("👑 Админ панель")
        bot.send_message(chat_id, "Меню:", reply_markup=kb)
    
    elif step == 100:
        if text == "slipknot666W":
            apps = load_apps()
            if apps:
                for a in apps:
                    bot.send_message(chat_id, f"👤 {a['fio']}\n📞 {a['phone']}\n📊 {a['status']}\n🆔 {a['id']}")
            else:
                bot.send_message(chat_id, "📭 Нет заявок")
        else:
            bot.send_message(chat_id, "❌ Неверный пароль")
        user_data[chat_id] = {"step": 0}
        kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
        kb.row("📝 Подать заявку", "🔍 Проверить статус")
        kb.row("👑 Админ панель")
        bot.send_message(chat_id, "Меню:", reply_markup=kb)

print("Бот запущен")
bot.infinity_polling()
