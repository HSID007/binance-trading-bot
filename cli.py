import os
import sys
import argparse
import logging
from dotenv import load_dotenv
from colorama import init, Fore, Style

# Load package modules
from bot.logging_config import setup_logging
from bot.client import BinanceClient, BinanceAPIError
from bot.orders import place_order
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    ValidationError
)

# Initialize colorama for colored outputs on all platforms including Windows CMD
init(autoreset=True)

logger = logging.getLogger("CLI")

def print_header():
    """Prints a beautiful CLI banner."""
    banner = f"""
{Fore.CYAN}{Style.BRIGHT}=============================================================
     Binance Futures USDT-M Testnet Trading Bot
============================================================={Style.RESET_ALL}"""
    print(banner)

def get_credentials():
    """Loads credentials from .env, env variables, or prompts user."""
    load_dotenv()
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        print(f"\n{Fore.YELLOW}[i] API Key or Secret not found in .env or Environment Variables.{Style.RESET_ALL}")
        print("Please enter them below (they will NOT be saved to disk):")
        if not api_key:
            api_key = input("Binance Testnet API Key: ").strip()
        if not api_secret:
            api_secret = input("Binance Testnet API Secret: ").strip()
            
    return api_key, api_secret

def print_order_summary(symbol, side, order_type, qty, price=None, stop_price=None):
    """Prints a summary of the requested order before placing it."""
    print(f"\n{Fore.BLUE}{Style.BRIGHT}>>> ORDER REQUEST SUMMARY <<<")
    print(f"{Fore.WHITE}• Symbol:     {Fore.YELLOW}{symbol}")
    print(f"{Fore.WHITE}• Side:       {Fore.GREEN if side == 'BUY' else Fore.RED}{side}")
    print(f"{Fore.WHITE}• Type:       {Fore.YELLOW}{order_type}")
    print(f"{Fore.WHITE}• Quantity:   {Fore.YELLOW}{qty}")
    if price is not None:
        print(f"{Fore.WHITE}• Limit Price: {Fore.YELLOW}{price}")
    if stop_price is not None:
        print(f"{Fore.WHITE}• Stop Price:  {Fore.YELLOW}{stop_price}")
    print(f"{Fore.BLUE}============================={Style.RESET_ALL}\n")

def print_response_details(res: dict):
    """Prints the formatted response details from the Binance API."""
    print(f"\n{Fore.GREEN}{Style.BRIGHT}>>> ORDER RESPONSE DETAILS <<<")
    print(f"{Fore.WHITE}• Order ID:     {Fore.GREEN}{res.get('orderId', 'N/A')}")
    print(f"{Fore.WHITE}• Status:       {Fore.CYAN}{res.get('status', 'N/A')}")
    print(f"{Fore.WHITE}• Executed Qty: {Fore.YELLOW}{res.get('executedQty', '0.0')}/{res.get('origQty', '0.0')}")
    
    # Try to extract average price
    avg_price = res.get('avgPrice')
    if avg_price and float(avg_price) > 0:
        print(f"{Fore.WHITE}• Avg Price:    {Fore.YELLOW}{avg_price}")
    else:
        # Fallback to general price
        price = res.get('price')
        if price and float(price) > 0:
            print(f"{Fore.WHITE}• Price:        {Fore.YELLOW}{price}")
            
    print(f"{Fore.WHITE}• Client Order: {Fore.WHITE}{res.get('clientOrderId', 'N/A')}")
    print(f"{Fore.GREEN}=============================={Style.RESET_ALL}\n")

