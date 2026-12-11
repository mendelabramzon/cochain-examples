"""Every network's raw bytes, as compact frames: what each network sends, a second at a time.

The `all-raw` preset sends each message exactly as cochain received it from the network's peers, in compact binary
frames (format native-binary-v2): a 38-byte head, then the bytes.

    COCH (4) | version 2 (1) | flags (1: 1 truncated, 2 replay, 4 height) | stream index (2) | type id (2)
    | seq (8) | received_at_ns (8) | height (8: slot or block number) | payload length (4)       -- big-endian

A stream's index is in the `subscribed` message; a type's id in a `message_type` message sent before its first frame.

    python raw_frames.py
"""

import asyncio
import collections
import json
import os
import struct
import time

import websockets

URL = "wss://cochain.cc/v1/stream"
HEAD = struct.Struct(">4sBBHHQQQI")  # 38 bytes


async def main() -> None:
    key = os.environ.get("COCHAIN_KEY")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    streams, types = {}, {}
    count, size = collections.Counter(), collections.Counter()
    async with websockets.connect(URL, additional_headers=headers, subprotocols=["cochain.v1"], max_size=None) as ws:
        await ws.recv()  # hello
        await ws.send(json.dumps({"op": "subscribe", "preset": "all-raw"}))
        last = time.time()
        async for message in ws:
            if isinstance(message, str):
                m = json.loads(message)
                if m.get("op") == "subscribed":
                    streams = {s["index"]: s["network"] for s in m["streams"]}
                elif m.get("op") == "message_type":
                    types[m["type_id"]] = m["message_type"]
                continue
            magic, version, flags, index, type_id, seq, received_ns, height, length = HEAD.unpack_from(message)
            assert magic == b"COCH" and version == 2
            payload = message[HEAD.size : HEAD.size + length]
            key_ = (streams.get(index, index), types.get(type_id, type_id))
            count[key_] += 1
            size[key_] += len(payload)
            if time.time() - last >= 1:
                last = time.time()
                print(f"--- {time.strftime('%H:%M:%S')}")
                for (net, kind), n in count.most_common(12):
                    print(f"{net:18} {kind:40} {n:6} frames {size[(net, kind)] / 1024:9.1f} KiB", flush=True)
                count.clear()
                size.clear()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
