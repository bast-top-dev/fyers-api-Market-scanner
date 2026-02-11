#!/usr/bin/env python3
"""
Quick Start Script for Fyers Market Scanner
Helps with initial setup and validation
"""

import sys
import subprocess
import os


def print_banner():
    """Print welcome banner"""
    print("=" * 70)
    print("  FYERS MARKET SCANNER - QUICK START SETUP")
    print("=" * 70)
    print()


def check_python_version():
    """Check if Python version is adequate"""
    print("Checking Python version...", end=" ")
    if sys.version_info < (3, 8):
        print("❌")
        print("ERROR: Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    print(f"✓ ({sys.version.split()[0]})")
    return True


def install_dependencies():
    """Install required packages"""
    print("\nInstalling dependencies...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✓ All dependencies installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False


def check_config():
    """Check if configuration is set up"""
    print("\nChecking configuration...", end=" ")
    
    try:
        import config
        
        if (config.FYERS_APP_ID == "YOUR_APP_ID_HERE" or 
            config.FYERS_ACCESS_TOKEN == "YOUR_ACCESS_TOKEN_HERE"):
            print("⚠️  Not configured")
            print("\nWARNING: API credentials not set up!")
            print("Please edit config.py and add your Fyers API credentials:")
            print("  - FYERS_APP_ID")
            print("  - FYERS_ACCESS_TOKEN")
            return False
        
        print("✓")
        return True
        
    except ImportError:
        print("❌")
        print("ERROR: config.py not found")
        return False


def create_env_file():
    """Create .env file from template"""
    if not os.path.exists('.env') and os.path.exists('.env.example'):
        print("\nCreating .env file from template...", end=" ")
        try:
            with open('.env.example', 'r') as src:
                with open('.env', 'w') as dst:
                    dst.write(src.read())
            print("✓")
            print("Please edit .env file with your credentials")
        except Exception as e:
            print(f"❌ {e}")


def display_next_steps():
    """Show what to do next"""
    print("\n" + "=" * 70)
    print("  SETUP COMPLETE!")
    print("=" * 70)
    print("\nNext Steps:")
    print("1. Edit config.py and add your Fyers API credentials")
    print("2. Customize scanning parameters if needed (optional)")
    print("3. Run the scanner: python market_scanner.py")
    print("\nFor detailed instructions, see README.md")
    print("=" * 70)


def run_test_mode():
    """Ask if user wants to run in test mode"""
    print("\nWould you like to run a connectivity test? (y/n): ", end="")
    response = input().strip().lower()
    
    if response == 'y':
        print("\nRunning connectivity test...")
        try:
            import config
            from fyers_apiv3 import fyersModel
            
            fyers = fyersModel.FyersModel(
                client_id=config.FYERS_APP_ID,
                token=config.FYERS_ACCESS_TOKEN
            )
            
            # Try to get profile
            response = fyers.get_profile()
            
            if response.get('code') == 200:
                print("✓ API connection successful!")
                print(f"  Logged in as: {response.get('data', {}).get('name', 'Unknown')}")
            else:
                print(f"⚠️  API connection issue: {response}")
                
        except Exception as e:
            print(f"❌ Test failed: {e}")


def main():
    """Main setup flow"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\nPlease install dependencies manually:")
        print("  pip install -r requirements.txt")
        sys.exit(1)
    
    # Create .env file if needed
    create_env_file()
    
    # Check configuration
    config_ok = check_config()
    
    if config_ok:
        # Run test mode
        run_test_mode()
    
    # Show next steps
    display_next_steps()


if __name__ == "__main__":
    main()
