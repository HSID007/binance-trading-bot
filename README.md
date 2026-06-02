# Binance Futures Testnet Trading Bot

A simplified, robust, and clean Python Command Line Interface (CLI) trading bot to place orders on the Binance Futures Testnet (USDT-M).

This project demonstrates a production-ready application design, clean architectural separation (CLI/Validation/Client layers), complete input verification, and comprehensive API request/response logging.

---

## Features

- **Standard Order Types:** Support for `MARKET` and `LIMIT` orders.
- **Bonus Order Type:** Support for `STOP_MARKET` orders.
- **Dual Operations:** Support for both `BUY` and `SELL` sides.
- **Enhanced CLI UX:** Supports a rich interactive CLI menu with color-coded alerts and input validation.
- **Flexible execution:** Accepts inputs via command-line arguments or via interactive console prompts.
- **Robust Client Signing:** Built-in HMAC-SHA256 signature verification matching Binance's API requirements.
- **Automatic Server Time Synchronization:** Syncs local clock offset with Binance's server time to avoid `Timestamp out of recvWindow` exceptions.
- **Mock Mode:** Allows testing the application workflow and validating commands without entering real credentials.

---

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py            # Signed HMAC-SHA256 Binance Testnet API Client
    orders.py            # Handles mapping and placement of order types
    validators.py        # Input parameter validations and custom exceptions
    logging_config.py    # Structured file logging & clean CLI terminal logging
  cli.py                 # Main CLI entrypoint (CLI arguments & interactive loop)
  .env                   # Local environmental configuration (API credentials, Mock flag)
  requirements.txt       # Python dependencies
  trading_bot.log        # Generated log files (contains detailed API calls)
  README.md              # Project documentation
```

---

## Setup Instructions

### 1. Prerequisites
Ensure you have Python 3.8+ installed.

### 2. Clone and Setup Environment
Navigate to the directory and install dependencies:
```bash
pip install -r requirements.txt
```

### 3. Configure API Credentials
Create a `.env` file in the `trading_bot/` root directory (a sample `.env` is initialized automatically):
```env
BINANCE_API_KEY=your_actual_binance_testnet_api_key
BINANCE_API_SECRET=your_actual_binance_testnet_api_secret
MOCK_BINANCE=false
```
*Note: If you set `MOCK_BINANCE=true`, the application will run in simulated response mode, allowing you to try the CLI syntax or interactive mode without submitting live requests to Binance servers.*

---

## Running Examples

### 1. Interactive Menu Mode (Recommended)
Simply launch `cli.py` without arguments:
```bash
python cli.py
```
This launches a colorful prompt-driven menu with validation warnings and status indicators.

### 2. Non-interactive CLI Mode
You can place orders directly using command line arguments.

#### Place a MARKET Buy Order:
```bash
python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.01
```

#### Place a LIMIT Sell Order:
```bash
python cli.py -s BTCUSDT -d SELL -t LIMIT -q 0.02 -p 35500
```

#### Place a STOP_MARKET Sell Order:
```bash
python cli.py -s BTCUSDT -d SELL -t STOP_MARKET -q 0.01 -x 33000
```

To see all options, run:
```bash
python cli.py --help
```

---

## Logging System

- Logging is configured globally in `bot/logging_config.py`.
- **Console Output:** Formatted dynamically with color tags (`colorama`) to show clear Success/Fail messages, validation errors, and requests.
- **Log File (`trading_bot.log`):** Automatically logs full timestamped actions including HTTP methods, URL queries, request parameters (with signatures masked for security), response status codes, and server JSON responses.
