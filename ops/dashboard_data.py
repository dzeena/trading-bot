"""Build the trading-bot dashboard's data files from this repo (plus GitHub run status and Yahoo prices).

Writes ops/dashboard/<dataset>.json, each {"rows": [...], "meta": [...]}, for the dashboard artifact
"Trading bot dashboard". Read-only: it never trades and never changes repo files other than ops/dashboard/.
Run from the repo root on an up-to-date main:  python3 ops/dashboard_data.py
GitHub data needs `gh` (or GITHUB_TOKEN); Yahoo data needs query1.finance.yahoo.com. Each part fails on its own.
"""
import csv, datetime as dt, json, os, re, subprocess, sys
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "ops" / "dashboard"
REPO = "dzeena/trading-bot"
ET = ZoneInfo("America/New_York")
NOW = dt.datetime.now(dt.timezone.utc)
UA = {"User-Agent": "Mozilla/5.0"}
SOURCE = Path(__file__).read_text()
LIVE_DAYS_NEEDED = 60          # proposed bar: trading days of practice before real money is considered


def read(p):
    f = ROOT / p
    return f.read_text() if f.exists() else ""


def gh(path):
    """GitHub REST GET via the gh CLI (or GITHUB_TOKEN)."""
    tok = os.getenv("GITHUB_TOKEN")
    if tok:
        r = requests.get(f"https://api.github.com/{path}", headers={"Authorization": f"Bearer {tok}"}, timeout=30)
        r.raise_for_status()
        return r.json()
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60)
    if out.returncode:
        raise RuntimeError(out.stderr.strip()[:200])
    return json.loads(out.stdout)


def closes(sym, start, adjusted=False):
    """Daily closes {date: close} from Yahoo since `start` (a date). adjusted=True: dividend-adjusted closes,
    as the bot and the backtests use (the 200-day trend check must use these)."""
    p1 = int(dt.datetime.combine(start - dt.timedelta(days=400), dt.time()).timestamp())
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}",
                     params={"period1": p1, "period2": int(NOW.timestamp()), "interval": "1d"}, headers=UA, timeout=30)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    tz = ZoneInfo(res["meta"].get("exchangeTimezoneName", "America/New_York"))
    out = {}
    ts, cl = res["timestamp"], res["indicators"]["quote"][0]["close"]
    if adjusted and res["indicators"].get("adjclose"):
        cl = res["indicators"]["adjclose"][0]["adjclose"]
    now_local = dt.datetime.now(tz)
    for k, (t, c) in enumerate(zip(ts, cl)):
        d = dt.datetime.fromtimestamp(t, tz).date()
        if d == now_local.date() and now_local.time() < dt.time(16, 0):
            continue                                    # today's bar is partial until the 4 PM ET close
        if c is None and k == len(ts) - 1:
            c = res["meta"].get("regularMarketPrice")   # Yahoo sometimes leaves the newest close empty for hours
        if c is not None:
            out[d] = float(c)
    return out


def clean(s):
    s = re.sub(r"\*\*|`", "", s or "")
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s.strip()


def table_rows(text, header_first):
    """Rows of every markdown table whose first header cell is `header_first`, with the section heading."""
    rows, cols, section = [], None, ""
    for line in text.splitlines():
        if line.startswith("## "):
            section, cols = line[3:].strip(), None
            continue
        if not line.startswith("|"):
            cols = None if not line.strip() else cols
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols is None:
            cols = cells if cells and clean(cells[0]) == header_first else None
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        rows.append((section, dict(zip(cols, cells))))
    return rows


def section_after(text, heading_re):
    """Text of the LAST markdown section whose heading matches `heading_re`, up to the next heading."""
    blocks = re.split(r"(?m)^(#{2,3} .*)$", text)
    found = ""
    for i in range(1, len(blocks), 2):
        if re.search(heading_re, blocks[i]):
            found = blocks[i + 1]
    return found


def bullets(text, limit=6):
    items, cur = [], None
    for line in text.splitlines():
        if re.match(r"^\s{0,2}[-*] |^\s{0,2}\d+\. ", line):
            if cur:
                items.append(cur)
            cur = re.sub(r"^\s*([-*]|\d+\.)\s+", "", line).strip()
        elif cur is not None and line.startswith("  ") and line.strip():
            cur += " " + line.strip()
        elif not line.strip() and cur:
            items.append(cur); cur = None
    if cur:
        items.append(cur)
    return [clean(i) for i in items][:limit]


