"""TN10. Ảnh DICOM: chính sách ẩn danh p1 của bài báo trên tệp 0002.DCM, mã gốc và DSV+ với bốn cách ẩn danh; rồi một thư mục nhiều tệp."""
import time
import duckdb, pandas as pd, pydicom
import dsvx as x
from common import *
from dsvplus import AB, FastPlanner

src = repo() / "DataProductLayer/DataProduct2/Data/0002.DCM"; code = "getattr(data, attr,None) == None"        # nguyên văn ab:Imp6 trong code_metadata.json
assert code in (repo() / "Connector/ValidationFramework/translator/code_metadata.json").read_text()
_, _, sdm = load_original(); P = FastPlanner(sdm, repo() / "Connector/ValidationFramework/planner/rules"); (u, pc), = P.plan([AB["0002DCM"]]); s = x.to_spec(u, pc); print(s); attr = s["attr"]
con, plan, rows = duckdb.connect(), x.JointPlan([s]), []
def ours(paths): con.register("t", x.dicom_table(paths, [s])); return plan.verdicts(plan.run("t", con))[s["id"]]
print("giá trị gốc rỗng?", not getattr(pydicom.dcmread(src), attr, None))
for name, v, truth in (("có mã bệnh nhân", "UPENN-GBM-00002", False), ("xoá giá trị, giữ thẻ (độ dài 0)", "", True), ("xoá hẳn thẻ", None, True)):
    d = pydicom.dcmread(src)
    if v is None: delattr(d, attr) if attr in d else None
    else: setattr(d, attr, v)
    f = WORK / "t.dcm"; d.save_as(f); rows.append(dict(case=name, truth=truth, original=bool(eval(code, dict(data=pydicom.dcmread(f), attr=attr))), dsv=ours([f])))
r = pd.DataFrame(rows); r.to_csv(RES / "exp10_dicom.csv", index=False); print(r.to_string())
D = WORK / "dcm"; D.mkdir(exist_ok=True); b = src.read_bytes(); fs = []
for i in range(2000): f = D / f"{i}.dcm"; f.write_bytes(b); fs.append(f)
rows = []
for rep in range(3):
    t = time.perf_counter(); a = [eval(code, dict(data=pydicom.dcmread(f), attr=attr)) for f in fs]; t1 = time.perf_counter() - t
    t = time.perf_counter(); v = ours(fs); rows.append(dict(rep=rep, files=len(fs), original_s=t1, dsv_s=time.perf_counter() - t))
r = pd.DataFrame(rows); r.to_csv(RES / "exp10_time.csv", index=False); print(r.to_string())
