# Installation & Setup Guide

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.8+** installed on your system
2. **Fyers Trading Account** with API access enabled
3. **Active internet connection**
4. **Terminal/Command Prompt** access

---

## Step-by-Step Installation

### Step 1: Download the Project

Download all files to a directory on your computer:

```bash
mkdir fyers-scanner
cd fyers-scanner
# Copy all project files here
```

### Step 2: Install Python Dependencies

Open terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install fyers-apiv3 pandas prettytable python-dateutil websocket-client python-dotenv
```

**For Windows users:**
```cmd
python -m pip install -r requirements.txt
```

**For Mac/Linux users:**
```bash
python3 -m pip install -r requirements.txt
```

### Step 3: Get Fyers API Credentials

#### 3.1 Create Fyers API App

1. Go to [Fyers API Dashboard](https://myapi.fyers.in/)
2. Log in with your Fyers credentials
3. Click on **"My Apps"** → **"Create App"**
4. Fill in the details:
   - **App Name:** Market Scanner
   - **App Type:** Web App
   - **Redirect URL:** `http://127.0.0.1:5000/callback`
5. Click **"Create"** and note down your **App ID**

#### 3.2 Generate Access Token

Fyers uses OAuth 2.0, so you need to generate an access token:

**Method 1: Using Fyers Token Generator (Recommended for beginners)**

1. Download the Fyers Token Generator tool from Fyers documentation
2. Run the tool with your App ID and App Secret
3. Complete the authentication flow
4. Copy the generated **Access Token**

**Method 2: Manual OAuth Flow (For advanced users)**

```python
# Use fyers_apiv3 authentication helper
from fyers_apiv3 import fyersModel

# Step 1: Generate auth code URL
client_id = "YOUR_APP_ID"
redirect_uri = "http://127.0.0.1:5000/callback"
response_type = "code"
state = "sample_state"

session = fyersModel.SessionModel(
    client_id=client_id,
    redirect_uri=redirect_uri,
    response_type=response_type,
    state=state,
    secret_key="YOUR_SECRET_KEY",
    grant_type="authorization_code"
)

# Generate URL and open in browser
auth_url = session.generate_authcode()
print(auth_url)

# After login, extract auth_code from redirect URL
# Then generate token:
session.set_token("AUTH_CODE_FROM_URL")
response = session.generate_token()
access_token = response['access_token']
```

### Step 4: Configure the Scanner

#### Option A: Using config.py (Simple)

1. Open `config.py` in a text editor
2. Find these lines:
   ```python
   FYERS_APP_ID = "YOUR_APP_ID_HERE"
   FYERS_ACCESS_TOKEN = "YOUR_ACCESS_TOKEN_HERE"
   ```
3. Replace with your actual credentials:
   ```python
   FYERS_APP_ID = "ABC123-100"
   FYERS_ACCESS_TOKEN = "eyJ0eXAiOiJKV1QiLC..."
   ```
4. Save the file

#### Option B: Using .env file (Recommended for security)

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Edit `.env` file:
   ```bash
   FYERS_APP_ID=ABC123-100
   FYERS_ACCESS_TOKEN=eyJ0eXAiOiJKV1QiLC...
   ```
3. The scanner will automatically load these credentials

### Step 5: Run the Quick Setup

Run the setup script to verify everything:

```bash
python setup.py
```

This will:
- Check Python version
- Install dependencies
- Validate configuration
- Test API connection

### Step 6: Start Scanning

```bash
python market_scanner.py
```

---

## Configuration Options

### Basic Parameters (config.py)

```python
# Scanning Thresholds
MIN_CANDLE_VALUE_CRORES = 10.0      # Minimum ₹10 Cr candle value
VOLUME_MULTIPLIER = 10.0            # Volume must be 10x SMA
MIN_PRICE_CHANGE_PERCENT = 0.3      # Minimum 0.3% price change
SMA_LENGTH = 2000                   # Use 2000 candles for SMA

# Timing
SCAN_REFRESH_INTERVAL = 20          # Check every 20 seconds
MORNING_SMA_TIME = "09:15"          # Calculate SMA at 9:15 AM

# Display
MAX_DISPLAY_ROWS = 50               # Show max 50 detected stocks
ENABLE_AUDIO_ALERT = False          # Beep on detection
```

### Advanced Settings

```python
# Performance Optimization
NUM_WORKER_THREADS = 4              # Parallel processing threads
MAX_PARALLEL_SYMBOLS = 100          # Batch size for processing

# WebSocket Settings
WS_RECONNECT_DELAY = 5              # Seconds before reconnect
WS_MAX_RECONNECT_ATTEMPTS = 10      # Max reconnection tries

# Logging
ENABLE_DEBUG_LOGGING = False        # Detailed logs
LOG_FILE_PATH = "scanner.log"       # Log file location
```

---

## Using Custom Watchlists

Instead of scanning 2,000+ symbols, you can use predefined watchlists:

### Method 1: Use Predefined Lists

In `market_scanner.py`, modify the `fetch_nse_symbols()` method:

```python
from watchlist import get_watchlist

def fetch_nse_symbols(self) -> List[str]:
    # Use Nifty 50 instead of all stocks
    return get_watchlist("nifty50")
    
    # Other options:
    # return get_watchlist("niftybank")
    # return get_watchlist("niftyit")
    # return get_watchlist("highvolume")
```

### Method 2: Combine Multiple Lists

