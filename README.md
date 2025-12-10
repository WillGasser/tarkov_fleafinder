# Tarkov Flea vs Trader Finder

Two small helpers to spot when selling to a trader beats selling on the flea market.

## Requirements

- Python 3.8+
- `pip install -r requirements.txt`

## Scripts

### Live prices via Tarkov Market

`tarkov_live_flea_vs_trader.py` uses the Tarkov Market REST API for current flea and trader prices.

Usage:
```bash
export TARKOV_MARKET_API_KEY=your_api_key
python tarkov_live_flea_vs_trader.py --limit 50 --min-profit 0 --include-tags ammo,barter
```

Options:
- `--limit N` (default 50): number of rows to display.
- `--min-profit X` (default 0): minimum profit in RUB to include.
- `--include-tags TAG1,TAG2`: only show items that have any of the provided tags.

### Historical/graph data via tarkov.dev

`tarkov_flea_vs_trader.py` uses the tarkov.dev GraphQL API and `avg24hPrice` for flea pricing.

Run:
```bash
python tarkov_flea_vs_trader.py
```

This prints items where the best trader offer beats the 24h average flea price.
