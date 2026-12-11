# cochain as an MCP server

cochain's MCP server is remote (streamable HTTP) at **`https://cochain.cc/mcp`**. It works without a key at a lower
rate; a free key from [@cochaincc_bot](https://t.me/cochaincc_bot) raises the limits (send it as
`Authorization: Bearer ck_...`). Its card: <https://cochain.cc/mcp/server-card>. In the official MCP Registry it is
[`cc.cochain/cochain`](https://registry.modelcontextprotocol.io/v0/servers?search=cc.cochain).

## Claude Code

```sh
claude mcp add --transport http cochain https://cochain.cc/mcp
# with a key:
claude mcp add --transport http cochain https://cochain.cc/mcp --header "Authorization: Bearer $COCHAIN_KEY"
```

## Claude Desktop, Cursor, and other clients that take a JSON config

```json
{
  "mcpServers": {
    "cochain": {
      "type": "http",
      "url": "https://cochain.cc/mcp",
      "headers": { "Authorization": "Bearer ck_..." }
    }
  }
}
```

(Leave out `headers` to use it without a key. A client that speaks only stdio can bridge with
`npx mcp-remote https://cochain.cc/mcp`.)

## The tools

| Tool | What it answers |
|---|---|
| `get_context` | what the networks did in the last minutes, as Markdown within a token budget |
| `list_networks` | each network observed, and one line on what it is doing now |
| `get_changes` | a network's last 5 minutes against the 5 before |
| `get_notable_events` | the largest stablecoin transfers and swaps, large native transfers, deployments, unlimited approvals |
| `get_coverage` | how fully a network's window was observed |
| `get_trading_context` | assets (BTC, ETH, SOL, HYPE, any market or token) in the last 5 minutes against the 5 before |
| `get_asset_context` | everything seen of one asset, across its markets and chains |
| `list_assets` | the keys `get_asset_context` takes |
| `get_alarms` | stalled blocks, silent sources, fee spikes, with their evidence |
| `get_fee_advice` | per EVM network: block interval and the priority fees that landed |
| `get_token_events` | new pools, new tokens and other events read from transactions |
| `get_stocks` | tokenized stocks heard trading on-chain |
| `get_fingerprint` | a network's full 5-minute fingerprint (JSON) |

Try asking: *"What happened on Base in the last five minutes?"*, *"Any large stablecoin transfers on Arbitrum right
now?"*, *"How are BTC's order books on Hyperliquid moving?"*
