"""Daily health check for the PAPER practice bot (runs on GitHub Actions after the bot's two daily runs).

Checks, on trading days only:
  1. The practice-bot workflow ran today and no run failed.
  2. bot/state.json acted on the last completed session (last_decision_close = previous trading day).
  3. No order placed today was rejected, canceled or expired, or is still unfilled.
  4. The Alpaca paper positions match what bot/state.json says the bot holds.
  5. The bot holds what the frozen strategy says it should hold right now.
Silent when all is well. Any problem -> one high-priority ntfy alert and a failed (red) workflow run.
Read-only: never places or cancels orders, never edits state. `--dry-run` prints instead of alerting.
"""
import datetime as dt, json, os, sys
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_bot as rb  # noqa: E402  (paper mode unless BOT_MODE=live; nothing runs on import)

ET = ZoneInfo("America/New_York")
UNFILLED = {"new", "accepted", "pending_new", "partially_filled", "accepted_for_bidding", "held"}
FAILED = {"rejected", "canceled", "expired", "suspended", "stopped"}


def workflow_runs_today(today):
    repo, token = os.getenv("GITHUB_REPOSITORY"), os.getenv("GITHUB_TOKEN")
    if not (repo and token):
        return None  # not on GitHub Actions; skip this check
    r = requests.get(f"https://api.github.com/repos/{repo}/actions/workflows/practice-bot.yml/runs",
                     headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
                     params={"per_page": 20, "event": "schedule"}, timeout=30)
    r.raise_for_status()
    runs = []
    for run in r.json().get("workflow_runs", []):
        started = dt.datetime.fromisoformat(run["created_at"].replace("Z", "+00:00")).astimezone(ET).date()
        if started == today:
            runs.append(run)
    return runs


def check():
    problems, notes = [], []
    now = dt.datetime.now(ET)
    today = now.date()
    cal = rb.api("GET", "/calendar", params={"start": str(today - dt.timedelta(days=10)), "end": str(today)})
    days = [dt.date.fromisoformat(d["date"]) for d in cal]
    if today not in days:
        print(f"{today} is not a trading day; nothing to check."); return problems, notes
    prev_day = max(d for d in days if d < today)

    # 1. workflow runs
    runs = workflow_runs_today(today)
    if runs is not None:
        if not runs:
            problems.append("The practice bot did not run today (no scheduled GitHub run found).")
        bad = [r_ for r_ in runs if r_.get("conclusion") not in (None, "success", "skipped")]
        for r_ in bad:
            problems.append(f"A practice-bot run ended '{r_['conclusion']}': {r_['html_url']}")

    # 2. state acted on the last session
    st = json.loads(rb.STATE_F.read_text()) if rb.STATE_F.exists() else {}
    if st.get("strategy") != rb.CFG["strategy"]:
        problems.append(f"state.json runs {st.get('strategy')!r} but config says {rb.CFG['strategy']!r}.")
    if st.get("last_decision_close") != str(prev_day):
        problems.append(f"The bot has not acted on the {prev_day} close yet "
                        f"(last decision: {st.get('last_decision_close')}).")
    halted = bool(st.get("halted"))
    if halted:
        notes.append("Bot is HALTED (STOP command or drawdown limit); it should hold nothing.")

    # 3. today's orders
    start_et = dt.datetime.combine(today, dt.time(0, 0), ET).isoformat()
    for o in rb.api("GET", "/orders", params={"status": "all", "after": start_et, "limit": 100}):
        s = o.get("status", "")
        desc = f"{o.get('side')} {o.get('qty') or o.get('notional')} {o.get('symbol')}"
        if s in FAILED:
            problems.append(f"Order {desc} was {s}.")
        elif s in UNFILLED:
            problems.append(f"Order {desc} is still '{s}' (not filled).")

    # 4. account positions vs the bot's own records
    held = {p["symbol"]: float(p["qty"]) for p in rb.api("GET", "/positions")}
    booked = {k: float(v) for k, v in st.get("holdings", {}).items() if abs(float(v)) > 1e-4}
    for sym in sorted(set(held) | set(booked)):
        h, b = held.get(sym, 0.0), booked.get(sym, 0.0)
        if abs(h - b) > max(0.01 * abs(b), 1e-3):
            problems.append(f"{sym}: account holds {h:.4f}, bot records {b:.4f}.")

    # 5. holdings vs what the frozen strategy wants now
    strat = rb.load_strategy()  # also verifies the frozen checksum
    if getattr(strat, "KIND", "") == "weights":
        want = set() if halted else {k for k, w in strat.target_weights(rb.completed_closes(rb.CFG["data_symbols"])).items()
                                     if w > 0}
        have = {k for k, q in held.items() if q > 1e-4}
        if want != have:
            problems.append(f"Strategy wants {sorted(want) or 'cash'}, account holds {sorted(have) or 'cash'}.")
        notes.append(f"Strategy {rb.CFG['strategy']} wants {sorted(want) or 'cash'}; account holds "
                     f"{sorted(have) or 'cash'}.")
    else:
        notes.append(f"Strategy kind {getattr(strat, 'KIND', 'sleeves')!r}: holdings-vs-strategy check skipped.")
    return problems, notes


def main():
    try:
        problems, notes = check()
    except Exception as e:  # the check itself broke: say so rather than stay silent
        problems, notes = [f"Health check could not run: {type(e).__name__}: {str(e)[:250]}"], []
    lines = (["PROBLEMS:"] + [f"- {p}" for p in problems] if problems else ["All checks passed."]) + \
            [f"- {n}" for n in notes]
    text = "\n".join(lines)
    print(text)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text("## Practice bot health check\n\n" + text + "\n")
    if problems:
        rb.alert(f"Trading bot HEALTH CHECK: {len(problems)} problem(s) ({rb.TAG})", text[:1500], "high")
        sys.exit(1)


if __name__ == "__main__":
    main()
