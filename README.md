# Telegram Bot

A Python-based Telegram bot with event notification capabilities, built using python-telegram-bot library (v20.x).

## Features

- **Event Notifications**: Scheduled scraping and event monitoring with database storage
- **Multiple Commands**: Start, help, and configuration commands
- **Echo Functionality**: Echoes user messages as a basic interactive feature
- **Configurable**: Easy configuration via environment variables
- **Database-backed**: Persistent storage of events using SQLite
- **Scheduled Tasks**: Automatic periodic checks and notifications

## Prerequisites

- Python 3.8+
- Telegram Bot Token (from @BotFather)
- Target Chat ID for notifications

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd Telegram Bot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure the bot:
```bash
cp .env.example .env
```

4. Edit `.env` with your values:
   - Get bot token from [@BotFather](https://t.me/BotFather) on Telegram
   - Find your chat ID (can use @userinfobot)

## Configuration

Edit the `.env` file with your settings:

```env
# Required
BOT_TOKEN=your_bot_token_here
CHAT_ID=your_chat_id_here

# Optional
CHECK_INTERVAL=15
DATABASE_PATH=data/events.db
USER_AGENT=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36
LOG_LEVEL=INFO
LOG_FILE=logs/bot.log
```

### Environment Variables

- **BOT_TOKEN** (required): Telegram bot token from @BotFather
- **CHAT_ID** (required): Telegram chat ID to send notifications to
- **CHECK_INTERVAL** (optional): Minutes between checks (default: 15)
- **DATABASE_PATH** (optional): SQLite database path (default: data/events.db)
- **USER_AGENT** (optional): User agent for web scraping
- **LOG_LEVEL** (optional): Logging level (DEBUG, INFO, WARNING, ERROR)
- **LOG_FILE** (optional): Log file path (default: logs/bot.log)

## Usage

### Running the Bot

```bash
python bot.py
```

Or with explicit token:
```bash
python bot.py
```

The bot will start polling for updates and begin scheduled checks.

### Available Commands

- `/start` - Start the bot and see welcome message
- `/help` - Show help information and available commands
- Any text message - Echoed back by the bot

## Project Structure

```
Telegram Bot/
├── bot.py            # Main bot script
├── requirements.txt   # Python dependencies
├── .env.example      # Example environment configuration
├── .env              # Your local configuration (gitignored)
├── README.md         # This file
├── data/             # Database directory
│   └── events.db     # SQLite database (created automatically)
└── logs/             # Log directory
    └── bot.log       # Bot logs (created automatically)
```

## Development

### Dependencies

- `python-telegram-bot==20.7` - Telegram Bot API wrapper
- `python-dotenv==1.0.0` - Environment variable management

### Extending the Bot

The `bot.py` file contains handler functions that can be customized:

- `start_command()` - Handles /start command
- `help_command()` - Handles /help command
- `echo_message()` - Handles regular text messages
- `error_handler()` - Handles errors

## Troubleshooting

### Bot not responding
- Ensure your bot token is correct
- Check that you started the bot with `/start`
- Verify your internet connection

### Database errors
- Ensure the `data/` directory exists or is created automatically
- Check file permissions for database path

### Permission errors
- Ensure write permissions for the log file directory
- Check that the bot can create the database

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.