# --------------------------------------------------------------------------- datasets
def ds_account_equity_trades():
    cfg = json.loads(read("bot/config.json") or "{}")
    st = json.loads(read("bot/state.json") or "{}")
    trades = list(csv.DictReader(read("bot/logs/trades.csv").splitlines()))
    start_capital = float(cfg.get("capital", 500))
    start_day = (dt.date.fromisoformat(trades[0]["time_utc"][:10]) if trades else dt.date.today())
    syms = sorted({t["symbol"] for t in trades} | set(st.get("holdings", {})) | {"SPY"})
    px = {s: closes(s, start_day) for s in syms}
    days = sorted(d for d in px["SPY"] if d >= start_day)

    # equity curve: replay the trade log at its booked prices, value at each day's close
    cash, hold, eq, i = start_capital, {}, [], 0
    tl = sorted(trades, key=lambda t: t["time_utc"])
    for d in days:
        while i < len(tl) and dt.date.fromisoformat(tl[i]["time_utc"][:10]) <= d:
            t = tl[i]; q = float(t["qty"]); p = float(t["est_price"]); sgn = 1 if t["action"] == "buy" else -1
            if t.get("status") != "ERROR":
                hold[t["symbol"]] = hold.get(t["symbol"], 0.0) + sgn * q; cash -= sgn * q * p
            i += 1
        val = cash + sum(q * px[s].get(d, 0.0) for s, q in hold.items() if abs(q) > 1e-4)
        spy = start_capital * px["SPY"][d] / px["SPY"][days[0]]
        eq.append({"date": d.isoformat(), "bot": round(val, 2), "spy": round(spy, 2)})

    spy_hist = closes("SPY", dt.date.today(), adjusted=True)   # same basis as the bot's frozen rule
    sd = sorted(spy_hist)
    spy_close, sma200 = spy_hist[sd[-1]], sum(spy_hist[d] for d in sd[-200:]) / 200
    holdings = {k: float(v) for k, v in st.get("holdings", {}).items() if abs(float(v)) > 1e-4}
    value = st.get("cash", start_capital) + sum(q * px.get(s, {}).get(days[-1], 0.0) for s, q in holdings.items())
    held = ", ".join(sorted(holdings)) or "Cash"
    above = spy_close > sma200
    want = "SSO (2× S&P 500)" if above else "Cash"
    # the bot only updates state.peak when it decides, so take the highest value seen (state, daily curve, now)
    peak = max([float(st.get("peak", value)), value] + [r["bot"] for r in eq])
    acct = [{
        "strategy": st.get("strategy", cfg.get("strategy")), "mode": cfg.get("mode", "paper"),
        "value": round(value, 2), "peak": round(peak, 2), "start_value": start_capital,
        "start_date": start_day.isoformat(), "return_pct": round((value / start_capital - 1) * 100, 2),
        "spy_return_pct": round((eq[-1]["spy"] / start_capital - 1) * 100, 2) if eq else None,
        "drawdown_pct": round((value / peak - 1) * 100, 2),
        "holding": held, "strategy_wants": want, "spy_close": round(spy_close, 2), "spy_sma200": round(sma200, 2),
        "spy_vs_sma_pct": round((spy_close / sma200 - 1) * 100, 2), "spy_close_date": sd[-1].isoformat(),
        "last_decision": st.get("last_decision_close"), "halted": bool(st.get("halted")),
    }]
    tr = [{"date": t["time_utc"][:10], "strategy": t["strategy"], "action": t["action"], "symbol": t["symbol"],
           "qty": round(float(t["qty"]), 4), "price": round(float(t["est_price"]), 2),
           "amount": round(float(t["qty"]) * float(t["est_price"]), 2), "status": t["status"]} for t in reversed(tl)]
    return acct, eq, tr


