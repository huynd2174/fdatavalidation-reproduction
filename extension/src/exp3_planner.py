"""TN3. Planner trên lưới của Hình 14c (n data product, n//10 chính sách mỗi product).
dùng: exp3_planner.py <own|shared> <n> <biến thể,...> <số lần> <tệp kết quả>
own    : mỗi data product có bản sao chính sách riêng, đúng như mô phỏng của bài báo
shared : liên bang ban hành n//10 chính sách, mọi data product cùng dùng
Khối đo giống ecosystem_simulation.py: tìm data product, gắn chính sách, sinh PC, ghi ∆ ra đĩa."""
import importlib.util, subprocess, sys, time
import pandas as pd
from rdflib import Graph, URIRef
import dsvplus as d
from common import *
from dsvplus import AB, TB

scen, n, variants, reps, out = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(","), int(sys.argv[4]), sys.argv[5]
import shutil, tempfile
ROOT = Path(tempfile.mkdtemp(dir=WORK)) / "repo"          # mã gốc ghi đè sdm.ttl nên mỗi tiến trình dùng bản riêng
shutil.copytree(repo(), ROOT)
import matplotlib; matplotlib.use("Agg")
sys.path.insert(0, str(ROOT))
import Connector.ValidationFramework.experiments.Ecosystem.ecosystem_simulation as es
from Connector.ValidationFramework.planner.planner import DCParser as Head
old = ROOT / "nov2024"; old.mkdir()
tar = subprocess.run(["git", "-C", str(repo()), "archive", "c5f519e", "Connector/ValidationFramework/parser",
                      "FederatedComputationalGovernance/SemanticDataModel"], check=True, capture_output=True).stdout
subprocess.run(["tar", "-x", "-C", str(old)], input=tar, check=True)
sp = importlib.util.spec_from_file_location("old_parser", old / "Connector/ValidationFramework/parser/parser.py")
mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
RULES = ROOT / "Connector/ValidationFramework/planner/rules"
FAST = {"DSV+": {}, "-inplace": dict(inplace=False), "-dispatch": dict(dispatch=False),
        "-prepared": dict(prepared=False), "-memo": dict(memo=False), "-batch": {}}
meta = json.load(open(ROOT / "DataPlatformLayer/Integration/dp1.json"))
k = max(1, n // 10)


def ecosystem():
    eco = Graph().parse(ROOT / "Connector/ValidationFramework/experiments/Ecosystem/sdm_copy.ttl")
    for _ in range(n):
        p = es.Profiler(str(ROOT / "DataProductLayer/DataProduct/Data/Explotation/UPENN-GBM_clinical_info_v2.1.csv"))
        eco += p.get_source_graph()
        f = es.Federator(p.get_dataname(), eco)
        f.add_mappings(meta["mappings"]); f.add_policies(meta["policies"][:1])
    return eco


rows = []
for rep in range(reps):
    base = ecosystem()
    for v in variants:
        eco = Graph()
        for t in base: eco.add(t)
        parse = [0.0]
        if v in ("head", "nov2024"):                       # tách phần phân tích cú pháp SPARQL
            import rdflib.plugins.sparql.processor as pr
            if not hasattr(pr, "_orig"): pr._orig = pr.parseQuery
            def timed(q):
                a = time.perf_counter(); r = pr._orig(q); parse[0] += time.perf_counter() - a; return r
            pr.parseQuery = timed
        elif "_orig" in dir(sys.modules.get("rdflib.plugins.sparql.processor")):
            sys.modules["rdflib.plugins.sparql.processor"].parseQuery = sys.modules["rdflib.plugins.sparql.processor"]._orig
        t0 = time.perf_counter()
        dps = list(es.get_datasets_associated(es.get_CMD(eco)[0], eco))
        shared = None
        for i, dp in enumerate(dps):
            dc = eco.value(AB[dp], TB.hasDC)
            if scen == "own":
                es.duplicate_policies(eco, AB.p1, dc, k)
            else:
                if shared is None:
                    es.duplicate_policies(eco, AB.p1, dc, k)
                    shared = [p for p in eco.objects(dc, TB.hasPolicy) if p != AB.p1]
                for p in shared: eco.add((dc, TB.hasPolicy, p))
            eco.remove((dc, TB.hasPolicy, AB.p1))
            if v in ("head", "nov2024"):
                with quiet(): eco += (Head if v == "head" else mod.DCParser)(dp, eco).parse_contracts()
        if v in FAST:
            pl = d.FastPlanner(eco, RULES, **FAST[v])
            # -batch: ghi lại toàn bộ ∆ sau mỗi data product như planner gốc, thay vì một lần ở cuối
            for group in ([[x] for x in dps] if v == "-batch" else [dps]):
                pl.plan([AB[x] for x in group])
                pl.g.serialize(ROOT / "sdm_fast.ttl", format="turtle")
            eco = pl.g
        dt = time.perf_counter() - t0
        rows.append(dict(scenario=scen, planner=v, data_products=n, policies=k, rep=rep, seconds=dt, sparql_parse_s=parse[0],
                         operations=int(es.queryOPS(eco)), checkers=sum(1 for _ in eco.subjects(d.RDF.type, TB.PolicyChecker)), triples=len(eco)))
        print(rows[-1], flush=True)
        pd.DataFrame(rows).to_csv(RES / "runs" / out, index=False)
shutil.rmtree(ROOT.parent)
