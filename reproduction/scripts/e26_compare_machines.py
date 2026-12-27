"""Every machine measured by e21_other_machine.py (plus the PC file) against the paper, size by size: speed-up, SHACL share, seconds over the paper's.
usage: python e26_compare_machines.py <authors' framework_comparision folder> <results folder>"""
import csv, glob, json, os, statistics as st, sys
A, R = sys.argv[1:3]; med = st.median
P = {int(r["size"]): float(r["execution_time"]) for r in csv.DictReader(open(os.path.join(A, "framework_benchmark_results.csv")))}
S = {int(r["size"]): r for r in csv.DictReader(open(os.path.join(A, "shacl_benchmark_results.csv")))}
runs = {}
for f in sorted(glob.glob(os.path.join(R, "gh_*.jsonl"))):
    rows = [json.loads(l) for l in open(f)]; cpu = rows[0]["cpu"]; name = os.path.basename(f)[:-6]
    for r in rows[1:]:
        if "session" in r: runs.setdefault((name, cpu, r["session"]), []).append(r)
f = os.path.join(R, "other_machine_pc.csv")
if os.path.exists(f):
    for r in csv.DictReader(open(f)): runs.setdefault(("pc", "Intel Core i3-1115G4", int(r["session"])), []).append(dict(part=r["step"], size=int(r["size"] or 0), s=float(r["seconds"]), shacl_s=float(r["shacl_s"] or 0)))
out = []
for (name, cpu, s), rows in runs.items():
    pl = [r["s"] for r in rows if r["part"] == "planner"]
    for n in P:
        u = [r["s"] for r in rows if r["part"] == "udf" and r["size"] == n]; v = [r for r in rows if r["part"] == "rdfvalidator" and r["size"] == n]
        if u and v:
            v = v[0]; paper = float(S[n]["execution_time"])
            out.append(dict(machine=name, cpu=cpu, session=s, size=n, rdfvalidator_s=round(v["s"], 2), udf_median_s=round(med(u), 4), speed_up=round(v["s"] / med(u)), paper_speed_up=round(paper / P[n]), shacl_share=round(v["shacl_s"] / v["s"], 3), paper_shacl_share=round(float(S[n]["shacl_validation_time"]) / paper, 3), rdfvalidator_vs_paper=round(v["s"] / paper, 2), udf_vs_paper=round(med(u) / P[n], 2), planner_median_s=round(med(pl), 3)))
w = csv.DictWriter(open(os.path.join(R, "other_machines.csv"), "w", newline=""), out[0]); w.writeheader(); w.writerows(out)
keys = list(dict.fromkeys((o["machine"], o["session"]) for o in out)); print("size".rjust(7), "paper".rjust(6), *[f"{m[-9:]}/{s}".rjust(12) for m, s in keys])
for n in P:
    row = {(o["machine"], o["session"]): o for o in out if o["size"] == n}
    if row: print(str(n).rjust(7), str(round(float(S[n]["execution_time"]) / P[n])).rjust(6), *[(f"{row[k]['speed_up']} {row[k]['shacl_share']:.0%}" if k in row else "-").rjust(12) for k in keys])
