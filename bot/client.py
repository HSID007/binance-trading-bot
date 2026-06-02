import hmac
import hashlib
import time
import logging
import requests
from urllib.parse import urlencode
from typing import Dict, Any, Optional

logger = logging.getLogger("BinanceClient")

class BinanceAPIError(Exception):
    """Exception raised for errors returned by the Binance API."""
    def __init__(self, status_code: int, response_json: Dict[str, Any]):
        self.status_code = status_code
        self.code = response_json.get("code", -1)
        self.msg = response_json.get("msg", "Unknown error")
        super().__init__(f"Binance API Error {status_code}: [{self.code}] {self.msg}")

class BinanceClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        base_url: str = "https://testnet.binancefuture.com"
    ):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip('/')
        
        # Validate that credentials are set if we attempt signed requests
        logger.debug(f"BinanceClient initialized with base_url={self.base_url}")

    def _get_server_time_offset(self) -> int:
        """Calculates difference between local time and Binance server time."""
        try:
            url = f"{self.base_url}/fapi/v1/time"
            logger.debug(f"Fetching server time from: {url}")
            start_time = int(time.time() * 1000)
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            server_time = response.json().get("serverTime")
            end_time = int(time.time() * 1000)
            
            # Estimate latency
            latency = (end_time - start_time) // 2
            offset = server_time - (start_time + latency)
            logger.debug(f"Server time: {server_time}, Local time: {start_time}, Offset: {offset}ms")
            return offset
        except Exception as e:
            logger.warning(f"Could not fetch server time for synchronization: {e}. Defaulting to 0 offset.")
            return 0

    def _sign_payload(self, params: Dict[str, Any]) -> str:
        """Signs query parameters with HMAC-SHA256."""
        if not self.api_secret:
            raise ValueError("API Secret must be provided to sign requests.")
        
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        return signature

    def request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False
    ) -> Dict[str, Any]:
        """Sends HTTP request to Binance Futures API."""
        url = f"{self.base_url}{path}"
        params = params or {}
        
        # Prepare headers
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
        }
        
        if signed:
            if not self.api_key or not self.api_secret:
                raise ValueError("Both API Key and API Secret must be configured for signed requests.")
            
            headers["X-MBX-APIKEY"] = self.api_key
            
            # Sync timestamp with server time to avoid Timestamp errors (Mandatory on Binance API)
            offset = self._get_server_time_offset()
            params["timestamp"] = int(time.time() * 1000) + offset
            params["recvWindow"] = 5000
            
            # Generate signature
            params["signature"] = self._sign_payload(params)

        # Logging request
        masked_params = params.copy()
        if "signature" in masked_params:
            masked_params["signature"] = masked_params["signature"][:8] + "..."
            
        logger.info(f"API Request: {method.upper()} {path} | Params: {masked_params}")

        # Check for MOCK_BINANCE environment variable
        import os
        if os.getenv("MOCK_BINANCE", "").lower() == "true":
            logger.info("MOCK MODE ENABLED: Simulating API response locally.")
            mock_resp = {
                "orderId": int(time.time()),
                "symbol": params.get("symbol", "BTCUSDT"),
                "status": "NEW" if params.get("type") == "LIMIT" else "FILLED",
                "clientOrderId": f"mock_{int(time.time() * 1000)}",
                "price": str(params.get("price", "0.0")),
                "avgPrice": str(params.get("price", "35000.00")) if params.get("type") == "MARKET" else "0.0",
                "origQty": str(params.get("quantity", "0.0")),
                "executedQty": "0.0" if params.get("type") == "LIMIT" else str(params.get("quantity", "0.0")),
                "cumQuote": "0.0",
                "timeInForce": params.get("timeInForce", "GTC"),
                "type": params.get("type", "LIMIT"),
                "side": params.get("side", "BUY")
            }
            logger.info("API Response Status: 200 (MOCK)")
            logger.debug(f"API Response Body: {mock_resp}")
            return mock_resp

        try:
            if method.upper() == "GET":
                response = requests.get(url, params=params, headers=headers, timeout=15)
            elif method.upper() == "POST":
                # POST payload should be URL-encoded form data
                response = requests.post(url, data=params, headers=headers, timeout=15)
            elif method.upper() == "DELETE":
                response = requests.delete(url, data=params, headers=headers, timeout=15)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            # Logging response
            logger.info(f"API Response Status: {response.status_code}")
            logger.debug(f"API Response Body: {response.text}")

            if response.status_code != 200:
                try:
                    err_json = response.json()
                    raise BinanceAPIError(response.status_code, err_json)
                except ValueError:
                    raise BinanceAPIError(response.status_code, {"code": -1, "msg": response.text})

            return response.json()

        except requests.exceptions.RequestException as e:
            logger.error(f"Network error or request timeout: {e}")
            raise ConnectionError(f"Network error occurred during API request: {e}")
        except Exception as e:
            if not isinstance(e, BinanceAPIError):
                logger.error(f"Unexpected error: {e}")
            raise e
