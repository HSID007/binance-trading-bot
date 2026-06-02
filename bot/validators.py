import re

class ValidationError(Exception):
    """Exception raised for errors in the input validation."""
    pass

def validate_symbol(symbol: str) -> str:
    """Validates and returns the standardized uppercase symbol."""
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    
    clean_symbol = symbol.strip().upper()
    # Binance symbols are alphanumeric. Typically they end with USDT, BUSD, USDC, etc.
    if not re.match(r"^[A-Z0-9]{3,15}$", clean_symbol):
        raise ValidationError(
            f"Invalid symbol format: '{symbol}'. "
            f"Must be alphanumeric (3-15 chars, e.g., BTCUSDT)."
        )
    return clean_symbol

def validate_side(side: str) -> str:
    """Validates the order side (BUY or SELL)."""
    if not side:
        raise ValidationError("Side cannot be empty.")
    
    clean_side = side.strip().upper()
    if clean_side not in ("BUY", "SELL"):
        raise ValidationError(f"Invalid side: '{side}'. Must be 'BUY' or 'SELL'.")
    return clean_side

def validate_order_type(order_type: str) -> str:
    """Validates the order type."""
    if not order_type:
        raise ValidationError("Order type cannot be empty.")
    
    clean_type = order_type.strip().upper()
    allowed_types = ("MARKET", "LIMIT", "STOP_MARKET")
    if clean_type not in allowed_types:
        raise ValidationError(
            f"Invalid order type: '{order_type}'. "
            f"Must be one of {', '.join(allowed_types)}."
        )
    return clean_type

def validate_quantity(quantity: str) -> float:
    """Validates quantity is a positive float."""
    try:
        val = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Quantity '{quantity}' must be a valid number.")
    
    if val <= 0:
        raise ValidationError(f"Quantity {val} must be greater than zero.")
    return val

def validate_price(price: str, order_type: str) -> float:
    """Validates price for LIMIT orders."""
    order_type_upper = order_type.upper()
    
    # LIMIT and STOP_MARKET (if we use price) or other conditions
    if order_type_upper == "LIMIT":
        if not price:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            val = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Price '{price}' must be a valid number.")
        
        if val <= 0:
            raise ValidationError(f"Price {val} must be greater than zero.")
        return val
    else:
        # For MARKET orders, price is not needed, return None/0.0
        if price:
            try:
                # If provided, still validate it's positive if they pass it
                val = float(price)
                if val <= 0:
                    raise ValidationError(f"Price {val} must be greater than zero.")
                return val
            except (ValueError, TypeError):
                raise ValidationError(f"Price '{price}' must be a valid number.")
        return None
