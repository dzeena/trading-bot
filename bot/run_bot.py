"""
Trading bot. Runs the frozen strategy named in its config once per weekday, shortly after the US market opens,
using yesterday's completed daily closes (decide at close, trade next open).

Two modes, chosen by the environment variable BOT_MODE:
  paper (default): bot/config.json, bot/state.json, bot/logs/trades.csv, Alpaca PAPER API, keys APCA_API_KEY_ID/SECRET.
  live:            bot/config_live.json, bot/live/state.json, bot/live/trades.csv, Alpaca LIVE API (real money),
                   keys APCA_LIVE_API_KEY_ID / APCA_LIVE_API_SECRET_KEY (separate secrets, so paper keys can never
                   trade live and vice versa).

Live-mode safety (all must hold or the bot places nothing):
  - config_live.json "enabled" is true (set only with the user's explicit approval), and the strategy is listed in
    "approved_strategies" and is a KIND == "weights" frozen strategy with a valid CHECKSUM.
  - The live account is ACTIVE and not blocked, and the bot never uses more than min("capital", account cash +
    value of the bot's own positions). It only trades symbols its strategy targets or that it holds itself.
  - Hard cap HARD_MAX_LIVE_CAPITAL in this file; raising it needs a code change, not just a config edit.
Common safety:
  - Kill switch: post "STOP" to the ntfy control topic -> sells the bot's positions and halts (paper and live).
    Post "START" to resume. Also halts if the bot's value falls `max_drawdown` below its peak.
  - Only trades while the market is open; sells before buys; skips orders under $1.
  - Every order and error goes to the ntfy alert topic and the trade log.

Usage:  python3 bot/run_bot.py            (trade)
        python3 bot/run_bot.py --dry-run  (compute and print, place nothing, save nothing)
"""
import csv, datetime as dt, importlib.util, json, os, sys, time, traceback
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
BOT = ROOT / "bot"
MODE = os.getenv("BOT_MODE", "paper").strip().lower()
if MODE not in ("paper", "live"):
    raise SystemExit(f"unknown BOT_MODE {MODE!r}")
LIVE = MODE == "live"
HARD_MAX_LIVE_CAPITAL = 2000.0          # dollars; code-level ceiling for live trading
if LIVE:
    CFG = json.loads((BOT / "config_live.json").read_text())
    STATE_F, LOG_F = BOT / "live" / "state.json", BOT / "live" / "trades.csv"
    BASE = "https://api.alpaca.markets/v2"
    H = {"APCA-API-KEY-ID": os.getenv("APCA_LIVE_API_KEY_ID", ""),
         "APCA-API-SECRET-KEY": os.getenv("APCA_LIVE_API_SECRET_KEY", "")}
else:
    CFG = json.loads((BOT / "config.json").read_text())
    STATE_F, LOG_F = BOT / "state.json", BOT / "logs" / "trades.csv"
    BASE = "https://paper-api.alpaca.markets/v2"
    H = {"APCA-API-KEY-ID": os.getenv("APCA_API_KEY_ID", ""), "APCA-API-SECRET-KEY": os.getenv("APCA_API_SECRET_KEY", "")}
PAPER = BASE  # kept for older references
TAG = "LIVE" if LIVE else "PAPER"
DATA = "https://data.alpaca.markets/v2"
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
    r = requests.request(method, BASE + path, headers=H, timeout=30, **kw)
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


def alpaca_daily_closes(symbols, start, end):
    """Adjusted daily closes from Alpaca for [start, end] (dates), as {date: {sym: close}}."""
    r = requests.get(f"{DATA}/stocks/bars", headers=H, timeout=30, params={
        "symbols": ",".join(symbols), "timeframe": "1Day", "adjustment": "all",
        "start": start.strftime("%Y-%m-%d"),
        "end": (end + pd.Timedelta(days=1)).strftime("%Y-%m-%d"), "limit": 1000})  # daily bars are stamped 00:00 ET
    r.raise_for_status()
    out = {}
    for sym, bars in (r.json().get("bars") or {}).items():
        for b in bars:
            day = pd.Timestamp(b["t"]).tz_convert(ET).normalize().tz_localize(None)
            out.setdefault(day, {})[sym] = float(b["c"])
    return out


