"""
Practice trading bot (PAPER ONLY). Runs the frozen strategy named in bot/config.json once per weekday,
shortly after the US market opens, using yesterday's completed daily closes (decide at close, trade next open).

Safety:
  - Paper only: the live Alpaca URL is not in this file. Going live requires a new, reviewed version.
  - Trades only `capital` dollars of the account (the account may hold more fake money).
  - Kill switch: post "STOP" to the ntfy control topic (config.ntfy_control_topic) -> sells everything, halts.
    Post "START" to resume. Also halts if the bot's value falls `max_drawdown` below its peak.
  - Only trades while the market is open; sells before buys; skips orders under $1.
  - Every order and error is sent to the ntfy alert topic and appended to bot/logs/trades.csv.

Usage:  python3 bot/run_bot.py            (trade)
        python3 bot/run_bot.py --dry-run  (compute and print, place nothing, save nothing)
Env:    APCA_API_KEY_ID, APCA_API_SECRET_KEY (paper keys), NTFY_TOPIC (alerts, optional override)
"""
import csv, datetime as dt, importlib.util, json, os, sys, time, traceback
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
BOT = ROOT / "bot"
CFG = json.loads((BOT / "config.json").read_text())
STATE_F, LOG_F = BOT / "state.json", BOT / "logs" / "trades.csv"
PAPER = "https://paper-api.alpaca.markets/v2"
DATA = "https://data.alpaca.markets/v2"
H = {"APCA-API-KEY-ID": os.getenv("APCA_API_KEY_ID", ""), "APCA-API-SECRET-KEY": os.getenv("APCA_API_SECRET_KEY", "")}
DRY = "--dry-run" in sys.argv
NTFY = os.getenv("NTFY_TOPIC") or CFG["ntfy_alert_topic"]
ET = "America/New_York"


# ------------------------------------------------------------------ helpers
def alert(title, msg, prio="default"):
    print(f"[ALERT] {title}: {msg}")
    if DRY:
        return
    try:
        requests.post(f"https://ntfy.sh/{NTFY}", data=msg.encode(), timeout=10,
                      headers={"Title": title, "Priority": prio})
    except Exception as e:  # alerts must never crash the bot
        print("ntfy failed:", e)


def api(method, path, **kw):
    r = requests.request(method, PAPER + path, headers=H, timeout=30, **kw)
    if r.status_code >= 400:
        raise RuntimeError(f"Alpaca {method} {path} -> {r.status_code}: {r.text[:300]}")
    return r.json() if r.text else {}


def latest_price(sym):
    r = requests.get(f"{DATA}/stocks/{sym}/trades/latest", headers=H, params={"feed": "iex"}, timeout=20)
    r.raise_for_status()
    return float(r.json()["trade"]["p"])


def load_strategy():
    folder = ROOT / "strategies" / "frozen" / CFG["strategy"]
    code = (folder / "strategy.py").read_bytes()
    import hashlib
    want = (folder / "CHECKSUM").read_text().split()[0]
    if hashlib.sha256(code).hexdigest() != want:
        raise RuntimeError("Frozen strategy checksum mismatch: refusing to trade")
    spec = importlib.util.spec_from_file_location("frozen_strategy", folder / "strategy.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def completed_closes(symbols):
    """Adjusted daily closes up to and including the last COMPLETED session (today's partial bar dropped)."""
    # yfinance keeps a sqlite cache that can report "database is locked" when it downloads
    # several symbols in parallel threads; use a private cache folder, no threads, and retry.
    import tempfile, time
    yf.set_tz_cache_location(tempfile.mkdtemp(prefix="yfcache-"))
    d = None
    for attempt in range(4):
        raw = yf.download(symbols, period="2y", interval="1d", auto_adjust=True,
                          progress=False, threads=False)
        if not raw.empty:
            d = raw["Close"].dropna(how="any")
            if len(d) > 250 and all(s in d.columns for s in symbols):
                break
        time.sleep(5 * (attempt + 1))
    if d is None or len(d) <= 250 or not all(s in d.columns for s in symbols):
        raise RuntimeError("could not download daily prices for " + ",".join(symbols))
    today = pd.Timestamp.now(tz=ET).normalize().tz_localize(None)
    d.index = pd.to_datetime(d.index).tz_localize(None)
    return d[d.index < today]


def control_command():
    """Latest STOP/START message on the ntfy control topic (last 30 days), or None."""
    try:
        r = requests.get(f"https://ntfy.sh/{CFG['ntfy_control_topic']}/json",
                         params={"poll": "1", "since": "30d"}, timeout=15)
        cmds = [json.loads(l).get("message", "").strip().upper() for l in r.text.splitlines() if l.strip()]
        cmds = [c for c in cmds if c in ("STOP", "START")]
        return cmds[-1] if cmds else None
    except Exception as e:
        print("control topic check failed:", e)
        return None


def log(rows):
    if DRY or not rows:
        return
    LOG_F.parent.mkdir(exist_ok=True)
    new = not LOG_F.exists()
    with LOG_F.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["time_utc", "strategy", "action", "symbol", "qty", "est_price", "order_id", "status", "note"])
        if new:
            w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ core
