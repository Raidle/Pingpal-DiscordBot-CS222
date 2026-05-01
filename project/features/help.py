import discord
from discord.ext import commands
from discord import app_commands


class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="help", description="Show all available commands and input formats")
    async def help(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="📋 PingPal — Commands & Input Formats",
            color=discord.Color.blurple()
        )

        embed.add_field(
            name="⏰ One-Time Reminders",
            value=(
                "`/remindme in 10 minutes do laundry`\n"
                "`/remindme in 2 hours start homework`\n"
                "`/remindme tomorrow at 2:30pm call mom`\n"
                "`/remindme next friday at 9:00am standup`\n"
                "`/remindme 5/15 at 3:00pm dentist appointment`\n"
                "\n"
                "`/myreminders` — list your pending reminders\n"
                "`/deletereminder <id>` — delete a reminder by ID"
            ),
            inline=False
        )

        embed.set_footer(text="All responses are private — only you can see them.")

        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot):
    await bot.add_cog(Help(bot))