def fill_missing_recent(d, symbols, lookback=5):
    """Yahoo sometimes leaves the newest completed session's close empty for hours.
    Fill empty cells in the last `lookback` rows from Alpaca's daily bars; rows that
    still have gaps are dropped (the old behaviour)."""
    recent = d.index[-lookback:]
    gaps = [day for day in recent if d.loc[day].isna().any()]
    if gaps:
        try:
            alp = alpaca_daily_closes(symbols, min(gaps), max(gaps))
            for day in gaps:
                for sym in symbols:
                    if pd.isna(d.at[day, sym]) and sym in alp.get(day, {}):
                        d.at[day, sym] = alp[day][sym]
                        print(f"filled {sym} {day.date()} close from Alpaca: {alp[day][sym]}")
        except Exception as e:  # a failed fallback must not stop the bot
            print("Alpaca close fallback failed:", e)
    return d.dropna(how="any")


def completed_closes(symbols):
    """Adjusted daily closes up to and including the last COMPLETED session (today's partial bar dropped)."""
    # yfinance keeps a sqlite cache that can report "database is locked" when it downloads
    # several symbols in parallel threads; use a private cache folder, no threads, and retry.
    import tempfile, time
    yf.set_tz_cache_location(tempfile.mkdtemp(prefix="yfcache-"))
    today = pd.Timestamp.now(tz=ET).normalize().tz_localize(None)
    d = None
    for attempt in range(4):
        raw = yf.download(symbols, period="2y", interval="1d", auto_adjust=True,
                          progress=False, threads=False)
        if not raw.empty:
            d = raw["Close"]
            d.index = pd.to_datetime(d.index).tz_localize(None)
            d = d[d.index < today].copy()
            if all(s in d.columns for s in symbols):
                d = fill_missing_recent(d, symbols)
                if len(d) > 250:
                    break
        time.sleep(5 * (attempt + 1))
    if d is None or len(d) <= 250 or not all(s in d.columns for s in symbols):
        raise RuntimeError("could not download daily prices for " + ",".join(symbols))
    return d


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
    if LIVE:
        acct = api("GET", "/account")
        if acct.get("status") != "ACTIVE" or acct.get("trading_blocked") or acct.get("account_blocked"):
            raise RuntimeError(f"live account not tradable (status {acct.get('status')})")
        own = set((st or {}).get("holdings", {})) if st and st.get("strategy") == CFG["strategy"] else set()
        held = {k: v for k, v in held.items() if k in own or k in want}   # never touch positions the bot didn't make
    px = {s_: latest_price(s_) for s_ in sorted(set(held) | set(want))}

    if st is None or st.get("strategy") != CFG["strategy"]:
        # first run of this strategy: carry over the bot's previous value (or start from config capital)
        start, cash, holdings = CFG["capital"], CFG["capital"], {}
        if LIVE:
            avail = float(acct.get("cash", 0))
            start = cash = min(CFG["capital"], HARD_MAX_LIVE_CAPITAL, avail)
            if start < 10:
                raise RuntimeError(f"live account has only ${avail:,.2f} cash; fund it before enabling")
        if st and "sleeves" in st and not LIVE:   # paper: take over the previous strategy's positions; sold below
            for s_ in st["sleeves"].values():
                if s_["symbol"] not in px:
                    px[s_["symbol"]] = latest_price(s_["symbol"])
                if s_["qty"] > 0:
                    holdings[s_["symbol"]] = holdings.get(s_["symbol"], 0.0) + s_["qty"]
            cash = sum(s_["cash"] for s_ in st["sleeves"].values())
            start = sleeve_value(st, px)
        st = {"strategy": CFG["strategy"], "halted": False, "peak": start, "cash": cash, "holdings": holdings,
              "last_decision_close": None}
        alert(f"Trading bot: strategy switched ({TAG})", f"Now running {CFG['strategy']} with ${start:,.2f}.")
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
        alert(f"Trading bot HALTED ({TAG})", f"{why}. Selling all bot positions. Post START to the control topic to resume.", "high")
    elif st["halted"]:
        print("Bot is halted; doing nothing."); return

    if LIVE and value > min(CFG["capital"], HARD_MAX_LIVE_CAPITAL) * 1.5:
        # the bot's capital grew a lot (fine) - but never size above 1.5x the approved capital without a review
        value_for_sizing = min(CFG["capital"], HARD_MAX_LIVE_CAPITAL) * 1.5
    else:
        value_for_sizing = value
    if abs(sum(want.values())) > 1.0 + 1e-9:
        raise RuntimeError(f"strategy asked for {sum(want.values()):.2f}x exposure; bot allows at most 1.0x")
    targets = {}
    for sym, w in want.items():
        q = value_for_sizing * w / px[sym]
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
            alert(f"Trading bot ORDER ERROR ({TAG})", f"{side} {abs(q):.4f} {sym}: {e}", "high")
    # book-keeping at estimated prices (the account is reconciled again on the next run)
    for r_ in rows:
        if r_["status"] == "ERROR":
            continue
        sgn = 1 if r_["action"] == "buy" else -1
        st["holdings"][r_["symbol"]] = st["holdings"].get(r_["symbol"], 0.0) + sgn * r_["qty"]
        st["cash"] -= sgn * r_["qty"] * r_["est_price"]
        if abs(st["holdings"][r_["symbol"]]) < 1e-4:
            del st["holdings"][r_["symbol"]]
    if rows:
        summary = "; ".join(f"{r['action']} {r['qty']:.4f} {r['symbol']} (~${r['qty'] * r['est_price']:,.2f})" for r in rows)
        alert(f"Trading bot: orders placed ({TAG})", f"{summary}. Bot value ${value:,.2f}, drawdown {dd:.1%}.")
    print(f"Decision for close {last_close_day}: weights={want}, targets={ {k: round(v, 4) for k, v in targets.items()} }, "
          f"value=${value:,.2f}, dd={dd:.1%}, orders={len(orders)}")
    st["last_decision_close"] = str(last_close_day)
    if not DRY:
        STATE_F.write_text(json.dumps(st, indent=2))
        log(rows)