def sleeve_value(st, px):
    return sum(s["cash"] + s["qty"] * px.get(s["symbol"], 0.0) for s in st["sleeves"].values())


def fractionable(sym):
    try:
        return bool(api("GET", f"/assets/{sym}").get("fractionable", False))
    except Exception as e:
        print("asset check failed:", e); return False


def main_weights(strat):
    """Generic path for frozen strategies with KIND == "weights": target_weights(closes) -> {symbol: weight}."""
    closes = completed_closes(CFG["data_symbols"])
    last_close_day = closes.index[-1].date()
    clock = api("GET", "/clock")
    if not clock["is_open"] and not DRY:
        print("Market closed; nothing to do."); return
    st = json.loads(STATE_F.read_text()) if STATE_F.exists() else None
    if st and st.get("strategy") == CFG["strategy"] and st.get("last_decision_close") == str(last_close_day) and not DRY:
        print("Already acted on", last_close_day); return
    held = {p["symbol"]: float(p["qty"]) for p in api("GET", "/positions")}
    want = strat.target_weights(closes)
    px = {s_: latest_price(s_) for s_ in sorted(set(held) | set(want))}

    if st is None or st.get("strategy") != CFG["strategy"]:
        # first run of this strategy: carry over the bot's previous value (or start from config capital)
        start, cash, holdings = CFG["capital"], CFG["capital"], {}
        if st and "sleeves" in st:          # take over the previous strategy's positions; they are sold below
            for s_ in st["sleeves"].values():
                if s_["symbol"] not in px:
                    px[s_["symbol"]] = latest_price(s_["symbol"])
                if s_["qty"] > 0:
                    holdings[s_["symbol"]] = holdings.get(s_["symbol"], 0.0) + s_["qty"]
            cash = sum(s_["cash"] for s_ in st["sleeves"].values())
            start = sleeve_value(st, px)
        st = {"strategy": CFG["strategy"], "halted": False, "peak": start, "cash": cash, "holdings": holdings,
              "last_decision_close": None}
        alert("Trading bot: strategy switched (PAPER)", f"Now running {CFG['strategy']} with ${start:,.2f}.")
    value = st["cash"] + sum(q * px.get(k, latest_price(k)) for k, q in st["holdings"].items())
    st["peak"] = max(st["peak"], value)
    dd = value / st["peak"] - 1
    cmd = control_command()
    if cmd == "START" and st["halted"]:
        st["halted"] = False
        alert("Trading bot resumed", f"START received. Bot value ${value:,.2f}.")
    if (cmd == "STOP" or dd <= -CFG["max_drawdown"]) and not st["halted"]:
        why = "STOP command" if cmd == "STOP" else f"drawdown {dd:.1%} hit the {CFG['max_drawdown']:.0%} limit"
        st["halted"] = True; want = {}
        alert("Trading bot HALTED", f"{why}. Selling all bot positions. Post START to the control topic to resume.", "high")
    elif st["halted"]:
        print("Bot is halted; doing nothing."); return

    targets = {}
    for sym, w in want.items():
        q = value * w / px[sym]
        targets[sym] = q if fractionable(sym) else float(int(q))
    orders = []
    for sym in sorted(set(held) | set(targets)):
        diff = targets.get(sym, 0.0) - held.get(sym, 0.0)
        if abs(diff) * px[sym] >= 1.0:
            orders.append((sym, round(diff, 6)))
    orders.sort(key=lambda o: o[1])
    rows, now = [], dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    for sym, q in orders:
        side = "buy" if q > 0 else "sell"
        body = {"symbol": sym, "qty": str(abs(q)), "side": side, "type": "market", "time_in_force": "day"}
        if DRY:
            print("DRY-RUN order:", body); continue
        try:
            o = api("POST", "/orders", json=body)
            rows.append(dict(time_utc=now, strategy=CFG["strategy"], action=side, symbol=sym, qty=abs(q),
                             est_price=px[sym], order_id=o.get("id"), status=o.get("status"), note=""))
            time.sleep(2)
        except Exception as e:
            rows.append(dict(time_utc=now, strategy=CFG["strategy"], action=side, symbol=sym, qty=abs(q),
                             est_price=px[sym], order_id="", status="ERROR", note=str(e)[:200]))
            alert("Trading bot ORDER ERROR", f"{side} {abs(q):.4f} {sym}: {e}", "high")
    # book-keeping at estimated prices (the account is reconciled again on the next run)
    for r_ in rows:
        if r_["status"] == "ERROR":
            continue
        sgn = 1 if r_["action"] == "buy" else -1
        st["holdings"][r_["symbol"]] = st["holdings"].get(r_["symbol"], 0.0) + sgn * r_["qty"]
        st["cash"] -= sgn * r_["qty"] * r_["est_price"]
        if abs(st["holdings"][r_["symbol"]]) < 1e-9:
            del st["holdings"][r_["symbol"]]
    if rows:
        summary = "; ".join(f"{r['action']} {r['qty']:.4f} {r['symbol']} (~${r['qty'] * r['est_price']:,.2f})" for r in rows)
        alert("Trading bot: orders placed (PAPER)", f"{summary}. Bot value ${value:,.2f}, drawdown {dd:.1%}.")
    print(f"Decision for close {last_close_day}: weights={want}, targets={ {k: round(v, 4) for k, v in targets.items()} }, "
          f"value=${value:,.2f}, dd={dd:.1%}, orders={len(orders)}")
    st["last_decision_close"] = str(last_close_day)
    if not DRY:
        STATE_F.write_text(json.dumps(st, indent=2))
        log(rows)


