def normalize_stock_code(code: str) -> str:
    """
    Normalizes a stock code to the canonical format (e.g., 'sh.600000').
    - If it already has a prefix, returns it as is.
    - If it's a 6-digit code, adds 'sh.' or 'sz.' based on leading digits.
    """
    code = code.strip().lower()
    if code.startswith('sh.') or code.startswith('sz.'):
        return code

    if code.isdigit() and len(code) == 6:
        if code.startswith('6'):
            return f"sh.{code}"
        elif code.startswith('0') or code.startswith('3'):
            return f"sz.{code}"
        # Add other rules for Beijing stock exchange etc. if needed
    
    # If it doesn't match any rule, return it as is and let the backend handle potential errors.
    return code


def normalize_crypto_symbol(symbol: str) -> str:
    """
    Normalizes a crypto symbol.
    - Converts to uppercase.
    - If only a base currency is provided (e.g., 'btc'), appends '-USDT'.
    """
    symbol = symbol.strip().upper()

    if symbol.endswith('-SWAP'):
        # Handles BTC-SWAP -> BTC-USDT-SWAP
        # Check if it already has a quote, e.g. BTC-USD-SWAP
        parts = symbol.split('-')
        if len(parts) == 2: # Only base and SWAP, e.g. "BTC-SWAP"
            return f"{parts[0]}-USDT-SWAP"
        return symbol # Already fully specified like "BTC-USD-SWAP"
    
    if '-' not in symbol:
        # Handles BTC -> BTC-USDT
        return f"{symbol}-USDT"
    
    return symbol


def complete_watchlist_stock(ctx, param, incomplete):
    """
    Shell completion function for stock tickers from the watchlist.
    """
    from ccli.workspace.manager import Workspace
    try:
        # We need to find the workspace without failing if it doesn't exist
        ws_path = Workspace._find_workspace()
        if not ws_path:
            return []
        
        workspace = Workspace(ws_path)
        stocks = workspace.securities.get('stock', [])
        return [s for s in stocks if s.startswith(incomplete)]
    except Exception:
        # Fail silently if anything goes wrong during completion
        return []


def complete_watchlist_crypto(ctx, param, incomplete):
    """
    Shell completion function for crypto symbols from the watchlist.
    """
    from ccli.workspace.manager import Workspace
    try:
        ws_path = Workspace._find_workspace()
        if not ws_path:
            return []
        
        workspace = Workspace(ws_path)
        cryptos = workspace.securities.get('crypto', [])
        return [c for c in cryptos if c.startswith(incomplete)]
    except Exception:
        return []

def format_price(price: float, currency: str = "USD") -> str:
    """
    Formats a price using scientific notation for very small values,
    or fixed-point otherwise.
    """
    if price == 0:
        return f"0.0000 {currency}"

    # If standard 4-decimal formatting would result in "0.0000", use scientific notation
    if f"{price:.4f}" == "0.0000":
        return f"{price:.2e} {currency}"
    
    # For CNY, typically 2 decimal places
    if currency == "CNY":
        return f"{price:.2f} {currency}"
    
    # Default for USD and other cryptos
    return f"{price:.4f} {currency}"

def parse_human_readable_value(value_str: str) -> float:
    """Converts a string like '50M' or '1B' to a float."""
    if not isinstance(value_str, str):
        return float(value_str)
    
    multipliers = {
        'K': 1_000,
        'M': 1_000_000,
        'B': 1_000_000_000,
    }
    value_str = value_str.upper()
    for suffix, multiplier in multipliers.items():
        if value_str.endswith(suffix):
            return float(value_str[:-1]) * multiplier
    return float(value_str)
