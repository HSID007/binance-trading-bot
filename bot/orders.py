import logging
from typing import Dict, Any, Optional
from .client import BinanceClient

logger = logging.getLogger("Orders")

def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None
) -> Dict[str, Any]:
    """
    Sends order request to Binance Futures Testnet REST API.
    Handles different order types and required parameters.
    """
    # Base params
    params: Dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity
    }

    # Additional logic based on order type
    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price is required for LIMIT orders.")
        params["price"] = price
        params["timeInForce"] = "GTC"  # Good 'Til Cancelled (standard default)
        
    elif order_type == "STOP_MARKET":
        if stop_price is None:
            raise ValueError("Stop Price is required for STOP_MARKET orders.")
        params["stopPrice"] = stop_price

    logger.info(
        f"Preparing {order_type} {side} order for {symbol}. "
        f"Qty: {quantity}, Price: {price}, StopPrice: {stop_price}"
    )

    # Call the client
    response = client.request(
        method="POST",
        path="/fapi/v1/order",
        params=params,
        signed=True
    )

    return response
