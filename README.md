==========================================
AUTOMATED WEEKLY GAP TRADING BOT FOR MT5
==========================================


1. PROJECT OVERVIEW
--------------------
This is a fully automated, professional-grade trading bot developed in Python. The primary goal of this bot is to execute a specific "Weekend Gap" trading strategy on the US30 symbol (or any configured CFD/Forex symbol) every week without any manual intervention.

The bot is designed for long-term, stable operation on a Windows VPS. It connects directly to the MetaTrader 5 terminal, processes market data, makes trading decisions based on a predefined strategy, and sends real-time notifications to a private Telegram channel.


2. KEY FEATURES
----------------
- Fully Automated Trading: Runs automatically every week at a scheduled time.
- Specific Trading Strategy: Implements a "Weekend Gap" strategy by comparing Friday's closing price with Sunday's opening price.
- Configurable Risk Management: Take Profit is calculated as a percentage of the gap size, and Stop Loss is a fixed percentage of the entry price. All parameters are easily configurable.
- Dynamic Position Sizing: Automatically calculates the trade volume (lot size) based on the account balance and specified leverage.
- Real-time Telegram Notifications: Sends detailed alerts for executed trades, or status messages if no trade is taken.
- Robust and Stable: Built with comprehensive error handling and logging to ensure it runs silently and reliably for years.
- Headless Operation: Designed to run in the background on a server with no user interface.


3. PROJECT STRUCTURE
--------------------
The project is organized into clear and maintainable modules:

MTradingBot/
├── venv/                   # Virtual environment folder
├── config.py               # All settings, credentials, and parameters
├── main.py                 # The main entry point of the bot; contains the scheduler loop
├── strategy_logic.py       # The "brain" of the bot; contains the core trading algorithm
├── mt5_connector.py        # Handles all communication with the MetaTrader 5 terminal
├── telegram_notifier.py    # Handles sending messages to Telegram
├── requirements.txt        # A list of all required Python libraries
└── trading_bot.log         # Log file where all activities and errors are recorded


4. PREREQUISITES
-----------------
Before running the bot, ensure you have the following:

- Python 3.10 or newer installed.
- A running instance of the MetaTrader 5 Desktop Terminal on the same machine.
- An MT5 trading account (demo or live).
- A Telegram Bot Token and a private Channel ID.


5. INSTALLATION AND SETUP
-------------------------
Follow these steps to set up the project:

1. Clone/Download the Project:
   Place the project folder (`MTradingBot`) in a suitable location (e.g., C:\MTradingBot).

2. Create and Activate Virtual Environment:
   Open a terminal (PowerShell or CMD), navigate to the project folder, and run:
   
     # Create the virtual environment
     python -m venv venv

     # Activate the virtual environment
     .\venv\Scripts\Activate

3. Install Dependencies:
   With the virtual environment active, install all required libraries:
   
     pip install -r requirements.txt

4. Configure the Bot:
   Open the `config.py` file and fill in all the required details. This is the most important step.


6. CONFIGURATION (config.py)
----------------------------
This file acts as the control panel for the bot.

MT5_ACCOUNT:
  Description: Your MetaTrader 5 account number.
  Example: 12345678

MT5_PASSWORD:
  Description: Your MT5 account password.
  Example: "YourPassword"

MT5_SERVER:
  Description: The server name provided by your broker.
  Example: "YourBroker-Server"

SYMBOL:
  Description: The trading symbol the bot will monitor (e.g., US30, EURUSD).
  Example: "US30"

BROKER_TIMEZONE:
  Description: The timezone of your broker's server (e.g., "Etc/GMT+3"). Check the Journal tab in MT5 for the correct time.
  Example: "Etc/GMT+3"

GAP_THRESHOLD_PERCENT:
  Description: The minimum gap size (in %) required to place a trade.
  Example: 0.2

TAKE_PROFIT_PERCENT_OF_GAP:
  Description: The Take Profit as a fraction of the gap size (0.75 = 75%).
  Example: 0.75

STOP_LOSS_PERCENT_OF_ENTRY:
  Description: The Stop Loss as a percentage of the entry price.
  Example: 3.0

LEVERAGE:
  Description: The account leverage to use for position sizing.
  Example: 5

TRADING_DAY:
  Description: The day to run the strategy.
  Example: "sunday"

TRADING_TIME:
  Description: The time to run the strategy (24-hour format, Stockholm time).
  Example: "22:15"

TIMEZONE:
  Description: The timezone for the scheduler.
  Example: "Europe/Stockholm"

TELEGRAM_BOT_TOKEN:
  Description: The API token for your Telegram bot from BotFather.
  Example: "Your_Token_Here"

TELEGRAM_CHAT_ID:
  Description: The ID of the private channel where notifications will be sent (usually starts with -100).
  Example: "-100123456789"

MAGIC_NUMBER:
  Description: A unique number to identify trades placed by this bot.
  Example: 234001


7. RUNNING THE BOT
------------------
1. Start MetaTrader 5:
   Ensure your MT5 terminal is running and you are logged into your account.

2. Enable Algorithmic Trading:
   In the MT5 terminal, click the "Algo Trading" button in the toolbar so that it turns GREEN.

3. Run the Bot:
   - For Live/Production Mode:
     Open a terminal in the project directory, activate the virtual environment, and run:
     
       python main.py
       
     The bot will start and wait for the scheduled time (e.g., Sunday at 22:15).

   - For Immediate Testing:
     1. Open main.py.
     2. Uncomment the lines in the "IMMEDIATE TESTING" section.
     3. Run `python main.py`. The bot will execute the strategy logic once and then stop.


8. DEPLOYMENT ON A WINDOWS VPS
------------------------------
To ensure the bot runs 24/7 and restarts automatically, use the Windows Task Scheduler.

1. Open Task Scheduler.
2. Click Create Task... (not Create Basic Task).
3. General Tab:
   - Name: WeeklyTradingBot
   - Select "Run whether user is logged on or not".
   - Check "Run with highest privileges".
4. Triggers Tab:
   - Click New... and set "Begin the task:" to "At startup".
5. Actions Tab:
   - Click New....
   - Action: Start a program
   - Program/script: Provide the full path to your virtual environment's Python executable (e.g., C:\MTradingBot\venv\Scripts\python.exe).
   - Add arguments (optional): main.py
   - Start in (optional): Provide the full path to your project folder (e.g., C:\MTradingBot).
6. Settings Tab:
   - Uncheck "Stop the task if it runs longer than:".
   - Configure "If the task fails, restart every:" to 1 minute.
7. Click OK and enter your Windows user password when prompted.


9. LOGGING
----------
All bot activities, decisions, trades, and errors are logged in the `trading_bot.log` file in the main project directory. Check this file to debug any issues.
