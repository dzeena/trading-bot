"""
Backtest the TJR rules on ES + NQ 1-minute data, plus ablations (each rule switched off)
so we can see which rules actually add value.
    python3 run_tjr.py                       # Yahoo, last ~29 days
    python3 run_tjr.py nq.csv es.csv         # your own longer 1m history
"""
import sys
from dataclasses import replace
import pandas as pd
from data import load_1m
from tjr import TJRBacktest, TJRParams, summarize

pd.set_option("display.width", 200); pd.set_option("display.max_columns", 20)
nq = load_1m("NQ=F", csv=sys.argv[1] if len(sys.argv) > 2 else None)
es = load_1m("ES=F", csv=sys.argv[2] if len(sys.argv) > 2 else None)
ndays = len({d for d in nq.index.date if pd.Timestamp(d).weekday() < 5})
print(f"Data: {nq.index.min()} -> {nq.index.max()}  ({ndays} weekdays)\n")

base = TJRParams()
variants = {
    "TJR rules (as in video)":            base,
    "  no ES/NQ alignment filter":        replace(base, require_alignment=False),
    "  no 1m continuation (enter on 5m)": replace(base, require_continuation=False),
    "  entries until 10:30 only":         replace(base, entry_end=pd.Timestamp("10:30").time()),
    "  entries until 11:30":              replace(base, entry_end=pd.Timestamp("11:30").time()),
    "  BOS only (no inverse FVGs)":       replace(base, use_ifvg=False),
    "  always trade NQ":                  replace(base, trade="NQ"),
}
rows, main = [], None
for name, p in variants.items():
    bt = TJRBacktest(nq, es, p); tr = bt.run()
    if main is None: main, mainbt = tr, bt
    rows.append(dict(variant=name, **summarize(tr, ndays)))
print(pd.DataFrame(rows).set_index("variant").to_string())
print("\nTrades (TJR rules):")
print(main.to_string(index=False) if len(main) else "none")
main.to_csv("tjr_trades.csv", index=False)
