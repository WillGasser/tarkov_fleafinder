import requests

API_URL = "https://api.tarkov.dev/graphql"

# Known traders in Tarkov; used to filter out flea market and other sources.
TRADER_SOURCES = {
    "prapor",
    "therapist",
    "fence",
    "skier",
    "peacekeeper",
    "mechanic",
    "ragman",
    "jaeger",
    "lightkeeper",
}

GRAPHQL_QUERY = """
query FetchItems {
  items {
    id
    name
    shortName
    avg24hPrice
    sellFor {
      price
      source
    }
  }
}
"""


def fetch_items():
    """Fetch all items from tarkov.dev with flea and trader price info."""
    response = requests.post(
        API_URL,
        json={"query": GRAPHQL_QUERY},
        headers={"Content-Type": "application/json"},
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Request failed with status {response.status_code}: {response.text}"
        )

    payload = response.json()

    if "errors" in payload:
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")

    items = payload.get("data", {}).get("items")
    if items is None:
        raise RuntimeError("No items returned from API response.")

    return items


def best_trader_offer(sell_for):
    """Return the best trader offer dict with price and source, or None."""
    best = None
    for offer in sell_for or []:
        source = offer.get("source")
        price = offer.get("price")

        if not source or price is None:
            continue

        if source.lower() not in TRADER_SOURCES:
            continue

        if price <= 0:
            continue

        if best is None or price > best["price"]:
            best = {"price": price, "source": source}

    return best


def find_profitable_items(items):
    profitable = []

    for item in items:
        flea_price = item.get("avg24hPrice")
        if not flea_price or flea_price <= 0:
            continue

        trader_offer = best_trader_offer(item.get("sellFor"))
        if not trader_offer:
            continue

        profit = trader_offer["price"] - flea_price
        if profit <= 0:
            continue

        profitable.append(
            {
                "name": item.get("shortName") or item.get("name") or "Unknown item",
                "trader": trader_offer["source"],
                "trader_price": trader_offer["price"],
                "flea_price": flea_price,
                "profit": profit,
            }
        )

    profitable.sort(key=lambda x: x["profit"], reverse=True)
    return profitable


def print_table(profitable_items):
    if not profitable_items:
        print("No items found where a trader beats the flea price.")
        return

    header = (
        f"{'Profit':>10} | {'Trader':<12} | {'Trader Price':>13} | "
        f"{'Flea Price':>10} | Item"
    )
    print(header)
    print("-" * len(header))

    for entry in profitable_items:
        print(
            f"{entry['profit']:>10,.0f} | "
            f"{entry['trader']:<12} | "
            f"{entry['trader_price']:>13,.0f} | "
            f"{entry['flea_price']:>10,.0f} | "
            f"{entry['name']}"
        )


def main():
    print("Fetching Tarkov item data from tarkov.dev...")
    items = fetch_items()
    profitable_items = find_profitable_items(items)
    print_table(profitable_items)


if __name__ == "__main__":
    main()
