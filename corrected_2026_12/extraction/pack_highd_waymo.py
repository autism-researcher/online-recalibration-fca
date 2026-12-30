"""Copy what is needed for the corrected highD and Waymo extraction into small compressed files.
usage: pack_highd_waymo.py HIGHD_DATA_DIR WAYMO_DIR OUT_DIR   (WAYMO_DIR holds training/ and validation/)
Reads the raw datasets only.
Needs only numpy and pandas (no TensorFlow). It can be stopped and started again:
files that are already finished are skipped."""
import os, sys, time, glob, struct, traceback
import numpy as np, pandas as pd
if len(sys.argv) != 4: sys.exit(__doc__)
HIGHD, WAYMO, OUT = sys.argv[1:]

def save(path, d):
    tmp = path + ".part"
    with open(tmp, "wb") as f: np.savez_compressed(f, **d)
    os.replace(tmp, path)

# ---------------------------------------------------------------- highD
F32 = ["x", "y", "width", "height", "xVelocity", "yVelocity", "xAcceleration", "yAcceleration", "dhw", "ttc", "precedingXVelocity"]
I32 = ["frame", "id", "precedingId", "laneId"]
def pack_highd(tr, out):
    pre = tr[:-len("_tracks.csv")]
    d = pd.read_csv(tr, usecols=F32 + I32)
    z = {c: d[c].to_numpy(np.float64).astype(np.float32) for c in F32}       # files hold 2 decimals: exact after rounding
    z.update({c: d[c].to_numpy(np.int32) for c in I32})
    m = pd.read_csv(pre + "_recordingMeta.csv").iloc[0]
    z["upper"] = np.array([float(v) for v in str(m["upperLaneMarkings"]).split(";") if v.strip()])
    z["lower"] = np.array([float(v) for v in str(m["lowerLaneMarkings"]).split(";") if v.strip()])
    z["frameRate"] = np.array([float(m["frameRate"])]); z["locationId"] = np.array([int(m["locationId"])])
    t = pd.read_csv(pre + "_tracksMeta.csv")
    z["meta_id"] = t["id"].to_numpy(np.int32); z["meta_dir"] = t["drivingDirection"].to_numpy(np.int32)
    z["meta_truck"] = (t["class"].astype(str).str.lower() == "truck").to_numpy()
    save(out, z); return len(d)

# ---------------------------------------------------------------- Waymo: plain protocol-buffer reader
def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1; r |= (c & 127) << s
        if c < 128: return r, i
        s += 7
def fields(b, i=0, end=None):
    """yield (field number, wire type, value or (start, stop))"""
    end = len(b) if end is None else end
    while i < end:
        k, i = varint(b, i); w = k & 7
        if w == 2:
            n, i = varint(b, i); yield k >> 3, 2, (i, i + n); i += n
        elif w == 1: yield k >> 3, 1, b[i:i + 8]; i += 8
        elif w == 5: yield k >> 3, 5, b[i:i + 4]; i += 4
        elif w == 0:
            v, i = varint(b, i); yield k >> 3, 0, v
        else: raise ValueError("unknown wire type %d" % w)
def records(path):
    with open(path, "rb") as f:
        while True:
            h = f.read(12)
            if not h: return
            if len(h) < 12: raise IOError("file ends inside a record header")
            n = struct.unpack("<Q", h[:8])[0]; b = f.read(n)
            if len(b) < n or len(f.read(4)) < 4: raise IOError("file ends inside a record")
            yield b
# ObjectState: x=2 y=3 z=4 (double) length=5 width=6 height=7 heading=8 vx=9 vy=10 (float) valid=11
KEEP = {2: 0, 3: 1, 4: 2, 5: 3, 6: 4, 8: 5, 9: 6, 10: 7}; NC = 9
def track(b, s, e):
    tid = typ = 0; st = []
    for f, w, v in fields(b, s, e):
        if f == 1: tid = v
        elif f == 2: typ = v
        elif f == 3: st.append(v)
    return tid, typ, st
def states(b, st):
    a = np.zeros((len(st), NC))
    for r, (s, e) in enumerate(st):
        for f, w, v in fields(b, s, e):
            if f in KEEP: a[r, KEEP[f]] = struct.unpack("<d" if w == 1 else "<f", v)[0]
            elif f == 11: a[r, 8] = v
    return a
def lane_points(b, s, e):
    """polyline points and lane type of a LaneCenter message"""
    typ = 0; P = []
    for f, w, v in fields(b, s, e):
        if f == 2 and w == 0: typ = v
        elif f == 8:
            x = y = 0.0
            for g, _, u in fields(b, *v):
                if g == 1: x = struct.unpack("<d", u)[0]
                elif g == 2: y = struct.unpack("<d", u)[0]
            P.append((x, y))
    return typ, P
