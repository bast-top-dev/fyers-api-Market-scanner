#!/usr/bin/env python3
"""
Fyers API v3 Real-Time Market Scanner
High-performance institutional footprint detector for NSE Equity market
"""

import os
import sys
import time
import threading
import logging
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List, Optional, Set
import webbrowser

import pandas as pd
from prettytable import PrettyTable
from fyers_apiv3 import fyersModel
from fyers_apiv3.FyersWebsocket import data_ws

import config


class MarketScanner:
    """Main scanner class for real-time market monitoring"""
    
    def __init__(self):
        """Initialize the scanner with configuration"""
        self.setup_logging()
        
        # API credentials
        self.client_id = config.FYERS_APP_ID
        self.access_token = config.FYERS_ACCESS_TOKEN
        
        # Initialize Fyers client
        self.fyers = fyersModel.FyersModel(
            client_id=self.client_id,
            token=self.access_token,
            log_path=config.LOG_FILE_PATH if config.ENABLE_DEBUG_LOGGING else ""
        )
        
        # Data storage
        self.symbols: List[str] = []
        self.volume_sma: Dict[str, float] = {}
        self.current_candles: Dict[str, Dict] = {}
        self.detected_stocks: List[Dict] = []
        self.detected_symbols: Set[str] = set()
        
        # WebSocket
        self.ws = None
        self.ws_thread = None
        self.ws_running = False
        
        # Threading locks
        self.data_lock = threading.Lock()
        self.display_lock = threading.Lock()
        
        # Status flags
        self.sma_calculated = False
        self.is_running = True
        
        self.logger.info("Market Scanner initialized")
    
    def setup_logging(self):
        """Configure logging system"""
        log_level = logging.DEBUG if config.ENABLE_DEBUG_LOGGING else logging.INFO
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(config.LOG_FILE_PATH),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger(__name__)
    
    def fetch_nse_symbols(self) -> List[str]:
        """Fetch all liquid NSE equity symbols"""
        self.logger.info("Fetching NSE equity symbols...")
        
        try:
            # Get all NSE symbols
            response = self.fyers.symbols()
            
            if response.get('code') != 200:
                self.logger.error(f"Failed to fetch symbols: {response}")
                return []
            
            # Filter for NSE CM (Capital Market) symbols
            symbols = []
            for symbol_data in response.get('data', []):
                symbol = symbol_data.get('symbol', '')
                if symbol.startswith(f'{config.EXCHANGE}:{config.SEGMENT}:'):
                    symbols.append(symbol)
            
            # Remove duplicates and sort
            symbols = sorted(list(set(symbols)))
            
            self.logger.info(f"Found {len(symbols)} NSE equity symbols")
            return symbols
            
        except Exception as e:
            self.logger.error(f"Error fetching symbols: {e}")
            return []
    
    def fetch_historical_data(self, symbol: str, candles: int = 2000) -> Optional[pd.DataFrame]:
        """Fetch historical 1-minute candle data for a symbol"""
        try:
            # Calculate from/to dates (last 10 trading days should cover 2000 1-min candles)
            to_date = datetime.now()
            from_date = to_date - timedelta(days=10)
            
            data = {
                "symbol": symbol,
                "resolution": config.DATA_RESOLUTION,
                "date_format": "1",
                "range_from": from_date.strftime("%Y-%m-%d"),
                "range_to": to_date.strftime("%Y-%m-%d"),
                "cont_flag": "1"
            }
            
            response = self.fyers.history(data=data)
            
            if response.get('code') != 200 or not response.get('candles'):
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(
                response['candles'],
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            
            # Convert timestamp to datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
            
            # Get last N candles
            df = df.tail(candles)
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error fetching history for {symbol}: {e}")
            return None
    
    def calculate_volume_sma(self):
        """Calculate volume SMA for all symbols at market open"""
        self.logger.info("Calculating volume SMA baseline for all symbols...")
        
        start_time = time.time()
        calculated = 0
        
        for symbol in self.symbols:
            try:
                df = self.fetch_historical_data(symbol, config.SMA_LENGTH)
                
                if df is not None and len(df) > 0:
                    sma = df['volume'].mean()
                    
                    with self.data_lock:
                        self.volume_sma[symbol] = sma
                    
                    calculated += 1
                    
                    if calculated % 100 == 0:
                        self.logger.info(f"Progress: {calculated}/{len(self.symbols)} symbols processed")
                
                # Rate limiting to avoid API throttling
                time.sleep(0.1)
                
            except Exception as e:
                self.logger.error(f"Error calculating SMA for {symbol}: {e}")
        
        elapsed = time.time() - start_time
        self.logger.info(f"SMA calculation completed in {elapsed:.2f}s for {calculated} symbols")
        
        self.sma_calculated = True
    
    def on_message(self, message):
        """WebSocket message handler"""
        try:
            if isinstance(message, dict):
                symbol = message.get('symbol')
                
                if not symbol:
                    return
                
                # Extract candle data
                candle_data = {
                    'symbol': symbol,
                    'ltp': message.get('ltp', 0),
                    'volume': message.get('volume', 0),
                    'open': message.get('open_price', message.get('ltp', 0)),
                    'high': message.get('high_price', message.get('ltp', 0)),
                    'low': message.get('low_price', message.get('ltp', 0)),
                    'close': message.get('ltp', 0),
                    'timestamp': datetime.now()
                }
                
                # Store current candle
                with self.data_lock:
                    self.current_candles[symbol] = candle_data
                
        except Exception as e:
            self.logger.error(f"Error processing WebSocket message: {e}")
    
    def on_error(self, error):
        """WebSocket error handler"""
        self.logger.error(f"WebSocket error: {error}")
    
    def on_close(self):
        """WebSocket close handler"""
        self.logger.warning("WebSocket connection closed")
        self.ws_running = False
    
    def start_websocket(self):
        """Initialize and start WebSocket connection"""
        self.logger.info("Starting WebSocket connection...")
        
        try:
            # Create WebSocket instance
            self.ws = data_ws.FyersDataSocket(
                access_token=self.access_token,
                log_path=config.LOG_FILE_PATH if config.ENABLE_DEBUG_LOGGING else "",
                litemode=False,
                write_to_file=False,
                reconnect=True,
                on_connect=self.on_connect,
                on_close=self.on_close,
                on_error=self.on_error,
                on_message=self.on_message
            )
            
            # Connect WebSocket
            self.ws.connect()
            self.ws_running = True
            
        except Exception as e:
            self.logger.error(f"Failed to start WebSocket: {e}")
            self.ws_running = False
    
    def on_connect(self):
        """WebSocket connection established handler"""
        self.logger.info("WebSocket connected successfully")
        
        # Subscribe to all symbols
        self.subscribe_symbols()
    
    def subscribe_symbols(self):
        """Subscribe to all symbols via WebSocket"""
        if not self.ws:
            return
        
        self.logger.info(f"Subscribing to {len(self.symbols)} symbols...")
        
        # Prepare symbol list for subscription
        symbol_list = [f"{symbol}" for symbol in self.symbols]
        
        # Subscribe in batches to avoid overload
        batch_size = 100
        for i in range(0, len(symbol_list), batch_size):
            batch = symbol_list[i:i+batch_size]
            
            try:
                # Subscribe to symbol data feed
                self.ws.subscribe(symbols=batch, data_type="SymbolUpdate")
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                self.logger.error(f"Error subscribing to batch {i//batch_size}: {e}")
        
        self.logger.info("Symbol subscription completed")
    
    def check_trigger_conditions(self, symbol: str, candle: Dict) -> bool:
        """Check if a candle meets all trigger conditions"""
        try:
            # Get volume SMA
            sma = self.volume_sma.get(symbol, 0)
            if sma == 0:
                return False
            
            ltp = candle['ltp']
            volume = candle['volume']
            open_price = candle['open']
            
            # Calculate metrics
            candle_value_crores = (ltp * volume) / 10000000  # Convert to crores
            volume_ratio = volume / sma if sma > 0 else 0
            price_change_pct = ((ltp - open_price) / open_price * 100) if open_price > 0 else 0
            
            # Check all conditions
            value_check = candle_value_crores >= config.MIN_CANDLE_VALUE_CRORES
            volume_check = volume_ratio >= config.VOLUME_MULTIPLIER
            momentum_check = abs(price_change_pct) >= config.MIN_PRICE_CHANGE_PERCENT
            
            if config.ENABLE_DEBUG_LOGGING and (value_check or volume_check or momentum_check):
                self.logger.debug(
                    f"{symbol}: Value={candle_value_crores:.2f}Cr, "
                    f"Vol={volume_ratio:.2f}x, Price={price_change_pct:.2f}%"
                )
            
            return value_check and volume_check and momentum_check
            
        except Exception as e:
            self.logger.error(f"Error checking conditions for {symbol}: {e}")
            return False
    
    def scan_market(self):
        """Main scanning loop to check all current candles"""
        while self.is_running:
            try:
                if not self.sma_calculated:
                    time.sleep(1)
                    continue
                
                # Copy current candles for processing
                with self.data_lock:
                    candles_to_check = dict(self.current_candles)
                
                # Check each candle
                for symbol, candle in candles_to_check.items():
                    if symbol in self.detected_symbols:
                        continue  # Already detected today
                    
                    if self.check_trigger_conditions(symbol, candle):
                        self.add_detection(symbol, candle)
                
                # Wait before next scan
                time.sleep(config.SCAN_REFRESH_INTERVAL)
                
            except Exception as e:
                self.logger.error(f"Error in scan loop: {e}")
                time.sleep(1)
    
    def add_detection(self, symbol: str, candle: Dict):
        """Add a newly detected stock to the results"""
        try:
            # Calculate all metrics
            ltp = candle['ltp']
            volume = candle['volume']
            open_price = candle['open']
            sma = self.volume_sma.get(symbol, 0)
            
            candle_value_crores = (ltp * volume) / 10000000
            volume_ratio = volume / sma if sma > 0 else 0
            price_change_pct = ((ltp - open_price) / open_price * 100) if open_price > 0 else 0
            
            detection = {
                'timestamp': datetime.now().strftime("%H:%M:%S"),
                'symbol': symbol.split(':')[-1],  # Clean symbol name
                'ltp': ltp,
                'volume': volume,
                'value_cr': candle_value_crores,
                'vol_ratio': volume_ratio,
                'price_change': price_change_pct,
                'full_symbol': symbol
            }
            
            with self.display_lock:
                self.detected_stocks.append(detection)
                self.detected_symbols.add(symbol)
            
            self.logger.info(
                f"DETECTION: {symbol} | Value: ₹{candle_value_crores:.2f}Cr | "
                f"Volume: {volume_ratio:.2f}x | Price: {price_change_pct:+.2f}%"
            )
            
            # Audio alert if enabled
            if config.ENABLE_AUDIO_ALERT:
                self.play_alert()
                
        except Exception as e:
            self.logger.error(f"Error adding detection: {e}")
    
    def play_alert(self):
        """Play audio alert (platform-specific)"""
        try:
            if sys.platform == 'win32':
                import winsound
                winsound.Beep(1000, 500)
            elif sys.platform == 'darwin':
                os.system('afplay /System/Library/Sounds/Glass.aiff')
            else:
                os.system('paplay /usr/share/sounds/freedesktop/stereo/bell.oga')
        except:
            pass
    
    def display_dashboard(self):
        """Display live dashboard in terminal"""
        while self.is_running:
            try:
                time.sleep(config.DASHBOARD_REFRESH_RATE)
                
                # Clear screen
                os.system('cls' if os.name == 'nt' else 'clear')
                
                # Header
                print("=" * 100)
                print("FYERS API v3 - INSTITUTIONAL FOOTPRINT SCANNER")
                print("=" * 100)
                print(f"Status: {'SCANNING' if self.sma_calculated else 'CALCULATING SMA...'} | "
                      f"Time: {datetime.now().strftime('%H:%M:%S')} | "
                      f"Symbols: {len(self.symbols)} | "
                      f"Detected: {len(self.detected_stocks)}")
                print("=" * 100)
                print()
                
                # Thresholds
                print(f"Thresholds: Value ≥ ₹{config.MIN_CANDLE_VALUE_CRORES}Cr | "
                      f"Volume ≥ {config.VOLUME_MULTIPLIER}x SMA | "
                      f"Momentum ≥ {config.MIN_PRICE_CHANGE_PERCENT}%")
                print()
                
                # Results table
                if self.detected_stocks:
                    with self.display_lock:
                        # Create table
                        table = PrettyTable()
                        table.field_names = [
                            "#", "Time", "Symbol", "LTP", "Volume", 
                            "Value (Cr)", "Vol Ratio", "Price %", "Action"
                        ]
                        
                        # Add rows (most recent first)
                        for idx, stock in enumerate(reversed(self.detected_stocks[-config.MAX_DISPLAY_ROWS:]), 1):
                            table.add_row([
                                idx,
                                stock['timestamp'],
                                stock['symbol'],
                                f"₹{stock['ltp']:.2f}",
                                f"{stock['volume']:,}",
                                f"₹{stock['value_cr']:.2f}",
                                f"{stock['vol_ratio']:.2f}x",
                                f"{stock['price_change']:+.2f}%",
                                f"[{idx}] Chart"
                            ])
                        
                        print(table)
                else:
                    print("No institutional footprints detected yet. Scanning in progress...")
                
                print()
                print("=" * 100)
                print("Press Ctrl+C to exit | Type number + Enter to open chart")
                print("=" * 100)
                
            except Exception as e:
                self.logger.error(f"Error updating dashboard: {e}")
    
    def open_chart(self, index: int):
        """Open TradingView chart for selected stock"""
        try:
            with self.display_lock:
                if 1 <= index <= len(self.detected_stocks):
                    stock = list(reversed(self.detected_stocks))[-index]
                    symbol = stock['full_symbol']
                    
                    # Format URL
                    chart_url = config.CHART_URL_TEMPLATE.format(symbol=symbol)
                    
                    # Open in browser
                    if config.BROWSER_PATH:
                        webbrowser.get(config.BROWSER_PATH).open(chart_url)
                    else:
                        webbrowser.open(chart_url)
                    
                    self.logger.info(f"Opened chart for {stock['symbol']}")
                    
        except Exception as e:
            self.logger.error(f"Error opening chart: {e}")
    
    def handle_user_input(self):
        """Handle keyboard input for chart opening"""
        while self.is_running:
            try:
                user_input = input()
                
                if user_input.strip().isdigit():
                    index = int(user_input.strip())
                    self.open_chart(index)
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                self.logger.error(f"Error handling input: {e}")
    
    def wait_for_market_open(self):
        """Wait until market opens to start SMA calculation"""
        target_time = datetime.strptime(config.MORNING_SMA_TIME, "%H:%M").time()
        
        while True:
            now = datetime.now().time()
            
            if now >= target_time:
                break
            
            wait_seconds = (
                datetime.combine(datetime.today(), target_time) - 
                datetime.combine(datetime.today(), now)
            ).total_seconds()
            
            self.logger.info(f"Waiting for {config.MORNING_SMA_TIME}. Time until start: {int(wait_seconds)}s")
            time.sleep(min(60, wait_seconds))
    
    def run(self):
        """Main execution flow"""
        try:
            # Fetch symbols
            self.symbols = self.fetch_nse_symbols()
            
            if not self.symbols:
                self.logger.error("No symbols found. Exiting.")
                return
            
            # Wait for market open time
            # self.wait_for_market_open()  # Uncomment for production
            
            # Calculate SMA baseline
            self.calculate_volume_sma()
            
            # Start WebSocket
            ws_thread = threading.Thread(target=self.start_websocket, daemon=True)
            ws_thread.start()
            
            # Wait for WebSocket to connect
            time.sleep(5)
            
            # Start scanning thread
            scan_thread = threading.Thread(target=self.scan_market, daemon=True)
            scan_thread.start()
            
            # Start display thread
            display_thread = threading.Thread(target=self.display_dashboard, daemon=True)
            display_thread.start()
            
            # Handle user input in main thread
            self.handle_user_input()
            
        except KeyboardInterrupt:
            self.logger.info("Received shutdown signal")
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Clean shutdown"""
        self.logger.info("Shutting down scanner...")
        self.is_running = False
        
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
        
        self.logger.info("Scanner stopped")


def main():
    """Entry point"""
    print("Initializing Fyers Market Scanner...")
    print()
    
    # Validate configuration
    if config.FYERS_APP_ID == "YOUR_APP_ID_HERE" or config.FYERS_ACCESS_TOKEN == "YOUR_ACCESS_TOKEN_HERE":
        print("ERROR: Please configure your Fyers API credentials in config.py")
        sys.exit(1)
    
    # Create and run scanner
    scanner = MarketScanner()
    scanner.run()


if __name__ == "__main__":
    main()
