"""Fig. 14c - planner scalability with the number of data products and policies.
The published ecosystem_simulation.py only varies policies for ONE data product and does not produce the published results.csv.
The published grid is: n data products = 1..100, policies per product = n // 10, operations = 2 * n * (n // 10).
This script rebuilds that grid from the authors' own functions; the timed block is the one in ecosystem_simulation.py.
usage: e4_ecosystem.py <shard> <n>[,<n>...]"""
import os, sys, io, time, json, contextlib, tempfile
import common
shard, ns = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
ROOT = common.private_copy("eco_" + shard)
import pandas as pd
from rdflib import Graph
import Connector.ValidationFramework.experiments.Ecosystem.ecosystem_simulation as es
from Connector.ValidationFramework.planner.planner import DCParser
abox, tbox = es.abox, es.tbox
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
        eco += DCParser(dp, eco).parse_contracts()
    dt = time.time() - t0                                # ----
    rows.append(dict(data_products=n, policies=k, execution_time=dt, operations=int(es.queryOPS(eco)), triples_before=triples, triples_after=len(eco)))
    print(rows[-1], flush=True)
    common.save(f"fig14c_part_{shard}.csv", pd.DataFrame(rows))