def ds_jobs_and_runs():
    runs = gh(f"repos/{REPO}/actions/runs?per_page=100")["workflow_runs"]
    def last(name_part, scheduled_only=False):
        for r in runs:
            if name_part in r["name"] and (not scheduled_only or r["event"] == "schedule") and r["status"] == "completed":
                return r
    log = read("research/LOG.md")
    dates = re.findall(r"(?m)^## (\d{4}-\d{2}-\d{2})", log)
    weekly = re.findall(r"(?m)^## (\d{4}-\d{2}-\d{2})", read("research/WEEKLY.md"))
    maint = re.findall(r"(?m)^## (\d{4}-\d{2}-\d{2})", read("ops/MAINTENANCE_LOG.md"))
    rows = []
    for job, sched, r in [("Practice bot", "Weekdays ~9:37 AM ET (backup ~12:13 PM)", last("Practice trading bot", True)),
                          ("Health check", "Weekdays ~2:29 PM ET", last("health check", True) or last("health check"))]:
        rows.append({"job": job, "schedule": sched,
                     "last_run": r["created_at"] if r else None,
                     "result": ("OK" if r and r["conclusion"] == "success" else (r["conclusion"] if r else "Not run yet")),
                     "link": r["html_url"] if r else f"https://github.com/{REPO}/actions"})
    for job, sched, d in [("Strategy research", "Weekdays 6:17 PM ET", dates[-1] if dates else None),
                          ("Maintainer", "Saturdays 2:37 PM ET", maint[-1] if maint else None),
                          ("Weekly recap", "Sundays 6:43 PM ET", weekly[-1] if weekly else None)]:
        rows.append({"job": job, "schedule": sched, "last_run": d, "result": "OK" if d else "Not run yet",
                     "link": f"https://github.com/{REPO}"})
    failed = [r for r in runs if r["conclusion"] == "failure" and r["event"] == "schedule"
              and dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) > NOW - dt.timedelta(days=3)]
    return rows, failed, runs


def ds_needs(failed, prs):
    rows = []
    for p in prs:
        rows.append({"item": f"Approve or close pull request #{p['number']}", "detail": p["title"], "link": p["html_url"]})
    for r in failed:
        rows.append({"item": f"Failed run: {r['name']}", "detail": f"{r['created_at'][:16].replace('T', ' ')} UTC",
                     "link": r["html_url"]})
    log = read("research/LOG.md")
    last_entry = log.split("\n## ")[-1]
    m = re.search(r"(?mi)^- User:\s*(.+)$", last_entry)
    if m and not re.match(r"(?i)nothing", m.group(1).strip()):
        rows.append({"item": "Research asks you", "detail": clean(m.group(1)), "link": f"https://github.com/{REPO}/blob/main/research/LOG.md"})
    return rows


def ds_strategies():
    rows = []
    for _, r in table_rows(read("research/CANDIDATES.md"), "Strategy"):
        status = clean(r.get("Status", ""))
        if "HIGHER-RISK" in status and "FROZEN" in status and "approved" in status.lower():
            label = "Practice trading"
        elif "FAILED" in status or "Not eligible" in status or "below" in status.lower():
            label = "Not eligible"
        elif "FROZEN" in status:
            label = "Approved"
        else:
            label = "Watch"
        rows.append({"strategy": clean(r.get("Strategy")), "market": clean(r.get("Market / TF")),
                     "test_return": clean(r.get("Test return")), "sharpe": clean(r.get("Test Sharpe")),
                     "max_drawdown": clean(r.get("Max DD")), "trades": clean(r.get("Trades")),
                     "added": clean(r.get("Added")), "label": label, "status": status[:300]})
    return rows


def ds_tested():
    verdict = {"❌": "Rejected", "👀": "Watch", "🧪": "Practice", "✅": "Passed"}
    rows = []
    for section, r in table_rows(read("research/STRATEGIES.md"), "Strategy"):
        st = r.get("Status", "")
        v = next((name for e, name in verdict.items() if e in st), "Other")
        period = re.sub(r"^\d+\.\s*", "", section).split("(")[0].strip()
        if section.lower().startswith("up next"):
            period = "Other"
        rows.append({"strategy": clean(r.get("Strategy")), "market": clean(r.get("Market")),
                     "result": clean(r.get("Test result")), "verdict": v, "tested": clean(r.get("Tested")),
                     "holding_period": period})
    rows.sort(key=lambda x: x["tested"], reverse=True)
    return rows


def ds_queue():
    rows = []
    q = read("research/QUEUE.md")
    upnext = q.split("## Done")[0]
    for _, r in table_rows(upnext, "#"):
        rows.append({"rank": int(clean(r.get("#")) or 0), "idea": clean(r.get("Idea")), "market": clean(r.get("Market")),
                     "hold": clean(r.get("Hold")), "evidence": clean(r.get("Evidence / source")),
                     "tier": clean(r.get("Tier"))})
    return rows


