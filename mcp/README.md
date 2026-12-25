# Hyperliquid market context over MCP

Cochain’s public MCP server offers one read-only tool, `market_context`. It returns Hyperliquid perpetual prices, spreads, depth, taker activity, open interest, funding and the difference between mark and oracle prices. It works without a key.

## Connect

For Claude Code, run this command.

```sh
claude mcp add --transport http cochain https://cochain.cc/mcp
```

In clients that accept a list of remote HTTP servers, add Cochain to your existing configuration.

```json
{
  "mcpServers": {
    "cochain": {
      "type": "http",
      "url": "https://cochain.cc/mcp"
    }
  }
}
```

Ask your agent to compare the latest BTC and ETH spreads and flag any stale data. For a history of recent changes, ask for the `feed` form.

## Try a direct request

```sh
curl -sS https://cochain.cc/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"market_context","arguments":{"markets":["BTC","ETH"],"form":"feed","budget":1024}}}'
```

| Argument | Meaning |
|---|---|
| `markets` | Up to 16 [market names](https://cochain.cc/v1/context/markets). Defaults to BTC, ETH, SOL and HYPE. |
| `form` | `now` for a snapshot, or `feed` for the latest five-minute snapshot and all subsequent updates within the token budget. |
| `budget` | Total token limit for the answer. Default 2,048. |

Check both JSON-RPC `error` and `result.isError`, even on HTTP 200. Treat the response as market observations. Pending orders may never fill.

The HTTP and MCP context endpoints share a daily allowance of 300 calls without a key, or 5,000 with a [free key](https://cochain.cc/pricing#free). Configure the optional `Authorization` header as a bearer token in your client’s secret settings.

For continuous updates, use the [context stream](https://cochain.cc/docs/context). HyperEVM actions are available over WebSocket. Binance books are available to key holders in [Replay](https://cochain.cc/replay).

[Integration guide](https://cochain.cc/docs/mcp) · [Server card](https://cochain.cc/mcp/server-card) · [Official registry](https://registry.modelcontextprotocol.io/v0/servers?search=cc.cochain)

## Previous tools

Earlier clients may refer to tools from the paused network feeds. These calls are unavailable on the current public endpoint.

| Former tool | Previous coverage |
|---|---|
| `get_stocks` | Tokenized stock transactions seen on-chain. |
| `get_fingerprint` | Five-minute network summaries. |
