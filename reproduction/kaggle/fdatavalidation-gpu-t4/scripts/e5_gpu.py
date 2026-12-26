"""GPU variant (NOT in the paper): the same generated UDF, with pandas transparently replaced by cudf.pandas.
Run as:  python -m cudf.pandas e5_gpu.py <max_n> <reps>     (or plain python for a CPU control in the same environment)
Only the pandas part of the UDF can use a GPU; rdflib, SPARQL planning and pySHACL are pure Python and stay on the CPU."""
import os, sys, io, time, contextlib
import common
max_n, reps = int(sys.argv[1]), int(sys.argv[2])
engine = "gpu_cudf" if "cudf.pandas" in sys.modules else "cpu_pandas"
ROOT = common.private_copy("gpu_" + engine)
common.apply_patches(ROOT)
import pandas as pd
from rdflib import Graph
from Connector.ValidationFramework.planner.planner import DCParser
from Connector.ValidationFramework.translator import executor as ex
sdm = Graph().parse(os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"))
raw = open(os.path.join(ROOT, common.CSV), "rb").read().replace(b"\r\n", b"\n").rstrip(b"\n") + b"\n"
head, body = raw[: raw.index(b"\n") + 1], raw[raw.index(b"\n") + 1:]
tmp, rows = os.path.join(ROOT, "temp.csv"), []
udfs = {}
for policy in ("p2", "p3"):
    parser = DCParser(common.DP1, sdm); parser._read_contracts()
    pc = parser._parse_policy(ex.abox[policy])
    with contextlib.redirect_stdout(io.StringIO()):
        udfs[policy] = ex.PCTranslator(pc.get_URI().split("#")[1], sdm + pc).translate()
for n in range(max_n + 1):
    with open(tmp, "wb") as f:
        f.write(head)
        for _ in range(2**n):
            f.write(body)
    for policy, udf in udfs.items():
        for rep in range(reps):
            t = time.time()
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    res, err = str(udf(tmp)), ""
            except Exception as e:
                res, err = "", f"{type(e).__name__}: {e}"[:200]
            rows.append(dict(engine=engine, policy=policy, n=n, size=body.count(b"\n") * 2**n, rep=rep, execution_time=time.time() - t, result=res, error=err))
    print(rows[-1], flush=True)
    common.save(f"runs/gpu_{engine}.csv", pd.DataFrame(rows))
os.remove(tmp)
