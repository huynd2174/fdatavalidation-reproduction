"""Fig. 14b: which policy does the authors' framework_benchmark.py time, and does it matter? The script takes the first row of an unordered query.
Uses the tree of commit 4819bfd (the code before the run in the authors' log). Every policy it can pick for DP1 is timed on the same CSV, in rotating order.
usage: python e32_policy_picked.py <tree of 4819bfd> <output csv> [rounds, default 10] [rows as a power of two times 671, default 9]"""
import contextlib, csv, gc, io, os, statistics as st, sys, tempfile, time
D, out, rounds, n = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), int((sys.argv[3:4] or [10])[0]), int((sys.argv[4:5] or [9])[0]); E = D + "/Connector/ValidationFramework/experiments/framework_comparision"; sys.path[:0] = [D, E]; os.chdir(E); S = D + "/FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"; keep = open(S).read()
with contextlib.redirect_stdout(io.StringIO()):
    import framework_benchmark as b, pandas as pd
    from rdflib import Graph, Namespace
    T = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#"); g = Graph().parse(S, format="turtle"); dp = "UPENN-GBM_clinical_info_v21csv"; s = g + b.DCParser(dp, g).parse_contracts(); udf = {}
    for x in b.queryPC(s, dp): udf.setdefault(str(s.value(x, T.accordingTo)).split("#")[-1], b.PCTranslator(x.split("#")[1], s).translate())
open(S, "w").write(keep); df = pd.read_csv(D + "/DataProductLayer/DataProduct/Data/Explotation/UPENN-GBM_clinical_info_v2.1.csv"); df = pd.concat([df] * 2 ** n, ignore_index=True); f = tempfile.mktemp(suffix=".csv"); df.to_csv(f, index=False, na_rep="NA"); size = len(df); del df; rows = []; P = sorted(udf)
for r in range(rounds + 1):
    for p in P[r % len(P):] + P[:r % len(P)]:
        gc.collect(); t = time.time(); err = ""
        try:
            with contextlib.redirect_stdout(io.StringIO()): udf[p](f)
        except Exception as e: err = type(e).__name__
        if r: rows.append(dict(policy=p, rows=size, round=r, seconds=time.time() - t, error=err))     # round 0 warms up the file cache and is not kept
os.remove(f)
with open(out, "w", newline="") as h: w = csv.DictWriter(h, rows[0]); w.writeheader(); w.writerows(rows)
for p in P: v = [r["seconds"] for r in rows if r["policy"] == p]; print(p, f"median {st.median(v):.3f} s, {min(v):.3f} to {max(v):.3f}, {len(v)} runs", {r["error"] for r in rows if r["policy"] == p} - {""} or "")
