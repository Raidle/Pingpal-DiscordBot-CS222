from datetime import datetime

import discord
from discord.ext import commands, tasks
from discord import app_commands

from database import (
    init_db,
    add_reminder,
    get_due_reminders,
    get_user_reminders,
    mark_reminder_sent,
    delete_reminder,
)
from utilities.parser import parse_reminder
from utilities.helpers import format_datetime, chunk_lines

class Reminders(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        init_db()
        self.reminder_loop.start()

    def cog_unload(self):
        self.reminder_loop.cancel()

    # Background loop 

    @tasks.loop(seconds=5)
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

    # Helper 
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

    # Slash commands

    @app_commands.command(name="remindme", description="Set a reminder")
    @app_commands.describe(text="When and what to remind you about. E.g. 'in 10 minutes do laundry'")
    async def remindme(self, interaction: discord.Interaction, text: str):
        remind_at, message = parse_reminder(text)

        if remind_at is None or not message:
            await interaction.response.send_message(
                "Couldn't understand that format. Try:\n"
                "`/remindme in 10 minutes do laundry`\n"
                "`/remindme in 2 hours start homework`\n"
                "`/remindme tomorrow at 14:30 join meeting`\n"
                "`/remindme next friday at 9:00am standup`",
                ephemeral=True
            )
            return

        if remind_at <= datetime.now():
            await interaction.response.send_message(
                "That time has already passed.",
                ephemeral=True
            )
            return

        reminder_id = add_reminder(
            interaction.user.id,
            interaction.channel_id,
            message,
            remind_at.isoformat(),
        )

        await interaction.response.send_message(
            f"Saved reminder **#{reminder_id}** for {format_datetime(remind_at)}: {message}",
            ephemeral=True
        )

    @app_commands.command(name="myreminders", description="List your active reminders")
    async def myreminders(self, interaction: discord.Interaction):
        reminders = get_user_reminders(interaction.user.id)

        if not reminders:
            await interaction.response.send_message(
                "You have no active reminders.",
                ephemeral=True
            )
            return

        lines = ["**Your active reminders:**"]
        for r in reminders:
            remind_time = datetime.fromisoformat(r["remind_at"])
            lines.append(f"**#{r['id']}** | {format_datetime(remind_time)} | {r['message']}")

        # Send first chunk as the required initial response
        chunks = chunk_lines(lines)
        await interaction.response.send_message(chunks[0], ephemeral=True)

        # Send any overflow chunks as followups
        for chunk in chunks[1:]:
            await interaction.followup.send(chunk, ephemeral=True)

    @app_commands.command(name="deletereminder", description="Delete a reminder by its ID")
    @app_commands.describe(reminder_id="The ID of the reminder to delete (from /myreminders)")
    async def deletereminder(self, interaction: discord.Interaction, reminder_id: int):
        deleted = delete_reminder(reminder_id, interaction.user.id)

        if deleted:
            await interaction.response.send_message(
                f"Deleted reminder **#{reminder_id}**.",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                f"Reminder #{reminder_id} not found (or it belongs to someone else).",
                ephemeral=True
            )

    @app_commands.command(name="helpreminders", description="Show all reminder commands")
    async def helpreminders(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            "**Reminder Commands**\n"
            "`/remindme <text>` — create a reminder\n"
            "`/myreminders` — list your pending reminders\n"
            "`/deletereminder <id>` — delete a reminder by ID\n",
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Reminders(bot))