"""usage: pack_ngsim.py NGSIM_CSV OUT_DIR
Copy the columns needed for re-extraction from the raw NGSIM CSV into small compressed files.
Reads the CSV only; writes ngsim_<location>.npz to OUT_DIR. No value is changed."""
import os, sys, time
import numpy as np, pandas as pd
if len(sys.argv) != 3: sys.exit(__doc__)
CSV = sys.argv[1]
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
NEED = ["Vehicle_ID", "Frame_ID", "Local_X", "Local_Y", "Lane_ID", "Preceding", "Space_Headway", "Location",
        "Global_Time", "v_Length", "v_Vel"]
EXTRA = ["Total_Frames"]        # not used by the extraction
header = list(pd.read_csv(CSV, nrows=0).columns)
print("columns in the file:", header, flush=True)
low = {str(h).strip().lower(): h for h in header}
missing = [c for c in NEED if c.lower() not in low]
if missing:
    sys.exit("STOPPED: required columns not found: %s" % missing)
absent = [c for c in EXTRA if c.lower() not in low]
if absent:
    print("optional columns not in the file (this is fine):", absent)
names = {low[c.lower()]: c for c in NEED + EXTRA if c.lower() in low}

def numeric(s):
    if not pd.api.types.is_numeric_dtype(s):   # e.g. "1,234.5" written with thousands commas
        s = pd.to_numeric(s.astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce")
    return s

t = time.time(); parts = {}; n = 0
for ch in pd.read_csv(CSV, usecols=list(names), chunksize=1000000, low_memory=False):
    ch = ch.rename(columns=names); n += len(ch)
    print("  read %d rows (%.0f s)" % (n, time.time() - t), flush=True)
    for loc, g in ch.groupby("Location", sort=False, dropna=False):
        parts.setdefault(str(loc), []).append(g.drop(columns="Location").apply(numeric))
for loc, p in parts.items():
    d = pd.concat(p, ignore_index=True)          # original row order kept
    out = os.path.join(OUT, "ngsim_%s.npz" % loc.replace("/", "_").replace(" ", "_"))
    np.savez_compressed(out, **{c: d[c].to_numpy() for c in d.columns})
    print("wrote %s: %d rows, %d empty cells, %.0f MB" % (out, len(d), int(d.isna().sum().sum()), os.path.getsize(out) / 1e6), flush=True)
print("DONE: %d rows in total" % n)
