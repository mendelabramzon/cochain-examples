"""Read one sampled Hyperliquid wire frame per second.

    python3 python/raw_frames.py

The hl-raw preset uses native-binary-v2. Each big-endian header is 38 bytes.
The subscribed and message_type frames explain the stream and type indexes.
See https://cochain.cc/docs/reference#messages.
"""

import asyncio
import json
import os
import struct
import sys

from websockets.asyncio.client import connect

URL = "wss://tyo1.cochain.cc/v1/stream"
HEAD = struct.Struct(">4sBBHHQQQI")
SAMPLE = {"op": "subscribe", "preset": "hl-raw", "sample_ms": 1000}


async def main() -> None:
    key = os.environ.get("COCHAIN_KEY")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    streams, types = {}, {}
    async with connect(URL, additional_headers=headers, subprotocols=["cochain.v1"], max_size=None) as ws:
        if json.loads(await ws.recv()).get("op") != "hello":
            sys.exit("Expected a hello message.")
        await ws.send(json.dumps(SAMPLE))
        async for message in ws:
            if isinstance(message, str):
                m = json.loads(message)
                if m.get("op") == "subscribed":
                    streams = {s["index"]: s["network"] for s in m["streams"]}
                elif m.get("op") == "message_type":
                    types[m["type_id"]] = m["message_type"]
                elif m.get("op") == "error":
                    sys.exit(f"Subscription error: {m}")
                elif m.get("op") == "gap":
                    print(f"# gap: {message}", file=sys.stderr)
                continue
            magic, version, flags, index, type_id, seq, received_ns, height, length = HEAD.unpack_from(message)
            payload = message[HEAD.size:]
            if magic != b"COCH" or version != 2 or length != len(payload):
                sys.exit("Invalid native-binary-v2 frame.")
            print(
                f"{streams[index]} {types[type_id]} seq={seq} received_at_ns={received_ns} "
                f"bytes={len(payload)} height={height if flags & 4 else '-'} "
                f"replay={bool(flags & 2)} truncated={bool(flags & 1)}",
                flush=True,
            )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
