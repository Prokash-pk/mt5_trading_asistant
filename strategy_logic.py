import logging
from datetime import datetime
import pytz
import config
import mt5_connector
import telegram_notifier

logger = logging.getLogger(__name__)

def execute_strategy():
    """The main trading logic function."""
    logger.info("="*50)
    logger.info(f"Trading logic shuru... Time: {datetime.now(pytz.timezone(config.TIMEZONE))}")
    
    if not mt5_connector.connect_and_login():
        telegram_notifier.send_message("🔴 **CRITICAL: MT5 Connection Failed!** 🔴")
        return

    try:
        friday_close, sunday_open = mt5_connector.get_market_prices()
        if friday_close is None or sunday_open is None:
            logger.warning("Price data nahi mil saka. Iss hafte trade nahi hoga.")
            return

        logger.info(f"Prices Fetched: Friday Close={friday_close:.2f}, Sunday Open={sunday_open:.2f}")

        gap_points = sunday_open - friday_close
        gap_percent = (gap_points / friday_close) * 100
        logger.info(f"Gap Analysis: Points={gap_points:.2f}, Percentage={gap_percent:.3f}%")

        if abs(gap_percent) < config.GAP_THRESHOLD_PERCENT:
            logger.info("Gap threshold not met. No trade this week.")
            no_trade_msg = telegram_notifier.format_no_trade_message(gap_percent)
            telegram_notifier.send_message(no_trade_msg)
            return

        entry_price = sunday_open
        if gap_points < 0:
            direction = "LONG"
            tp_price = entry_price - (gap_points * config.TAKE_PROFIT_PERCENT_OF_GAP)
            sl_price = entry_price * (1 - config.STOP_LOSS_PERCENT_OF_ENTRY / 100)
        else:
            direction = "SHORT"
            tp_price = entry_price - (gap_points * config.TAKE_PROFIT_PERCENT_OF_GAP)
            sl_price = entry_price * (1 + config.STOP_LOSS_PERCENT_OF_ENTRY / 100)

        logger.info(f"Trade Decided: {direction} | Entry={entry_price:.2f} | TP={tp_price:.2f} | SL={sl_price:.2f}")

        account_info = mt5_connector.mt5.account_info()
        if not account_info:
            logger.error("Account info fetch nahi kar paye.")
            return
        
        volume = mt5_connector.calculate_lot_size(account_info.balance, entry_price)
        if volume is None or volume <= 0:
            logger.error(f"Invalid volume calculate hua: {volume}. Trade nahi hoga.")
            return

        result = mt5_connector.place_order(direction, volume, sl_price, tp_price)

        if result:
            exec_time = datetime.now(pytz.timezone(config.TIMEZONE))
            trade_msg = telegram_notifier.format_trade_message(
                direction, result.price, tp_price, sl_price, exec_time
            )
            telegram_notifier.send_message(trade_msg)
        else:
            telegram_notifier.send_message(
                f"‼️ **TRADE FAILED TO EXECUTE** ‼️\n"
                f"**Symbol:** `{config.SYMBOL}`\n"
                f"**Direction:** `{direction}`\n"
                f"**Reason:** MT5 order send failed. Check logs on VPS."
            )

    except Exception as e:
        logger.critical(f"Strategy logic me unexpected error: {e}", exc_info=True)
        telegram_notifier.send_message(f"🔥 **BOT CRASHED** 🔥\n**Error:** `{e}`\nCheck logs on VPS immediately.")
    finally:
        mt5_connector.disconnect()
        logger.info("Trading logic cycle complete.")
        logger.info("="*50 + "\n")