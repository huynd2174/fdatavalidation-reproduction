"""Fig. 14a: grade the planned number and compare the conditions of e34_fig14a_conditions.py, always within one machine.
usage: python e35_fig14a_effects.py <folder holding h14a-*/> <out.csv>"""
import glob, os, sys
import pandas as pd
PAPER = {"p1v2": 596.87, "p2": 615.98, "p3": 526.17, "p4": 615.98, "p5": 596.87}  # read off the published chart, e16_digitize_fig14a.py
R = []
for f in sorted(glob.glob(sys.argv[1] + "/h14a-*/fig14a_conditions.csv")):
    d = os.path.dirname(f); t = pd.read_csv(f); t = t[t.policy.isin(PAPER)]
    cpu = open(d + "/cpu.txt").read().split(":")[1].strip(); base = t[(t.dieu_kien == "hien-tai") & (t.lan == 1)]
    m = base.groupby("policy").planner_ms.median(); r = dict(may=os.path.basename(d), cpu=cpu, vong=base.vong.nunique(), chinh_ms=base.planner_ms.median(), policy_thap=m.min(), policy_cao=m.max(), so_voi_597=base.planner_ms.median() / 596.87)
    def ratio(x):   # median over policies of (condition / planned number), only for policies both have
        x = x.groupby("policy").planner_ms.median(); c = x.index.intersection(m.index); return (x[c] / m[c]).median()
    r["lan2/lan1"] = ratio(t[(t.dieu_kien == "hien-tai") & (t.lan == 2)])
    for k in ("thp", "g-9918558", "g-4819bfd", "g-fe91780"): r[k] = ratio(t[(t.dieu_kien == k) & (t.lan == 1)])
    R.append(r)
t = pd.DataFrame(R).sort_values(["cpu", "may"]); t.round(4).to_csv(sys.argv[2], index=False); print(t.round(3).to_string(index=False))
print(t.groupby("cpu").agg(may=("may", "size"), ms=("chinh_ms", "median"), thap=("chinh_ms", "min"), cao=("chinh_ms", "max")).round(0).to_string())
print(t[["lan2/lan1", "thp", "g-9918558", "g-4819bfd", "g-fe91780"]].agg(["median", "min", "max"]).round(3).to_string())
