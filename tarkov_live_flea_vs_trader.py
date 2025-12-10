import argparse
import os
import sys
from typing import Any, Dict, List, Set

import requests

API_URL = "https://api.tarkov-market.app/api/v1/items/all"


def get_api_key() -> str:
    api_key = os.environ.get("TARKOV_MARKET_API_KEY")
    if not api_key:
        print(
            "Missing API key. Please set TARKOV_MARKET_API_KEY environment variable.",
            file=sys.stderr,
        )
        sys.exit(1)
    return api_key


def fetch_all_items(api_key: str) -> List[Dict[str, Any]]:
    response = requests.get(API_URL, headers={"x-api-key": api_key})
    if response.status_code != 200:
        raise RuntimeError(
            f"Request failed with status {response.status_code}: {response.text}"
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise RuntimeError(f"Failed to parse JSON response: {exc}") from exc

    if not isinstance(data, list):
        raise RuntimeError("Unexpected response format: expected a list of items.")

    return data


def compute_profit_rows(
    items: List[Dict[str, Any]],
    min_profit: int,
    include_tags: Set[str],
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []

    for item in items:
        flea_price = item.get("price")
        trader_price = item.get("traderPrice")

        if flea_price is None or flea_price <= 0:
            continue
        if trader_price is None or trader_price <= 0:
            continue

        profit = trader_price - flea_price
        if profit <= 0 or profit < min_profit:
            continue

        tags = set(item.get("tags") or [])
        if include_tags and not (tags & include_tags):
            continue

        rows.append(
            {
                "name": item.get("shortName") or item.get("name") or "Unknown item",
                "full_name": item.get("name") or item.get("shortName") or "Unknown item",
                "trader": item.get("traderName") or "Unknown trader",
                "trader_price": trader_price,
                "flea_price": flea_price,
                "profit": profit,
            }
        )

    rows.sort(key=lambda x: x["profit"], reverse=True)
    return rows


def print_table(rows: List[Dict[str, Any]], limit: int) -> None:
    if not rows:
        print("No items found where a trader beats the live flea price.")
        return

    header = (
        f"{'PROFIT':>10} | {'TRADER':<12} | {'TRADER ₽':>12} | "
        f"{'FLEA ₽':>10} | NAME"
    )
    print(header)
    print("-" * len(header))

    for row in rows[:limit]:
        print(
            f"{row['profit']:>10,.0f} | "
            f"{row['trader']:<12} | "
            f"{row['trader_price']:>12,.0f} | "
            f"{row['flea_price']:>10,.0f} | "
            f"{row['name']}"
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compare live Tarkov flea prices vs trader prices."
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=50,
        help="Number of top profitable items to display (default: 50).",
    )
    parser.add_argument(
        "--min-profit",
        type=int,
        default=0,
        help="Minimum profit in RUB required to include an item (default: 0).",
    )
    parser.add_argument(
        "--include-tags",
        type=str,
        default="",
        help="Comma-separated list of tags to include (any match).",
    )
    return parser.parse_args()


def parse_tags(tag_arg: str) -> Set[str]:
    tags = {tag.strip().lower() for tag in tag_arg.split(",") if tag.strip()}
    return tags


def main() -> None:
    args = parse_args()
    include_tags = parse_tags(args.include_tags)

    api_key = get_api_key()
    print("Fetching live Tarkov Market data...")
    items = fetch_all_items(api_key)
    rows = compute_profit_rows(items, args.min_profit, include_tags)
    print_table(rows, args.limit)


if __name__ == "__main__":
    main()
