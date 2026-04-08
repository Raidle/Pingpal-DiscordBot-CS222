import discord
from discord.ext import commands
import os
import asyncio
from dotenv import load_dotenv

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
    "features.recurring",
    "features.tasks"
]

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    
    # Load all cogs (feature files)
    for cog in COGS:
        try:
            await bot.load_extension(cog)
            print(f"  ✓ Loaded {cog}")
        except Exception as e:
            print(f"  ✗ Failed to load {cog}: {e}")
    
    # Sync slash commands with Discord — do this once on startup
    synced = await bot.tree.sync()
    print(f"Synced {len(synced)} slash commands")
    
# bot.run(os.getenv("DISCORD_TOKEN"))
bot.close()