def scenario(b):
    sid = ""; sdc = -1; tr = []; mp = []; ts = []
    for f, w, v in fields(b):
        if f == 5: sid = b[v[0]:v[1]].decode()
        elif f == 6: sdc = v
        elif f == 2: tr.append(v)
        elif f == 8: mp.append(v)
        elif f == 1:
            if w == 1: ts.append(struct.unpack("<d", v)[0])
            else: ts.extend(np.frombuffer(b[v[0]:v[1]], "<f8").tolist())
    T = [track(b, *v) for v in tr]
    if 0 <= sdc < len(T): ego = sdc
    else:                                            # same fallback as the original extractor
        c = [(-int(states(b, t[2])[:, 8].sum()), t[0], i) for i, t in enumerate(T) if t[1] == 1]
        if not c: return None
        ego = min(c)[2]
    E = states(b, T[ego][2]); n = len(E)
    ids = []; V = []
    for i, t in enumerate(T):
        if i == ego or t[1] != 1: continue
        s = states(b, t[2])
        if len(s) < n: s = np.vstack([s, np.zeros((n - len(s), NC))])
        s = s[:n]; ok = s[:, 8] > 0
        s[ok, 0] -= E[ok, 0]; s[ok, 1] -= E[ok, 1]; s[ok, 2] -= E[ok, 2]; s[~ok] = 0      # positions relative to ego, same step
        ids.append(t[0]); V.append(s.astype(np.float32))
    allp = []; car = []; seg = []; segcar = []
    for v in mp:
        for f, w, u in fields(b, *v):
            if f == 3 and w == 2:
                typ, P = lane_points(b, *u)
                if len(P) >= 2:
                    allp += P; car += [typ != 3] * len(P)
                    seg += [p + q for p, q in zip(P[:-1], P[1:])]; segcar += [typ != 3] * (len(P) - 1)
    # lane_offset columns, metres from the ego centre, -1 = no such lane:
    # 0 nearest polyline point, any lane (the original rule); 1 same, bicycle lanes left out;
    # 2 nearest line segment, any lane; 3 same, bicycle lanes left out; 4 same as 3, lane direction within 45 degrees of ego heading
    off = np.full((n, 5), -1.0)
    if allp:
        A = np.array(allp); c = np.array(car); G = np.array(seg); gc = np.array(segcar)
        D = G[:, 2:] - G[:, :2]; L2 = (D ** 2).sum(1); good = L2 > 0; ang = np.arctan2(D[:, 1], D[:, 0])
        for q in range(n):
            p = E[q, :2]; d = np.hypot(A[:, 0] - p[0], A[:, 1] - p[1])
            t = np.clip(((p - G[:, :2]) * D).sum(1) / np.where(good, L2, 1), 0, 1); g = np.hypot(*(G[:, :2] + t[:, None] * D - p).T)
            al = gc & good & (np.cos(ang - E[q, 5]) > np.cos(np.pi / 4))
            for k, (v, m) in enumerate([(d, None), (d, c), (g, None), (g, gc), (g, al)]):
                if m is None: off[q, k] = v.min()
                elif m.any(): off[q, k] = v[m].min()
    return sid, T[ego][0], T[ego][1], E, np.array(ids, np.int32), (np.stack(V) if V else np.zeros((0, n, NC), np.float32)), off, len(ts), ego == sdc
def pack_waymo(path, out):
    R = [scenario(b) for b in records(path)]; R = [r for r in R if r is not None]
    n = np.array([len(r[3]) for r in R]); k = np.array([len(r[4]) for r in R])
    z = dict(scenario_id=np.array([r[0] for r in R]), ego_id=np.array([r[1] for r in R]), ego_type=np.array([r[2] for r in R]),
             ego_is_sdc=np.array([r[8] for r in R]), n_time=np.array([r[7] for r in R]), n_steps=n, n_vehicles=k,
             ego=np.concatenate([r[3] for r in R]), lane_offset=np.concatenate([r[6] for r in R]).astype(np.float32),
             veh_id=np.concatenate([r[4] for r in R]), veh=np.concatenate([r[5].reshape(-1, NC) for r in R]),
             columns=np.array(["x", "y", "z", "length", "width", "heading", "vx", "vy", "valid"]))
    save(out, z); return len(R)
def job(a):
    kind, src, out = a; t = time.time()
    if os.path.exists(out): return "skip  %s (already done)" % os.path.basename(out), True
    try: n = (pack_highd if kind == "highD" else pack_waymo)(src, out)
    except Exception: return "ERROR %s\n%s" % (src, traceback.format_exc()), False
    return "ok    %s: %d %s, %.0f MB, %.0f s" % (os.path.basename(out), n, "rows" if kind == "highD" else "scenarios", os.path.getsize(out) / 1e6, time.time() - t), True
if __name__ == "__main__":
    import multiprocessing as mp
    os.makedirs(OUT, exist_ok=True); t0 = time.time()
    H = sorted(glob.glob(os.path.join(HIGHD, "*_tracks.csv"))); S = sorted(glob.glob(os.path.join(WAYMO, "*", "*.tfrecord*")))
    print("found %d highD recordings (expected 60) and %d Waymo files (expected 45)" % (len(H), len(S)), flush=True)
    if not H or not S: sys.exit("STOPPED: a dataset folder is empty or was moved:\n  %s\n  %s" % (HIGHD, WAYMO))
    J = [("highD", p, os.path.join(OUT, "highd_%s.npz" % os.path.basename(p)[:2])) for p in H]
    J += [("Waymo", p, os.path.join(OUT, "waymo_%s.npz" % os.path.basename(p).replace(".tfrecord", "").split("-of-")[0])) for p in S]
    w = max(1, min(4, (os.cpu_count() or 2) - 1)); bad = 0
    with mp.Pool(w) as pool:
        for i, (msg, ok) in enumerate(pool.imap_unordered(job, J)):
            bad += not ok; print("[%d/%d, %.0f min] %s" % (i + 1, len(J), (time.time() - t0) / 60, msg), flush=True)
    size = sum(os.path.getsize(p) for p in glob.glob(os.path.join(OUT, "*.npz"))) / 1e6
    print(("DONE: all %d files written" % len(J) if not bad else "FINISHED WITH %d ERRORS: see the lines marked ERROR" % bad) + ", %.0f MB in total" % size)
