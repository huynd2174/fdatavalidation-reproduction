"""Does ONE speed factor for the machine explain the timing gaps?
The factor comes from Fig. 14c only (median ratio paper / ours at 10, 20 ... 100 products). It is then applied, unchanged, to the other experiments.
usage: python e15_one_machine_factor.py <reproduction folder> <authors' repo>"""
import sys, os, glob
import pandas as pd
D, REPO = sys.argv[1:3]; R = os.path.join(D, "results"); X = os.path.join(REPO, "Connector/ValidationFramework/experiments")
med = lambda pat, k: pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(R, pat))]).groupby(k).median(numeric_only=True)
s = pd.read_csv(f"{X}/framework_comparision/shacl_benchmark_results.csv").set_index("size"); u = pd.read_csv(f"{X}/framework_comparision/framework_benchmark_results.csv").set_index("size"); e = pd.read_csv(f"{X}/Ecosystem/results.csv").set_index("data_products")
K = "../kaggle/fdatavalidation-full-cpu/results/"
rows = []
for cond, ec, sh, fw, pl in [("container, authors' Python build", "runs_authors_python/fig14c_nov2024_fpy_rep*.csv", "runs_authors_python/fig14b_fpy_shacl_*.csv", "runs_authors_python/fig14b_fpy_framework_*.csv", "runs_authors_python/fig14a_original.csv"),
                             ("Kaggle A", "../kaggle/fdatavalidation-14c-tuantu-v3/results/runs/fig14c_nov2024_seq.csv", K + "fig14b_rdfvalidator.csv", K + "runs/fig14b_framework_p2.csv", K + "fig14a_original.csv")]:
    c = med(ec, "data_products").execution_time; c = c[(c.index % 10 == 0) & (c.index > 0)]; f = (e.execution_time / c).dropna().median()
    a = med(sh, "size").execution_time; b = med(fw, "size").execution_time; p = pd.read_csv(os.path.join(R, pl)).groupby("policy").planner_ms.median().median() / 1000
    for name, ours, paper in [(f"RDFValidator, {n:,} rows", a[n], s.execution_time[n]) for n in (21472, 85888, 343552)] + [(f"framework UDF, {n:,} rows", b[n], u.execution_time[n]) for n in (343552, 21987328)] + [("Fig. 14a planner, one policy (paper: read off the chart)", p, .6)]:
        rows.append(dict(condition=cond, factor_from_fig14c=f, experiment=name, ours_s=ours, scaled_s=ours * f, paper_s=paper, scaled_vs_paper=ours * f / paper))
t = pd.DataFrame(rows).round(3); t.to_csv(os.path.join(R, "cause_one_machine_factor.csv"), index=False); print(t.to_string())
