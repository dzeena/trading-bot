"""Offline tests for bot/health_check.py (no network, no orders). Run: python3 tests/test_health_check.py"""
import datetime as dt, importlib.util, json, os, sys, tempfile
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ET = ZoneInfo("America/New_York")


def load():
    os.environ["BOT_MODE"] = "paper"
    sys.path.insert(0, str(ROOT / "bot"))
    spec = importlib.util.spec_from_file_location("health_check_t", ROOT / "bot" / "health_check.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def setup(hc, *, above=True, positions=None, holdings=None, orders=(), runs="ok", last_close=None,
          strategy=None, halted=False):
    """Wire the health check to fakes. Today is always a trading day; the previous calendar entry is yesterday."""
    today = dt.datetime.now(ET).date()
    prev = today - dt.timedelta(days=1)
    rb = hc.rb
    tmp = Path(tempfile.mkdtemp())
    rb.STATE_F = tmp / "state.json"
    rb.STATE_F.write_text(json.dumps({
        "strategy": strategy or rb.CFG["strategy"], "halted": halted, "peak": 500, "cash": 500,
        "holdings": holdings if holdings is not None else {}, "last_decision_close": last_close or str(prev)}))
    idx = pd.bdate_range("2025-01-01", periods=300)
    px = np.linspace(100, 130, 300) if above else np.linspace(130, 100, 300)
    rb.completed_closes = lambda syms: pd.DataFrame({"SPY": px}, index=idx)
    hc.workflow_runs_today = lambda d: ([] if runs == "none" else
                                        [{"conclusion": runs if runs != "ok" else "success", "html_url": "u"}])

    def api(method, path, **kw):
        if path == "/calendar":
            return [{"date": str(today - dt.timedelta(days=i))} for i in range(4, -1, -1)]
        if path == "/orders":
            return list(orders)
        if path == "/positions":
            return [{"symbol": k, "qty": str(v)} for k, v in (positions or {}).items()]
        raise AssertionError(f"unexpected API call {method} {path}")
    rb.api = api


def test_all_good_holding_sso():
    hc = load(); setup(hc, above=True, positions={"SSO": 10.0}, holdings={"SSO": 10.0})
    problems, notes = hc.check()
    assert problems == [], problems


def test_all_good_cash_with_float_leftover():
    # state.json can carry a tiny float leftover such as IEF -3e-7 after a full sell; it must not alarm
    hc = load(); setup(hc, above=False, positions={}, holdings={"IEF": -3.06e-07})
    problems, _ = hc.check()
    assert problems == [], problems


def test_missing_run_flagged():
    hc = load(); setup(hc, above=False, runs="none")
    problems, _ = hc.check()
    assert any("did not run today" in p for p in problems), problems


def test_failed_run_flagged():
    hc = load(); setup(hc, above=False, runs="failure")
    problems, _ = hc.check()
    assert any("ended 'failure'" in p for p in problems), problems


def test_stale_decision_flagged():
    hc = load(); setup(hc, above=False, last_close="2020-01-02")
    problems, _ = hc.check()
    assert any("has not acted" in p for p in problems), problems


def test_strategy_mismatch_flagged():
    hc = load(); setup(hc, above=False, strategy="something_else_v1")
    problems, _ = hc.check()
    assert any("config says" in p for p in problems), problems


def test_rejected_and_unfilled_orders_flagged():
    hc = load()
    setup(hc, above=False, orders=[{"status": "rejected", "side": "buy", "qty": "1", "symbol": "SSO"},
                                   {"status": "pending_new", "side": "sell", "qty": "1", "symbol": "IEF"},
                                   {"status": "filled", "side": "sell", "qty": "1", "symbol": "TLT"}])
    problems, _ = hc.check()
    assert any("was rejected" in p for p in problems), problems
    assert any("still 'pending_new'" in p for p in problems), problems
    assert not any("TLT" in p for p in problems), problems


def test_position_mismatch_flagged():
    hc = load(); setup(hc, above=True, positions={"SSO": 10.0}, holdings={"SSO": 8.0})
    problems, _ = hc.check()
    assert any("account holds 10.0000, bot records 8.0000" in p for p in problems), problems


def test_holds_wrong_thing_for_strategy():
    hc = load(); setup(hc, above=False, positions={"SSO": 10.0}, holdings={"SSO": 10.0})
    problems, _ = hc.check()
    assert any("Strategy wants cash" in p for p in problems), problems


def test_halted_wants_cash():
    hc = load(); setup(hc, above=True, positions={}, holdings={}, halted=True)
    problems, notes = hc.check()
    assert problems == [], problems
    assert any("HALTED" in n for n in notes), notes


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn(); print("PASS", name)
            except Exception as e:  # noqa: BLE001
                fails += 1; print("FAIL", name, repr(e))
    sys.exit(1 if fails else 0)
