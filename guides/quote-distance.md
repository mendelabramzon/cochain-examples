# Did the extra fills pay for themselves?

In four recorded hours of Hyperliquid BTC trading, a simulated market maker at the best bid and ask got 3,052 fills. Moving both quotes two ticks back gave up 1,811 of those fills and reduced the modeled loss by $268.37. **All three settings lost money.**

[Read the one-page comparison](btc-2026-12-25.pdf) or [try a fresh replay](https://cochain.cc/replay).

## What the simulation held constant

Cochain replayed each UTC hour from 18:00 to 22:00 on 25 December 2026 with the same recorded book, starting flat each hour. The strategy quoted $1,000 per side, with a $4,000 position limit, a 1.5 basis point maker fee and a 4.5 basis point taker fee. Each step on this market's price grid is a tick. The `behind` parameter moves the resting bid down and the ask up by that many ticks.

| Distance | Fills | Execution edge | Inventory P&L | Fees | Net P&L | If closed each hour |
|---|---:|---:|---:|---:|---:|---:|
| At best | 3,052 | −$2.28 | −$271.62 | $273.02 | −$546.93 | −$550.62 |
| 1 tick back | 1,413 | $3.36 | −$187.77 | $151.90 | −$336.31 | −$341.01 |
| 2 ticks back | 1,241 | $18.61 | −$160.85 | $136.31 | −$278.55 | −$283.40 |

Numbers use the engine's *likely* fill assumptions. Net P&L adds execution edge, subsequent midpoint moves on held inventory and funding, then deducts fees. Funding was zero in these windows. Totals use full precision before rounding. The last column also deducts the estimated cost to flatten at each hour's end.

The fee reduction accounted for $136.71 of the difference between quoting at the best price and two ticks back. The rest came from execution edge and changes in the value of inventory. The different fill assumptions in the PDF change the size of the loss. None of the three turns it into a gain.

## Reproduce the comparison on a new hour

1. Open [Replay](https://cochain.cc/replay). The BTC example loads without a key.
2. Select the strategy that quotes at the best bid and ask. Choose BTC and an hour of complete coverage.
3. Choose **Compare 0, 1 and 2 ticks behind**. Use a [free key](https://cochain.cc/pricing#free) for your own run.
4. Compare the same hours and fees across settings. Check the fill assumptions and the coverage warnings. Separate missing hours from zero fills.
5. Pick the next hours in advance and repeat. Keep results from those hours separate from the ones you used to choose settings.

The rolling book window normally covers the last five hours. A new run will use a different recording. The example above came from four independent one-hour comparisons. Its 21:00 UTC hour also went through the public API and matched the command-line run.

## Check for adverse fills

A loss on inventory can come from carrying exposure through a broad price move. To study adverse selection, align each simulated fill to the midpoint just before it and again at a fixed horizon, such as ten seconds after it. Use midpoint changes for buys and reverse the sign for sells. A negative signed change means the market moved against the trade. Exclude fills when either midpoint is missing and record the share that remains. Compare results by side, quote distance and market conditions. Keep these markouts separate from the P&L calculation to avoid counting the same move twice.

These are simulations. Real queue position is uncertain, and new orders can change other participants’ behavior. All four hours had some unresolved maker volume under the baseline. This short example cannot establish a lasting advantage.

[API reference](https://cochain.cc/docs/reference#replay) · [Request a 30-day execution review](https://cochain.cc/pricing#pilot)
