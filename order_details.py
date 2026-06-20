"""Groww order details fetcher using the Python SDK.

Install the SDK first:
    pip install growwapi

The script reads the access token from GROWW_API_AUTH_TOKEN or from --access-token.
Example:
    python order_details.py --access-token YOUR_TOKEN --order-id GMK39038RDT490CCVRO --segment CASH
"""

import argparse
import os

from growwapi import GrowwAPI

try:
    import pandas as pd
except ImportError:
    pd = None

try:
    from tabulate import tabulate
except ImportError:
    tabulate = None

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


def print_order_detail(order_detail: dict) -> None:
    if pd is not None:
        # Create DataFrame with Field and Value columns for better readability
        df = pd.DataFrame(
            [(k, v) for k, v in order_detail.items()],
            columns=["Field", "Value"]
        )
        print("\n" + "="*80)
        print("ORDER DETAILS")
        print("="*80)
        print(df.to_string(index=False))
        print("="*80 + "\n")
        return

    if tabulate is not None:
        rows = [[k, v] for k, v in order_detail.items()]
        print("\n" + tabulate(rows, headers=["Field", "Value"], tablefmt="grid") + "\n")
        return

    print("Order detail response:")
    max_key = max((len(str(k)) for k in order_detail.keys()), default=0)
    for key, value in order_detail.items():
        print(f"{key.ljust(max_key)} : {value}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Groww order details via the Python SDK.")
    parser.add_argument(
        "--access-token",
        help="Groww access token. If omitted, the GROWW_API_AUTH_TOKEN environment variable is used.",
    )
    parser.add_argument(
        "--order-id",
        help="Groww order ID (groww_order_id) to fetch details for.",
    )
    parser.add_argument(
        "--segment",
        help="Trading segment for the order, such as CASH, FNO, or COMMODITY.",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=10,
        help="Number of orders to fetch when looking up the latest order.",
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

        order_id = args.order_id
        segment = args.segment

        if not order_id or not segment:
            print("No order ID/segment provided. Fetching latest available order from order list...")
            order_list_response = groww.get_order_list(
                page=0,
                page_size=args.page_size,
                segment=segment if segment else None,
                timeout=args.timeout,
            )

            order_list = None
            if isinstance(order_list_response, dict):
                order_list = order_list_response.get("order_list") or order_list_response.get("orders")

            if not order_list:
                print("No orders available in the account.")
                return

            first_order = order_list[0]
            order_id = first_order.get("groww_order_id")
            segment = first_order.get("segment")

            print("Using order:")
            print(first_order)

        if not order_id or not segment:
            raise ValueError("Unable to determine order ID or segment for order detail lookup.")

        order_detail = groww.get_order_detail(
            groww_order_id=order_id,
            segment=segment,
            timeout=args.timeout,
        )

        if isinstance(order_detail, dict):
            print_order_detail(order_detail)
        else:
            print(order_detail)

    except Exception as exc:
        print("Failed to fetch order details:", exc)


if __name__ == "__main__":
    main()
