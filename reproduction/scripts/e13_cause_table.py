"""Numbers behind the table of causes: ratio to the paper per step, size, machine and interpreter build.
usage: python e13_cause_table.py <reproduction folder> <authors' repo>"""
import sys, os, glob, json
import pandas as pd
D, REPO = sys.argv[1:3]; R = os.path.join(D, "results"); X = os.path.join(REPO, "Connector/ValidationFramework/experiments")
med = lambda pat, key: pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(R, pat)))]).groupby(key).median(numeric_only=True)
S = {}
p = pd.read_csv(f"{X}/framework_comparision/shacl_benchmark_results.csv").set_index("size"); u = pd.read_csv(f"{X}/framework_comparision/framework_benchmark_results.csv").set_index("size"); e = pd.read_csv(f"{X}/Ecosystem/results.csv").set_index("data_products")
rows = []
def add(cond, step, s, ref):
    for k, v in (s / ref).dropna().items(): rows.append(dict(condition=cond, step=step, size=k, seconds=s[k], paper_seconds=ref[k], ratio=v))
for cond, sh, fw, ec in [("container, system Python", "runs/fig14b_authors_shacl_*.csv", "runs/fig14b_authors_framework_*.csv", "runs/fig14c_nov2024_seqA*.csv"), ("container, authors' Python build", "runs_authors_python/fig14b_fpy_shacl_*.csv", "runs_authors_python/fig14b_fpy_framework_*.csv", "runs_authors_python/fig14c_nov2024_fpy_rep*.csv"),
                         ("Kaggle A", "../kaggle/fdatavalidation-full-cpu/results/fig14b_rdfvalidator.csv", "../kaggle/fdatavalidation-full-cpu/results/runs/fig14b_framework_p2.csv", "../kaggle/fdatavalidation-14c-tuantu-v3/results/runs/fig14c_nov2024_seq.csv"),
                         ("Kaggle B", "../kaggle/fdatavalidation-full/results/fig14b_rdfvalidator.csv", "../kaggle/fdatavalidation-full/results/runs/fig14b_framework_p2.csv", None)]:
    s = med(sh, "size"); f = med(fw, "size").execution_time
    add(cond, "csv_to_rdf", s.rdf_conversion_time, p.rdf_conversion_time); add(cond, "shacl", s.shacl_validation_time, p.shacl_validation_time); add(cond, "rdfvalidator_total", s.execution_time, p.execution_time); add(cond, "udf", f, u.execution_time)
    if ec: g = med(ec, "data_products").execution_time; add(cond, "fig14c", g[g.index % 10 == 0], e.execution_time)
t = pd.DataFrame(rows); t.to_csv(os.path.join(R, "cause_ratios_to_paper.csv"), index=False)
print(t[(t["size"] >= 5000) | (t.step == "fig14c")].groupby(["condition", "step"]).ratio.agg(["min", "median", "max", "size"]).round(2).to_string())
b = pd.read_json(os.path.join(R, "cause_python_builds.jsonl"), lines=True); w = b.groupby(["step", "size", "env"]).wall.median().unstack(); w["authors_build_vs_system"] = w.flatpak / w.exact; w["authors_build_vs_same_with_pgo"] = w.flatpak / w.pgo
w.round(4).to_csv(os.path.join(R, "cause_python_builds.csv")); print(w.round(3).to_string())
