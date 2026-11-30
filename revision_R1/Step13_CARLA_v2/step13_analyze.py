#!/usr/bin/env python3
"""RESS revision, Step 13: pre-specified analysis of the CARLA v2 runs (see step13_freeze_record.md).

Standard library only (runs in the CARLA venv). For each scenario, run label and arm:
  - validity checks V1-V8 (per episode, with counts of failures);
  - collision rate with exact Clopper-Pearson 95% CI; how many episodes reached the conflict (onset);
  - paired exact McNemar tests on the same seeds: clamp vs online, clamp vs fixed, clamp vs AEB;
  - secondary outcomes (median and range): impact speed, minimum TTC and maximum DRAC in the conflict
    window (from the tick logs), brake onset time and TTC at brake onset, pre-event intervention rate,
    a_req and gap at onset;
  - collisions by road section; replicate A vs B agreement per episode;
  - every COLLISION_DETECTION_DISAGREEMENT with depth, face and speeds.

Usage:
  python step13_analyze.py --runs lead_brake:full_lead,cut_in:full_cut,crossing:full_cross --out step13_results
  (for pilots, e.g. --runs lead_brake:pilot3b_lead,cut_in:pilot3_cut,crossing:pilot3_cross)
Reads <prefix>_A_summary.csv / _ticks.csv, <prefix>_B_*, <prefix>_A_exo_* where present.
Writes <out>.md and <out>.json.
"""
import argparse, csv, json, math, os, sys
from collections import defaultdict

ARMS = ["none", "fixed", "online", "clamp", "aeb"]
V_EGO, V_TOL, A_REQ_LO, A_REQ_HI, DEV_MAX = 13.89, 0.3, 3.6, 4.5, 0.10
# V1: the scripted hazard keeps its cruise speed in the warm-up (within 1 m/s): lead 13.89, cut-in car 8.33
# (rev 4 wrote ">= 10 m/s", set when the cut-in car drove at 11.11 m/s in rev 3)
HAZ_V_MIN = {"lead_brake": 13.89 - 1.0, "cut_in": 8.33 - 1.0}
WARM, SETTLE = 4.0, 2.0


# ---------------------------------------------------------------- exact statistics (no scipy)
def comb(n, k):                            # math.comb needs Python 3.8; the CARLA venv is 3.7
    if k < 0 or k > n: return 0
    k = min(k, n - k); r = 1
    for i in range(1, k + 1):
        r = r * (n - k + i) // i
    return r


def binom_cdf(k, n, p):
    if k < 0: return 0.0
    if k >= n: return 1.0
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def clopper_pearson(x, n, alpha=0.05):
    if n == 0: return (float("nan"), float("nan"))
    lower = 0.0 if x == 0 else _bisect_lower(x, n, alpha)
    upper = 1.0 if x == n else _bisect_upper(x, n, alpha)
    return lower, upper


def _bisect_lower(x, n, alpha):
    lo, hi = 0.0, 1.0                      # P(X >= x | p) = alpha/2, increasing in p
    for _ in range(80):
        mid = (lo + hi) / 2
        if 1 - binom_cdf(x - 1, n, mid) < alpha / 2: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def _bisect_upper(x, n, alpha):
    lo, hi = 0.0, 1.0                      # P(X <= x | p) = alpha/2, decreasing in p
    for _ in range(80):
        mid = (lo + hi) / 2
        if binom_cdf(x, n, mid) > alpha / 2: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def mcnemar_exact(b, c):
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


# ---------------------------------------------------------------- loading
def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def load_summary(path):
    rows = list(csv.DictReader(open(path)))
    return {(int(r["seed"]), r["arm"]): r for r in rows}


def tick_metrics(path):
    """Per (seed, arm): min TTC and max DRAC within the conflict window (onset to resolution/contact),
    hazard speed during warm-up after settling (V1), lateral start of the hazard (V2)."""
    out = defaultdict(lambda: dict(min_ttc=None, max_drac=0.0, warm_min_hv=None, lat0=None))
    if not os.path.exists(path):
        return out
    for r in csv.DictReader(open(path)):
        k = (int(r["seed"]), r["arm"]); m = out[k]; t = float(r["t"])
        g0 = fnum(r["gap"])
        if m["lat0"] is None and r["haz_lat"] != "" and r["onset"] == "0" and g0 is not None and 0 < g0 <= 12.0:
            m["lat0"] = float(r["haz_lat"])         # lateral offset just before the cut-in (V2)
        if -WARM + SETTLE <= t < 0 and r["haz_speed"] != "":
            hv = float(r["haz_speed"]); m["warm_min_hv"] = hv if m["warm_min_hv"] is None else min(m["warm_min_hv"], hv)
        if r["onset"] == "1" and r["geo_contact"] == "0" and r["sensor_contact"] == "0" and r["inpath"] == "1":
            ttc = float(r["ttc"]); m["min_ttc"] = ttc if m["min_ttc"] is None else min(m["min_ttc"], ttc)
            g, c = fnum(r["gap"]), fnum(r["closing"])
            if g is not None and c is not None and g > 0.1 and c > 0.1:
                m["max_drac"] = max(m["max_drac"], c * c / (2 * g))
    return out