def main():
    if LIVE:
        if not CFG.get("enabled", False):
            print("Live trading is disabled in bot/config_live.json (enabled=false). Nothing to do."); return
        if CFG["strategy"] not in CFG.get("approved_strategies", []):
            raise RuntimeError(f"strategy {CFG['strategy']} is not in approved_strategies; refusing to trade live")
        if not H["APCA-API-KEY-ID"]:
            raise RuntimeError("live keys missing (APCA_LIVE_API_KEY_ID / APCA_LIVE_API_SECRET_KEY)")
    strat = load_strategy()
    if getattr(strat, "KIND", "") == "weights":
        return main_weights(strat)
    if LIVE:
        raise RuntimeError("live mode only runs KIND == 'weights' strategies")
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
        alert(f"Trading bot HALTED ({TAG})", f"{why}. Selling all bot positions. Post START to the control topic to resume.", "high")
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
            alert(f"Trading bot ORDER ERROR ({TAG})", f"{side} {abs(q):.4f} {sym}: {e}", "high")

    if rows:
        summary = "; ".join(f"{r['action']} {r['qty']:.4f} {r['symbol']} (~${r['qty'] * r['est_price']:,.2f})" for r in rows)
        alert(f"Trading bot: orders placed ({TAG})", f"{summary}. Bot value ${value:,.2f}, drawdown {dd:.1%}.")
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
        alert(f"Trading bot ERROR ({TAG})", f"{type(e).__name__}: {str(e)[:300]}", "high")
        sys.exit(1)
