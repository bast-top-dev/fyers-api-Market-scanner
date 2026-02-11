# Fyers API v3 Market Scanner Configuration

# ==================== API CREDENTIALS ====================
FYERS_APP_ID = "YOUR_APP_ID_HERE"  # Your Fyers App ID
FYERS_ACCESS_TOKEN = "YOUR_ACCESS_TOKEN_HERE"  # Your Fyers Access Token

# ==================== SCANNING PARAMETERS ====================
# Minimum candle value threshold (in Crores)
MIN_CANDLE_VALUE_CRORES = 10.0  # ₹10 Crore

# Volume multiplier threshold (current volume vs SMA)
VOLUME_MULTIPLIER = 10.0  # 10x the SMA

# Minimum price change percentage for momentum
MIN_PRICE_CHANGE_PERCENT = 0.3  # 0.3%

# SMA calculation period (number of candles)
SMA_LENGTH = 2000  # 2000 candles

# ==================== SCANNING BEHAVIOR ====================
# Refresh interval for current forming candle (in seconds)
SCAN_REFRESH_INTERVAL = 20  # 20 seconds

# Time to calculate morning SMA baseline
MORNING_SMA_TIME = "09:15"  # HH:MM format (24-hour)

# ==================== MARKET CONFIGURATION ====================
# Exchange and segment
EXCHANGE = "NSE"
SEGMENT = "CM"  # Capital Market (Equity)

# Minimum daily volume to consider a stock as "liquid"
MIN_DAILY_VOLUME_FILTER = 100000  # Stocks with avg volume > 100K

# ==================== DISPLAY SETTINGS ====================
# Maximum number of rows to display in the live dashboard
MAX_DISPLAY_ROWS = 50

# Enable audio alert when new stock is detected
ENABLE_AUDIO_ALERT = False

# Dashboard refresh rate (in seconds)
DASHBOARD_REFRESH_RATE = 1

# ==================== TECHNICAL SETTINGS ====================
# Websocket reconnection settings
WS_RECONNECT_DELAY = 5  # seconds
WS_MAX_RECONNECT_ATTEMPTS = 10

# Historical data fetch batch size
HISTORICAL_BATCH_SIZE = 50  # Fetch history for N symbols at a time

# Data resolution
DATA_RESOLUTION = "1"  # 1-minute candles

# ==================== CHARTING ====================
# Fyers TradingView chart URL template
CHART_URL_TEMPLATE = "https://trades.fyers.in/chart?symbol={symbol}&interval=1"

# Browser to use for opening charts (None = default browser)
BROWSER_PATH = None  # or specify path like: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"

# ==================== LOGGING ====================
# Enable detailed logging
ENABLE_DEBUG_LOGGING = False

# Log file path
LOG_FILE_PATH = "scanner.log"

# ==================== PERFORMANCE ====================
# Number of worker threads for parallel processing
NUM_WORKER_THREADS = 4

# Maximum symbols to process in parallel
MAX_PARALLEL_SYMBOLS = 100
