import schedule
import time
import logging
import sys
from strategy_logic import execute_strategy
import config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("trading_bot.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def scheduled_job():
    logger.info("Scheduler triggered. Running the trading strategy.")
    execute_strategy()

def main():
    logger.info(">>> Automated Trading Bot Started <<<")
    logger.info(f"Strategy scheduled for every {config.TRADING_DAY} at {config.TRADING_TIME} ({config.TIMEZONE})")

    schedule_job = getattr(schedule.every(), config.TRADING_DAY)
    schedule_job.at(config.TRADING_TIME, config.TIMEZONE).do(scheduled_job)
    
    # ---- For testing purposes, you can run it once immediately ----
    # logger.info("Running once for an initial test...")
    # scheduled_job()

    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Bot stopped manually by user.")
    except Exception as e:
        logger.critical(f"FATAL ERROR in main loop: {e}", exc_info=True)