# Quick Reference Guide

## Quick Start (3 Steps)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Add your credentials to config.py:**
   ```python
   FYERS_APP_ID = "YOUR_APP_ID"
   FYERS_ACCESS_TOKEN = "YOUR_TOKEN"
   ```

3. **Run:**
   ```bash
   python market_scanner.py
   ```

---

## Common Commands

### Installation
```bash
# Install all dependencies
pip install -r requirements.txt

# Run setup wizard
python setup.py
```

### Running the Scanner
```bash
# Standard mode
python market_scanner.py

# Background mode (Linux/Mac)
nohup python market_scanner.py > output.log 2>&1 &

# With custom Python path
/path/to/python3 market_scanner.py
```

### Stopping the Scanner
```bash
# Press Ctrl+C in the terminal

# Kill background process (Linux/Mac)
ps aux | grep market_scanner
kill -9 <PID>
```

---

## Common Configuration Changes

### Lower Detection Thresholds (More Alerts)
```python
# In config.py
MIN_CANDLE_VALUE_CRORES = 5.0      # Lower from 10
VOLUME_MULTIPLIER = 5.0            # Lower from 10
MIN_PRICE_CHANGE_PERCENT = 0.2     # Lower from 0.3
```

### Scan Nifty 50 Only (Faster)
```python
# In market_scanner.py, modify fetch_nse_symbols():
from watchlist import get_watchlist
return get_watchlist("nifty50")
```

### Enable Audio Alerts
```python
# In config.py
ENABLE_AUDIO_ALERT = True
```

### Change Refresh Rate
```python
# In config.py
SCAN_REFRESH_INTERVAL = 10  # Check every 10 seconds
```

---

## Keyboard Shortcuts

| Action | Command |
|--------|---------|
| Open chart for detected stock | Type number (e.g., `1`) + Enter |
| Exit scanner | Ctrl+C |
| Clear terminal | Ctrl+L |

---

## File Structure

```
fyers-scanner/
├── market_scanner.py       # Main application
├── config.py              # Configuration (EDIT THIS)
├── config_env.py          # Alternative config with .env support
├── watchlist.py           # Predefined stock lists
├── utils.py               # Helper functions
├── setup.py               # Setup wizard
├── requirements.txt       # Dependencies
├── README.md             # Full documentation
├── INSTALLATION.md       # Detailed setup guide
├── .env.example          # Environment variable template
└── scanner.log           # Logs (auto-generated)
```

---

## Dashboard Interpretation

```
+---+----------+------------+----------+----------+------------+-----------+----------+
| # | Time     | Symbol     | LTP      | Volume   | Value (Cr) | Vol Ratio | Price %  |
+---+----------+------------+----------+----------+------------+-----------+----------+
| 1 | 10:45:28 | RELIANCE   | ₹2,456.75| 125,000  | ₹30.71     | 12.50x    | +0.45%   |
+---+----------+------------+----------+----------+------------+-----------+----------+
```

- **#**: Row number (type this to open chart)
- **Time**: When the stock was detected (HH:MM:SS)
- **Symbol**: Stock name
- **LTP**: Last Traded Price
- **Volume**: Current 1-minute volume
- **Value (Cr)**: Candle value in crores (LTP × Volume)
- **Vol Ratio**: How many times normal volume (e.g., 12.5x average)
- **Price %**: Price change in current candle

---

## Trigger Conditions (All Must Be True)

1. ✅ **Value ≥ ₹10 Cr** (LTP × Volume)
2. ✅ **Volume ≥ 10x SMA** (2000-candle average)
3. ✅ **Price change ≥ 0.3%** (in current 1-min candle)

---

## Common Issues & Quick Fixes

| Issue | Quick Fix |
|-------|-----------|
| "Invalid token" | Regenerate access token from Fyers |
| "No symbols found" | Check internet connection & API credentials |
| "WebSocket failed" | Wait 5 minutes and retry |
| "No detections" | Lower thresholds in config.py |
| Too slow | Use `get_watchlist("nifty50")` instead of all stocks |
| High CPU usage | Reduce `NUM_WORKER_THREADS` in config.py |

---

## Predefined Watchlists

Use these in `fetch_nse_symbols()`:

```python
# Available options:
get_watchlist("nifty50")      # 50 large-cap stocks
get_watchlist("niftybank")    # 12 banking stocks
get_watchlist("niftyit")      # 10 IT stocks
get_watchlist("highvolume")   # 10 high-volume stocks
get_watchlist("custom")       # Your custom list

# Combine multiple:
get_combined_watchlist("nifty50", "niftybank")
```

---

## Customizing for Your Strategy

### Aggressive Scanner (More Alerts)
```python
MIN_CANDLE_VALUE_CRORES = 3.0
VOLUME_MULTIPLIER = 5.0
MIN_PRICE_CHANGE_PERCENT = 0.15
SCAN_REFRESH_INTERVAL = 10
```

### Conservative Scanner (Fewer, Stronger Alerts)
```python
MIN_CANDLE_VALUE_CRORES = 25.0
VOLUME_MULTIPLIER = 15.0
MIN_PRICE_CHANGE_PERCENT = 0.5
SCAN_REFRESH_INTERVAL = 30
```

### Day Trading Focus (Fast Refresh)
```python
SCAN_REFRESH_INTERVAL = 5
SMA_LENGTH = 500
```

### Swing Trading Focus (Slower, Higher Quality)
```python
SCAN_REFRESH_INTERVAL = 60
MIN_CANDLE_VALUE_CRORES = 50.0
```

---

## Environment Variables (.env file)

Instead of editing config.py, create a `.env` file:

```bash
FYERS_APP_ID=YOUR_APP_ID
FYERS_ACCESS_TOKEN=YOUR_TOKEN
MIN_CANDLE_VALUE_CRORES=10.0
VOLUME_MULTIPLIER=10.0
MIN_PRICE_CHANGE_PERCENT=0.3
```

Then use `config_env.py` instead of `config.py`

---

## Logs & Debugging

### View Logs
```bash
# Real-time log viewing
tail -f scanner.log

# View last 50 lines
tail -n 50 scanner.log

# Search for errors
grep "ERROR" scanner.log
```

### Enable Debug Mode
```python
# In config.py
ENABLE_DEBUG_LOGGING = True
```

---

## Performance Tips

1. **Use smaller watchlists** (Nifty 50 instead of all 2000 stocks)
2. **Reduce SMA length** (1000 instead of 2000 candles)
3. **Increase refresh interval** (30 seconds instead of 20)
4. **Lower worker threads** (2 instead of 4) if high CPU usage
5. **Use SSD** for better I/O performance

---

## Safety Reminders

⚠️ **This is a scanning tool only** - it does not place trades  
⚠️ **Validate signals** before taking any trading action  
⚠️ **Backtest thoroughly** before relying on the scanner  
⚠️ **Monitor API limits** to avoid throttling  
⚠️ **Keep credentials secure** - never share your access token  

---

## Support Resources

- **Full Documentation:** README.md
- **Installation Help:** INSTALLATION.md
- **Fyers API Docs:** https://docs.fyers.in/
- **Fyers Support:** https://support.fyers.in/
- **API Status:** https://status.fyers.in/

---

**Pro Tip:** Start with Nifty 50 watchlist and lower thresholds to see results quickly, then adjust based on your needs.
