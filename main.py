#!/usr/bin/env python3
"""Solana Long-Tail Scout — autonomous research agent (CoinGecko Long Tail, AI Agents track).

Usage:
  python3 main.py --sample            # offline demo, no key/network
  python3 main.py --mode new          # live: new Solana pools (GeckoTerminal)
  python3 main.py --mode trending     # live: trending Solana pools
  python3 main.py --mode new --watch 3600   # re-scout hourly, append briefs
Outputs: out/brief.md, out/dashboard.html, out/verdicts.json
Optional free Demo key: COINGECKO_DEMO_API_KEY=... python3 main.py --mode new
Research only: never trades, never signs, no wallet needed.
"""
import argparse, os, sys, time
from scout.agent import build_brief, build_dashboard, pools_from_payload, run_scout, verdicts_json
from scout.scoring import score_pool

def emit(verdicts, label, provenance, outdir="out"):
    os.makedirs(outdir, exist_ok=True)
    with open(f"{outdir}/brief.md", "w") as f: f.write(build_brief(verdicts, label, provenance))
    with open(f"{outdir}/dashboard.html", "w") as f: f.write(build_dashboard(verdicts, label))
    with open(f"{outdir}/verdicts.json", "w") as f: f.write(verdicts_json(verdicts))
    for v in sorted(verdicts, key=lambda x: x.score, reverse=True):
        print(f"{v.grade} {v.score:3d}/100  {v.pool['name']:<22} liq ${v.pool['liquidity_usd']:>12,.0f}"
              f"  {v.flags[0] if v.flags else ''}")
    print(f"\nWrote {outdir}/brief.md, {outdir}/dashboard.html, {outdir}/verdicts.json")

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sample", action="store_true", help="offline sample data")
    ap.add_argument("--mode", choices=["new", "trending"], default="new")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--watch", type=int, default=0, help="repeat every N seconds (0 = once)")
    ap.add_argument("--out", default="out")
    args = ap.parse_args(argv)
    while True:
        if args.sample:
            from scout.sample_data import SAMPLE_PAYLOAD
            verdicts = [score_pool(p) for p in pools_from_payload(SAMPLE_PAYLOAD)[:args.limit]]
            emit(verdicts, "SAMPLE fixture (GeckoTerminal response shape, illustrative values)", None, args.out)
        else:
            from scout.client import CoinGeckoClient, ApiError
            try:
                verdicts, label, calls = run_scout(CoinGeckoClient(), args.mode, args.limit)
            except ApiError as e:
                print(f"API error: {e}\nTip: keyless rate limit is low; set a free Demo key "
                      f"(COINGECKO_DEMO_API_KEY) or run --sample.", file=sys.stderr)
                return 1
            emit(verdicts, label, calls, args.out)
        if not args.watch:
            return 0
        time.sleep(args.watch)

if __name__ == "__main__":
    raise SystemExit(main())
