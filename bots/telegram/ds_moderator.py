import discord
from discord.ext import commands

# Настройки доступа (бот будет видеть текст)
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Список запрещенных слов (можешь дополнять)
BAD_WORDS = ["мат1", "мат2", "хуй", "бля", "пиздец", "дурак"] 

@bot.event
async def on_ready():
    print(f'🛡️ Модератор {bot.user} заступил на службу!')
    await bot.change_presence(activity=discord.Game(name="следит за порядком"))

@bot.event
async def on_message(message):
    # Игнорируем сообщения от самого бота
    if message.author == bot.user:
        return

    # Проверка на плохие слова
    text = message.content.lower()
    for word in BAD_WORDS:
        if word in text:
            await message.delete()
            await message.channel.send(f"⚠️ {message.author.mention}, не ругайся! Сообщение удалено.")
            return # Выходим, чтобы не обрабатывать дальше

    # Обязательно в конце, чтобы работали команды (!clear)
    await bot.process_commands(message)

@bot.command(name='clear')
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 5):
    """Удаляет указанное количество сообщений (по умолчанию 5)"""
    await ctx.channel.purge(limit=amount + 1) # +1 чтобы удалить саму команду
    await ctx.send(f"🧹 Удалено {amount} сообщений.", delete_after=3)

# ВСТАВЬ СЮДА ТОКЕН ОТ ДИСКОРД-БОТА
DISCORD_TOKEN = "СЮДА_ВСТАВЬ_ТОКЕН_ДИСКОРД_БОТА"

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)
