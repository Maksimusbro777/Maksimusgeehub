import discord
from discord.ext import commands

import bootstrap
import config
from core import orchestrator

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'✅ {bot.user} в сети (GeekHub System)!')
    await bot.change_presence(activity=discord.Game(name="GeekHub | !ai"))

# Проверка: слушаемся только создателя
def is_owner(ctx):
    return ctx.author.id == config.DISCORD_MY_ID

@bot.command(name='ai')
async def ask_ai(ctx, *, text: str):
    """Использование: !ai Привет, как дела?"""
    if not is_owner(ctx): 
        return await ctx.reply("⛔ Я слушаюсь только своего создателя.")
    
    async with ctx.typing():
        # Вызываем наш ОРКЕСТРАТОР (мозги)
        reply, model = orchestrator.smart_route(text)
        
        # Discord режет сообщения на 2000 символов
        if len(reply) > 1900:
            reply = reply[:1900] + "..."
            
        await ctx.reply(f"{reply}\n\n*🧠 Модель: {model}*")

@bot.command(name='rofl')
async def ask_rofl(ctx, *, text: str):
    """Использование: !rofl Расскажи мем"""
    if not is_owner(ctx): 
        return await ctx.reply("⛔ Я слушаюсь только своего создателя.")
    
    async with ctx.typing():
        reply, model = orchestrator.smart_route(text)
        if len(reply) > 1900: reply = reply[:1900] + "..."
        await ctx.reply(f"{reply}\n\n*🤣 Модель: {model}*")

if __name__ == "__main__":
    bot.run(config.DISCORD_TOKEN)
