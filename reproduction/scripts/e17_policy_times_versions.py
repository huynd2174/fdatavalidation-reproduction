"""Fig. 14a with each December 2024 state of the authors' repo: their policy_times.py, unmodified, a fresh process per run (as they ran it), one at a time.
Reference: numbers printed on the chart of commit 9918558 (2796.65 ms for all policies of DP1 together, 604.91 ms for DP3), and the bars of the final chart (fig14a_digitized.csv).
A fixed pure-Python loop is timed before every run, so that sessions on different hosts can be told apart.
usage: python e17_policy_times_versions.py <folder of e7_prepare_history.sh trees> <runs> <out.csv> [key ...]"""
import contextlib, glob, io, json, os, re, runpy, shutil, subprocess, sys, time
import pandas as pd
if sys.argv[1] == "one":
    tree = sys.argv[2]; sys.path.insert(0, tree); os.chdir(sys.argv[3])
    t = time.perf_counter(); d = {}
    for i in range(2_000_000): d[i & 1023] = str(i)
    probe = time.perf_counter() - t
    import matplotlib; matplotlib.use("Agg"); buf = io.StringIO()
    with contextlib.redirect_stdout(buf): ns = runpy.run_path(tree + "/Connector/ValidationFramework/experiments/policy_times/policy_times.py", run_name="__main__")
    P = ns["policy_times"]
    if re.search("Parser time for dataset", buf.getvalue()): r = {k: float(v) * 1e3 for k, v in re.findall(r"Parser time for dataset (\S+): (\S+) seconds", buf.getvalue())}
    else: r = {k: v["parser_times"][0] * 1e3 for k, v in P.items()}
    print("@@" + json.dumps(dict(probe=probe, planner=r, executor=[v["translation_times"][0] * 1e3 for v in P.values()]))); sys.exit()
T, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; keys = sys.argv[4:] or ["035c69ac", "fa844d68", "273448fd"]
label = {"035c69ac": "9918558 (2024-12-16)", "fa844d68": "8326dc3 (2024-12-23, final chart)", "273448fd": "9b88655 (today)"}; rows = []
tmp = os.path.join(T, "..", "policy_times_run"); os.makedirs(tmp, exist_ok=True)
for r in range(n):
    for k in keys:
        tree = os.path.abspath(os.path.join(T, k)); sdm = tree + "/FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"; shutil.copy(sdm, tmp + "/sdm.bak")
        p = subprocess.run([sys.executable, __file__, "one", tree, tmp], capture_output=True, text=True, env=dict(os.environ, PYTHONHASHSEED=str(r + 1))); shutil.copy(tmp + "/sdm.bak", sdm)
        m = re.search("@@(.*)", p.stdout)
        if not m: print(k, "failed", p.stderr[-300:]); continue
        j = json.loads(m[1]); rows += [dict(tree=k, commit=label.get(k, k), run=r, unit=u, planner_ms=v, executor_ms=pd.Series(j["executor"]).median(), probe_s=j["probe"]) for u, v in j["planner"].items()]
t = pd.DataFrame(rows); t.to_csv(out, index=False); print(t.groupby(["commit", "unit"])[["planner_ms", "executor_ms", "probe_s"]].agg(["median", "min", "max"]).round(3).to_string())
