# coinpeek

Peek at crypto prices right from your terminal — price, 24h / 7d change and market cap in one clean, color-coded table. **Zero dependencies**, just Python.

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

## Why

I spend a lot of time around crypto markets, and opening a browser tab just to check a couple of prices always felt heavier than it should be. `coinpeek` answers "where's the market right now?" in one command, using [CoinGecko's](https://www.coingecko.com/) public API — no API key, no account, nothing to install beyond Python itself.

It's a sibling of [pulse](https://github.com/0iroN/pulse): pulse watches your machine's vitals, coinpeek watches the market's.

## Install

```bash
git clone https://github.com/0iroN/coinpeek.git
cd coinpeek
```

That's it. No `pip install` — it only uses the Python standard library.

## Usage

```bash
python coinpeek.py                 # top 10 coins by market cap
python coinpeek.py btc eth sol     # just the coins you care about
python coinpeek.py -c try btc      # quote in another currency (₺, €, £...)
python coinpeek.py -t 25           # show the top 25
python coinpeek.py --watch 30      # live view, refreshing every 30s
```

## Example

```text
  coinpeek  · USD · 21:06:40

    #  COIN                PRICE       24H        7D   MARKET CAP
    1  BTC               $62,052 ▲   0.48% ▼   5.94%       $1.24T
    2  ETH                $1,634 ▼   0.63% ▼  10.54%     $196.94B
    3  USDT            $0.999181 ▼   0.00% ▲   0.05%     $186.79B
    4  BNB               $589.92 ▼   0.41% ▼   5.77%      $79.49B
    5  USDC            $0.999874 ▲   0.01% ▲   0.03%      $74.91B
```

Gains are green, losses are red, so the day's mood is obvious at a glance.

## Notes

- Data comes from CoinGecko's free public endpoints, which are rate-limited. `--watch` enforces a minimum 10-second interval to stay polite.
- Coins are matched by symbol (`btc`) or CoinGecko id (`bitcoin`) within the top 250 by market cap.
- This is a price *viewer*, not financial advice and not a trading tool.

## License

[MIT](LICENSE) © Osman Demir
