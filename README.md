# Team-26.031 - PingPal

PingPal is a Discord bot that lets you set reminders without leaving Discord. The idea came from wanting something lightweight; most of us already have Discord open, so why open another app just to set a reminder? You type a command, the bot saves it, and it pings you when the time comes.

## Features
- ⏰ One-time reminders with natural language input — `in 10 minutes`, `tomorrow at 3pm`, `next friday at 9am`
- 🗓️ Date-based reminders — `5/15 at 2:00pm dentist`
- 📋 `/help` to see everything the bot can do

## Technical Architecture

Built with Python and `discord.py`. Each file has one job, and they communicate in a pretty simple chain.

- **`bot.py`** — starts everything. Loads the Cog files, initializes the database, and syncs slash commands with Discord when the bot comes online.

- **`database.py`** — all the SQLite stuff lives here. Functions like `add_reminder`, `get_due_reminders`, and `mark_reminder_sent`—nothing Discord-specific, just data in and data out.

- **`features/reminders.py`** — the main Cog. Handles the slash commands (`/remindme`, `/myreminders`, `/deletereminder`) and runs a background loop every 5 seconds that checks the database for reminders that are due and sends them to the right channel.

- **`utilities/parser.py`** — takes whatever the user typed and tries to pull a datetime and a message out of it. Handles relative time (`in X minutes`), absolute time (`at 3:00pm`), named days (`next friday`), tomorrow, and standard date formats.

- **`utilities/helpers.py`** — small utility functions used by reminders.py. `format_datetime()` turns a datetime into something readable, and `chunk_lines()` splits long lists into chunks under Discord's 2000-character message limit.

## Installation

1. Clone the repo
```bash
   git clone https://github.com/SP26-UIUC-CS222/Team-26.031
   cd Team-26.031
```
2. Set up a virtual environment
```bash
   python -m venv bot-env
   source bot-env/bin/activate      # Windows: bot-env\Scripts\activate
   pip install -r requirements.txt
```
3. Create a Discord bot and get your token
   - Go to https://discord.com/developers/applications
   - Click **New Application**, give it a name (e.g. PingPal)
   - Go to the **Bot** tab on the left sidebar
   - Click **Reset Token** and copy the token — you won't see it again
   - On the same page, scroll down to **Privileged Gateway Intents** and enable:
     - **Server Members Intent**
     - **Message Content Intent**
   - Click **Save Changes**

4. Invite the bot to your Discord server
   - Go to the **OAuth2** tab → **URL Generator**
   - Under **Scopes**, check `bot` and `applications.commands`
   - Under **Bot Permissions**, check `Send Messages`, `Read Message History`, and `Use Slash Commands`
   - Copy the generated URL at the bottom and open it in your browser
   - Select your server and click **Authorize**
  
5. Create a `.env` file in the project root
```bash
  DISCORD_TOKEN=your_token_here
```   
   
6. Make sure these two empty files exist (Python needs them to treat the
   folders as packages):
```bash
  features/init.py
  utilities/init.py
```
   
7. Run it
```bash
   python bot.py
```

8. When it starts, you should see:
```bash
  We have logged in as PingPal#XXXX
  ✓ Loaded features.reminders
  Synced 5 slash commands
```

## Commands

| Command | Description |
|---|---|
| `/help` | Show all available commands |
| `/remindme <text>` | Set a reminder — just describe when and what |
| `/myreminders` | List your pending reminders |
| `/allreminders` | List every reminder you've ever set |
| `/deletereminder <id>` | Cancel a reminder by its ID |

## Team

| Name | Role |
|---|---|
| Eldiar | `bot.py`, `help.py` — bot setup, Cog loading, project integration |
| Dawn | `features/reminders.py` — slash commands and the background scheduling loop |
| Rama | `database.py` — SQLite schema and all the read/write functions |
| Will | `utilities/parser.py` — natural language time parsing |
