"""
Utility functions for the market scanner
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta


def format_indian_number(num: float) -> str:
    """Format numbers in Indian numbering system (lakhs/crores)"""
    if num >= 10000000:  # 1 crore
        return f"₹{num/10000000:.2f}Cr"
    elif num >= 100000:  # 1 lakh
        return f"₹{num/100000:.2f}L"
    elif num >= 1000:
        return f"₹{num/1000:.2f}K"
    else:
        return f"₹{num:.2f}"


def calculate_price_change(open_price: float, close_price: float) -> float:
    """Calculate percentage price change"""
    if open_price == 0:
        return 0.0
    return ((close_price - open_price) / open_price) * 100


def is_market_hours() -> bool:
    """Check if current time is within market hours (9:15 AM - 3:30 PM)"""
    now = datetime.now().time()
    market_open = datetime.strptime("09:15", "%H:%M").time()
    market_close = datetime.strptime("15:30", "%H:%M").time()
    
    return market_open <= now <= market_close


def get_trading_days_back(days: int) -> datetime:
    """Get date N trading days back (excluding weekends)"""
    current = datetime.now()
    trading_days = 0
    
    while trading_days < days:
        current -= timedelta(days=1)
        # Skip weekends
        if current.weekday() < 5:  # Monday = 0, Friday = 4
            trading_days += 1
    
    return current


def clean_symbol_name(symbol: str) -> str:
    """Extract clean symbol name from Fyers format (NSE:CM:SYMBOL-EQ)"""
    parts = symbol.split(':')
    if len(parts) >= 3:
        # Remove -EQ suffix if present
        clean = parts[2].replace('-EQ', '')
        return clean
    return symbol


def validate_config(config_module) -> List[str]:
    """Validate configuration and return list of errors"""
    errors = []
    
    # Check credentials
    if config_module.FYERS_APP_ID == "YOUR_APP_ID_HERE":
        errors.append("FYERS_APP_ID not configured")
    
    if config_module.FYERS_ACCESS_TOKEN == "YOUR_ACCESS_TOKEN_HERE":
        errors.append("FYERS_ACCESS_TOKEN not configured")
    
    # Check numeric values
    if config_module.MIN_CANDLE_VALUE_CRORES <= 0:
        errors.append("MIN_CANDLE_VALUE_CRORES must be positive")
    
    if config_module.VOLUME_MULTIPLIER <= 0:
        errors.append("VOLUME_MULTIPLIER must be positive")
    
    if config_module.MIN_PRICE_CHANGE_PERCENT < 0:
        errors.append("MIN_PRICE_CHANGE_PERCENT cannot be negative")
    
    if config_module.SMA_LENGTH < 1:
        errors.append("SMA_LENGTH must be at least 1")
    
    return errors


def get_symbol_info(symbol: str) -> Dict[str, str]:
    """Extract information from Fyers symbol format"""
    parts = symbol.split(':')
    
    return {
        'exchange': parts[0] if len(parts) > 0 else '',
        'segment': parts[1] if len(parts) > 1 else '',
        'symbol': parts[2] if len(parts) > 2 else symbol,
        'clean_name': clean_symbol_name(symbol)
    }


def calculate_sma(values: List[float], period: Optional[int] = None) -> float:
    """Calculate Simple Moving Average"""
    if not values:
        return 0.0
    
    if period:
        values = values[-period:]
    
    return sum(values) / len(values) if values else 0.0


def format_timestamp(dt: datetime = None) -> str:
    """Format datetime for display"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%H:%M:%S")


def create_chart_url(symbol: str, interval: str = "1") -> str:
    """Create Fyers TradingView chart URL"""
    return f"https://trades.fyers.in/chart?symbol={symbol}&interval={interval}"


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for different log levels"""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record):
        """Add color to log level"""
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{self.RESET}"
        return super().format(record)


def setup_colored_logging(logger: logging.Logger, level: int = logging.INFO):
    """Set up colored console logging"""
    handler = logging.StreamHandler()
    handler.setFormatter(
        ColoredFormatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    )
    logger.addHandler(handler)
    logger.setLevel(level)


def batch_list(items: List, batch_size: int) -> List[List]:
    """Split list into batches"""
    return [items[i:i + batch_size] for i in range(0, len(items), batch_size)]


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safely divide two numbers, returning default if denominator is zero"""
    if denominator == 0:
        return default
    return numerator / denominator


def truncate_string(s: str, max_length: int, suffix: str = "...") -> str:
    """Truncate string to maximum length"""
    if len(s) <= max_length:
        return s
    return s[:max_length - len(suffix)] + suffix


def parse_time(time_str: str) -> datetime.time:
    """Parse time string in HH:MM format"""
    return datetime.strptime(time_str, "%H:%M").time()


def seconds_until(target_time: str) -> int:
    """Calculate seconds until target time (HH:MM format)"""
    now = datetime.now()
    target = datetime.strptime(target_time, "%H:%M").time()
    target_dt = datetime.combine(now.date(), target)
    
    if target_dt < now:
        # Target is tomorrow
        target_dt += timedelta(days=1)
    
    return int((target_dt - now).total_seconds())


def format_volume(volume: int) -> str:
    """Format volume with appropriate suffix"""
    if volume >= 10000000:  # 1 crore
        return f"{volume/10000000:.2f}Cr"
    elif volume >= 100000:  # 1 lakh
        return f"{volume/100000:.2f}L"
    elif volume >= 1000:
        return f"{volume/1000:.0f}K"
    else:
        return str(volume)


def calculate_value_in_crores(price: float, volume: int) -> float:
    """Calculate candle value in crores"""
    return (price * volume) / 10000000
