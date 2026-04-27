#reminder command script
#enable/disable recurring feature

from datetime import datetime

import discord
from discord.ext import commands, tasks
from datetime import datetime

# Import all the database functions we actually need
from database import (
    add_reminder,
    get_due_reminders,
    get_user_reminders,
    mark_reminder_sent,
    delete_reminder
)
from utilities.parser import parse_reminder

from database import (init_db, add_reminder, get_due_reminders, get_user_reminders, mark_reminder_sent, delete_reminder,)

from helpers import format_datetime, chunk_lines
from parser import parse_reminder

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
    current_time = datetime.now().isoformat()
    due_reminders = get_due_reminders(current_time)

    for reminder in due_reminders:
      await self.send_reminder_message(
        reminder["channel_id"],
        reminder["user_id"],
        reminder["message"],
      )
      mark_reminder_sent(reminder["id"])

  @reminder_loop.before_loop
  async def before_reminder_loop(self):
    await self.bot.wait_until_ready()

  @commands.command(name="remindme")
  async def remindme(self, ctx, *, text=None):
    remind_at, message = parse_reminder(text)
    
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
      
    reminder_id = add_reminder(
      ctx.author.id,
      ctx.channel.id,
      message,
      remind_at.isoformat()
    )

    await ctx.send(
      f"Saved reminder #{reminder_id} for {format_datetime(remind_at)}: {message}"
    )

  @commands.command(name="myreminders")
  async def myreminders(self, ctx):
    reminders = get_user_reminders(ctx.author.id)
    
    if not reminders:
      await ctx.send("You have no active reminders.")
      return
      
    lines = ["**Your active reminders:**"]
    for reminder in reminders:
      remind_time = datetime.fromisoformat(reminder["remind_at"])
      lines.append(
        f"#{reminder['id']} | {format_datetime(remind_time)} | {reminder['message']}"
      )
    for chunk in chunk_lines(lines):
      await ctx.send(chunk)
  
  @commands.command(name="deletereminder")
  async def deletereminder(self, ctx, reminder_id: int = None):
    if reminder_id is None:
      await ctx.send("Use: `!deletereminder 3`")
      return
      
    deleted = delete_reminder(reminder_id, ctx.author.id)
    
    if deleted:
      await ctx.send(f"Deleted reminder #{reminder_id}.")
    else:
      await ctx.send("No reminder.")
      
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