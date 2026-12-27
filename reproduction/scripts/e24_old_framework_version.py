"""The authors' repository holds an older set of Fig. 14b framework times (commit fe91780, 21 Nov 2024: 1.041 s at 343,552 rows)
next to the published one (commit 9918558: 0.445 s). Which code changed in between, and what did the older code answer?
Runs P2 as each tree generates it, on the data sizes of Fig. 14b, one tree per process.
usage: python e24_old_framework_version.py <tree> <label> <out.jsonl> <largest n> [repeats]"""
import contextlib, io, json, os, shutil, sys, time
import pandas as pd
tree, label, out, top = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3]), int(sys.argv[4]); reps = int(sys.argv[5]) if len(sys.argv) > 5 else 3
work = os.path.join(os.path.dirname(out), "tree_" + label); shutil.rmtree(work, ignore_errors=True); shutil.copytree(tree, work, symlinks=True)
G = os.path.join(work, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"); t = open(G).read().replace(tree, work); open(G, "w").write(t)
sys.path.insert(0, work); os.chdir(work)
from rdflib import Graph, Namespace
try: from Connector.ValidationFramework.planner.planner import DCParser; from Connector.ValidationFramework.translator.executor import PCTranslator
except ImportError: from Connector.ValidationFramework.parser.parser import DCParser; from Connector.ValidationFramework.translator.translator import PCTranslator
tb = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#"); ab = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#")
sdm = Graph().parse(G); dp = "UPENN-GBM_clinical_info_v21csv"
quiet = lambda: contextlib.redirect_stdout(io.StringIO())
old = set(sdm.subjects(tb.accordingTo, None))
with quiet(): g = sdm + DCParser(dp, sdm).parse_contracts()
pcs = sorted((str(p).split("#")[-1], pc) for pc, p in g.subject_objects(tb.accordingTo) if pc not in old)
src = pd.read_csv(os.path.join(tree, "DataProductLayer/DataProduct/Data/Explotation/UPENN-GBM_clinical_info_v2.1.csv"))
rec = lambda **k: open(out, "a").write(json.dumps(dict(label=label, **k)) + "\n")
print(label, "policies planned:", [p for p, _ in pcs], "columns:", src.shape[1])
for p, pc in pcs:
    if p != "p2": continue
    try:
        with quiet(): udf = PCTranslator(str(pc).split("#")[1], g).translate()
    except Exception as e: rec(policy=p, error=f"{type(e).__name__}: {e}"[:200]); print(p, "translate:", type(e).__name__, str(e)[:100]); continue
    for n in range(top + 1):
        size = len(src) * 2**n; f = os.path.join(work, f"temp_{size}.csv"); pd.concat([src] * 2**n, ignore_index=True).to_csv(f, index=False, na_rep="NA"); ts = []; r = None
        try:
            for _ in range(reps):
                a = time.time()
                with quiet(): r = udf(f)
                ts.append(round(time.time() - a, 5))
            rec(policy=p, size=size, seconds=ts, result=str(r)[:40]); print(p, size, ts, str(r)[:40], flush=True)
        except Exception as e: rec(policy=p, size=size, error=f"{type(e).__name__}: {e}"[:200]); print(p, size, type(e).__name__, str(e)[:100]); break
        finally: os.remove(f)
