import telebot
import os

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise Exception("Ошибка: переменная окружения BOT_TOKEN не установлена!")

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(message, "Привет! Я твой бот 🤖")

@bot.message_handler(func=lambda m: True)
def echo(message):
    bot.reply_to(message, "Ты написал: " + message.text)

bot.infinity_polling()
