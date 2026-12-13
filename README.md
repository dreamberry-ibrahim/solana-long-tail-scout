# 🛰️ Solana Long-Tail Scout

An autonomous **research agent** for Solana's long tail. Every run it scouts new and
trending Solana DEX pools, scores each pool's rug / liquidity risk with transparent,
explainable rules, and writes a grounded brief + dashboard where **every number is
copied from the API response** — nothing is invented, and no LLM is in the scoring loop.

**It never trades, never signs, and needs no wallet.** Research and monitoring only —
exactly the kind of agent the Long Tail AI Agents track says is welcome ("Does my
agent have to trade? No.").

Built 13 Dec 2026 for the **CoinGecko × Superteam "Long Tail" hackathon — AI Agents track**
(submissions close 15 Dec 2026, 23:59 UTC).

## Run it (30 seconds, zero dependencies — Python 3.10+ stdlib only)

```bash
python3 main.py --sample          # offline demo, no key, no network
python3 main.py --mode new        # live: newest Solana pools
python3 main.py --mode trending   # live: trending Solana pools
python3 main.py --mode new --watch 3600   # autonomous hourly re-scout
python3 -m unittest discover -s tests -v  # 5 tests
```

Outputs land in `out/` (or `sample_output/` for the bundled demo):
`brief.md` (ranked table + cited reasons + API provenance), `dashboard.html`
(open in any browser), `verdicts.json` (machine-readable, for bots/Telegram/Discord).

## How CoinGecko API is used

- **GeckoTerminal onchain API** (CoinGecko's onchain DEX data):
  `GET /api/v2/networks/solana/new_pools` and `/trending_pools` — pool liquidity
  (`reserve_in_usd`), 24h volume, FDV, market cap, price change, buy/sell counts,
  pool creation time. These fields drive every score and flag.
- **CoinGecko market API**: `GET /api/v3/coins/markets?category=solana-ecosystem`,
  `/search/trending`, `/coins/{id}` (client methods in `scout/client.py`).
- Works **keyless** on the public API; an optional free Demo key (no card) or the
  hackathon Analyst key goes in `COINGECKO_DEMO_API_KEY` (see `.env.example`,
  sent as `x-cg-demo-api-key`). No key is committed. Attribution is printed in
  every brief and dashboard footer.

## How Solana is used

All scouted data is **Solana onchain data** (network `solana`): live DEX pools,
their reserves, transactions and ages. Pool addresses are printed in every verdict
so anyone can verify on a Solana explorer. No wallet connection is required because
the agent is deliberately read-only — it cannot move funds, by design.

## Scoring (explainable, deterministic)

Start 50/100, then cited adjustments: liquidity depth, volume/liquidity ratio
(wash-trading pattern >10x, dead pool <0.02x), pool age (rug window <24h),
FDV vs real depth, FDV/market-cap dilution, 24h collapse/parabolic moves, and
buy-share of transactions. Grades A–F. Each flag quotes the exact input value,
e.g. `🚩 Volume/liquidity 26.5x (>10x): churn/wash-trading pattern`.

## Screenshots

![Dashboard](docs/screenshot-1-dashboard.png)

![Rug flags](docs/screenshot-2-rug-flags.png)

![How it runs](docs/screenshot-3-how-it-runs.png)

Screenshots rendered from the agent's real sample-mode output (`out/verdicts.json`), labelled SAMPLE. Live mode uses real API data.

## Honest limits

- Sample mode uses illustrative fixture values in exact GeckoTerminal response
  shape, labelled SAMPLE in every output. Live mode uses real API data.
- Keyless API rate limits are low; a free Demo key raises them.
- Scores are a triage heuristic, not financial advice and not a safety guarantee.

Data by CoinGecko and GeckoTerminal. MIT-style use for hackathon judging.
