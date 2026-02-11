"""
Custom Watchlist Management
Use this module to define specific stocks to scan instead of the entire market
"""

# ==================== NIFTY 50 STOCKS ====================
NIFTY_50 = [
    "NSE:CM:RELIANCE-EQ",
    "NSE:CM:TCS-EQ",
    "NSE:CM:HDFCBANK-EQ",
    "NSE:CM:INFY-EQ",
    "NSE:CM:ICICIBANK-EQ",
    "NSE:CM:HINDUNILVR-EQ",
    "NSE:CM:ITC-EQ",
    "NSE:CM:SBIN-EQ",
    "NSE:CM:BHARTIARTL-EQ",
    "NSE:CM:KOTAKBANK-EQ",
    "NSE:CM:LT-EQ",
    "NSE:CM:AXISBANK-EQ",
    "NSE:CM:ASIANPAINT-EQ",
    "NSE:CM:MARUTI-EQ",
    "NSE:CM:TITAN-EQ",
    "NSE:CM:SUNPHARMA-EQ",
    "NSE:CM:ULTRACEMCO-EQ",
    "NSE:CM:BAJFINANCE-EQ",
    "NSE:CM:NESTLEIND-EQ",
    "NSE:CM:HCLTECH-EQ",
    "NSE:CM:WIPRO-EQ",
    "NSE:CM:ADANIGREEN-EQ",
    "NSE:CM:ONGC-EQ",
    "NSE:CM:TATAMOTORS-EQ",
    "NSE:CM:NTPC-EQ",
    "NSE:CM:POWERGRID-EQ",
    "NSE:CM:TATASTEEL-EQ",
    "NSE:CM:M&M-EQ",
    "NSE:CM:BAJAJFINSV-EQ",
    "NSE:CM:TECHM-EQ",
    "NSE:CM:ADANIPORTS-EQ",
    "NSE:CM:CIPLA-EQ",
    "NSE:CM:DIVISLAB-EQ",
    "NSE:CM:DRREDDY-EQ",
    "NSE:CM:EICHERMOT-EQ",
    "NSE:CM:GRASIM-EQ",
    "NSE:CM:HEROMOTOCO-EQ",
    "NSE:CM:HINDALCO-EQ",
    "NSE:CM:INDUSINDBK-EQ",
    "NSE:CM:JSWSTEEL-EQ",
    "NSE:CM:BRITANNIA-EQ",
    "NSE:CM:COALINDIA-EQ",
    "NSE:CM:TATACONSUM-EQ",
    "NSE:CM:UPL-EQ",
    "NSE:CM:BAJAJ-AUTO-EQ",
    "NSE:CM:APOLLOHOSP-EQ",
    "NSE:CM:BPCL-EQ",
    "NSE:CM:SBILIFE-EQ",
    "NSE:CM:ADANIENT-EQ",
    "NSE:CM:LTIM-EQ",
]

# ==================== NIFTY BANK STOCKS ====================
NIFTY_BANK = [
    "NSE:CM:HDFCBANK-EQ",
    "NSE:CM:ICICIBANK-EQ",
    "NSE:CM:SBIN-EQ",
    "NSE:CM:KOTAKBANK-EQ",
    "NSE:CM:AXISBANK-EQ",
    "NSE:CM:INDUSINDBK-EQ",
    "NSE:CM:BANDHANBNK-EQ",
    "NSE:CM:FEDERALBNK-EQ",
    "NSE:CM:IDFCFIRSTB-EQ",
    "NSE:CM:PNB-EQ",
    "NSE:CM:BANKBARODA-EQ",
    "NSE:CM:AUBANK-EQ",
]

# ==================== NIFTY IT STOCKS ====================
NIFTY_IT = [
    "NSE:CM:TCS-EQ",
    "NSE:CM:INFY-EQ",
    "NSE:CM:HCLTECH-EQ",
    "NSE:CM:WIPRO-EQ",
    "NSE:CM:TECHM-EQ",
    "NSE:CM:LTIM-EQ",
    "NSE:CM:PERSISTENT-EQ",
    "NSE:CM:COFORGE-EQ",
    "NSE:CM:MPHASIS-EQ",
    "NSE:CM:LTTS-EQ",
]

# ==================== HIGH VOLUME STOCKS ====================
HIGH_VOLUME_STOCKS = [
    "NSE:CM:RELIANCE-EQ",
    "NSE:CM:TATAMOTORS-EQ",
    "NSE:CM:TATASTEEL-EQ",
    "NSE:CM:SBIN-EQ",
    "NSE:CM:ICICIBANK-EQ",
    "NSE:CM:HDFCBANK-EQ",
    "NSE:CM:ADANIPORTS-EQ",
    "NSE:CM:BAJFINANCE-EQ",
    "NSE:CM:BHARTIARTL-EQ",
    "NSE:CM:ITC-EQ",
]

# ==================== CUSTOM WATCHLIST ====================
# Add your own custom stocks here
CUSTOM_WATCHLIST = [
    # Example:
    # "NSE:CM:SYMBOL-EQ",
]


def get_watchlist(name: str = "nifty50"):
    """
    Get a predefined watchlist by name
    
    Args:
        name: Watchlist name (nifty50, niftybank, niftyit, highvolume, custom)
    
    Returns:
        List of symbol strings
    """
    watchlists = {
        "nifty50": NIFTY_50,
        "niftybank": NIFTY_BANK,
        "niftyit": NIFTY_IT,
        "highvolume": HIGH_VOLUME_STOCKS,
        "custom": CUSTOM_WATCHLIST,
    }
    
    return watchlists.get(name.lower(), NIFTY_50)


def get_combined_watchlist(*names):
    """
    Combine multiple watchlists
    
    Args:
        *names: Variable number of watchlist names
    
    Returns:
        Combined list with duplicates removed
    """
    combined = []
    for name in names:
        combined.extend(get_watchlist(name))
    
    # Remove duplicates while preserving order
    seen = set()
    return [x for x in combined if not (x in seen or seen.add(x))]


# ==================== USAGE EXAMPLES ====================
"""
To use a custom watchlist in market_scanner.py:

1. Import the watchlist module:
   from watchlist import get_watchlist

2. In the fetch_nse_symbols() method, replace with:
   def fetch_nse_symbols(self) -> List[str]:
       return get_watchlist("nifty50")

3. Or combine multiple watchlists:
   from watchlist import get_combined_watchlist
   
   def fetch_nse_symbols(self) -> List[str]:
       return get_combined_watchlist("nifty50", "niftybank")
"""
