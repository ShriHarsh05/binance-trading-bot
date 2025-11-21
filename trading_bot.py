import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException

# Setup logging to save data to a file
# I am logging both errors and info to track what the bot is doing
logging.basicConfig(
    filename='bot_log.txt',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class BinanceTestnetBot:
    def __init__(self, api_key, api_secret):
        # Connect to the Futures Testnet
        self.base_url = 'https://testnet.binancefuture.com'
        
        try:
            # We need to set testnet=True so the library knows to use the sandbox
            self.client = Client(api_key, api_secret, testnet=True)
            self.client.API_URL = self.base_url
            
            # Quick ping to make sure we are actually connected
            self.client.futures_ping()
            print("Successfully connected to Binance Futures Testnet!")
            logging.info("Bot started and connected to Testnet.")
            
        except Exception as e:
            print(f"Error connecting to Binance: {e}")
            logging.error(f"Connection failed: {e}")
            exit()

    # Helper to get the correct rounding precision for a symbol
    # If we don't do this, the API rejects orders with too many decimal places
    def get_precision(self, symbol):
        try:
            info = self.client.futures_exchange_info()
            for x in info['symbols']:
                if x['symbol'] == symbol:
                    return x['quantityPrecision'], x['pricePrecision']
        except:
            pass
        return 3, 2 # Default values just in case

    def place_order(self, symbol, side, order_type, qty, price=None):
        try:
            symbol = symbol.upper()
            side = side.upper()
            order_type = order_type.upper()
            
            # Get precision to round the numbers correctly
            qty_precision, price_precision = self.get_precision(symbol)
            
            # Round the quantity
            qty = round(float(qty), qty_precision)
            
            # Prepare the order parameters
            params = {
                'symbol': symbol,
                'side': side,
                'type': order_type,
                'quantity': qty
            }

            # Add price if it's a Limit order
            if order_type == 'LIMIT':
                if price is None:
                    print("Error: You must provide a price for Limit orders.")
                    return
                params['price'] = round(float(price), price_precision)
                params['timeInForce'] = 'GTC' # Good Till Cancelled

            print(f"Sending {side} order for {qty} {symbol}...")
            logging.info(f"Sending order: {params}")

            # Send to Binance
            response = self.client.futures_create_order(**params)
            
            print("Order successful!")
            print(f"Order ID: {response['orderId']}")
            print(f"Status: {response['status']}")
            logging.info(f"Order placed successfully: {response}")

        except BinanceAPIException as e:
            print(f"Binance API Error: {e.message}")
            logging.error(f"API Error: {e}")
        except Exception as e:
            print(f"An error occurred: {e}")
            logging.error(f"Unexpected error: {e}")

    def check_balance(self):
        try:
            balances = self.client.futures_account_balance()
            print("\n--- USDT Balance ---")
            for b in balances:
                if b['asset'] == 'USDT':
                    # Sometimes the key is 'balance' or 'withdrawAvailable'
                    total = b.get('balance', 0)
                    available = b.get('withdrawAvailable', b.get('availableBalance', 0))
                    print(f"Total: {total}")
                    print(f"Available: {available}")
                    logging.info(f"Balance checked. Available: {available}")
        except Exception as e:
            print(f"Could not get balance: {e}")

# Main part of the script
if __name__ == "__main__":
    
    # Credentials for Testnet
    # In a real app, I would use environment variables for safety
    API_KEY = "1OoIfpBMCcEPNwZe2v2Up80ossCLdvmeCpmgT3P7XRyE0KjERt5Ta3NJ4m43EIKO"
    SECRET_KEY = "0gCApdXwBaQ0HhnJBqeMl7JJK8jYhuVS2aNc1htaONC5rpzmoImQOAl5k4EyAOo3"

    bot = BinanceTestnetBot(API_KEY, SECRET_KEY)

    while True:
        print("\n1. Place Order")
        print("2. Check Balance")
        print("3. Exit")
        
        choice = input("Choose an option: ")

        if choice == '1':
            sym = input("Symbol (e.g. BTCUSDT): ")
            side = input("Side (BUY/SELL): ")
            type_order = input("Type (MARKET/LIMIT): ")
            amount = input("Quantity: ")
            
            price_input = None
            if type_order.upper() == 'LIMIT':
                price_input = input("Price: ")
            
            bot.place_order(sym, side, type_order, amount, price_input)

        elif choice == '2':
            bot.check_balance()

        elif choice == '3':
            break
        else:
            print("Invalid choice, try again.")