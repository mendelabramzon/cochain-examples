"""When Arbitrum One's and Robinhood Chain's blocks reach Ethereum.

Each sequencer posts its blocks to Ethereum in batches; cochain reads each batch from its own Ethereum listener and
says which blocks it carries, and how long after the sequencer's feed sent them. Also: deposits and retryable tickets
from Ethereum as the chain takes them.

    python arbitrum_posted.py
"""

import asyncio
import json
import os
import time

import websockets

URL = "wss://cochain.cc/v1/stream"


async def main() -> None:
    key = os.environ.get("COCHAIN_KEY")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    async with websockets.connect(URL, additional_headers=headers, subprotocols=["cochain.v1"], max_size=None) as ws:
        await ws.recv()  # hello
        await ws.send(json.dumps({"op": "subscribe", "channel": "blocks", "networks": ["arbitrum-one", "robinhood"]}))
        blocks = 0
        async for message in ws:
            m = json.loads(message)
            d, net = m.get("data") or {}, m.get("network")
            kind = d.get("kind")
            if kind == "block":
                blocks += 1
                if not d.get("signed"):
                    print(f"{net}: block {d.get('block')} NOT signed by the sequencer's key")
                if d.get("timeboosted"):
                    print(f"{net}: block {d.get('block')}: express-lane transactions at {d['timeboosted']}")
            elif kind == "posted":
                after = d.get("after_feed_ms")
                lag = f", {after / 1000:.1f} s after the feed" if after is not None else ""
                print(
                    f"{time.strftime('%H:%M:%S')} {net}: batch {d['batch']} on Ethereum (block {d['l1_block']}): "
                    f"blocks {d['first_block']}..{d['last_block']} ({d['blocks']}){lag} [{blocks} feed blocks heard]",
                    flush=True,
                )
            elif kind == "delayed":
                print(f"{net}: from Ethereum, {d.get('what')} in block {d.get('block')}: {json.dumps(d)[:240]}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
