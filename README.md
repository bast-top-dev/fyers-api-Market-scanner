# Fyers API v3 Real-Time Market Scanner

A high-performance Python application that scans the entire NSE Equity market in real-time to identify "Institutional Footprint" candles based on volume, value, and momentum criteria.

## Features

✅ **Real-Time WebSocket Streaming** - Monitors ~2,000 NSE equity symbols simultaneously  
✅ **Volume SMA Baseline** - Calculates 2,000-candle volume SMA at market open  
✅ **Multi-Criteria Filtering** - Detects candles with high value, volume surge, and momentum  
✅ **Live Terminal Dashboard** - Real-time display with PrettyTable formatting  
✅ **Persistent Detection List** - All detected stocks stored for the session  
✅ **One-Click Charting** - Instantly open Fyers TradingView charts  
✅ **Fully Customizable** - All parameters configurable via config.py  

---

## Installation

### 1. Prerequisites
- Python 3.8 or higher
- Fyers API v3 account with valid credentials
- Active internet connection

### 2. Clone or Download
```bash
# Download the files to your local directory
cd /path/to/your/project
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

Or manually install:
```bash
pip install fyers-apiv3 pandas prettytable python-dateutil websocket-client
```

---

## Configuration

### 1. Get Fyers API Credentials
1. Log in to [Fyers API Dashboard](https://myapi.fyers.in/)
2. Create a new App (if not already created)
3. Generate an Access Token using the authentication flow
4. Copy your `App ID` and `Access Token`

### 2. Edit config.py
Open `config.py` and update the following:

```python
# ==================== API CREDENTIALS ====================
FYERS_APP_ID = "YOUR_APP_ID_HERE"  # Replace with your actual App ID
FYERS_ACCESS_TOKEN = "YOUR_ACCESS_TOKEN_HERE"  # Replace with your access token

# ==================== SCANNING PARAMETERS ====================
MIN_CANDLE_VALUE_CRORES = 10.0  # Minimum candle value (₹10 Cr)
VOLUME_MULTIPLIER = 10.0  # Volume must be 10x the SMA
MIN_PRICE_CHANGE_PERCENT = 0.3  # Minimum 0.3% price movement
SMA_LENGTH = 2000  # Number of candles for SMA calculation
```

### 3. Customize Other Settings (Optional)
You can adjust these in `config.py`:
- `SCAN_REFRESH_INTERVAL` - How often to check current candle (default: 20 seconds)
- `MORNING_SMA_TIME` - When to calculate SMA baseline (default: "09:15")
- `MAX_DISPLAY_ROWS` - Maximum rows in dashboard (default: 50)
- `ENABLE_AUDIO_ALERT` - Play sound when stock detected (default: False)

---

## Usage

### 1. Start the Scanner
```bash
python market_scanner.py
```

### 2. What Happens Next
1. **Symbol Loading** - Fetches all NSE equity symbols (~2,000)
2. **SMA Calculation** - At 9:15 AM (or immediately in test mode), calculates volume SMA for all symbols
3. **WebSocket Connection** - Subscribes to real-time data for all symbols
4. **Live Scanning** - Continuously monitors for institutional footprint candles
5. **Dashboard Display** - Shows detected stocks in a live-updating table

### 3. Dashboard Interface
```
====================================================================================================
FYERS API v3 - INSTITUTIONAL FOOTPRINT SCANNER
====================================================================================================
Status: SCANNING | Time: 10:45:32 | Symbols: 1,847 | Detected: 12
====================================================================================================

Thresholds: Value ≥ ₹10Cr | Volume ≥ 10x SMA | Momentum ≥ 0.3%

+---+----------+------------+----------+----------+------------+-----------+----------+-------------+
| # | Time     | Symbol     | LTP      | Volume   | Value (Cr) | Vol Ratio | Price %  | Action      |
+---+----------+------------+----------+----------+------------+-----------+----------+-------------+
| 1 | 10:45:28 | RELIANCE   | ₹2,456.75| 125,000  | ₹30.71     | 12.50x    | +0.45%   | [1] Chart   |
| 2 | 10:42:15 | TCS        | ₹3,890.20| 89,000   | ₹34.62     | 15.30x    | -0.38%   | [2] Chart   |
| 3 | 10:38:42 | INFY       | ₹1,623.45| 156,000  | ₹25.33     | 11.20x    | +0.52%   | [3] Chart   |
+---+----------+------------+----------+----------+------------+-----------+----------+-------------+

====================================================================================================
Press Ctrl+C to exit | Type number + Enter to open chart
====================================================================================================
```

### 4. Open Charts
To view a stock's chart in your browser:
1. Type the number shown in the "Action" column (e.g., `1` for the first stock)
2. Press Enter
3. The Fyers TradingView chart will open automatically

### 5. Stop the Scanner
Press `Ctrl+C` to gracefully shutdown the scanner.

---

## How It Works

### Trigger Logic (All 3 Conditions Must Be Met)

1. **Value Check**  
   ```
   Candle Value = LTP × Volume ≥ ₹10 Crore
   ```

2. **Volume Check**  
   ```
   Current Volume ≥ 10x Volume SMA (2,000 candles)
   ```

3. **Momentum Check**  
   ```
   Absolute Price Change ≥ 0.3% in current 1-min candle
   ```

### Data Flow

```
Market Open (09:15 AM)
   ↓
