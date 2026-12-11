"""Print a cochain stream: one subscription, each message as it comes.

    export COCHAIN_KEY=ck_...        # optional: a free key from https://t.me/cochaincc_bot raises the limits
    python stream.py                                   # swaps as calldata asks them, every network
    python stream.py '{"op":"subscribe","preset":"swaps-executed"}'
    python stream.py '{"op":"subscribe","channel":"transactions","networks":["ethereum-mainnet"],"filters":{"stage":["pending"]}}'

Every channel, filter and preset: https://cochain.cc/docs/reference
"""

import asyncio
import json
import os
import sys

import websockets

URL = "wss://cochain.cc/v1/stream"
DEFAULT = {"op": "subscribe", "channel": "actions.decoded", "filters": {"kinds": ["swap"]}}


async def main() -> None:
    command = json.loads(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    key = os.environ.get("COCHAIN_KEY")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    async with websockets.connect(URL, additional_headers=headers, subprotocols=["cochain.v1"], max_size=None) as ws:
        hello = json.loads(await ws.recv())
        print(f"# connected: {hello.get('connection_id')}, networks {', '.join(hello.get('networks', []))}", file=sys.stderr)
        await ws.send(json.dumps(command))
        async for message in ws:
            if isinstance(message, bytes):
                print(f"# a binary frame of {len(message)} bytes (see raw_frames.py)")
                continue
            m = json.loads(message)
            if m.get("op") in ("subscribed", "stats", "message_type"):
                print(f"# {m['op']}: {json.dumps(m)[:200]}", file=sys.stderr)
            elif m.get("op") == "error":
                sys.exit(f"error: {m}")
            else:
                print(json.dumps(m.get("data", m)))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
