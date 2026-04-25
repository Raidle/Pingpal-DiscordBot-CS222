#reminder command script
#enable/disable recurring feature

import re
import sqlite3
from datetime import datetime, timedelta

import discord
from discord.ext import commands, tasks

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
  due_reminders = self.get_due_reminders()

  for reminder in due_reminders:
    await self.send_reminder_message(
      reminder["channel_id"],
      reminder["user_id"],
      reminder["message"],
    )
    self.mark_reminder_sent(reminder["id"])
  pass

@reminder_loop.before_loop
async def before_reminder_loop(self):
  await self.bot.wait_until_ready()

@commands.command(name="remindme")
async def remindme(self, ctx, *, text=None):
  remind_at, message = self.parse_reminder_input(text)
  if remind_at is None or not message:
    await ctx.send(
      "Use one of these formats:\n"
      "`!remindme in 10 minutes do laundry`\n"
      "`!remindme in 2 hours start homework`\n"
      "`!remindme tomorrow 14:30 join meeting`\n"
      "`!remindme at 2026-04-20 18:00 call mom`"
            )
    return
    
  if remind_at <= datetime.now():
    await ctx.send("That time has passed.")
    return
  reminder_id = self.save_reminder(ctx.author.id, ctx.channel.id, message, remind_at)
  pretty_time = remind_at.strftime("%Y-%m-%d %H:%M")
  await ctx.send(f"Saved reminder #{reminder_id} for {pretty_time}: {message}")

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
