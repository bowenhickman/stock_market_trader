"""
alpaca_client.py

Submit paper trade orders to Alpaca.
"""

import requests
from config import ALPACA_API_KEY, ALPACA_API_SECRET, ALPACA_BASE_URL

HEADERS = {
    "APCA-API-KEY-ID": ALPACA_API_KEY,
    "APCA-API-SECRET-KEY": ALPACA_API_SECRET,
    "Content-Type": "application/json",
}


def submit_order(symbol: str, qty: int, side: str,
                 type_: str = "market", time_in_force: str = "day") -> None:
    """
    Submit a paper order to Alpaca.
    side should be 'buy' or 'sell'.
    """
    url = f"{ALPACA_BASE_URL}/v2/orders"  # contains "paper"
    payload = {
        "symbol": symbol,
        "qty": qty,
        "side": side,
        "type": type_,
        "time_in_force": time_in_force,
    }

    resp = requests.post(url, headers=HEADERS, json=payload)
    if resp.status_code != 200:
        print("Order error:", resp.status_code, resp.text)
    else:
        print("Submitted order:", resp.json())
