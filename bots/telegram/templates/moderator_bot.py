import telebot
bot = telebot.TeleBot("ВСТАВЬ_ТОКЕН")
BAD_WORDS = ["мат1", "мат2", "плохое_слово"]

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Я слежу за порядком!")

@bot.message_handler(content_types=['text'])
def moderate(message):
    text = message.text.lower()
    for word in BAD_WORDS:
        if word in text:
            bot.delete_message(message.chat.id, message.message_id)
            bot.send_message(message.chat.id, "Удалено за нарушение правил!")
            return
bot.infinity_polling()
