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


class Reminders(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.reminder_loop.start()   # starts the background loop

    def cog_unload(self):
        self.reminder_loop.cancel()

    # ── Background loop ───────────────────────────────────────────────────────

    @tasks.loop(seconds=30)
    async def reminder_loop(self):
        now = datetime.now().isoformat()
        due = get_due_reminders(now)           # calls database.py directly

        for reminder in due:
            await self.send_reminder_message(
                reminder["channel_id"],
                reminder["user_id"],
                reminder["message"],
            )
            mark_reminder_sent(reminder["id"]) # calls database.py directly

    @reminder_loop.before_loop
    async def before_reminder_loop(self):
        await self.bot.wait_until_ready()

    # ── Helper ────────────────────────────────────────────────────────────────

    async def send_reminder_message(self, channel_id, user_id, message):
        channel = self.bot.get_channel(int(channel_id))

        if channel is None:
            try:
                channel = await self.bot.fetch_channel(int(channel_id))
            except Exception:
                return

        try:
            await channel.send(f"Reminder <@{user_id}>: {message}")
        except Exception:
            pass

    # ── Commands ──────────────────────────────────────────────────────────────

    @commands.command(name="remindme")
    async def remindme(self, ctx, *, text=None):
        if not text:
            await ctx.send(
                "Use one of these formats:\n"
                "`!remindme in 10 minutes do laundry`\n"
                "`!remindme in 2 hours start homework`\n"
            )
            return

        remind_at, message = parse_reminder(text)   # uses parser.py

        if remind_at is None or not message:
            await ctx.send("Couldn't understand that time format. Try: `!remindme in 30 minutes call mom`")
            return

        if remind_at <= datetime.now():
            await ctx.send("That time has already passed.")
            return

        reminder_id = add_reminder(             # calls database.py directly
            ctx.author.id,
            ctx.channel.id,
            message,
            remind_at.isoformat(),              # database stores strings
        )
        pretty_time = remind_at.strftime("%Y-%m-%d %H:%M")
        await ctx.send(f"Saved reminder #{reminder_id} for **{pretty_time}**: {message}")

    @commands.command(name="myreminders")
    async def myreminders(self, ctx):
        reminders = get_user_reminders(ctx.author.id)

        if not reminders:
            await ctx.send("You have no pending reminders.")
            return

        lines = []
        for r in reminders:
            # remind_at is stored as an ISO string — parse it back for display
            dt = datetime.fromisoformat(r["remind_at"])
            lines.append(f"**#{r['id']}** — {dt.strftime('%Y-%m-%d %H:%M')} — {r['message']}")

        await ctx.send("Your pending reminders:\n" + "\n".join(lines))

    @commands.command(name="deletereminder")
    async def deletereminder(self, ctx, reminder_id: int = None):
        if reminder_id is None:
            await ctx.send("Please provide a reminder ID. Example: `!deletereminder 3`")
            return

        deleted = delete_reminder(reminder_id, ctx.author.id)

        if deleted:
            await ctx.send(f"Deleted reminder #{reminder_id}.")
        else:
            await ctx.send(f"Reminder #{reminder_id} not found (or it belongs to someone else).")

    @commands.command(name="helpreminders")
    async def helpreminders(self, ctx):
        await ctx.send(
            "**Reminder Commands**\n"
            "`!remindme <time> <message>` — create a reminder\n"
            "`!myreminders` — list your pending reminders\n"
            "`!deletereminder <id>` — delete a reminder by ID\n"
        )


async def setup(bot):
    await bot.add_cog(Reminders(bot))