import discord
from discord.ext import commands

# ВСТАВЬ СВОЙ ТОКЕН DISCORD ВНУТРЬ КАВЫЧЕК:
TOKEN = 'ВСТАВЬ_СВОЙ_ТОКЕН_СЮДА'

intents = discord.Intents.default()
intents.typing = False
intents.presences = False
intents.message_content = True # Обязательно для работы команд

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'✅ {bot.user} подключился к Discord!')
    await bot.change_presence(activity=discord.Game(name="!привет"))

@bot.command(name='привет')
async def hello(ctx):
    await ctx.send(f'Привет, {ctx.author.mention}! Я бот, которого написал MaksimusAI.')

@bot.command(name='инфо')
async def info(ctx):
    embed = discord.Embed(title="Информация о сервере", color=0x00ff00)
    embed.add_field(name="Название сервера", value=ctx.guild.name, inline=False)
    embed.add_field(name="Количество участников", value=ctx.guild.member_count, inline=False)
    await ctx.send(embed=embed)

if __name__ == "__main__":
    bot.run(TOKEN)
