#!/usr/bin/env python3
"""coinpeek - peek at crypto prices right from your terminal. Zero dependencies."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

API = "https://api.coingecko.com/api/v3/coins/markets"

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
GREEN = "\033[32m"
RED = "\033[31m"
CYAN = "\033[36m"

CURRENCY_SIGNS = {"usd": "$", "eur": "€", "try": "₺", "gbp": "£", "btc": "₿"}


def enable_terminal() -> None:
    """Prepare the terminal: ANSI escapes and UTF-8 output (needed on Windows)."""
    if os.name == "nt":
        os.system("")
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass


def colorize(text: str, color: str, use_color: bool) -> str:
    return f"{color}{text}{RESET}" if use_color else text


def fetch_markets(currency: str, per_page: int) -> list[dict]:
    params = urllib.parse.urlencode({
        "vs_currency": currency,
        "order": "market_cap_desc",
        "per_page": per_page,
        "page": 1,
        "price_change_percentage": "24h,7d",
    })
    request = urllib.request.Request(f"{API}?{params}", headers={"User-Agent": "coinpeek/1.0"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def fmt_price(value: float | None, sign: str) -> str:
    if value is None:
        return "-"
    if value >= 1000:
        return f"{sign}{value:,.0f}"
    if value >= 1:
        return f"{sign}{value:,.2f}"
    return f"{sign}{value:.6f}"


def fmt_cap(value: float | None, sign: str) -> str:
    if not value:
        return "-"
    for threshold, suffix in ((1e12, "T"), (1e9, "B"), (1e6, "M")):
        if value >= threshold:
            return f"{sign}{value / threshold:.2f}{suffix}"
    return f"{sign}{value:,.0f}"


def fmt_change(value: float | None, use_color: bool) -> str:
    if value is None:
        return f"{'-':>9}"
    arrow = "▲" if value >= 0 else "▼"
    text = f"{arrow} {abs(value):6.2f}%"
    return colorize(f"{text:>9}", GREEN if value >= 0 else RED, use_color)


def render(coins: list[dict], currency: str, use_color: bool) -> str:
    sign = CURRENCY_SIGNS.get(currency, "")
    header = (
        f"  {'#':>3}  {'COIN':<10} {'PRICE':>14} {'24H':>9} {'7D':>9} {'MARKET CAP':>12}"
    )
    lines = [
        f"\n  {colorize('coinpeek', BOLD + CYAN, use_color)}"
        f"  {colorize(f'· {currency.upper()} · {datetime.now():%H:%M:%S}', DIM, use_color)}",
        "",
        colorize(header, DIM, use_color),
    ]
    for coin in coins:
        rank = coin.get("market_cap_rank") or "-"
        symbol = colorize(f"{coin['symbol'].upper():<10}", BOLD, use_color)
        price = f"{fmt_price(coin.get('current_price'), sign):>14}"
        day = fmt_change(coin.get("price_change_percentage_24h_in_currency"), use_color)
        week = fmt_change(coin.get("price_change_percentage_7d_in_currency"), use_color)
        cap = f"{fmt_cap(coin.get('market_cap'), sign):>12}"
        lines.append(f"  {rank:>3}  {symbol} {price} {day} {week} {cap}")
    lines.append("")
    return "\n".join(lines)


def select_coins(markets: list[dict], wanted: list[str]) -> tuple[list[dict], list[str]]:
    """Pick coins matching the requested symbols/ids, keeping the user's order."""
    selected, missing = [], []
    for name in wanted:
        key = name.lower()
        match = next(
            (c for c in markets if c["symbol"].lower() == key or c["id"].lower() == key),
            None,
        )
        if match:
            selected.append(match)
        else:
            missing.append(name)
    return selected, missing


def snapshot(args: argparse.Namespace, use_color: bool) -> int:
    per_page = 250 if args.coins else args.top
    try:
        markets = fetch_markets(args.currency, per_page)
    except urllib.error.HTTPError as err:
        if err.code == 429:
            print("coinpeek: rate limited by CoinGecko - wait a minute and try again", file=sys.stderr)
        else:
            print(f"coinpeek: CoinGecko returned HTTP {err.code}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError) as err:
        print(f"coinpeek: network error - {err}", file=sys.stderr)
        return 1

    if args.coins:
        coins, missing = select_coins(markets, args.coins)
        for name in missing:
            print(f"coinpeek: '{name}' not found in the top 250 coins", file=sys.stderr)
        if not coins:
            return 1
    else:
        coins = markets

    print(render(coins, args.currency, use_color))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="coinpeek",
        description="Peek at crypto prices right from your terminal. Zero dependencies.",
    )
    parser.add_argument("coins", nargs="*", metavar="COIN",
                        help="coin symbols or ids (e.g. btc eth sol); default: top coins")
    parser.add_argument("-c", "--currency", default="usd",
                        help="quote currency (usd, eur, try, gbp, btc, ...); default: usd")
    parser.add_argument("-t", "--top", type=int, default=10, metavar="N",
                        help="how many top coins to show when no COIN is given (default 10)")
    parser.add_argument("-w", "--watch", type=float, metavar="SECONDS",
                        help="refresh continuously every SECONDS (Ctrl+C to stop)")
    parser.add_argument("--no-color", action="store_true", help="disable colored output")
    args = parser.parse_args(argv)
    args.currency = args.currency.lower()

    use_color = not args.no_color and sys.stdout.isatty()
    enable_terminal()

    if not args.watch:
        return snapshot(args, use_color)

    try:
        while True:
            print("\033[2J\033[H", end="")
            status = snapshot(args, use_color)
            if status != 0:
                return status
            time.sleep(max(10.0, args.watch))
    except KeyboardInterrupt:
        print()
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
