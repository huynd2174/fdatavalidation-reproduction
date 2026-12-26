"""Fig. 14a - planner vs execution time per policy pattern.
A) the authors' policy_times.py, unmodified; B) same measurement with the policy-checker id passed correctly, repeated,
plus the UDF run itself (which policy_times.py never times)."""
import os, sys, io, time, runpy, contextlib, statistics
import common
ROOT = common.private_copy("policy_times")
REPS = int(os.environ.get("E2_REPS", "10"))
SCRIPT = os.path.join(ROOT, "Connector/ValidationFramework/experiments/policy_times/policy_times.py")
os.chdir(common.WORK)
import pandas as pd
LABEL = {"p1": "Privacy (p1)", "p1v2": "Privacy", "p2": "Statistical Properties", "p3": "Schema Validation", "p4": "Fairness", "p5": "Data Consistency"}

rows = []
for rep in range(REPS):
    with contextlib.redirect_stdout(io.StringIO()):
        ns = runpy.run_path(SCRIPT, run_name="__main__")
    for p, t in ns["policy_times"].items():
        rows.append(dict(rep=rep, policy=p, pattern=LABEL[p], planner_ms=t["parser_times"][0] * 1e3, translator_ms=t["translation_times"][0] * 1e3))
common.save("fig14a_original.csv", pd.DataFrame(rows))
print(pd.DataFrame(rows).groupby("pattern")[["planner_ms", "translator_ms"]].median())

# --- B) corrected
common.apply_patches(ROOT)
for m in [m for m in sys.modules if m.startswith("Connector")]:
    del sys.modules[m]
from rdflib import Graph
from Connector.ValidationFramework.planner.planner import DCParser
import Connector.ValidationFramework.translator.executor as ex
SDM = os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl")
sdm0 = Graph().parse(SDM)
rows = []
for rep in range(REPS):
    for dp in (common.DP1, "modelpkl"):
        parser = DCParser(dp, sdm0)
        for policy in parser._read_contracts()[0]:
            name = policy.split("#")[1]
            t0 = time.perf_counter(); pc = parser._parse_policy(policy); t1 = time.perf_counter()
            g = sdm0 + pc
            with contextlib.redirect_stdout(io.StringIO()):
                t2 = time.perf_counter(); udf = ex.PCTranslator(pc.get_URI().split("#")[1], g).translate(); t3 = time.perf_counter()
            assert udf is not None
            path = g.value(g.value(pc.get_URI(), ex.tbox.nextStep), ex.tbox.hasInput)
            err, dt = "", None
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    t4 = time.perf_counter(); udf(path); dt = (time.perf_counter() - t4) * 1e3
            except Exception as e:
                err = f"{type(e).__name__}: {e}"
            rows.append(dict(rep=rep, policy=name, pattern=LABEL[name], planner_ms=(t1 - t0) * 1e3, translator_ms=(t3 - t2) * 1e3, udf_ms=dt, udf_error=err))
common.save("fig14a_corrected.csv", pd.DataFrame(rows))
print(pd.DataFrame(rows).groupby("pattern")[["planner_ms", "translator_ms", "udf_ms"]].median())
print(pd.DataFrame(rows).query("udf_error!=''")[["policy", "udf_error"]].drop_duplicates())
common.save("machine_e2.json", common.machine())
