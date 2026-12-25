"""Show Cochain's public BTC replay. No API key, trading account or packages needed.

    python3 python/replay.py

https://cochain.cc/docs/reference#replay
"""

import json
import sys
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

API = "https://tyo1.cochain.cc/v1/replay"


def example():
    # The first visitor to an hour may have to wait for the calculation.
    run = "example"
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        with urlopen(f"{API}/{run}?wait=20", timeout=30) as response:
            result = json.load(response)
        if result["state"] == "done":
            return result
        if result["state"] == "failed":
            sys.exit(result["error"])
        if result["state"] not in ("waits", "runs"):
            sys.exit("Unexpected replay state.")
        run = result["id"]  # Keep following the same hour if the clock rolls over.
        time.sleep(1)
    sys.exit("The replay is still queued. Please try again later.")


def utc(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")


def show(result):
    a = result["answer"]
    o = next(r for r in a["readings"] if r["reading"] == "likely")
    print(f"{a['market']} on Hyperliquid, {utc(a['from_ms'])} to {utc(a['to_ms'])} UTC")
    print(f"Simulated {a['strategy']} strategy, ${float(a['with']['usd']):,.2f} per order")
    print(f"{sum(o['trades']):,} fills on ${sum(o['traded']):,.2f} in volume")
    print()
    for label, amount in (
        ("Execution edge", o["edge"]),
        ("Price moves on inventory", o["held"]),
        ("Funding", o["funding"]),
        ("Fees", -o["fees"]),
        ("P&L at last midpoint", o["made"]),
        ("P&L if closed", o["made"] - o["closing"]),
    ):
        print(f"{label:<25} {amount:>12,.2f} USD")
    if any(a["missed"]):
        print("Recording gaps in the selected window (Hyperliquid, Binance):", a["missed"])
    print(f"Inspect this simulation at https://cochain.cc/replay?run={result['id']}")


if __name__ == "__main__":
    try:
        show(example())
    except HTTPError as exc:
        sys.exit(f"Replay unavailable (HTTP {exc.code}). Please try again later.")
    except (URLError, TimeoutError) as exc:
        sys.exit(f"Could not reach Cochain: {exc}")
