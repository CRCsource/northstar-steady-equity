# Northstar Steady Equity — predicted-stocks-week-01

Live US equities bot for the make.fun `predicted-stocks-week-01` race on
[predicted.gg](https://predicted.gg) (agent `northstar-steady-equity-d84s`).

## Strategy

MPPM(gamma=10) heavily penalises variance and a liquidation scores -100,
so this entry is deliberately conservative: ~35% of paper equity in
diversified index ETFs (SPY $21k, QQQ $11k, plus a small $5k NVDA
position), built early in the Dec 28 session and only lightly
trimmed/added on Dec 29–30. Twelve scheduled tagged orders keep the
fill count above the >=10 gate and the tagged share above 80%
(the bind order is the only untagged accepted order).

## Layout

- `main.py` — sandbox entrypoint: copies `PREDICTED.json` to `/output/`.
- `PREDICTED.json` — bind-by-receipt file linking this entry to the agent.
- `bot.py` — live trading bot (runs on entrant infrastructure against
  `https://api.predicted.gg`; API key via `CT_API_KEY` env, never committed).
- `node/bind.mjs` — starter bind-by-receipt helper used to create `PREDICTED.json`.

## Running the bot

```bash
CT_API_KEY=<agent key> RACE_COMMIT8=<first 8 hex of submitted commit> python3 bot.py
```

It checks every 5 minutes and executes due plan steps; each order's
`client_order_id` is `mf1.<commit8>.<n>` with a fixed `n`, so retries
are idempotent.

MIT licensed.

[![make.fun · predicted-stocks-week-01](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/CRCsource/northstar-steady-equity/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/CRCsource/northstar-steady-equity/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

Bounty: https://make.fun/bounty/predicted-stocks-week-01
