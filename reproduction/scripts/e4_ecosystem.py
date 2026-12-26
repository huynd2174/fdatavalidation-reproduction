"""Fig. 14c - planner scalability with the number of data products and policies.
The published ecosystem_simulation.py only varies policies for ONE data product and does not produce the published results.csv.
The published grid is: n data products = 1..100, policies per product = n // 10, operations = 2 * n * (n // 10).
This script rebuilds that grid from the authors' own functions; the timed block is the one in ecosystem_simulation.py.
usage: e4_ecosystem.py <shard> <n>[,<n>...] [head|nov2024]
results.csv was committed on 2024-11-09 (c5f519e) and never regenerated, but the planner changed afterwards: 5 -> 7 SPARQL rules and
`self.g += pc` -> `self.g = self.g + pc` (copies the whole graph for every policy). `nov2024` uses the planner of c5f519e, i.e. the code
that belongs to the published numbers; `head` uses the planner published with the paper's repository today."""
import os, sys, io, time, json, contextlib, subprocess, tempfile
import common
shard, ns = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
VERSION = sys.argv[3] if len(sys.argv) > 3 else "head"
ROOT = common.private_copy(f"eco_{VERSION}_{shard}")
import pandas as pd
from rdflib import Graph
import Connector.ValidationFramework.experiments.Ecosystem.ecosystem_simulation as es
from Connector.ValidationFramework.planner.planner import DCParser
if VERSION == "nov2024":
    import importlib.util
    old = os.path.join(ROOT, "nov2024"); os.makedirs(old)
    tar = subprocess.run(["git", "-C", common.base_repo(), "archive", "c5f519e", "Connector/ValidationFramework/parser", "FederatedComputationalGovernance/SemanticDataModel"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", old], input=tar, check=True)
    spec = importlib.util.spec_from_file_location("old_parser", os.path.join(old, "Connector/ValidationFramework/parser/parser.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); DCParser = mod.DCParser
abox, tbox = es.abox, es.tbox
DP1 = os.environ.get("DP1", VERSION)                      # dp1.json of the same commit as the planner: 2 attribute mappings in c5f519e, 3 today
if DP1 == "nov2024":
    meta = json.loads(subprocess.run(["git", "-C", common.base_repo(), "show", "c5f519e:DataPlatformLayer/Integration/dp1.json"], check=True, capture_output=True, text=True).stdout)
else:
    meta = json.load(open(os.path.join(ROOT, "DataPlatformLayer/Integration/dp1.json")))
rows = []
for n in ns:
    k = n // 10
    eco = Graph().parse(os.path.join(ROOT, "Connector/ValidationFramework/experiments/Ecosystem/sdm_copy.ttl"), format="turtle")
    for _ in range(n):                                   # set-up as in the authors' __main__, not timed
        prof = es.Profiler(os.path.join(ROOT, common.CSV))
        eco += prof.get_source_graph()
        fed = es.Federator(prof.get_dataname(), eco)
        fed.add_mappings(meta["mappings"]); fed.add_policies(meta["policies"][:1])
    triples = len(eco)
    t0 = time.time()                                     # ---- timed block of ecosystem_simulation.py
    SDM = es.get_CMD(eco)
    for dp in es.get_datasets_associated(SDM[0], eco):
        dc = eco.value(predicate=tbox.hasDC, subject=abox[dp])
        eco = es.duplicate_policies(eco, abox["p1"], dc, k)
        eco.remove((dc, tbox.hasPolicy, abox["p1"]))
        with contextlib.redirect_stdout(io.StringIO()):
            eco += DCParser(dp, eco).parse_contracts()
    dt = time.time() - t0                                # ----
    rows.append(dict(planner=VERSION, dp1=DP1, mappings=len(meta["mappings"]), data_products=n, policies=k, execution_time=dt, operations=int(es.queryOPS(eco)), triples_before=triples, triples_after=len(eco)))
    print(rows[-1], flush=True)
    common.save(f"runs/fig14c_{VERSION}_{shard}.csv", pd.DataFrame(rows))
