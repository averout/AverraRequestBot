import os
import time
import telebot
from requests.exceptions import ReadTimeout, ConnectTimeout, ConnectionError
from telebot import types

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

bot = telebot.TeleBot(BOT_TOKEN)

user_data = {}

def get_main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("Оставить заявку")
    markup.row("Услуги", "Портфолио")
    markup.row("Написать напрямую")
    return markup

def get_service_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("Сайт", "Telegram-бот")
    markup.row("Дизайн", "Другое")
    markup.row("Назад")
    return markup

@bot.message_handler(commands=["start"])
def start(message):
    text = (
        "Привет. Я бот averout для приёма заказов.\n\n"
        "Здесь можно оставить заявку на сайт, Telegram-бота, дизайн или другую задачу."
    )
    bot.send_message(message.chat.id, text, reply_markup=get_main_menu())

@bot.message_handler(func=lambda message: message.text == "Услуги")
def services(message):
    text = (
        "Что я могу сделать:\n\n"
        "− Лендинг или простой сайт\n"
        "− Telegram-бот для заявок\n"
        "− Дизайн баннеров, карточек, обложек\n"
        "− Другие простые digital-задачи"
    )
    bot.send_message(message.chat.id, text, reply_markup=get_main_menu())

@bot.message_handler(func=lambda message: message.text == "Портфолио")
def portfolio(message):
    text = (
        "Моё портфолио:\n"
        "https://averout-dev.vercel.app\n\n"
        "GitHub:\n"
        "https://github.com/averout"
    )
    bot.send_message(message.chat.id, text, reply_markup=get_main_menu())

@bot.message_handler(func=lambda message: message.text == "Написать напрямую")
def direct_contact(message):
    text = "Напиши мне напрямую:\nTelegram: @clqbs"
    bot.send_message(message.chat.id, text, reply_markup=get_main_menu())

@bot.message_handler(func=lambda message: message.text == "Оставить заявку")
def create_order(message):
    user_data[message.chat.id] = {}
    bot.send_message(message.chat.id, "Выбери, что тебе нужно:", reply_markup=get_service_menu())

@bot.message_handler(func=lambda message: message.text in ["Сайт", "Telegram-бот", "Дизайн", "Другое"])
def choose_service(message):
    chat_id = message.chat.id
    if chat_id not in user_data:
        user_data[chat_id] = {}

    user_data[chat_id]["service"] = message.text
    msg = bot.send_message(chat_id, "Как тебя зовут или как к тебе обращаться?")
    bot.register_next_step_handler(msg, get_name)

def get_name(message):
    chat_id = message.chat.id
    if not message.text or message.text.strip() == "":
        msg = bot.send_message(chat_id, "Напиши имя или ник.")
        bot.register_next_step_handler(msg, get_name)
        return

    user_data[chat_id]["name"] = message.text.strip()
    msg = bot.send_message(chat_id, "Опиши задачу подробнее.")
    bot.register_next_step_handler(msg, get_task)

def get_task(message):
    chat_id = message.chat.id
    if not message.text or message.text.strip() == "":
        msg = bot.send_message(chat_id, "Нужно коротко описать задачу.")
        bot.register_next_step_handler(msg, get_task)
        return

    user_data[chat_id]["task"] = message.text.strip()
    msg = bot.send_message(chat_id, "Есть ли дедлайн? Если нет, напиши: нет")
    bot.register_next_step_handler(msg, get_deadline)

def get_deadline(message):
    chat_id = message.chat.id
    user_data[chat_id]["deadline"] = message.text.strip()
    msg = bot.send_message(chat_id, "Какой бюджет? Если не знаешь, напиши: обсуждаемо")
    bot.register_next_step_handler(msg, get_budget)

def get_budget(message):
    chat_id = message.chat.id
    user_data[chat_id]["budget"] = message.text.strip()
    msg = bot.send_message(chat_id, "Оставь контакт для связи: @username, номер или другой способ связи")
    bot.register_next_step_handler(msg, get_contact)

def get_contact(message):
    chat_id = message.chat.id
    user_data[chat_id]["contact"] = message.text.strip()

    username = message.from_user.username
    tg_username = f"@{username}" if username else "нет username"

    order_text = (
        "Новая заявка\n\n"
        f"Услуга: {user_data[chat_id]['service']}\n"
        f"Имя: {user_data[chat_id]['name']}\n"
        f"Задача: {user_data[chat_id]['task']}\n"
        f"Дедлайн: {user_data[chat_id]['deadline']}\n"
        f"Бюджет: {user_data[chat_id]['budget']}\n"
        f"Контакт: {user_data[chat_id]['contact']}\n"
        f"Telegram клиента: {tg_username}\n"
        f"User ID: {chat_id}"
    )

    bot.send_message(ADMIN_ID, order_text)
    bot.send_message(chat_id, "Заявка отправлена. Я скоро свяжусь с тобой.", reply_markup=get_main_menu())

    user_data.pop(chat_id, None)

@bot.message_handler(func=lambda message: message.text == "Назад")
def back_to_main(message):
    bot.send_message(message.chat.id, "Ты вернулся в главное меню.", reply_markup=get_main_menu())

@bot.message_handler(func=lambda message: True)
def fallback(message):
    bot.send_message(message.chat.id, "Выбери действие через меню ниже.", reply_markup=get_main_menu())

while True:
    try:
        print("Бот запускается...")
        bot.infinity_polling(timeout=30, long_polling_timeout=30)
    except (ReadTimeout, ConnectTimeout, ConnectionError) as e:
        print(f"Ошибка сети: {e}")
        print("Переподключение через 5 секунд...")
        time.sleep(5)
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        time.sleep(5)