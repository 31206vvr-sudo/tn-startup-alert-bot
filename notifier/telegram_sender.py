import requests
from typing import Optional
from urllib.parse import quote

from utils.logger import logger


class TelegramSender:
    """Telegram bot message sender."""
    
    def __init__(self, bot_token: str, chat_id: str):
        """
        Initialize Telegram sender.
        
        Args:
            bot_token: Telegram bot token
            chat_id: Telegram chat ID
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(
        self,
        text: str,
        parse_mode: str = "Markdown",
        disable_web_page_preview: bool = False
    ) -> bool:
        """
        Send message to Telegram chat.
        
        Args:
            text: Message text
            parse_mode: Parse mode (Markdown, HTML, etc.)
            disable_web_page_preview: Disable link previews
        
        Returns:
            True if sent successfully, False otherwise
        """
        url = f"{self.base_url}/sendMessage"
        payload = {
            'chat_id': self.chat_id,
            'text': text,
            'parse_mode': parse_mode,
            'disable_web_page_preview': disable_web_page_preview
        }
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if result.get('ok'):
                logger.info(f"Telegram message sent successfully")
                return True
            else:
                logger.error(f"Telegram API error: {result.get('description')}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send Telegram message: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending Telegram message: {str(e)}")
            return False
    
    def send_event_notification(self, event: dict) -> bool:
        """
        Send formatted event notification.
        
        Args:
            event: Event dictionary with keys:
                - title
                - website
                - url
                - published_date (optional)
                - category (optional)
        
        Returns:
            True if sent successfully, False otherwise
        """
        # Build message
        message_parts = ["🚀 **New Startup Opportunity**\n"]
        
        # Website
        message_parts.append(f"🏢 **Website:**\n{event.get('website', 'N/A')}\n")
        
        # Event title
        message_parts.append(f"📢 **Event:**\n{event.get('title', 'N/A')}\n")
        
        # Date
        if event.get('published_date'):
            date_str = event['published_date']
            if hasattr(date_str, 'strftime'):
                date_str = date_str.strftime('%d %B %Y')
            message_parts.append(f"📅 **Date:**\n{date_str}\n")
        
        # Location
        if event.get('location'):
            message_parts.append(f"📍 **Location:**\n{event['location']}\n")
        
        # Category
        if event.get('category'):
            message_parts.append(f"🏷️ **Category:**\n{event['category']}\n")
        
        # Description (truncated)
        if event.get('description'):
            desc = event['description'][:300]
            if len(event['description']) > 300:
                desc += "..."
            message_parts.append(f"📝 **Description:**\n{desc}\n")
        
        # Link
        message_parts.append(f"🔗 **Apply Here:**\n{event.get('url', 'N/A')}\n")
        
        # Separator
        message_parts.append("━━━━━━━━━━━━━━━━━━\n")
        
        # Hashtags
        hashtags = []
        if event.get('category'):
            hashtags.append(f"#{event['category'].replace(' ', '').replace('-', '')}")
        hashtags.append(f"#{event.get('website', 'Event').replace(' ', '')}")
        
        message_parts.append(" ".join(hashtags))
        
        # Join all parts
        message = "\n".join(message_parts)
        
        return self.send_message(message)
    
    def send_startup_message(self, text: str) -> bool:
        """
        Send a simple text message.
        
        Args:
            text: Message text
        
        Returns:
            True if sent successfully, False otherwise
        """
        return self.send_message(text)
    
    def test_connection(self) -> bool:
        """
        Test bot connection by calling getMe.
        
        Returns:
            True if connection successful, False otherwise
        """
        url = f"{self.base_url}/getMe"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get('ok'):
                bot_info = result.get('result', {})
                logger.info(f"Bot connection test successful: @{bot_info.get('username')}")
                return True
            else:
                logger.error("Bot connection test failed")
                return False
                
        except Exception as e:
            logger.error(f"Bot connection test error: {str(e)}")
            return False