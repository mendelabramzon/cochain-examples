# Cochain examples

[Replay a Hyperliquid market](https://cochain.cc/replay), stream orders from Cochain’s node in Tokyo, or give an AI agent a concise market update. Each example below works without a key.

## See what a quote would have earned

```sh
python3 python/replay.py
```

This standard-library client reads the public BTC example. It shows the UTC window, simulated fills, trading volume, fees, funding, price moves and profit or loss. The strategy quotes at the best bid and ask. It places no real orders.

Compare other quote distances in the [replay UI](https://cochain.cc/replay). A [free key](https://cochain.cc/pricing#free) lets you run your own settings over up to one hour from the last five. The [replay API](https://cochain.cc/docs/reference#replay) also supports testing several values together.

[Did the extra fills pay for themselves?](guides/quote-distance.md) compares three quote distances on the same four hours of BTC data. The [one-page report](guides/btc-2026-12-25.pdf) includes fill uncertainty, costs and peak risk.

To run one three-way comparison on the previous complete UTC hour, set `COCHAIN_KEY` in your local environment using your own free key. The script sends it only to the Cochain replay API in Tokyo. This is a simulation and places no orders.

```sh
python3 python/compare_quotes.py BTC
```

## Watch a live market

Choose Python or Node.js. Both clients start with a sample of pending Hyperliquid actions, at most one per second. Press Ctrl+C to stop.

```sh
python3 -m pip install -r python/requirements.txt
python3 python/stream.py
```

```sh
# Node.js 22 or newer, no packages required
node node/stream.mjs
```

Both accept a [subscription](https://cochain.cc/playground) as a JSON argument.

```sh
python3 python/stream.py '{"op":"subscribe","preset":"hl-blocks","sample_ms":1000}'
node node/stream.mjs '{"op":"subscribe","preset":"majors-context"}'
python3 python/stream.py '{"op":"subscribe","preset":"hyperevm-actions","sample_ms":1000}'
```

Use `wss://tyo1.cochain.cc/v1/stream` with the `cochain.v1` subprotocol. Wait for `hello` before sending a subscription. An order heard by a peer can still be cancelled or rejected. Sampling deliberately skips messages. A `gap` reports a separate interruption in delivery.

| Goal | Presets or tools |
|---|---|
| Inspect signed actions, large orders, blocks or builder oracle updates | `hl-pending`, `hl-large-orders`, `hl-blocks`, `hl-oracle` |
| Read sampled Hyperliquid wire frames | `hl-raw` via [python/raw_frames.py](python/raw_frames.py) |
| Follow HyperEVM transactions and decoded requests | `hyperevm-pending`, `hyperevm-actions` |
| Follow market summaries | `majors-context` for BTC, ETH, SOL and HYPE, or `all-context` |
| Request a market snapshot | [MCP tool](mcp/README.md) `market_context` or [HTTP](https://cochain.cc/v1/context/BTC) |

Cochain streams Hyperliquid and HyperEVM. Binance USD-margined perpetuals are recorded for key holders to use in replays. Other networks were paused on 22 December 2026. Keep [the Arbitrum and Robinhood example](python/arbitrum_posted.py) for historical reference. See [current sources](https://cochain.cc/networks) and skip entries marked `paused` in the [preset catalogue](https://cochain.cc/v1/presets).

## Access and limits

Anonymous streams allow 256 KB/s per connection. A free key raises that to 512 KB/s and includes 30 replays a day. The full raw stream can exceed both limits. Use `python3 python/raw_frames.py` for a sampled view.

Set `COCHAIN_KEY` in your environment to use a key with the streaming clients. Keep keys out of code, screenshots, shared URLs and logs.

[API reference](https://cochain.cc/docs/reference) · [Limits](https://cochain.cc/v1/tiers) · [Pricing](https://cochain.cc/pricing) · [Payment availability](https://cochain.cc/v1/billing)

## License

MIT
