#reminder command script
#enable/disable recurring feature

import discord
from discord.ext import commands, tasks
from datetime import datetime

from database import init_db

class Reminders(commands.Cog):
  def __init__(self, bot):
    self.bot = bot
    init_db()
    self.reminder_loop.start()

  def cog_unload(self):
    self.reminder_loop.cancel()

  async def send_reminder_message(self, channel_id, user_id, message):
    channel = self.bot.get_channel(int(channel_id))

    if channel is None:
      try:
        channel = await self.bot.fetch_channel(int(channel_id))
      except Exception:
        return
    
    try:
      await channel.send(f" Reminder <@{user_id}>: {message}")
    except Exception:
      pass

@tasks.loop(seconds=30)
async def reminder_loop(self):
  #add later but check database for due reminders
  pass

@reminder_loop.before_loop
async def before_reminder_loop(self):
  await self.bot.wait_until_ready()

@commands.command(name="remindme")
async def remindme(self, ctx, *, text=None):
  await ctx.send("Reminder command setup is in progress.")

@commands.command(name="myreminders")
async def myreminders(self, ctx):
  await ctx.send("Listing reminders is not set up yet.")

@commands.command(name="deletereminder")
async def deletereminder(self, ctx, reminder_id: int = None):
  await ctx.send("Delete reminder feature is not set up yet.")

@commands.command(name="helpreminders")
async def helpreminders(self, ctx):
  await ctx.send(
    "**Reminder Commands**\n"
    "` !remindme` - create a reminder\n"
    "` !myreminders` - list your reminder\n"
    "` !deletereminder` - delete a reminder\n"
    )  
async def setup(bot):
  await bot.add_cog(Reminders(bot))