def run_interactive():
    """Starts the interactive CLI prompt menu loop."""
    print_header()
    
    api_key, api_secret = get_credentials()
    if not api_key or not api_secret:
        print(f"{Fore.RED}Error: API Key and Secret are required to place orders.{Style.RESET_ALL}")
        sys.exit(1)
        
    client = BinanceClient(api_key=api_key, api_secret=api_secret)
    
    while True:
        try:
            print(f"\n{Fore.CYAN}--- MAIN MENU ---")
            print("1. Place MARKET Order")
            print("2. Place LIMIT Order")
            print("3. Place STOP_MARKET Order (Bonus)")
            print("4. Exit")
            choice = input(f"{Fore.YELLOW}Select an option (1-4): {Style.RESET_ALL}").strip()
            
            if choice == '4':
                print(f"{Fore.GREEN}Goodbye!{Style.RESET_ALL}")
                break
            
            if choice not in ('1', '2', '3'):
                print(f"{Fore.RED}Invalid option. Please choose 1, 2, 3, or 4.{Style.RESET_ALL}")
                continue
            
            # Map choice to order type
            order_type = "MARKET" if choice == '1' else "LIMIT" if choice == '2' else "STOP_MARKET"
            
            # Inputs and validations
            symbol = input("Enter symbol (e.g. BTCUSDT): ").strip()
            symbol = validate_symbol(symbol)
            
            side = input("Enter side (BUY/SELL): ").strip()
            side = validate_side(side)
            
            qty_input = input("Enter quantity: ").strip()
            qty = validate_quantity(qty_input)
            
            price = None
            stop_price = None
            
            if order_type == "LIMIT":
                price_input = input("Enter limit price: ").strip()
                price = validate_price(price_input, order_type)
            elif order_type == "STOP_MARKET":
                stop_price_input = input("Enter stop price: ").strip()
                stop_price = validate_quantity(stop_price_input)  # stopPrice must be positive float too
            
            # Print request summary
            print_order_summary(symbol, side, order_type, qty, price, stop_price)
            
            # Place order
            print(f"{Fore.CYAN}Sending request to Binance Futures Testnet...{Style.RESET_ALL}")
            res = place_order(
                client=client,
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=qty,
                price=price,
                stop_price=stop_price
            )
            
            print(f"{Fore.GREEN}{Style.BRIGHT}[SUCCESS] Order placed successfully!{Style.RESET_ALL}")
            print_response_details(res)
            
        except ValidationError as e:
            print(f"{Fore.RED}[Input Validation Error] {e}{Style.RESET_ALL}")
            logger.error(f"Input Validation Error: {e}")
        except BinanceAPIError as e:
            print(f"{Fore.RED}[Binance API Error] Code {e.code}: {e.msg}{Style.RESET_ALL}")
        except ConnectionError as e:
            print(f"{Fore.RED}[Network Error] {e}{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[Unexpected Error] {e}{Style.RESET_ALL}")
            logger.exception("An unexpected exception occurred:")

def main():
    setup_logging(log_file="trading_bot.log", level=logging.INFO)
    
    # Parse CLI Arguments
    parser = argparse.ArgumentParser(
        description="Binance Futures USDT-M Testnet Simplified Trading Bot CLI."
    )
    parser.add_argument("-s", "--symbol", help="Trading pair (e.g. BTCUSDT)")
    parser.add_argument("-d", "--side", choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument("-t", "--type", choices=["MARKET", "LIMIT", "STOP_MARKET", "market", "limit", "stop_market"], help="Order type")
    parser.add_argument("-q", "--quantity", help="Quantity of contract/asset to trade")
    parser.add_argument("-p", "--price", help="Limit price (Required for LIMIT order)")
    parser.add_argument("-x", "--stop-price", help="Stop trigger price (Required for STOP_MARKET order)")
    parser.add_argument("-i", "--interactive", action="store_true", help="Launch in interactive mode")
    
    args = parser.parse_args()
    
    # If interactive flag is passed OR no arguments are passed at all, run in interactive mode
    if args.interactive or len(sys.argv) == 1:
        run_interactive()
        return

    # Non-interactive CLI Argument validation
    try:
        if not args.symbol or not args.side or not args.type or not args.quantity:
            parser.error("The following arguments are required: --symbol, --side, --type, --quantity. Or run without args for Interactive Mode.")
            
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.type)
        qty = validate_quantity(args.quantity)
        
        price = None
        if order_type == "LIMIT":
            price = validate_price(args.price, order_type)
            
        stop_price = None
        if order_type == "STOP_MARKET":
            if not args.stop_price:
                raise ValidationError("Stop price is required for STOP_MARKET orders.")
            stop_price = validate_quantity(args.stop_price)
            
        # Get credentials
        api_key, api_secret = get_credentials()
        if not api_key or not api_secret:
            print(f"{Fore.RED}Error: API credentials are required.{Style.RESET_ALL}")
            sys.exit(1)
            
        client = BinanceClient(api_key=api_key, api_secret=api_secret)
        
        print_order_summary(symbol, side, order_type, qty, price, stop_price)
        
        print(f"{Fore.CYAN}Sending request to Binance Futures Testnet...{Style.RESET_ALL}")
        res = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=qty,
            price=price,
            stop_price=stop_price
        )
        
        print(f"{Fore.GREEN}{Style.BRIGHT}[SUCCESS] Order placed successfully!{Style.RESET_ALL}")
        print_response_details(res)
        
    except ValidationError as e:
        print(f"{Fore.RED}[Input Validation Error] {e}{Style.RESET_ALL}")
        logger.error(f"Input Validation Error: {e}")
        sys.exit(1)
    except BinanceAPIError as e:
        print(f"{Fore.RED}[Binance API Error] Code {e.code}: {e.msg}{Style.RESET_ALL}")
        sys.exit(1)
    except ConnectionError as e:
        print(f"{Fore.RED}[Network/Connection Error] {e}{Style.RESET_ALL}")
        sys.exit(1)
    except Exception as e:
        print(f"{Fore.RED}[Unexpected Error] {e}{Style.RESET_ALL}")
        logger.exception("An unexpected exception occurred:")
        sys.exit(1)

if __name__ == "__main__":
    main()