def ds_recs():
    rows = []
    log = read("research/LOG.md")
    d = re.findall(r"(?m)^## (\d{4}-\d{2}-\d{2})", log)
    for b in bullets(section_after(log, r"Recommendations"), 5):
        if re.match(r"(?i)user:\s*nothing", b):
            continue
        rows.append({"source": "Research", "date": d[-1] if d else "", "text": b})
    wk = read("research/WEEKLY.md")
    wd = re.findall(r"(?m)^## (\d{4}-\d{2}-\d{2})", wk)
    last = wk.split("\n## ")[-1]
    m = re.search(r"RECOMMENDATIONS:\s*(.+)", last, re.S)
    for b in bullets(m.group(1) if m else "", 4):
        rows.append({"source": "Weekly recap", "date": wd[-1] if wd else "", "text": b})
    ml = read("ops/MAINTENANCE_LOG.md")
    md = re.findall(r"(?m)^## (\d{4}-\d{2}-\d{2})", ml)
    for b in bullets(section_after(ml.split("\n## ")[-1] if md else "", r"Ideas for next time")
                     or (re.search(r"\*\*Ideas for next time\*\*(.+)", ml.split("\n## ")[-1], re.S) or [None, ""])[1], 4):
        rows.append({"source": "Maintainer", "date": md[-1] if md else "", "text": b})
    return rows


def ds_checklist(acct, runs):
    cfg_live = json.loads(read("bot/config_live.json") or "{}")
    strat = acct[0]["strategy"] if acct else ""
    frozen = (ROOT / "strategies" / "frozen" / strat).is_dir()
    reviewed = any(strat in p.name for p in (ROOT / "research" / "reviews").glob("*.md"))
    # practice days: trading days since this strategy started on paper (first trade or decision under its name)
    trades = list(csv.DictReader(read("bot/logs/trades.csv").splitlines()))
    first = min((t["time_utc"][:10] for t in trades if t["strategy"] == strat), default=None)
    spy = closes("SPY", dt.date.today())
    n_days = sum(1 for d in spy if first and d >= dt.date.fromisoformat(first))
    recent_fail = [r for r in runs if r["conclusion"] == "failure" and r["event"] == "schedule"
                   and ("Practice" in r["name"] or "health" in r["name"])
                   and dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) > NOW - dt.timedelta(days=28)]
    return [
        {"step": "A strategy is approved and frozen", "done": frozen, "detail": strat or "none"},
        {"step": "It passed the independent review", "done": reviewed,
         "detail": "review on file" if reviewed else "not reviewed yet (approved before the reviewer existed)"},
        {"step": f"At least {LIVE_DAYS_NEEDED} trading days of practice trading", "done": n_days >= LIVE_DAYS_NEEDED,
         "detail": f"{n_days} of {LIVE_DAYS_NEEDED} trading days so far" + (f" (since {first})" if first else "")},
        {"step": "Practice results in line with the backtest", "done": False,
         "detail": "judged once the practice period is complete"},
        {"step": "No failed bot runs or health checks in the last 4 weeks", "done": not recent_fail,
         "detail": f"{len(recent_fail)} failed run(s)" if recent_fail else "none failed"},
        {"step": "Your approval and a real-money limit", "done": bool(cfg_live.get("enabled")) and strat in cfg_live.get("approved_strategies", []),
         "detail": "real-money trading is off" if not cfg_live.get("enabled") else f"on, capital ${cfg_live.get('capital')}"},
    ]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = [{"label": "dashboard_data.py", "value": SOURCE, "type": "code", "lang": "python"},
            {"label": "Built", "value": NOW.isoformat(timespec="seconds")},
            {"label": "Repo commit", "value": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                                                             capture_output=True, text=True).stdout.strip()}]
    results, errors = {}, []
    def put(name, rows):
        results[name] = rows
        (OUT / f"{name}.json").write_text(json.dumps({"rows": rows, "meta": meta}, indent=1, default=str))
    acct, runs = [], []
    try:
        acct, eq, tr = ds_account_equity_trades(); put("account", acct); put("equity", eq); put("trades", tr)
    except Exception as e:
        errors.append(f"account: {e}")
    try:
        jobs, failed, runs = ds_jobs_and_runs(); put("jobs", jobs)
        prs = gh(f"repos/{REPO}/pulls?state=open&per_page=50")
        put("needs", ds_needs(failed, prs))
    except Exception as e:
        errors.append(f"jobs/needs: {e}")
    for name, fn in [("strategies", ds_strategies), ("tested", ds_tested), ("queue", ds_queue), ("recs", ds_recs)]:
        try:
            put(name, fn())
        except Exception as e:
            errors.append(f"{name}: {e}")
    try:
        put("checklist", ds_checklist(acct, runs))
    except Exception as e:
        errors.append(f"checklist: {e}")
    print(json.dumps({k: len(v) for k, v in results.items()}))
    if errors:
        print("ERRORS:\n" + "\n".join(errors), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
