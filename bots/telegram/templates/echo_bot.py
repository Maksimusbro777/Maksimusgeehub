import telebot
bot = telebot.TeleBot("ВСТАВЬ_ТОКЕН")

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Привет! Я эхо-бот. Напиши что-нибудь.")

@bot.message_handler(content_types=['text'])
def echo(message):
    bot.reply_to(message, message.text)

bot.infinity_polling()
