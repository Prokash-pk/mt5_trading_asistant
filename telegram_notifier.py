import logging
import telegram
import asyncio
import config

logger = logging.getLogger(__name__)

async def send_message_async(text):
    """Asynchronously sends a message to the pre-configured Telegram chat."""
    try:
        bot = telegram.Bot(token=config.TELEGRAM_BOT_TOKEN)
        await bot.send_message(
            chat_id=config.TELEGRAM_CHAT_ID,
            text=text,
            parse_mode='Markdown'
        )
        logger.info("Telegram notification safalta se bheja gaya.")
    except Exception as e:
        logger.error(f"Telegram message bhejte waqt error: {e}")

def send_message(text):
    """Wrapper function to run the async send_message in a sync context."""
    try:
        asyncio.run(send_message_async(text))
    except RuntimeError:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(send_message_async(text))

def format_trade_message(direction, entry_price, tp_price, sl_price, exec_time):
    """Formats the success trade message."""

    return (
        f"🚀 **Naya Trade Execute Hua** 🚀\n\n"
        f"🔹 **Symbol:** `{config.SYMBOL}`\n"
        f"📈 **Direction:** `{direction}`\n"
        f"🎯 **Entry Price:** `{entry_price:.2f}`\n"
        f"✅ **Take Profit:** `{tp_price:.2f}`\n"
        f"❌ **Stop Loss:** `{sl_price:.2f}`\n"
        f"🕒 **Time (Stockholm):** `{exec_time.strftime('%Y-%m-%d %H:%M:%S')}`"
    )

def format_no_trade_message(gap_percent):
    """Formats the no-trade message."""

    return (
        f"ℹ️ **Iss Hafte Koi Trade Nahi** ℹ️\n\n"
        f"🔹 **Symbol:** `{config.SYMBOL}`\n"
        f"📉 **Market Gap:** `{gap_percent:.3f}%`\n"
        f"**Karan:** Gap, zaroori threshold `{config.GAP_THRESHOLD_PERCENT}%` se kam tha."
    )