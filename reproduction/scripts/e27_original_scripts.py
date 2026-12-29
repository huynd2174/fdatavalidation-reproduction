"""Fig. 14b with the authors' own two benchmark scripts, unmodified, repeated on whatever machine this runs on (Linux, macOS, Windows).
framework_benchmark.py: tree of commit 4819bfd, the last one before the run in the authors' log (2024-11-24 23:03). Its parser reads the rule
  folders under their old names (initOP, OPS); copies under those names are the only thing added. shacl_benchmark.py: tree of commit 9b88655.
Both scripts double the data until they break; this driver ends them once the last size asked for is in their CSV. One process at a time.
usage: python e27_original_scripts.py <output folder> <repeats> [framework sizes, default 16] [SHACL sizes, default 10]
Every repeat leaves the CSV and the log that the authors' script wrote. Nothing is dropped or adjusted."""
import csv, io, json, os, shutil, statistics as st, subprocess, sys, tarfile, time
import common
out, reps = os.path.abspath(sys.argv[1]), int(sys.argv[2]); NF, NS = [int(x) for x in (sys.argv[3:5] + ["16", "10"][len(sys.argv) - 3:])]
os.makedirs(out, exist_ok=True); D = "Connector/ValidationFramework/experiments/framework_comparision"; G = "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"
def tree(commit):
    d = os.path.join(common.WORK, "tree_" + commit); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    data = subprocess.run(["git", "-C", common.base_repo(), "archive", commit], check=True, capture_output=True).stdout
    tarfile.open(fileobj=io.BytesIO(data)).extractall(d)
    g = os.path.join(d, G); t = open(g, encoding="utf-8").read().replace(common.AUTHOR_ROOT, d.replace(os.sep, "/")); open(g, "w", encoding="utf-8").write(t)
    r = os.path.join(d, "Connector/ValidationFramework/parser/rules")
    if os.path.isdir(os.path.join(r, "Layer1")) and not os.path.isdir(os.path.join(r, "OPS")): shutil.copytree(os.path.join(r, "Layer1"), os.path.join(r, "initOP")); shutil.copytree(os.path.join(r, "Layer2"), os.path.join(r, "OPS"))
    return d
T = {"framework": (tree("4819bfd"), "framework_benchmark.py", "framework_benchmark_results.csv", NF), "shacl": (tree(common.REPO_COMMIT), "shacl_benchmark.py", "shacl_benchmark_results.csv", NS)}
def rows(f):
    try: return list(csv.DictReader(open(f)))
    except FileNotFoundError: return []
def run(kind, rep):
    root, script, result, n = T[kind]; w = os.path.join(common.WORK, f"cwd_{kind}"); shutil.rmtree(w, ignore_errors=True); os.makedirs(w); shutil.copy(os.path.join(root, D, "shacl_shape.ttl"), w)
    keep = open(os.path.join(root, G), encoding="utf-8").read(); env = dict(os.environ, PYTHONHASHSEED=str(rep), PYTHONPATH=root, MPLBACKEND="Agg"); start = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    p = subprocess.Popen([sys.executable, os.path.join(root, D, script)], cwd=w, env=env, stdout=open(os.path.join(w, "stdout.txt"), "w"), stderr=subprocess.STDOUT)
    while p.poll() is None and len(rows(os.path.join(w, result))) < n: time.sleep(1)
    ended = p.poll()
    if ended is None: p.kill(); p.wait()
    for f in (result, script.replace(".py", ".log"), "stdout.txt"):
        if os.path.exists(os.path.join(w, f)): shutil.copy(os.path.join(w, f), os.path.join(out, f"{kind}_{rep}_{f}"))
    open(os.path.join(root, G), "w", encoding="utf-8").write(keep); shutil.rmtree(w, ignore_errors=True); r = rows(os.path.join(out, f"{kind}_{rep}_{result}"))
    print(f"{start} UTC  {kind} run {rep}: {len(r)} sizes, largest {r[-1]['size'] if r else 0} rows in {float(r[-1]['execution_time']) if r else 0:.3f} s" + ("" if ended is None else f", the script ended by itself, exit {ended}"), flush=True); return r
m = common.machine(); m["system"] = " ".join(os.uname()[i] for i in (0, 2, 4)) if hasattr(os, "uname") else "Windows"; m["python_build"] = sys.version
if sys.platform == "darwin": m["cpu"] = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
json.dump(m, open(os.path.join(out, "machine.json"), "w"), indent=1); print(json.dumps(m), flush=True)
paper = {k: {int(r["size"]): r for r in rows(os.path.join(T["shacl"][0], D, f"{k}_benchmark_results.csv"))} for k in T}; res = []
for rep in range(1, reps + 1): res.append({k: {int(r["size"]): r for r in run(k, rep)} for k in T})
f = lambda r: float(r["execution_time"]); big = lambda n: f"{n:,}"
lines = [f"### Fig. 14b, the authors' scripts unmodified, {m['cpu']}", "", "| rows | paper: RDFValidator / framework / times faster | " + " | ".join(f"run {i + 1}" for i in range(reps)) + " | median times faster |", "|---" * (reps + 3) + "|"]
for n in paper["framework"]:
    c = []; q = []
    for x in res:
        a, b = x["shacl"].get(n), x["framework"].get(n)
        if a and b: q.append(f(a) / f(b)); c.append(f"{f(a):.1f} s / {f(b):.3f} s / {q[-1]:,.0f}")
        else: c.append(f"{f(b):.3f} s" if b else "-")
    p, s = paper["framework"][n], paper["shacl"].get(n); lines.append(f"| {big(n)} | " + (f"{f(s):.1f} s / {f(p):.3f} s / {f(s) / f(p):,.0f}" if s else f"{f(p):.3f} s") + " | " + " | ".join(c) + f" | {f'{st.median(q):,.0f}' if q else ''} |")
text = "\n".join(lines) + "\n"; print(text); open(os.path.join(out, "summary.md"), "w").write(text)
if os.environ.get("GITHUB_STEP_SUMMARY"): open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(text + "\n")
