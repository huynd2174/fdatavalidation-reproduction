"""Fig. 14b - the framework's UDF against RDFValidator (CSV -> RDF -> SHACL), data size 671 * 2^n.
usage: e3_framework_vs_rdf.py framework <policy> <max_n> <reps>
       e3_framework_vs_rdf.py shacl <n>[,<n>...] <tag>
       e3_framework_vs_rdf.py shape_check          (does the published SHACL shape validate anything?)
Paper, Sect. 4.2.3: the framework's time includes planning, translation and UDF execution -> column total_time.
Published framework_benchmark.py times the UDF call only -> column execution_time (this is what the published 0.44 s / 27.5 s are).
Measured code is the authors'; only the endless 'while True' loop is replaced by an explicit list of sizes."""
import os, sys, io, gc, time, contextlib
import common
mode = sys.argv[1]
ROOT = common.private_copy("fig14b_" + "_".join(sys.argv[1:3]).replace(",", "-"))
import pandas as pd, psutil
SRC = os.path.join(ROOT, common.CSV)
EXP = os.path.join(ROOT, "Connector/ValidationFramework/experiments/framework_comparision")
rss = lambda: psutil.Process().memory_info().rss / 2**20
rows = []

if mode == "framework":
    common.apply_patches(ROOT)            # needed only so that p5 / p1v2 can be benchmarked too; p1, p2, p3 are unaffected
    policy, max_n, reps = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    from rdflib import Graph
    from Connector.ValidationFramework.planner.planner import DCParser
    from Connector.ValidationFramework.translator import executor as ex
    sdm = Graph().parse(os.path.join(ROOT, "FederatedComputationalGovernance/SemanticDataModel/sdm.ttl"))

    def plan_and_translate():
        t0 = time.perf_counter()
        parser = DCParser(common.DP1, sdm); parser._read_contracts()
        pc = parser._parse_policy(ex.abox[policy]); g = sdm + pc
        t1 = time.perf_counter()
        with contextlib.redirect_stdout(io.StringIO()):
            udf = ex.PCTranslator(pc.get_URI().split("#")[1], g).translate()
        return udf, t1 - t0, time.perf_counter() - t1

    # Same bytes as concat + to_csv in framework_benchmark.py: header once, body 2^n times.
    df = pd.read_csv(SRC)
    text = df.to_csv(index=False, na_rep="NA").encode()
    head, body = text[: text.index(b"\n") + 1], text[text.index(b"\n") + 1:]
    tmp = os.path.join(ROOT, "temp.csv")
    for n in range(max_n + 1):
        with open(tmp, "wb") as f:
            f.write(head); chunk = body * min(2**n, 1024)
            for _ in range(max(1, 2**n // 1024)):
                f.write(chunk)
            del chunk
        for rep in range(reps):
            gc.collect(); m0 = rss()
            udf, plan_s, translate_s = plan_and_translate()
            t = time.time()
            with contextlib.redirect_stdout(io.StringIO()):
                res = udf(tmp)
            dt = time.time() - t
            rows.append(dict(policy=policy, n=n, size=len(df) * 2**n, rep=rep, execution_time=dt, memory_used=rss() - m0,
                             planner_s=plan_s, translator_s=translate_s, total_time=plan_s + translate_s + dt, result=str(res)))
        print(rows[-1], flush=True)
        common.save(f"runs/fig14b_framework_{policy}.csv", pd.DataFrame(rows))
        os.remove(tmp)
elif mode == "shape_check":
    os.chdir(EXP); sys.path.insert(0, EXP)
    import shacl_benchmark as sb, pyshacl
    from rdflib import Graph, Namespace
    TB = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#"); AB = Namespace(common.AB)
    published = open("shacl_shape.ttl").read()
    # minCount on the predicate that also selects the focus nodes can never fail, so the working shape targets rows by Gender
    shapes = {"published (tb:ID)": published, "namespace fixed (ab:ID)": published.replace("tb:ID", "ab:ID"),
              "fixed + rows targeted by ab:Gender": published.replace("tb:ID", "ab:ID").replace("sh:targetSubjectsOf ab:ID", "sh:targetSubjectsOf ab:Gender")}
    df = pd.read_csv(SRC); bad = df.copy(); bad.loc[:99, "ID"] = None
    for data, d in (("clean", df), ("100 IDs removed", bad)):
        g = sb.extract_tbox_from_dataframe(d, TB) + sb.convert_to_rdf(d, AB)
        for name, ttl in shapes.items():
            sg = Graph().parse(data=ttl, format="turtle")
            target = list(sg.objects(None, Namespace("http://www.w3.org/ns/shacl#").targetSubjectsOf))[0]
            for inf in ("rdfs", "none"):
                t = time.time(); ok, rep, _ = pyshacl.validate(g, shacl_graph=sg, inference=inf)
                rows.append(dict(data=data, shape=name, inference=inf, focus_nodes=len(set(g.subjects(target, None))), conforms=ok,
                                 violations=len(list(rep.objects(None, Namespace("http://www.w3.org/ns/shacl#").result))), seconds=time.time() - t))
    print(pd.DataFrame(rows).to_string()); common.save("shacl_shape_check.csv", pd.DataFrame(rows))
else:
    sizes, tag = [int(x) for x in sys.argv[2].split(",")], sys.argv[3]
    if os.environ.get("MEM_CAP_GB"):
        import resource
        cap = int(float(os.environ["MEM_CAP_GB"]) * 2**30); resource.setrlimit(resource.RLIMIT_DATA, (cap, cap))
    os.chdir(EXP); sys.path.insert(0, EXP)
    import shacl_benchmark as sb, pyshacl
    from rdflib import Graph, Namespace
    TB = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/tbox#")
    AB = Namespace("http://www.semanticweb.org/acraf/ontologies/2024/healthmesh/abox#")
    fixed = Graph().parse(data=open("shacl_shape.ttl").read().replace("tb:ID", "ab:ID"), format="turtle")
    df0 = pd.read_csv(SRC)
    for n in sizes:
        df = pd.concat([df0] * 2**n, ignore_index=True)
        row = dict(n=n, size=len(df), success=True, error="")
        rows.append(row)
        try:
            gc.collect(); m0 = rss(); t0 = time.time()
            g = sb.extract_tbox_from_dataframe(df, TB) + sb.convert_to_rdf(df, AB)
            t1 = time.time(); ok, _ = sb.validate_graph(g, "shacl_shape.ttl"); t2 = time.time()
            row.update(execution_time=t2 - t0, rdf_conversion_time=t1 - t0, shacl_validation_time=t2 - t1, memory_used=rss() - m0,
                       triples=len(g), conforms=ok, focus_nodes_published_shape=len(set(g.subjects(TB.ID, None))),
                       focus_nodes_fixed_shape=len(set(g.subjects(AB.ID, None))))
            print(row, flush=True)
            # Extra, not in the paper: shape aimed at the predicate that exists, without RDFS inference
            t = time.time(); row["fixed_shape_no_inference_time"] = None
            r = pyshacl.validate(g, shacl_graph=fixed, inference="none"); row.update(fixed_shape_no_inference_time=time.time() - t, fixed_shape_conforms=r[0])
            del g
        except MemoryError as e:
            row.update(success=False, error="MemoryError")
        print(row, flush=True)
        common.save(f"runs/fig14b_shacl_{tag}.csv", pd.DataFrame(rows))
common.save(f"machine_e3_{mode}.json", common.machine())
