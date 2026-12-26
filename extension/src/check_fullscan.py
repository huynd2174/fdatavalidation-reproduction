"""Kiểm tra TN1: mỗi công cụ có thật sự quét mọi dòng ở cỡ lớn nhất không?
dùng: check_fullscan.py tools <k> <last_row|null_tail> <số tiến trình>   lỗi chỉ nằm ở cuối tệp, so kết luận từng công cụ với đáp án
      check_fullscan.py gx <k,...>   số dòng Great Expectations đã xét, số vi phạm, ngoại lệ, thời gian băm bảng
      check_fullscan.py cause <k> <số dòng>   bật và tắt bước băm bảng của Great Expectations, giữ nguyên mọi thứ khác"""
import subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from common import *
from tools import AGE, IDC, TOOLS
AGE_POS = 2                                   # cột thứ 3 của CSV


def faulty(k, kind):
    """last_row: chỉ dòng cuối có Age = 3 (R4 sai). null_tail: 2% dòng cuối có Age rỗng (R2 và R4 sai)."""
    f = WORK / f"fault_{kind}_{k}.csv"
    if f.exists(): return f
    raw = source_csv().read_bytes(); head, _, body = raw.partition(b"\n"); body = body.rstrip(b"\n") + b"\n"
    def edit(line, val):
        p = line.split(b","); p[AGE_POS] = val; return b",".join(p)
    lines = body.splitlines(True); reps = 2 ** k; bad = 1 if kind == "last_row" else max(1, round(reps * .02))
    tail = (b"".join(lines[:-1]) + edit(lines[-1], b"3.0")) if kind == "last_row" else b"".join(edit(l, b"") for l in lines)
    with open(f, "wb") as o:
        o.write(head + b"\n")
        good = reps - bad
        for i in range(0, good, 256): o.write(body * min(256, good - i))
        for _ in range(bad): o.write(tail)
    return f


if sys.argv[1] == "tools":
    k, kind = int(sys.argv[2]), sys.argv[3]
    truth = {"last_row": dict(R1=False, R2=True, R3=True, R4=False), "null_tail": dict(R1=False, R2=False, R3=True, R4=False)}[kind]
    f = faulty(k, kind)
    def one(t):
        p = subprocess.run([sys.executable, str(HERE / "tools.py"), t, str(f)], capture_output=True, text=True)
        line = [l for l in p.stdout.splitlines() if l.startswith("@@")]
        v = json.loads(line[0][2:])["verdicts"] if line else p.stderr[-200:]
        r = dict(rows=671 * 2 ** k, fault=kind, tool=t, verdicts=json.dumps(v, sort_keys=True), correct=v == truth); print(r, flush=True); return r
    with ThreadPoolExecutor(int(sys.argv[4])) as ex:
        rows = list(ex.map(one, ["original", "dsv_pandas", "dsv_duckdb", "pandas_manual", "pandera", "great_expectations"]))
    f.unlink()
    out = RES / "exp1_fullscan_check.csv"; new = pd.DataFrame(rows)
    if out.exists():
        o = pd.read_csv(out); new = pd.concat([o[~((o.rows == rows[0]["rows"]) & (o.fault == kind))], new])
    new.to_csv(out, index=False)
elif sys.argv[1] in ("gx", "cause"):
    import great_expectations as gx, great_expectations.expectations as E
    import great_expectations.execution_engine.pandas_execution_engine as P
    h, spent, rows = P.hash_pandas_dataframe, [], []
    def timed(df):
        t = time.perf_counter(); r = h(df); spent.append(time.perf_counter() - t); return r
    P.hash_pandas_dataframe = timed
    ctx = gx.get_context(mode="ephemeral")
    b = ctx.data_sources.add_pandas("p").add_dataframe_asset("a").add_batch_definition_whole_dataframe("b")
    s = ctx.suites.add(gx.ExpectationSuite(name="s", expectations=[E.ExpectColumnValuesToBeNull(column=IDC), E.ExpectColumnValuesToNotBeNull(column=AGE, mostly=0.99),
        E.ExpectColumnValuesToBeOfType(column=IDC, type_="str"), E.ExpectColumnValuesToBeBetween(column=AGE, min_value=10), E.ExpectColumnValuesToNotBeNull(column=AGE)]))
    if sys.argv[1] == "cause":                    # ngưỡng 1e9 byte là mặc định của GX: bảng nhỏ hơn thì băm, lớn hơn thì không
        df = pd.read_csv(data(int(sys.argv[2])), nrows=int(sys.argv[3])); mb = df.memory_usage().sum() / 1e6
        for rep in range(3):
            for th in (1e9, 0, 1e12):
                if (th == 1e9) or ((mb < 1e3) == (th == 0)):
                    P.HASH_THRESHOLD = th; spent.clear(); t = time.perf_counter()
                    r = b.get_batch({"dataframe": df}).validate(s, result_format="BOOLEAN_ONLY")
                    rows.append(dict(rows=len(df), frame_MB=round(mb), default_threshold=th == 1e9, hashed=bool(spent), rep=rep, validate_s=round(time.perf_counter() - t, 2), hash_s=round(sum(spent), 2)))
        out = RES / "exp1_gx_cause.csv"; new = pd.DataFrame(rows)
        if out.exists():
            o = pd.read_csv(out); new = pd.concat([o[o.rows != len(df)], new])
        new.to_csv(out, index=False); print(new.to_string()); sys.exit()
    for k in map(int, sys.argv[2].split(",")):
        df = pd.read_csv(data(k)); n = len(df); mb = df.memory_usage().sum() / 1e6
        df.loc[n - 5:n - 1, AGE] = 3.0; df.loc[n - 8:n - 6, AGE] = float("nan")       # 5 giá trị nhỏ và 3 giá trị rỗng ở cuối bảng
        for fmt in ("BOOLEAN_ONLY", "BASIC"):
            spent.clear(); t = time.perf_counter(); r = b.get_batch({"dataframe": df}).validate(s, result_format=fmt); dt = time.perf_counter() - t
            for x in r.results:
                rows.append(dict(rows=n, frame_MB=round(mb), result_format=fmt, expectation=x.expectation_config.type, column=x.expectation_config.kwargs["column"], success=bool(x.success),
                                 element_count=x.result.get("element_count"), unexpected_count=x.result.get("unexpected_count"), raised="'raised_exception': True" in str(x.exception_info),
                                 validate_s=round(dt, 2), hash_calls=len(spent), hash_s=round(sum(spent), 2)))
        del df
    r = pd.DataFrame(rows); r.to_csv(RES / "exp1_gx_check.csv", index=False)
    print(r[r.result_format == "BASIC"].drop(columns=["result_format"]).to_string()); print(r[r.result_format == "BOOLEAN_ONLY"].drop_duplicates("rows")[["rows", "frame_MB", "validate_s", "hash_calls", "hash_s"]])
