# Step 17 (R3-6): brake chattering in the Step 13 CARLA tick logs. Run from Step13_CARLA_v2:
#   python ..\Step17_chattering\step17_carla_chattering.py full_lead_A_ticks.csv ... (one or more tick files)
# Per episode, from the moment the supervisors are active (t >= -2 s): switches of the supervisor signal "fire",
# brake onsets (fire or standstill hold switching on), and lengths of on-runs of "fire" (seconds, 0.05 s ticks).
import csv, sys, statistics as S
from collections import defaultdict
def ana(path):
    ep = defaultdict(list)
    for r in csv.DictReader(open(path)):
        if r['arm'] in ('none',): continue
        if float(r['t']) < -2.0: continue          # supervisor active from -W+SETTLE (A4: settle 2 s of 4 s warm-up)
        ep[(r['arm'], r['seed'])].append((int(r['fire']), int(r['fire']) or int(r['hold'])))
    out = defaultdict(lambda: {'sw': [], 'brake_cycles': [], 'runs': [], 'n': 0})
    for (arm, seed), v in ep.items():
        f = [a for a, _ in v]; b = [x for _, x in v]
        o = out[arm]; o['n'] += 1
        o['sw'].append(sum(1 for i in range(1, len(f)) if f[i] != f[i-1]))
        o['brake_cycles'].append(sum(1 for i in range(1, len(b)) if b[i] and not b[i-1]))
        run = 0
        for x in f + [0]:
            if x: run += 1
            elif run: o['runs'].append(run * 0.05); run = 0
    res = {}
    for arm, o in out.items():
        rr = o['runs']
        res[arm] = dict(eps=o['n'], fire_switches_med=S.median(o['sw']), fire_switches_max=max(o['sw']),
                        brake_onsets_med=S.median(o['brake_cycles']), brake_onsets_max=max(o['brake_cycles']),
                        on_run_med_s=round(S.median(rr), 2) if rr else None,
                        share_on_runs_below_0p5s=round(sum(1 for x in rr if x < 0.5) / len(rr), 3) if rr else None)
    return res
for p in sys.argv[1:]:
    print('==', p)
    for a, v in sorted(ana(p).items()): print('  ', a, v)
