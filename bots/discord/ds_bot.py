import os
import logging
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv

import bootstrap

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / "keys.env")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("GeekHub.Discord")

TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
if not TOKEN:
    raise RuntimeError("Не найден DISCORD_TOKEN в keys.env")

from core.ai_engine import get_ai_response, load_roles

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

chat_history = {}
MAX_HISTORY = 10

def update_memory(key, user_msg, bot_msg):
    hist = chat_history.get(key, [])
    hist.append({"role": "user", "content": user_msg})
    hist.append({"role": "assistant", "content": bot_msg})
    chat_history[key] = hist[-MAX_HISTORY:]

def _trim(text, limit=1900):
    return text if len(text) <= limit else text[:limit] + "…"

@bot.event
async def on_ready():
    logger.info(f"Discord-бот запущен как {bot.user}")
    try:
        await bot.tree.sync()
    except Exception as e:
        logger.warning(f"Не удалось синхронизировать слэш-команды: {e}")

@bot.command(name="ping")
async def ping(ctx):
    await ctx.send(f"🏓 Понг! Задержка: {round(bot.latency * 1000)} мс")

@bot.command(name="hello")
async def hello(ctx):
    await ctx.send(f"Привет, {ctx.author.mention}! 👋")

@bot.command(name="clear")
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 5):
    deleted = await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"🧹 Удалено: {len(deleted) - 1}", delete_after=3)

@clear.error
async def clear_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Нет прав для этой команды.", delete_after=3)
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❌ Укажи число, например: !clear 10", delete_after=3)

@bot.command(name="reset")
async def reset_memory(ctx):
    chat_history[ctx.channel.id] = []
    await ctx.send("🧹 Память диалога очищена.")

@bot.command(name="roles")
async def roles_cmd(ctx):
    roles = load_roles()
    await ctx.send("Роли: " + ", ".join(f"`{r}`" for r in roles.keys()))

@bot.command(name="code")
async def code_cmd(ctx, *, text: str):
    async with ctx.typing():
        reply, model = get_ai_response(text, role="tech")
    await ctx.send(_trim(f"💻 {reply}\n\n_Модель: {model}_"))

@bot.command(name="letters")
async def letters_cmd(ctx, *, text: str):
    async with ctx.typing():
        reply, model = get_ai_response(text, role="letters")
    await ctx.send(_trim(f"✉️ {reply}\n\n_Модель: {model}_"))

@bot.event
async def on_message(message):
    if message.author == bot.user or message.author.bot:
        return
    if message.content.startswith("!"):
        await bot.process_commands(message)
        return

    key = message.channel.id
    hist = chat_history.get(key, [])

    async with message.channel.typing():
        reply, model = get_ai_response(message.content, role="default", history=hist)
        update_memory(key, message.content, reply)

    await message.reply(_trim(f"{reply}\n\n_Модель: {model}_"), mention_author=True)

@bot.tree.command(name="ping", description="Проверить задержку бота")
async def ping_slash(interaction: discord.Interaction):
    await interaction.response.send_message(f"🏓 Понг! {round(bot.latency * 1000)} мс")

@bot.tree.command(name="ask", description="Спросить ИИ")
async def ask_slash(interaction: discord.Interaction, текст: str):
    await interaction.response.defer()
    hist = chat_history.get(interaction.channel_id, [])
    reply, model = get_ai_response(текст, role="default", history=hist)
    update_memory(interaction.channel_id, текст, reply)
    await interaction.followup.send(_trim(f"{reply}\n\n_Модель: {model}_"))

if __name__ == "__main__":
    bot.run(TOKEN)
