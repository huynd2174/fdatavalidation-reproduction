"""TN4. a: số chính sách N trên cùng data product; b: dữ liệu thêm dần; c: nhiều bên, chỉ gửi trạng thái.
dùng: exp4_fusion.py <a|b|c> <k> <số lần>   (k: 671*2^k dòng)"""
import sys, time
import pandas as pd
from rdflib import Literal
import dsvplus as d
from dsvplus import AB, ODRL, TB
from common import *
import shutil
from exp2_correctness import DCParser, PCTranslator, RULES, denial, quality, sdm_with

part, k, reps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
GQ = Literal("odrl:gteq")                    # cách viết duy nhất mà executor gốc hiểu


def policies(n):
    """n chính sách độ đầy đủ với ngưỡng khác nhau trên 3 cột (loại mà mã gốc chạy đúng)."""
    cols = [AB.Age, AB.Subject, AB.Survival]
    return lambda g: [quality(g, f"q{i}", cols[i % 3], GQ, 50 + i * 0.7) for i in range(n)]


def specs(g):
    return [d.to_spec(u, x) for u, x in d.FastPlanner(g, RULES).plan([AB[DP]])]


def original_udfs(g):
    P = DCParser(DP, g); pols, _ = P._read_contracts(); out = {}
    with quiet():
        for p in pols:
            pc = P._parse_policy(p)
            out[p.split("#")[1]] = PCTranslator(str(pc.URI).split("#")[1], g + pc).translate()
    return out


def clock(f):
    t = time.perf_counter(); r = f(); return time.perf_counter() - t, r


if part == "a":
    csv, rows = data(k), []
    csv.read_bytes()                          # làm nóng bộ đệm tệp
    for n in (1, 2, 4, 8, 16, 32):
        g = sdm_with(policies(n)); udfs = original_udfs(g); plan = d.FusedPlan(specs(g))
        for rep in range(reps):
            to, vo = clock(lambda: {p: bool(f(str(csv))) for p, f in udfs.items()})
            tp, vp = clock(lambda: plan.verdicts(plan.run_pandas(csv)))
            ta, va = clock(lambda: plan.verdicts(plan.run_pandas(csv, chunksize=None, usecols=False)))
            tq, vq = clock(lambda: plan.verdicts(plan.run_duckdb(csv, threads=1)))
            tm, vm = clock(lambda: plan.verdicts(plan.run_duckdb(csv)))
            assert vo == va == vp == vq == vm, "kết luận khác nhau"
            for tool, t in (("original", to), ("dsv_allcols", ta), ("dsv_pandas", tp), ("dsv_duckdb1", tq), ("dsv_duckdb", tm)):
                rows.append(dict(rows=671 * 2 ** k, policies=n, tool=tool, rep=rep, seconds=t))
        pd.DataFrame(rows).to_csv(RES / "exp4a_policies.csv", index=False)
    print(pd.DataFrame(rows).pivot_table(index="policies", columns="tool", values="seconds", aggfunc="median"))

elif part == "b":
    # nền 671*2^k dòng, thêm 10 lô, mỗi lô 1% nền; mỗi lô phải có kết luận mới cho 8 chính sách
    g = sdm_with(policies(8)); udfs = original_udfs(g); plan = d.FusedPlan(specs(g)); rows = []
    base = data(k); nb = max(1, 2 ** k // 100)
    batch = WORK / "batch.csv"; head, _, body = source_csv().read_bytes().partition(b"\n")
    batch.write_bytes(head + b"\n" + body * nb)
    for rep in range(reps):
        full = WORK / "grow.csv"; shutil.copy(base, full)
        t0, state = clock(lambda: plan.run_pandas(base))
        rows.append(dict(rep=rep, batch=0, rows=671 * 2 ** k, tool="incremental", seconds=t0))
        for b in range(1, 11):
            with open(full, "ab") as f: f.write(body * nb)
            ti, vi = clock(lambda: (state.update(plan.run_pandas(batch)), plan.verdicts(state))[1])
            tf, vf = clock(lambda: plan.verdicts(plan.run_pandas(full)))
            assert vi == vf
            n = 671 * (2 ** k + b * nb)
            rows += [dict(rep=rep, batch=b, rows=n, tool="incremental", seconds=ti), dict(rep=rep, batch=b, rows=n, tool="fused_full", seconds=tf)]
            if b in (1, 10):
                to, vo = clock(lambda: {p: bool(f(str(full))) for p, f in udfs.items()})
                assert vo == vf
                rows.append(dict(rep=rep, batch=b, rows=n, tool="original_full", seconds=to))
        full.unlink()
    r = pd.DataFrame(rows); r.to_csv(RES / "exp4b_incremental.csv", index=False)
    print(r.groupby(["tool", "batch"]).seconds.median().unstack(0))

else:
    # S bên giữ S phần rời nhau của cùng một bảng; so gửi dữ liệu thô với gửi trạng thái
    g = sdm_with(policies(8)); plan = d.FusedPlan(specs(g)); rows = []
    df = pd.read_csv(data(k)); whole = plan.verdicts(plan.chunk_state(df)); raw = data(k).stat().st_size
    for s in (2, 4, 8, 16, 32):
        st = [plan.chunk_state(df.iloc[i::s]) for i in range(s)]
        rows.append(dict(sites=s, rows=len(df), raw_bytes=raw, state_bytes=sum(len(json.dumps(x)) for x in st),
                         same_verdicts=plan.verdicts(plan.merge(st)) == whole))
    r = pd.DataFrame(rows); r.to_csv(RES / "exp4c_federated.csv", index=False); print(r)