def med_range(vals):
    v = sorted(x for x in vals if x is not None)
    if not v: return "n/a"
    m = v[len(v) // 2] if len(v) % 2 else 0.5 * (v[len(v) // 2 - 1] + v[len(v) // 2])
    return "%.2f [%.2f, %.2f]" % (m, v[0], v[-1])


# ---------------------------------------------------------------- analysis of one run
def analyse(scen, S, T):
    res = dict(n_rows=len(S))
    seeds = sorted({s for s, _ in S})
    ok = {k: r for k, r in S.items() if r.get("status", "ok") == "ok"}
    res["invalid_episodes"] = [dict(seed=s, arm=a, status=S[(s, a)].get("status")) for (s, a) in S if (s, a) not in ok]
    # validity checks
    V = defaultdict(list)
    for (s, a), r in ok.items():
        tm = T[(s, a)]
        if scen in ("lead_brake", "cut_in") and tm["warm_min_hv"] is not None and tm["warm_min_hv"] < HAZ_V_MIN[scen]:
            V["V1 hazard below its cruise speed - 1 m/s in warm-up"].append((s, a))
        if scen == "cut_in" and a == "none" and (fnum(r.get("onset_t")) is None or tm["lat0"] is None or abs(tm["lat0"]) < 2.5):
            V["V2 cut-in did not start in the adjacent lane or never entered"].append((s, a))
        if scen == "crossing" and a == "none" and r["collision"] != "1":
            V["V3 no-supervisor ego did not meet the pedestrian"].append((s, a))
        if r.get("contact_before_event") == "1":
            V["V4 contact before the event"].append((s, a))
        if a == "none":
            aq = fnum(r.get("a_req"))
            if aq is None or not (A_REQ_LO <= aq <= A_REQ_HI):
                V["V5 a_req outside 3.6-4.5 (no supervisor)"].append((s, a, None if aq is None else round(aq, 2)))
            v0 = fnum(r.get("onset_v_ego"))
            if v0 is None or abs(v0 - V_EGO) > V_TOL:
                V["V8 no-supervisor speed at onset outside 13.89 +- 0.3"].append((s, a, None if v0 is None else round(v0, 2)))
        if r["cls"] == "COLLISION_DETECTION_DISAGREEMENT":
            V["V6 detector disagreement (counted as collision)"].append((s, a))
        dev = fnum(r.get("script_max_pos_dev"))
        if dev is not None and dev > DEV_MAX:
            V["V7 script adherence > 0.10 m"].append((s, a, round(dev, 3)))
    res["validity"] = {k: dict(count=len(v), cases=v) for k, v in V.items()}
    # outcomes per arm
    arms = {}
    for a in ARMS:
        R = [ok[(s, a)] for s in seeds if (s, a) in ok]
        n = len(R); x = sum(int(r["collision"]) for r in R)
        lo, hi = clopper_pearson(x, n)
        reached = sum(1 for r in R if fnum(r.get("onset_t")) is not None)
        coll = [r for r in R if r["collision"] == "1"]
        arms[a] = dict(
            n=n, collisions=x, rate=(x / n if n else None), ci95=[lo, hi], reached_conflict=reached,
            post_resolution_contacts=sum(1 for r in R if r["cls"] == "post_resolution_contact"),
            impact_speed=med_range([fnum(r.get("v_rel")) for r in coll]),
            min_ttc=med_range([T[(int(r["seed"]), a)]["min_ttc"] for r in R]),
            max_drac=med_range([T[(int(r["seed"]), a)]["max_drac"] for r in R]),
            brake_onset_t=med_range([fnum(r.get("brake_onset_t")) for r in R]),
            ttc_at_brake=med_range([fnum(r.get("brake_onset_ttc")) for r in R]),
            pre_event_rate=med_range([fnum(r.get("pre_event_rate")) for r in R]),
            a_req=med_range([fnum(r.get("a_req")) for r in R]),
            gap_at_onset=med_range([fnum(r.get("onset_gap")) for r in R]),
            max_decel=med_range([fnum(r.get("max_ego_decel")) for r in R]))
    res["arms"] = arms
    # paired comparisons
    pairs = {}
    for other in ("online", "fixed", "aeb"):
        b = c = both = neither = 0
        for s in seeds:
            if (s, "clamp") in ok and (s, other) in ok:
                ci, oi = ok[(s, "clamp")]["collision"] == "1", ok[(s, other)]["collision"] == "1"
                if ci and not oi: b += 1
                elif oi and not ci: c += 1
                elif ci and oi: both += 1
                else: neither += 1
        pairs["clamp vs " + other] = dict(clamp_only=b, other_only=c, both=both, neither=neither,
                                         p_exact_mcnemar=mcnemar_exact(b, c))
    res["paired"] = pairs
    # by section
    sec = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for (s, a), r in ok.items():
        sec[r.get("section", "?")][a][0] += int(r["collision"]); sec[r.get("section", "?")][a][1] += 1
    res["by_section"] = {k: {a: "%d/%d" % tuple(v[a]) for a in ARMS if a in v} for k, v in sorted(sec.items(), key=lambda z: str(z[0]))}
    # disagreements
    res["disagreements"] = [dict(seed=s, arm=a, geo_t=fnum(r["geo_t"]), sensor_t=fnum(r["sensor_t"]),
                                 depth=fnum(r["geo_depth"]), face=r["geo_face"], v_rel=fnum(r["v_rel"]),
                                 v_ego=fnum(r["v_ego_contact"]))
                            for (s, a), r in sorted(ok.items()) if r["cls"] == "COLLISION_DETECTION_DISAGREEMENT"]
    return res


def agreement(SA, SB):
    keys = sorted(set(SA) & set(SB)); same = 0; diff = []
    for k in keys:
        ca, cb = SA[k].get("collision"), SB[k].get("collision")
        if ca == cb: same += 1
        else: diff.append(dict(seed=k[0], arm=k[1], A=ca, B=cb))
    return dict(episodes=len(keys), agree=same, disagree=diff)


# ---------------------------------------------------------------- report
def fmt_arm_table(arms):
    L = ["| Arm | Collisions | Rate [95% CI] | Reached conflict | Impact speed | Min TTC | Max DRAC | Pre-event rate | a_req at onset |",
         "|---|---|---|---|---|---|---|---|---|"]
    for a in ARMS:
        r = arms[a]
        ci = "%.2f [%.2f, %.2f]" % (r["rate"], r["ci95"][0], r["ci95"][1]) if r["n"] else "n/a"
        L.append("| %s | %d/%d | %s | %d/%d | %s | %s | %s | %s | %s |" % (
            a, r["collisions"], r["n"], ci, r["reached_conflict"], r["n"], r["impact_speed"], r["min_ttc"],
            r["max_drac"], r["pre_event_rate"], r["a_req"]))
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out", default="step13_results")
    a = ap.parse_args()
    allres = {}; md = ["# Step 13 CARLA v2 results (pre-specified analysis)", ""]
    for item in a.runs.split(","):
        scen, prefix = item.split(":")
        for label, suffix in (("full score, replicate A", "_A"), ("full score, replicate B", "_B"),
                              ("exogenous score, replicate A", "_A_exo")):
            sp = prefix + suffix + "_summary.csv"
            if not os.path.exists(sp):
                continue
            S = load_summary(sp); T = tick_metrics(prefix + suffix + "_ticks.csv")
            r = analyse(scen, S, T); allres["%s | %s" % (scen, label)] = r
            md += ["## %s: %s" % (scen, label), ""] + fmt_arm_table(r["arms"]) + [""]
            md.append("Paired (same seeds), exact McNemar: " + "; ".join(
                "%s: clamp-only %d, other-only %d, both %d, neither %d, p = %.3g" % (
                    k, v["clamp_only"], v["other_only"], v["both"], v["neither"], v["p_exact_mcnemar"])
                for k, v in r["paired"].items()))
            md.append("")
            md.append("Validity checks: " + ("all passed" if not r["validity"] else "; ".join(
                "%s: %d" % (k, v["count"]) for k, v in r["validity"].items())))
            if r["invalid_episodes"]:
                md.append("Invalid episodes (not analysed): %d %s" % (len(r["invalid_episodes"]), r["invalid_episodes"]))
            if r["disagreements"]:
                md.append("Detector disagreements: " + "; ".join(
                    "seed %d %s geo %.2f s depth %.3f m %s, %.1f m/s" % (d["seed"], d["arm"], d["geo_t"] or -1,
                                                                        d["depth"] or 0, d["face"], d["v_rel"] or 0)
                    for d in r["disagreements"]))
            md.append("Collisions by road section: " + "; ".join(
                "section %s: %s" % (k, ", ".join("%s %s" % (aa, vv) for aa, vv in v.items()))
                for k, v in r["by_section"].items()))
            md.append("")
        pa, pb = prefix + "_A_summary.csv", prefix + "_B_summary.csv"
        if os.path.exists(pa) and os.path.exists(pb):
            ag = agreement(load_summary(pa), load_summary(pb)); allres["%s | replicate agreement" % scen] = ag
            md += ["Replicate A vs B (%s): %d/%d episodes with the same collision outcome; differing: %s" % (
                scen, ag["agree"], ag["episodes"], ag["disagree"]), ""]
    json.dump(allres, open(a.out + ".json", "w"), indent=1, default=str)
    open(a.out + ".md", "w").write("\n".join(md))
    print("\n".join(md)); print("wrote %s.md and %s.json" % (a.out, a.out))


if __name__ == "__main__":
    main()
