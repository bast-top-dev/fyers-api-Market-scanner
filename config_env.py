#!/usr/bin/env python3
"""
Enhanced Market Scanner with Environment Variable Support
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()


def get_env(key: str, default=None):
    """Get environment variable with fallback to config.py"""
    return os.getenv(key, default)


# ==================== API CREDENTIALS ====================
# Try environment variables first, fall back to hardcoded values
FYERS_APP_ID = get_env('FYERS_APP_ID', "YOUR_APP_ID_HERE")
FYERS_ACCESS_TOKEN = get_env('FYERS_ACCESS_TOKEN', "YOUR_ACCESS_TOKEN_HERE")

# ==================== SCANNING PARAMETERS ====================
MIN_CANDLE_VALUE_CRORES = float(get_env('MIN_CANDLE_VALUE_CRORES', 10.0))
VOLUME_MULTIPLIER = float(get_env('VOLUME_MULTIPLIER', 10.0))
MIN_PRICE_CHANGE_PERCENT = float(get_env('MIN_PRICE_CHANGE_PERCENT', 0.3))
SMA_LENGTH = int(get_env('SMA_LENGTH', 2000))

# ==================== SCANNING BEHAVIOR ====================
SCAN_REFRESH_INTERVAL = int(get_env('SCAN_REFRESH_INTERVAL', 20))
MORNING_SMA_TIME = get_env('MORNING_SMA_TIME', "09:15")

# ==================== MARKET CONFIGURATION ====================
EXCHANGE = get_env('EXCHANGE', "NSE")
SEGMENT = get_env('SEGMENT', "CM")
MIN_DAILY_VOLUME_FILTER = int(get_env('MIN_DAILY_VOLUME_FILTER', 100000))

# ==================== DISPLAY SETTINGS ====================
MAX_DISPLAY_ROWS = int(get_env('MAX_DISPLAY_ROWS', 50))
ENABLE_AUDIO_ALERT = get_env('ENABLE_AUDIO_ALERT', 'False').lower() == 'true'
DASHBOARD_REFRESH_RATE = int(get_env('DASHBOARD_REFRESH_RATE', 1))

# ==================== TECHNICAL SETTINGS ====================
WS_RECONNECT_DELAY = int(get_env('WS_RECONNECT_DELAY', 5))
WS_MAX_RECONNECT_ATTEMPTS = int(get_env('WS_MAX_RECONNECT_ATTEMPTS', 10))
HISTORICAL_BATCH_SIZE = int(get_env('HISTORICAL_BATCH_SIZE', 50))
DATA_RESOLUTION = get_env('DATA_RESOLUTION', "1")

# ==================== CHARTING ====================
CHART_URL_TEMPLATE = get_env(
    'CHART_URL_TEMPLATE', 
    "https://trades.fyers.in/chart?symbol={symbol}&interval=1"
)
BROWSER_PATH = get_env('BROWSER_PATH', None)

# ==================== LOGGING ====================
ENABLE_DEBUG_LOGGING = get_env('ENABLE_DEBUG_LOGGING', 'False').lower() == 'true'
LOG_FILE_PATH = get_env('LOG_FILE_PATH', "scanner.log")

# ==================== PERFORMANCE ====================
NUM_WORKER_THREADS = int(get_env('NUM_WORKER_THREADS', 4))
MAX_PARALLEL_SYMBOLS = int(get_env('MAX_PARALLEL_SYMBOLS', 100))
