import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Bot token from environment variable or config
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')

# Command handlers
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the /start command is issued."""
    user = update.effective_user
    await update.message.reply_text(
        f"Hello {user.first_name}! 👋\n\n"
        "I'm your Telegram Bot. Here's what I can do:\n"
        "/start - Start the bot\n"
        "/help - Get help information\n\n"
        "Just send me any message and I'll echo it back!"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the /help command is issued."""
    help_text = """
🤖 *Available Commands:*

/start - Start the bot and see welcome message
/help - Show this help message

💬 *Echo Feature:*
Just send any text message and I'll echo it back!

📝 *Notes:*
- Replace YOUR_BOT_TOKEN_HERE with your actual bot token
- Get a token from @BotFather on Telegram
"""
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def echo_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Echo the user message."""
    user_message = update.message.text
    await update.message.reply_text(f"📨 You said: {user_message}")

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors."""
    print(f"Error occurred: {context.error}")

def main():
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(TOKEN).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_message))

    # Add error handler
    application.add_error_handler(error_handler)

    # Run the bot until you press Ctrl-C
    print("Bot is running...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()