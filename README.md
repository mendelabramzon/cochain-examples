# cochain examples

[cochain](https://cochain.cc) listens to each blockchain as a peer on its own network and streams what it hears — the
raw bytes, the transactions in them, the actions they ask, and context an AI model can read — over one WebSocket.
Ethereum, Base, Ink, Arbitrum One, Robinhood Chain, BNB Smart Chain, Polygon PoS, Solana, Hyperliquid and HyperEVM.

These are small, dependency-light clients to start from.

| Example | What it shows |
|---|---|
| [`python/stream.py`](python/stream.py) | any subscription, each message as it comes (default: swaps, every network) |
| [`python/arbitrum_posted.py`](python/arbitrum_posted.py) | when Arbitrum One's and Robinhood Chain's blocks reach Ethereum, from the sequencer feed and Ethereum's own gossip |
| [`python/raw_frames.py`](python/raw_frames.py) | every network's raw bytes in compact binary frames, counted a second at a time |
| [`node/stream.mjs`](node/stream.mjs) | the same as `stream.py`, with Node 22's built-in WebSocket |
| [`mcp/`](mcp/README.md) | cochain as a remote MCP server for Claude, Cursor and other agents |

## Start

```sh
pip install -r python/requirements.txt
python python/stream.py                       # works without a key, at a lower rate
export COCHAIN_KEY=ck_...                     # a free key: https://t.me/cochaincc_bot
python python/stream.py '{"op":"subscribe","preset":"swaps-executed"}'
```

One connection, one line per subscription:

```
wss://cochain.cc/v1/stream            Authorization: Bearer ck_...   (or ?key=ck_...)
{"op":"subscribe","channel":"transactions","networks":["ethereum-mainnet"],"filters":{"stage":["pending"]}}
```

The levels: `raw.native` (bytes as received), `transactions` and `blocks` and `receipts`, `actions.decoded` and
`actions.native` (what transactions ask, and on Ethereum, BSC and Polygon what they did), `agent` and `fingerprint`
(context for a model). Presets: <https://cochain.cc/v1/presets>. Every parameter: <https://cochain.cc/docs/reference>.
For models: <https://cochain.cc/llms.txt>.

## Pricing

Free without a key, and with a free key at a higher rate. Beyond that, prepaid traffic at $0.25 a GB in USDC or USDT,
topped up in [@cochaincc_bot](https://t.me/cochaincc_bot).

## License

MIT
