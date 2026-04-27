import discord
from discord.ext import commands
import os
import asyncio
from dotenv import load_dotenv
from database import init_db

# .env
load_dotenv()
token = os.getenv("DISCORD_TOKEN")

# 3378790911174720 -> intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

COGS = [
    "features.reminders",
    # "features.recurring",
    # "features.tasks",
    # "features.pomodoro",
]

@bot.event
async def on_ready():
    print(f'We have logged in as {bot.user}')
    
    init_db() 

    for cog in COGS:
        try:
            await bot.load_extension(cog)
            print(f"  ✓ Loaded {cog}")
        except Exception as e:
            print(f"  ✗ Failed: {cog} — {e}")

    
    # Syncs slash commands with Discord
    synced = await bot.tree.sync()
    print(f"Synced {len(synced)} slash commands")


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("Unknown command!")



bot.run(token)
# close = bot.close()
