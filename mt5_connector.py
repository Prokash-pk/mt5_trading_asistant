import logging
import MetaTrader5 as mt5
from datetime import datetime, timedelta
import pytz
import config

logger = logging.getLogger(__name__)

def connect_and_login():
    """Establishes connection to MT5 terminal and logs in."""
    if not mt5.initialize():
        logger.error(f"MT5 initialize failed, error code: {mt5.last_error()}")
        return False
    
    authorized = mt5.login(config.MT5_ACCOUNT, password=config.MT5_PASSWORD, server=config.MT5_SERVER)
    if not authorized:
        logger.error(f"MT5 login failed for account {config.MT5_ACCOUNT}, error code: {mt5.last_error()}")
        mt5.shutdown()
        return False
        
    logger.info(f"MT5 connected and logged in to account {config.MT5_ACCOUNT}.")
    return True

def disconnect():
    """Shuts down the connection to MT5."""
    mt5.shutdown()
    logger.info("MT5 connection closed.")

def get_market_prices():
    """
    Fetches Friday's close price and Sunday's current price using a more robust method.
    """
    try:
        symbol_info = mt5.symbol_info(config.SYMBOL)
        if not symbol_info:
            logger.error(f"Symbol {config.SYMBOL} not found.")
            return None, None

        if not mt5.symbol_select(config.SYMBOL, True):
            logger.error(f"Could not select symbol {config.SYMBOL}.")
            return None, None

        broker_tz = pytz.timezone(config.BROKER_TIMEZONE)
        logger.info(f"Using configured broker timezone: {config.BROKER_TIMEZONE}")

        today = datetime.now(broker_tz)
        last_friday = today
        while last_friday.weekday() != 4:
            last_friday -= timedelta(days=1)
        
        friday_start_time = last_friday.replace(hour=0, minute=0, second=0, microsecond=0)
        friday_end_time = last_friday.replace(hour=23, minute=59, second=59, microsecond=0)

        rates = mt5.copy_rates_range(config.SYMBOL, mt5.TIMEFRAME_M1, friday_start_time, friday_end_time)

        if rates is None or len(rates) == 0:
            logger.error(f"Friday ({friday_start_time.date()}) ka koi price data nahi mila.")
            return None, None

        friday_close_price = rates[-1]['close']
        friday_close_time = datetime.fromtimestamp(rates[-1]['time'], tz=broker_tz)
        logger.info(f"Found last Friday's close price: {friday_close_price} at {friday_close_time}")

        tick = mt5.symbol_info_tick(config.SYMBOL)
        if not tick:
            logger.error(f"Could not fetch current tick for {config.SYMBOL}.")
            return None, None
        
        sunday_open_price = (tick.bid + tick.ask) / 2
        return friday_close_price, sunday_open_price

    except Exception as e:
        logger.error(f"Price fetching me error aaya: {e}", exc_info=True)
        return None, None

def calculate_lot_size(balance, entry_price):
    """Calculates trade volume based on balance, leverage, and symbol specs."""
    symbol_info = mt5.symbol_info(config.SYMBOL)
    if not symbol_info:
        logger.error("Volume calculate karne ke liye symbol info nahi mila.")
        return None

    contract_size = symbol_info.contract_size
    volume_step = symbol_info.volume_step
    min_volume = symbol_info.volume_min
    max_volume = symbol_info.volume_max

    position_size = balance * config.LEVERAGE
    
    volume = position_size / (contract_size * entry_price)
    
    if volume < min_volume:
        logger.warning(f"Calculated volume {volume} is less than min volume {min_volume}. Using min_volume.")
        return min_volume
    if volume > max_volume:
        logger.warning(f"Calculated volume {volume} is more than max volume {max_volume}. Using max_volume.")
        return max_volume

    volume = round(volume / volume_step) * volume_step
    logger.info(f"Account Balance: {balance:.2f}, Entry: {entry_price:.2f}, Calculated Volume: {volume:.2f}")
    return volume

def place_order(direction, volume, sl_price, tp_price):
    """Places the trade order on MT5."""
    symbol = config.SYMBOL
    tick = mt5.symbol_info_tick(symbol)
    if not tick:
        logger.error("Order place karne ke liye current price nahi mila.")
        return None

    order_type = mt5.ORDER_TYPE_BUY if direction == "LONG" else mt5.ORDER_TYPE_SELL
    price = tick.ask if direction == "LONG" else tick.bid

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type,
        "price": price,
        "sl": float(sl_price),
        "tp": float(tp_price),
        "deviation": 20,
        "magic": config.MAGIC_NUMBER,
        "comment": "Weekly Gap Bot",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_FOK,
    }

    result = mt5.order_send(request)
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        logger.error(f"Order FAILED. Retcode: {result.retcode} - Comment: {result.comment}")
        return None
    
    logger.info(f"Order successful. Position #{result.order} opened.")
    return result