def main():
    strat = load_strategy()
    if getattr(strat, "KIND", "") == "weights":
        return main_weights(strat)
    universe = CFG["data_symbols"]
    closes = completed_closes(universe)
    last_close_day = closes.index[-1].date()

    clock = api("GET", "/clock")
    if not clock["is_open"] and not DRY:
        print("Market closed; nothing to do."); return

    st = json.loads(STATE_F.read_text()) if STATE_F.exists() else None
    if st and st.get("last_decision_close") == str(last_close_day) and not DRY:
        print("Already acted on", last_close_day); return

    traded = sorted({"SPY", "EFA", strat.GEM_BOND})
    px = {s: latest_price(s) for s in traded}

    # ---- first run: start with all capital in cash in both sleeves
    if st is None:
        half = CFG["capital"] / 2
        st = {"strategy": CFG["strategy"], "halted": False, "peak": CFG["capital"],
              "sleeves": {"rsi": {"symbol": "SPY", "qty": 0.0, "cash": half, "in": False},
                          "gem": {"symbol": strat.GEM_BOND, "qty": 0.0, "cash": half}},
              "last_rebalance_month": None, "last_decision_close": None}

    value = sleeve_value(st, px)
    st["peak"] = max(st["peak"], value)
    cmd = control_command()
    dd = value / st["peak"] - 1

    # ---- kill switch / drawdown halt
    if cmd == "START" and st["halted"]:
        st["halted"] = False
        alert("Trading bot resumed", f"START received. Bot value ${value:,.2f}.")
    if (cmd == "STOP" or dd <= -CFG["max_drawdown"]) and not st["halted"]:
        why = "STOP command" if cmd == "STOP" else f"drawdown {dd:.1%} hit the {CFG['max_drawdown']:.0%} limit"
        for s in st["sleeves"].values():
            s["cash"] += s["qty"] * px.get(s["symbol"], 0); s["qty"] = 0.0
        st["sleeves"]["rsi"]["in"] = False
        st["halted"] = True
        targets = {}
        alert("Trading bot HALTED", f"{why}. Selling all bot positions. Post START to the control topic to resume.", "high")
    elif st["halted"]:
        print("Bot is halted; doing nothing."); return
    else:
        # ---- strategy decisions from completed closes
        want_rsi = strat.rsi_sleeve_in_position(closes)
        gem_asset = strat.gem_asset(closes)
        month_end_rebalance = strat.is_month_end(closes.index[-1]) or st["last_rebalance_month"] is None
        if month_end_rebalance:
            half = value / 2
            st["sleeves"]["rsi"].update(qty=half / px["SPY"] if want_rsi else 0.0, cash=0.0 if want_rsi else half, **{"in": want_rsi})
            st["sleeves"]["gem"].update(symbol=gem_asset, qty=half / px[gem_asset], cash=0.0)
            st["last_rebalance_month"] = str(last_close_day)[:7]
        else:
            r = st["sleeves"]["rsi"]
            if want_rsi and not r["in"]:
                r.update(qty=r["cash"] / px["SPY"], cash=0.0, **{"in": True})
            elif not want_rsi and r["in"]:
                r.update(cash=r["qty"] * px["SPY"], qty=0.0, **{"in": False})
        targets = {}
        for s in st["sleeves"].values():
            if s["qty"] > 0:
                targets[s["symbol"]] = targets.get(s["symbol"], 0.0) + s["qty"]

    # ---- reconcile with the account and place orders (sells first)
    held = {p["symbol"]: float(p["qty"]) for p in api("GET", "/positions")}
    orders = []
    for sym in sorted(set(held) | set(targets)):
        if sym not in px:
            px[sym] = latest_price(sym)
        diff = targets.get(sym, 0.0) - held.get(sym, 0.0)
        if abs(diff) * px[sym] >= 1.0:
            orders.append((sym, round(diff, 6)))
    orders.sort(key=lambda o: o[1])  # negative (sells) first

    rows, now = [], dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    for sym, q in orders:
        side = "buy" if q > 0 else "sell"
        body = {"symbol": sym, "qty": str(abs(q)), "side": side, "type": "market", "time_in_force": "day"}
        if DRY:
            print("DRY-RUN order:", body); continue
        try:
            o = api("POST", "/orders", json=body)
            rows.append(dict(time_utc=now, strategy=CFG["strategy"], action=side, symbol=sym, qty=abs(q),
                             est_price=px[sym], order_id=o.get("id"), status=o.get("status"), note=""))
            time.sleep(2)
        except Exception as e:
            rows.append(dict(time_utc=now, strategy=CFG["strategy"], action=side, symbol=sym, qty=abs(q),
                             est_price=px[sym], order_id="", status="ERROR", note=str(e)[:200]))
            alert("Trading bot ORDER ERROR", f"{side} {abs(q):.4f} {sym}: {e}", "high")

    if rows:
        summary = "; ".join(f"{r['action']} {r['qty']:.4f} {r['symbol']} (~${r['qty'] * r['est_price']:,.2f})" for r in rows)
        alert("Trading bot: orders placed (PAPER)", f"{summary}. Bot value ${value:,.2f}, drawdown {dd:.1%}.")
    print(f"Decision for close {last_close_day}: targets={ {k: round(v, 4) for k, v in targets.items()} }, "
          f"value=${value:,.2f}, dd={dd:.1%}, orders={len(orders)}")
    st["last_decision_close"] = str(last_close_day)
    if not DRY:
        STATE_F.write_text(json.dumps(st, indent=2))
        log(rows)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        traceback.print_exc()
        alert("Trading bot ERROR", f"{type(e).__name__}: {str(e)[:300]}", "high")
        sys.exit(1)
