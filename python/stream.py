"""Print one Cochain subscription as JSON lines. Stop with Ctrl+C.

    python3 python/stream.py
    python3 python/stream.py '{"op":"subscribe","preset":"majors-context"}'
    python3 python/stream.py '{"op":"subscribe","preset":"hyperevm-actions","sample_ms":1000}'

Set COCHAIN_KEY for higher limits. See https://cochain.cc/docs/reference.
"""

import asyncio
import json
import os
import sys

from websockets.asyncio.client import connect

URL = "wss://tyo1.cochain.cc/v1/stream"
DEFAULT = {"op": "subscribe", "preset": "hl-pending", "sample_ms": 1000}


async def main() -> None:
    command = json.loads(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    key = os.environ.get("COCHAIN_KEY")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    async with connect(URL, additional_headers=headers, subprotocols=["cochain.v1"], max_size=None) as ws:
        hello = json.loads(await ws.recv())
        if hello.get("op") != "hello":
            sys.exit(f"Expected hello, got {hello}")
        print(f"# connected to {hello['origin']['collector']}", file=sys.stderr)
        await ws.send(json.dumps(command))
        async for message in ws:
            if isinstance(message, bytes):
                print(f"# binary frame of {len(message)} bytes (see raw_frames.py)", file=sys.stderr)
                continue
            m = json.loads(message)
            if m.get("op") == "error":
                sys.exit(f"Subscription error: {m}")
            if m.get("op"):
                print(f"# {m['op']}: {message}", file=sys.stderr)
            else:
                print(message, flush=True)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
