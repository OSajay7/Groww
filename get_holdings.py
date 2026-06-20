"""Groww holdings fetcher using the Python SDK.

Install the SDK first:
    pip install growwapi

The script reads the access token from the GROWW_API_AUTH_TOKEN environment
variable or from the --access-token command line argument.
"""

import argparse
import os

from growwapi import GrowwAPI

DEFAULT_ACCESS_TOKEN = (
    "eyJraWQiOiJaTUtjVXciLCJhbGciOiJFUzI1NiJ9.eyJleHAiOjE3ODIwMDE4MDAsImlhdCI6MTc4MTk3NDk0MiwibmJmIjoxNzgxOTc0OTQyLCJzdWIiOiJ7XCJ0b2tlblJlZklkXCI6XCIzNzQ4ZDk2Yy0wOWMyLTRkNWUtOThjOS0zYWQ5YzIxZDk2ZTVcIixcInZlbmRvckludGVncmF0aW9uS2V5XCI6XCJlMzFmZjIzYjA4NmI0MDZjODg3NGIyZjZkODQ5NTMxM1wiLFwidXNlckFjY291bnRJZFwiOlwiNDhiNDAzMDMtNGJmNi00ZTdlLTk2YTktMjNmOWM0MmEzOTk4XCIsXCJkZXZpY2VJZFwiOlwiNzg2NjQyMzktYjIyYy01OTc4LWFlYmItMWQ3NDJkMWQwYzI4XCIsXCJzZXNzaW9uSWRcIjpcIjc2MWFiYTAyLTdlMGYtNDJmZi1iMzkxLTY1Mzk4NzIzMTMzNFwiLFwiYWRkaXRpb25hbERhdGFcIjpcIno1NC9NZzltdjE2WXdmb0gvS0EwYktueHZqVjROZ0NlUjZwVjJwU3VNaXBSTkczdTlLa2pWZDNoWjU1ZStNZERhWXBOVi9UOUxIRmtQejFFQisybTdRPT1cIixcInJvbGVcIjpcIm9yZGVyLWJhc2ljLG5vbl90cmFkaW5nLWJhc2ljLG9yZGVyX3JlYWRfb25seS1iYXNpY1wiLFwic291cmNlSXBBZGRyZXNzXCI6XCIyMDIuMTQxLjMwLjEsMTcyLjY5LjIwMy4xMjcsMzUuMjQxLjIzLjEyM1wiLFwidHdvRmFFeHBpcnlUc1wiOjE3ODIwMDE4MDAwMDAsXCJ2ZW5kb3JOYW1lXCI6XCJncm93d0FwaVwifSIsImlzcyI6ImFwZXgtYXV0aC1wcm9kLWFwcCJ9.9RZMtJQIyzNOlPBG5mJL_2zcMp4nK3wrt6AXFrD3_q27oyIR2JXza3cebg6bxSnhleTpls48KxtVnPvqW6W1fw"
)


def load_access_token(cli_token: str | None) -> str:
    token = cli_token or os.getenv("GROWW_API_AUTH_TOKEN") or DEFAULT_ACCESS_TOKEN
    if not token:
        raise ValueError(
            "Access token not provided. Set GROWW_API_AUTH_TOKEN or use --access-token."
        )
    return token


def format_holdings(holdings_response: dict) -> None:
    holdings = holdings_response.get("holdings")
    if not holdings:
        print("No holdings data found in the response.")
        return

    print("\nHoldings:")
    for item in holdings:
        print(
            "- Symbol: {trading_symbol} | ISIN: {isin} | Qty: {quantity} | "
            "Avg: {average_price} | Free: {demat_free_quantity} | "
            "Pledged: {pledge_quantity}".format(**{k: item.get(k) for k in [
                "trading_symbol",
                "isin",
                "quantity",
                "average_price",
                "demat_free_quantity",
                "pledge_quantity",
            ]})
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Groww holdings via the Python SDK.")
    parser.add_argument(
        "--access-token",
        help="Groww access token. If omitted, the GROWW_API_AUTH_TOKEN environment variable is used.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=5,
        help="Request timeout in seconds.",
    )
    args = parser.parse_args()

    try:
        token = load_access_token(args.access_token)
        groww = GrowwAPI(token)

        holdings_response = groww.get_holdings_for_user(timeout=args.timeout)
        print("Holdings response:")
        print(holdings_response)

        if isinstance(holdings_response, dict):
            format_holdings(holdings_response)

    except Exception as exc:
        print("Failed to fetch holdings:", exc)


if __name__ == "__main__":
    main()