Fetch Historical Data (2,000 candles per symbol)
   ↓
Calculate Volume SMA for each symbol
   ↓
Connect to Fyers WebSocket
   ↓
Subscribe to all NSE equity symbols
   ↓
Receive Real-Time Tick Data (every second)
   ↓
Aggregate into 1-minute candles
   ↓
Check Trigger Conditions (every 20 seconds)
   ↓
Display Detected Stocks in Dashboard
   ↓
Store in Persistent List (no duplicates)
```

---

## File Structure

```
fyers-market-scanner/
│
├── market_scanner.py       # Main application script
├── config.py              # Configuration file (customizable)
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── scanner.log           # Log file (created automatically)
```

---

## Troubleshooting

### Error: "No symbols found"
**Solution:** Check your internet connection and verify your Fyers API credentials.

### Error: "WebSocket connection failed"
**Solution:** 
1. Ensure your access token is valid and not expired
2. Check if Fyers API is accessible (not under maintenance)
3. Try reconnecting after a few minutes

### SMA Calculation Takes Too Long
**Solution:** 
1. This is normal for ~2,000 symbols (can take 5-10 minutes)
2. Consider filtering for liquid stocks only (adjust `MIN_DAILY_VOLUME_FILTER` in config.py)
3. Reduce `SMA_LENGTH` if you want faster startup (not recommended for accuracy)

### No Stocks Detected
**Solution:**
1. Verify market is open and trading is active
2. Reduce thresholds temporarily to test (e.g., set `MIN_CANDLE_VALUE_CRORES = 5.0`)
3. Check logs in `scanner.log` for any errors

### Charts Not Opening
**Solution:**
1. Ensure a default web browser is set on your system
2. Manually copy the chart URL from logs and paste in browser
3. Check `CHART_URL_TEMPLATE` in config.py is correct

---

## Advanced Customization

### Modify Scanning Criteria

Edit `config.py`:

```python
# Scan for smaller institutional moves
MIN_CANDLE_VALUE_CRORES = 5.0    # ₹5 Cr instead of ₹10 Cr
VOLUME_MULTIPLIER = 7.0          # 7x instead of 10x
MIN_PRICE_CHANGE_PERCENT = 0.2   # 0.2% instead of 0.3%
```

### Change SMA Period

```python
SMA_LENGTH = 1000  # Use 1,000 candles instead of 2,000
```

### Enable Audio Alerts

```python
ENABLE_AUDIO_ALERT = True
```

### Filter for Specific Stocks

Modify `fetch_nse_symbols()` in `market_scanner.py`:

```python
def fetch_nse_symbols(self) -> List[str]:
    # Your custom stock list
    return [
        "NSE:CM:RELIANCE-EQ",
        "NSE:CM:TCS-EQ",
        "NSE:CM:INFY-EQ",
        # Add more...
    ]
```

---

## Performance Optimization

### For Lower RAM Usage
```python
# In config.py
MAX_PARALLEL_SYMBOLS = 50  # Reduce from 100
HISTORICAL_BATCH_SIZE = 25  # Reduce from 50
```

### For Faster Scanning
```python
SCAN_REFRESH_INTERVAL = 10  # Check every 10 seconds instead of 20
NUM_WORKER_THREADS = 8      # Increase parallel processing
```

---

## Limitations & Disclaimers

⚠️ **API Rate Limits** - Fyers API has rate limits. Scanning 2,000 symbols may approach these limits.  
⚠️ **Historical Data** - Limited to last 10 trading days due to API constraints.  
⚠️ **Real-Time Delays** - WebSocket data may have minor delays (1-2 seconds).  
⚠️ **No Trading Execution** - This is a scanning tool only. It does not place trades.  
⚠️ **Market Risk** - Institutional footprints do not guarantee profitable trades. Use at your own risk.  

---

## Technical Details

- **Language:** Python 3.8+
- **API:** Fyers API v3
- **WebSocket Protocol:** Fyers DataSocket
- **Data Resolution:** 1-minute candles
- **Threading:** Multi-threaded for concurrent processing
- **Display:** PrettyTable for terminal UI

---

## Support & Feedback

For issues, questions, or feature requests:
1. Check `scanner.log` for detailed error messages
2. Review this README thoroughly
3. Verify all configuration settings
4. Contact Fyers API support for API-related issues

---

## License

This project is provided as-is for personal and educational use. Ensure compliance with Fyers API terms of service.

---

## Changelog

### Version 1.0
- Initial release
- Real-time WebSocket streaming
- Volume SMA baseline calculation
- Multi-criteria institutional footprint detection
- Live terminal dashboard
- One-click charting
- Fully configurable parameters

---

**Happy Scanning! 📈**
