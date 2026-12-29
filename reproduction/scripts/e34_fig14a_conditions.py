"""Fig. 14a: which condition of the measurement changes the planner's time? The authors' policy_times.py, unmodified, one fresh process per run.
Conditions, taken in turn within one machine, the order reversed every other round:
  hien-tai   the graph committed with the final chart (same file since 2024-12-18), THP as the system has it
  thp        the same, with transparent huge pages set to "always" (Debian 12's default); needs sudo, skipped otherwise
  g-<commit> the graph as the authors committed it on another date, planner code unchanged
Every process runs the script twice: pass 1 is what the authors plotted (they ran it once), pass 2 is warm.
usage: python e34_fig14a_conditions.py <out folder> <rounds>"""
import contextlib, io, json, os, runpy, subprocess, sys
import common
REL = "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"
if sys.argv[1] == "one":
    root = sys.argv[2]; sys.path.insert(0, root); os.chdir(common.WORK); r = []
    import matplotlib; matplotlib.use("Agg")
    for k in (1, 2):
        with contextlib.redirect_stdout(io.StringIO()):
            ns = runpy.run_path(root + "/Connector/ValidationFramework/experiments/policy_times/policy_times.py", run_name="__main__")
        r += [dict(lan=k, policy=p, planner_ms=t["parser_times"][0] * 1e3, triples=len(ns["sdm"])) for p, t in ns["policy_times"].items()]
    print("@@" + json.dumps(r)); sys.exit()
import pandas as pd
O, N = os.path.abspath(sys.argv[1]), int(sys.argv[2]); os.makedirs(O, exist_ok=True)
root = common.private_copy("fig14a_dk"); sdm = os.path.join(root, REL); now = open(sdm, encoding="utf-8").read()
G = {"hien-tai": now, "thp": now}
for c in ("fe91780", "4819bfd", "9918558"):
    G["g-" + c] = subprocess.run(["git", "-C", common.base_repo(), "show", f"{c}:{REL}"], capture_output=True, text=True, check=True).stdout.replace(common.AUTHOR_ROOT, root)
T = "/sys/kernel/mm/transparent_hugepage/enabled"
def thp(v): return subprocess.run(f"echo {v} | sudo -n tee {T}", shell=True, capture_output=True).returncode == 0
try: before = open(T).read().split("[")[1].split("]")[0]
except Exception: before = ""
if not (before and thp("always") and "[always]" in open(T).read() and thp(before)): G.pop("thp"); print("no control over THP here: that condition is skipped")
rows = []
for v in range(N):
    for k in (list(G) if v % 2 == 0 else list(G)[::-1]):
        open(sdm, "w", encoding="utf-8").write(G[k])
        if k == "thp": thp("always")
        p = subprocess.run([sys.executable, __file__, "one", root], capture_output=True, text=True)
        if k == "thp": thp(before)
        if "@@" not in p.stdout: print(k, "failed:", p.stderr[-400:]); continue
        rows += [dict(dieu_kien=k, vong=v, **x) for x in json.loads(p.stdout.split("@@")[1])]
    pd.DataFrame(rows).to_csv(O + "/fig14a_conditions.csv", index=False)
t = pd.DataFrame(rows); t = t[t.policy != "p1"]   # the chart has no bar for p1
print(t.groupby(["dieu_kien", "lan", "policy"]).planner_ms.median().unstack().round(0).to_string())
print(t.groupby(["dieu_kien", "lan"]).agg(ms=("planner_ms", "median"), triples=("triples", "max")).round(0).to_string())
