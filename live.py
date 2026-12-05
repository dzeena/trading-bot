"""
Signal scanner (alerts only -- places NO orders). Run during 09:30-11:30 ET:
    python3 live.py NQ=F            # checks every 5 minutes, prints new setups
    NTFY_TOPIC=my-topic python3 live.py NQ=F   # also push to phone via ntfy.sh
Yahoo data is delayed for futures; use a broker feed before trading real money.
"""
import os, sys, time, datetime as dt, urllib.request
from data import load
from strategy import Params, find_setups

sym = sys.argv[1] if len(sys.argv) > 1 else "NQ=F"
p, seen = Params(), set()
while True:
    df = load(sym, period="5d")
    for s, _ in find_setups(df, p):
        key = (s["date"], s["side"])
        if s["date"] == dt.date.today() and key not in seen:
            seen.add(key)
            msg = (f"{sym} {s['side'].upper()} limit {s['entry']:.2f} stop {s['stop']:.2f} "
                   f"target {s['target']:.2f} (placed {s['placed']:%H:%M})")
            print(msg, flush=True)
            if os.getenv("NTFY_TOPIC"):
                urllib.request.urlopen(f"https://ntfy.sh/{os.environ['NTFY_TOPIC']}", msg.encode())
    time.sleep(300)
