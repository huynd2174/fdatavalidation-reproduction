"""Ratios between workloads, on each machine and in the paper. Machine speed cancels if every workload scales alike; the spread over our own machines shows how far it does not.
usage: python e19_ratios_between_workloads.py <reproduction folder> <authors' repo>"""
import glob, json, os, sys
import pandas as pd
D, REPO = sys.argv[1:3]; R = D + "/results/"; K = D + "/kaggle/"; X = REPO + "/Connector/ValidationFramework/experiments/"
med = lambda fs, k, c="execution_time": pd.concat([pd.read_csv(f) for p in fs for f in glob.glob(p)]).groupby(k)[c].median()
plan = lambda f: pd.read_csv(f).query("policy != 'p1'").groupby("policy").planner_ms.median().median() / 1e3
S = {}
dg = pd.read_csv(R + "fig14a_digitized.csv"); c = pd.read_csv(X + "Ecosystem/results.csv").set_index("data_products").execution_time
S["paper"] = dict(planner=dg[dg.part == "planner"].ms.median() / 1e3, eco10=c[10], eco20=c[20], rdf=pd.read_csv(X + "framework_comparision/shacl_benchmark_results.csv").set_index("size").execution_time[10736], **{f"udf{n}": pd.read_csv(X + "framework_comparision/framework_benchmark_results.csv").set_index("size").execution_time[n] for n in (343552, 5496832)})
def add(name, p, eco, rdf, udf): S[name] = dict(planner=plan(p), eco10=eco[10], eco20=eco[20], rdf=rdf[10736], udf343552=udf[343552], udf5496832=udf[5496832])
A = R + "runs_authors_python/"; add("container 25 Dec, authors' Python", A + "fig14a_original.csv", med([A + "fig14c_nov2024_fpy_rep*.csv"], "data_products"), med([A + "fig14b_fpy_shacl_*.csv"], "size"), med([A + "fig14b_fpy_framework_*.csv"], "size"))
F = K + "fdatavalidation-full-cpu/results/"; add("Kaggle A", F + "fig14a_original.csv", med([K + "fdatavalidation-14c-tuantu-v3/results/runs/fig14c_nov2024_seq.csv"], "data_products"), med([F + "fig14b_rdfvalidator.csv"], "size"), med([F + "runs/fig14b_framework_p2.csv"], "size"))
for i in (1, 2):                                                                       # sessions of e18_interleaved.sh; median over all rounds, no round left out
    t = pd.DataFrame(json.loads(l) for l in open(R + f"interleaved_{i}.jsonl")); m = t.groupby(["env", "step", "size"]).wall.median().unstack([1, 2]).median(); e = t[t["mode"] == "eco"].groupby("data_products").execution_time.median()
    S[f"container 26 Dec, interleaved session {i}"] = dict(planner=m[("planner_p2", 0)], eco10=e[10], eco20=e[20], rdf=m[("csv_to_rdf", 10736)] + m[("shacl", 10736)], udf343552=m[("udf_p2", 343552)], udf5496832=m[("udf_p2", 5496832)])
rows = [dict(condition=k, **{"eco10 / planner": v["eco10"] / v["planner"], "eco20 / planner": v["eco20"] / v["planner"], "rdf(10,736) / planner": v["rdf"] / v["planner"], "rdf(10,736) / udf(343,552)": v["rdf"] / v["udf343552"], "eco20 / udf(5,496,832)": v["eco20"] / v["udf5496832"], "rdf(10,736) / eco20": v["rdf"] / v["eco20"]}) for k, v in S.items()]
o = pd.DataFrame(rows).round(2); o.to_csv(R + "cause_ratios_between_workloads.csv", index=False)
print(o.to_string()); print("ours / paper"); print((o.set_index("condition") / o.set_index("condition").iloc[0]).round(2).to_string()); print(pd.DataFrame(S).T.round(3).to_string())
