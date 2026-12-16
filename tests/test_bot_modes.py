"""Offline tests for bot/run_bot.py (no network, no orders). Run: python3 tests/test_bot_modes.py"""
import importlib.util, json, os, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load(mode, cfg_override=None):
    os.environ["BOT_MODE"] = mode
    os.environ.setdefault("APCA_LIVE_API_KEY_ID", "test"); os.environ.setdefault("APCA_LIVE_API_SECRET_KEY", "test")
    spec = importlib.util.spec_from_file_location(f"bot_{mode}", ROOT / "bot" / "run_bot.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    if cfg_override:
        m.CFG.update(cfg_override)
    tmp = Path(tempfile.mkdtemp())
    m.STATE_F, m.LOG_F = tmp / "state.json", tmp / "trades.csv"
    return m


def fake_closes(above):
    idx = pd.bdate_range("2025-01-01", periods=300)
    px = np.linspace(100, 130, 300) if above else np.linspace(130, 100, 300)
    return pd.DataFrame({"SPY": px}, index=idx)


def wire(m, above, positions, cash=1000.0, fractionable=True, cmd=None):
    calls = {"orders": [], "alerts": []}
    m.completed_closes = lambda syms: fake_closes(above)
    m.latest_price = lambda s: {"SSO": 50.0, "IEF": 90.0, "AAPL": 200.0}.get(s, 100.0)
    m.control_command = lambda: cmd
    m.alert = lambda t, msg, prio="default": calls["alerts"].append((t, msg))
    m.time.sleep = lambda s: None
    def api(method, path, **kw):
        if path == "/clock": return {"is_open": True}
        if path == "/positions": return [{"symbol": k, "qty": str(v)} for k, v in positions.items()]
        if path == "/account": return {"status": "ACTIVE", "cash": str(cash), "trading_blocked": False, "account_blocked": False}
        if path.startswith("/assets/"): return {"fractionable": fractionable}
        if path == "/orders" and method == "POST":
            calls["orders"].append(kw["json"]); return {"id": "x", "status": "accepted"}
        raise AssertionError(path)
    m.api = api
    return calls


def test_live_disabled_does_nothing():
    m = load("live", {"enabled": False, "approved_strategies": ["sso_trend200_v1"]})
    c = wire(m, True, {}); m.main()
    assert c["orders"] == [] and not m.STATE_F.exists()


def test_live_unapproved_refuses():
    m = load("live", {"enabled": True, "approved_strategies": []})
    wire(m, True, {})
    try:
        m.main(); assert False, "should refuse"
    except RuntimeError as e:
        assert "approved_strategies" in str(e)


def test_live_buys_capped_and_ignores_foreign_positions():
    m = load("live", {"enabled": True, "approved_strategies": ["sso_trend200_v1"], "capital": 500})
    c = wire(m, True, {"AAPL": 3.0}, cash=5000.0); m.main()
    assert c["orders"] == [{"symbol": "SSO", "qty": "10.0", "side": "buy", "type": "market", "time_in_force": "day"}], c["orders"]
    st = json.loads(m.STATE_F.read_text()); assert abs(st["cash"]) < 1e-6 and st["holdings"]["SSO"] == 10.0


def test_live_hard_cap():
    m = load("live", {"enabled": True, "approved_strategies": ["sso_trend200_v1"], "capital": 1_000_000})
    c = wire(m, True, {}, cash=1_000_000); m.main()
    assert float(c["orders"][0]["qty"]) * 50.0 <= m.HARD_MAX_LIVE_CAPITAL + 1e-6


def test_live_cash_short_refuses():
    m = load("live", {"enabled": True, "approved_strategies": ["sso_trend200_v1"]})
    wire(m, True, {}, cash=5.0)
    try:
        m.main(); assert False
    except RuntimeError as e:
        assert "fund it" in str(e)


def test_live_sells_own_position_below_trend_and_whole_shares():
    m = load("live", {"enabled": True, "approved_strategies": ["sso_trend200_v1"], "capital": 525})
    c = wire(m, True, {}, cash=600.0, fractionable=False); m.main()
    assert c["orders"][0]["qty"] == "10.0"                       # 525/50 = 10.5 -> 10 whole shares
    st = json.loads(m.STATE_F.read_text()); st["last_decision_close"] = "2000-01-01"; m.STATE_F.write_text(json.dumps(st))
    c2 = wire(m, False, {"SSO": 10.0, "AAPL": 1.0}); m.main()
    assert c2["orders"] == [{"symbol": "SSO", "qty": "10.0", "side": "sell", "type": "market", "time_in_force": "day"}]


def test_stop_kill_switch_live():
    m = load("live", {"enabled": True, "approved_strategies": ["sso_trend200_v1"]})
    c = wire(m, True, {}, cash=1000); m.main()
    st = json.loads(m.STATE_F.read_text()); st["last_decision_close"] = "2000-01-01"; m.STATE_F.write_text(json.dumps(st))
    c2 = wire(m, True, {"SSO": 10.0}, cmd="STOP"); m.main()
    assert c2["orders"][0]["side"] == "sell" and json.loads(m.STATE_F.read_text())["halted"]


def test_paper_still_works():
    m = load("paper")
    assert m.BASE.startswith("https://paper-api")
    c = wire(m, True, {}); m.main()
    assert c["orders"] and c["orders"][0]["symbol"] == "SSO"


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("PASS", name)
            except Exception as e:
                fails += 1; print("FAIL", name, repr(e))
    sys.exit(1 if fails else 0)
