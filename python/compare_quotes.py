"""Simulate quoting 0, 1 and 2 ticks behind the best prices in one replay.

    python3 python/compare_quotes.py             # BTC
    python3 python/compare_quotes.py xyz:SP500

Set COCHAIN_KEY in your environment. This uses one custom replay for the
previous complete UTC hour. It never submits orders to a trading venue.
"""

import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from http.client import HTTPException, HTTPSConnection


def request(key, body=None, run=None):
    """Send only to Tokyo. HTTPSConnection never follows redirects."""
    path = "/v1/replay"
    headers = {"Authorization": f"Bearer {key}"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    else:
        if not run or not re.fullmatch(r"[a-f0-9]{32}", run):
            sys.exit("Unexpected replay ID.")
        path += f"/{run}?wait=20"
    conn = HTTPSConnection("tyo1.cochain.cc", timeout=30)
    try:
        if body is not None:
            conn.request("POST", path, body=json.dumps(body), headers=headers)
        else:
            conn.request("GET", path, headers=headers)
        response = conn.getresponse()
        if response.status in (401, 403):
            sys.exit("Cochain did not accept COCHAIN_KEY.")
        if response.status == 429:
            sys.exit("Cochain usage limit reached. Try again later.")
        if response.status not in (200, 202):
            sys.exit(f"Replay unavailable (HTTP {response.status}). Check the market and recording window.")
        return json.load(response)
    finally:
        conn.close()


def compare(key, market):
    hour = 3_600_000
    end = int(time.time() * 1000) // hour * hour
    result = request(key, body={
        "market": market, "from": end - hour, "to": end, "strategy": "touch",
        "set": {"usd": 1000, "behind": 0}, "vary": {"behind": [0, 1, 2]},
    })
    run = result["id"]
    deadline = time.monotonic() + 120
    # Even a cached result can come back as just an ID on the initial POST.
    while time.monotonic() < deadline:
        result = request(key, run=run)
        if result["state"] == "done":
            answer = result["answer"]
            if answer["market"] != market or answer["from_ms"] != end - hour or answer["to_ms"] != end:
                sys.exit("The response did not match the requested market and time.")
            return answer
        if result["state"] not in ("waits", "runs"):
            sys.exit("Replay failed. Check whether the full hour has been recorded.")
        time.sleep(1)
    sys.exit("Timed out waiting for the replay. It may still be running.")


def utc(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")


def show(answer):
    print(f"{answer['market']} on Hyperliquid, {utc(answer['from_ms'])} to {utc(answer['to_ms'])} UTC")
    print("Simulated $1,000 quotes per side. Net P&L includes fees and funding, marked at the final midpoint.")
    print("Ticks behind     Fills     Volume USD    Net P&L USD    If closed USD")
    for cell in answer["cells"]:
        ticks = int(cell["set"][0])
        fills, volume = sum(cell["trades"]), sum(cell["traded"])
        net = cell["made"][0]  # The engine's likely scenario.
        print(f"{ticks:>12} {fills:>9,} {volume:>14,.2f} {net:>14,.2f} {net - cell['closing']:>16,.2f}")

    if any(answer["missed"]) or answer["lacks"]:
        print("Warning: the recording contains gaps or missing data.")
    if answer["unpaced"]:
        print("Warning: some order delays were estimated from typical timing.")
    if answer["readings"][0]["unsure"]:
        print("Warning: some trades at the baseline quotes had unidentified makers.")
    if answer["proven"] is not True:
        print("Warning: maker fill accuracy has not been established for this market and window.")


def main():
    if len(sys.argv) > 2:
        sys.exit("Usage: python3 python/compare_quotes.py [MARKET]")
    market = sys.argv[1] if len(sys.argv) == 2 else "BTC"
    if not re.fullmatch(r"[\w.:-]{1,48}", market):
        sys.exit("Use a Hyperliquid market name such as BTC or xyz:SP500.")
    key = os.environ.get("COCHAIN_KEY", "").strip()
    if not re.fullmatch(r"ck_[0-9a-f]{48}", key):
        sys.exit("Set COCHAIN_KEY to your own Cochain API key before running this example.")
    try:
        show(compare(key, market))
    except (HTTPException, OSError):
        sys.exit("Could not reach Cochain. Check your connection and try again later.")
    except (ValueError, KeyError, TypeError, IndexError):
        sys.exit("Unexpected replay response.")


if __name__ == "__main__":
    main()
