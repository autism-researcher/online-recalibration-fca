#!/usr/bin/env python3
"""Compare every number of two result folders.   python compare_results.py results OUT_DIR [TOLERANCE]

Reads the .json files present in both folders (sub-folder tables/ too). Run times, dates, file names, checksums and
software versions are skipped. The time series of one highD segment is not part of results/ and is skipped too."""
import json, os, sys
SKIP = ("sha256", "inputs", "created", "runtime", "python", "numpy", "platform", "source", "dir", "timeseries", "seconds", "us_per", "script", "generated", "scaling")
A, B = sys.argv[1:3]; TOL = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-9; n = bad = files = 0
def walk(x, y, p):
    global n, bad
    if isinstance(x, dict) and isinstance(y, dict):
        for k in x.keys() | y.keys():
            if any(s in str(k).lower() for s in SKIP): continue
            if k not in x or k not in y: bad += 1; print("only in one folder:", p + "/" + str(k)); continue
            walk(x[k], y[k], p + "/" + str(k))
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for i, (u, v) in enumerate(zip(x, y)): walk(u, v, f"{p}/{i}")
    else:
        n += 1; num = all(isinstance(v, (int, float)) for v in (x, y))
        if not (x == y or (num and (x != x and y != y or abs(x - y) <= TOL * max(1, abs(x))))):
            bad += 1
            if bad <= 20: print("differs:", p, str(x)[:60], str(y)[:60])
for d in ("", "tables"):
    for f in sorted(os.listdir(os.path.join(A, d))):
        q = os.path.join(B, d, f)
        if f.endswith(".json") and os.path.exists(q): files += 1; walk(json.load(open(os.path.join(A, d, f))), json.load(open(q)), f)
print(f"{files} files, {n} values compared, {bad} differences"); sys.exit(bool(bad))