```python
from watchlist import get_combined_watchlist

def fetch_nse_symbols(self) -> List[str]:
    return get_combined_watchlist("nifty50", "niftybank")
```

### Method 3: Create Your Own List

Edit `watchlist.py`:

```python
CUSTOM_WATCHLIST = [
    "NSE:CM:RELIANCE-EQ",
    "NSE:CM:TCS-EQ",
    "NSE:CM:INFY-EQ",
    # Add your stocks here
]
```

Then use:
```python
return get_watchlist("custom")
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError"

**Solution:**
```bash
pip install --upgrade -r requirements.txt
```

### Issue: "Invalid Access Token"

**Causes:**
- Token expired (tokens are valid for limited time)
- Incorrect token format
- API subscription not active

**Solution:**
1. Generate a fresh access token from Fyers
2. Update `config.py` or `.env` file
3. Restart the scanner

### Issue: "WebSocket Connection Failed"

**Solution:**
1. Check internet connection
2. Verify Fyers API status: https://status.fyers.in/
3. Ensure firewall isn't blocking WebSocket connections
4. Try increasing `WS_RECONNECT_DELAY` in config

### Issue: "No Symbols Found"

**Solution:**
1. Check API credentials are correct
2. Verify you have data API access in your Fyers subscription
3. Test with a small watchlist first:
   ```python
   self.symbols = ["NSE:CM:RELIANCE-EQ", "NSE:CM:TCS-EQ"]
   ```

### Issue: "SMA Calculation Too Slow"

**Optimization Options:**

1. **Reduce SMA length:**
   ```python
   SMA_LENGTH = 1000  # Instead of 2000
   ```

2. **Use a smaller watchlist:**
   ```python
   return get_watchlist("nifty50")  # Only 50 stocks
   ```

3. **Increase batch size:**
   ```python
   HISTORICAL_BATCH_SIZE = 100  # Instead of 50
   ```

### Issue: "No Stocks Detected"

**Debugging Steps:**

1. **Lower thresholds temporarily:**
   ```python
   MIN_CANDLE_VALUE_CRORES = 5.0    # Lower from 10
   VOLUME_MULTIPLIER = 5.0          # Lower from 10
   MIN_PRICE_CHANGE_PERCENT = 0.1   # Lower from 0.3
   ```

2. **Enable debug logging:**
   ```python
   ENABLE_DEBUG_LOGGING = True
   ```
   Then check `scanner.log` for details

3. **Verify market is active:**
   - Market hours: 9:15 AM - 3:30 PM IST
   - Check if it's a trading day (not weekend/holiday)

### Issue: "High CPU/Memory Usage"

**Solutions:**

1. **Limit symbols:**
   ```python
   return get_watchlist("nifty50")
   ```

2. **Reduce worker threads:**
   ```python
   NUM_WORKER_THREADS = 2
   ```

3. **Increase refresh interval:**
   ```python
   SCAN_REFRESH_INTERVAL = 30  # Check every 30s instead of 20s
   ```

---

## Tips for Production Use

### 1. Token Refresh Automation

Fyers tokens expire daily. Consider creating a token refresh script:

```python
# token_refresh.py
import schedule
import time
from fyers_apiv3 import fyersModel

def refresh_token():
    # Add your token refresh logic here
    pass

schedule.every().day.at("08:00").do(refresh_token)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### 2. Error Notifications

Add email/SMS alerts for critical errors:

```python
def send_alert(message):
    # Add your notification logic
    # E.g., send email, SMS, or Telegram message
    pass
```

### 3. Data Backup

Save detected stocks to a CSV file:

```python
def save_detections_to_csv(self):
    df = pd.DataFrame(self.detected_stocks)
    df.to_csv(f"detections_{datetime.now().strftime('%Y%m%d')}.csv", index=False)
```

### 4. Run as a Background Service

**On Linux/Mac:**
```bash
nohup python market_scanner.py > output.log 2>&1 &
```

**On Windows (using Task Scheduler):**
1. Open Task Scheduler
2. Create Basic Task
3. Set to run `python market_scanner.py` at market open time
4. Configure to run whether user is logged in or not

---

## System Requirements

**Minimum:**
- CPU: 2 cores
- RAM: 4 GB
- Internet: 5 Mbps stable connection
- OS: Windows 10, macOS 10.14, Ubuntu 18.04 or newer

**Recommended:**
- CPU: 4+ cores
- RAM: 8 GB
- Internet: 10+ Mbps with low latency
- OS: Latest version

---

## Security Best Practices

1. **Never commit credentials to Git:**
   ```bash
   echo "config.py" >> .gitignore
   echo ".env" >> .gitignore
   ```

2. **Use environment variables:**
   Store credentials in `.env` file, not in code

3. **Rotate tokens regularly:**
   Generate new access tokens weekly

4. **Monitor API usage:**
   Keep track of API call limits to avoid throttling

---

## Getting Help

1. **Check logs:** Look in `scanner.log` for detailed error messages
2. **Review README.md:** Comprehensive documentation
3. **Fyers Support:** https://support.fyers.in/
4. **Fyers API Docs:** https://docs.fyers.in/

---

## Next Steps

Once you have the scanner running:

1. **Optimize thresholds** based on your trading strategy
2. **Create custom watchlists** for specific sectors
3. **Integrate with your trading workflow**
4. **Backtest the signals** against historical data
5. **Add custom indicators** if needed

---

**Happy Scanning! 🚀📈**
