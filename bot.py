"""Live bot for predicted-stocks-week-01 (runs on entrant infrastructure, not in sandbox).

Conservative steady-equity plan for the remaining NYSE sessions
(Dec 28/29/30, 14:30-21:00 UTC). Rationale: MPPM(gamma=10) heavily
penalises variance and liquidation scores -100, so exposure is capped
at ~35% of the $100k paper equity in diversified index ETFs (SPY/QQQ)
plus a small NVDA position, built early on Dec 28 and only lightly
trimmed/added afterwards. Small scheduled trades keep the fill count
above the >=10 gate without churning size.

Every order is tagged mf1.<commit8>.<n> with a fixed n per plan step,
so retries are idempotent (client_order_id is the idempotency key).
State is kept in bot-state.json next to this file (never committed
with keys; the API key comes from CT_API_KEY env only).

Usage:
  CT_API_KEY=... RACE_COMMIT8=<8hex> python3 bot.py --once   # run due steps
  CT_API_KEY=... RACE_COMMIT8=<8hex> python3 bot.py          # loop every 5 min
"""
import json, os, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = os.environ.get("PREDICTED_API_URL") or os.environ.get("CT_API_URL") or "https://api.predicted.gg"
KEY = os.environ.get("CT_API_KEY", "")
COMMIT8 = os.environ.get("RACE_COMMIT8", "").lower()
STATE = Path(__file__).with_name("bot-state.json")

# (due_utc, side, symbol, notional_usd or None, sell_fraction_of_position or None)
PLAN = [
    ("2026-12-28T14:35:00Z", "buy",  "SPY",  20000, None),
    ("2026-12-28T14:40:00Z", "buy",  "QQQ",  10000, None),
    ("2026-12-28T14:45:00Z", "buy",  "NVDA",  5000, None),
    ("2026-12-28T16:30:00Z", "buy",  "SPY",   1000, None),
    ("2026-12-28T19:30:00Z", "sell", "NVDA",  None, 0.20),
    ("2026-12-29T14:35:00Z", "buy",  "QQQ",   1000, None),
    ("2026-12-29T16:30:00Z", "sell", "SPY",   None, 0.05),
    ("2026-12-29T19:30:00Z", "buy",  "SPY",   1000, None),
    ("2026-12-30T14:35:00Z", "buy",  "SPY",   1000, None),
    ("2026-12-30T16:30:00Z", "sell", "QQQ",   None, 0.10),
    ("2026-12-30T18:30:00Z", "buy",  "QQQ",    500, None),
    ("2026-12-30T20:30:00Z", "sell", "SPY",   None, 0.10),
]

def api(path, method="GET", body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

def load_state():
    # Tolerate a corrupt/partial state file: fall back to empty rather than crashing the loop.
    # (Order tags stay idempotent, so re-running a step cannot double-fill.)
    if not STATE.exists():
        return {"done": []}
    try:
        data = json.loads(STATE.read_text())
        return data if isinstance(data.get("done"), list) else {"done": []}
    except (ValueError, OSError) as e:
        print(f"warning: unreadable state file ({e}), starting from empty done list")
        return {"done": []}

def run_due():
    if not KEY or len(COMMIT8) != 8:
        raise SystemExit("set CT_API_KEY and RACE_COMMIT8 (8 hex chars of submitted commit)")
    state = load_state()
    now = datetime.now(timezone.utc)
    print(f"run_due at {now.isoformat()}: {len(state['done'])}/{len(PLAN)} plan steps already done")
    for i, (due, side, symbol, notional, frac) in enumerate(PLAN, start=1):
        if i in state["done"]:
            continue
        if now < datetime.fromisoformat(due.replace("Z", "+00:00")):
            continue
        order = {"client_order_id": f"mf1.{COMMIT8}.{i}", "symbol": symbol,
                 "asset_class": "stock", "side": side, "type": "market",
                 "time_in_force": "day"}
        if side == "buy":
            order["notional"] = str(notional)
        else:
            pos = {p["symbol"]: float(p["qty"]) for p in api("/v1/positions").get("items", [])}
            qty = pos.get(symbol, 0) * frac
            if qty <= 0:
                print(f"step {i}: no {symbol} position to trim, skipping")
                state["done"].append(i); STATE.write_text(json.dumps(state)); continue
            order["qty"] = f"{qty:.6f}"
        try:
            acc = api("/v1/orders", "POST", order)
            print(f"step {i}: {side} {symbol} {order.get('notional') or order.get('qty')} "
                  f"-> {acc.get('order', {}).get('status')} {acc.get('receipt', {}).get('order_id')}")
            state["done"].append(i)
        except Exception as e:  # leave undone; idempotent retry next cycle
            print(f"step {i}: FAILED {e}")
        STATE.write_text(json.dumps(state))

if __name__ == "__main__":
    if "--once" in sys.argv:
        run_due()
    else:
        while True:
            try: run_due()
            except Exception as e: print("cycle error:", e)
            time.sleep(300)
