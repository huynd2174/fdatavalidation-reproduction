import os, pandas as pd, common
a = pd.read_csv(os.path.join(common.base_repo(), "Connector/ValidationFramework/experiments/Ecosystem/results.csv"))
for v in ("nov2024", "head"):
    r = pd.read_csv(f"{common.OUT}/runs/fig14c_{v}_seq.csv").merge(a, on=["data_products", "policies"], suffixes=("", "_paper"))
    r["ratio"] = r.execution_time / r.execution_time_paper
    print(v, len(r), "points; operations equal at", int((r.operations == r.operations_paper).sum()), "points; total", round(r.execution_time.sum(), 1), "s vs paper", round(r.execution_time_paper.sum(), 1), "s")
    print(r[r.data_products % 10 == 0][["data_products", "policies", "operations", "execution_time", "execution_time_paper", "ratio"]].round(2).to_string(index=False))
common.save("machine_14c.json", common.machine())
