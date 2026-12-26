"""TN13. Bốn luật của TN1 trên dữ liệu thật không nhân bản: COVID-19 Mexico 2021, 8.830.345 bệnh nhân, 40 cột.
Chỉ đổi tên hai cột (ID_REGISTRO -> ID, EDAD -> Age_at_scan_years) để mã gốc của bài báo chạy nguyên vẹn. Mỗi lần đo là một tiến trình riêng.
dùng: exp13_real.py [số lần] ; cần covid2021.csv do exp12_robust.py tải về"""
import subprocess, sys
import pandas as pd
from common import *
src, dst, rows = WORK / "covid2021.csv", WORK / "covid2021_ten_cot.csv", []
if not dst.exists():
    with open(src, "rb") as a, open(dst, "wb") as b: b.write(a.readline().replace(b'"ID_REGISTRO"', b'"ID"').replace(b'"EDAD"', b'"Age_at_scan_years"')); shutil.copyfileobj(a, b, 1 << 24)
for rep in range(int(sys.argv[1]) if len(sys.argv) > 1 else 3):
    for tool in ("original", "pandera", "great_expectations", "pandas_manual", "dsv_pandas", "dsv_duckdb1", "dsv_duckdb"):
        with open(dst, "rb") as h:
            while h.read(1 << 24): pass
        r = dict(tool=tool, rep=rep, ok=False); p = subprocess.run([sys.executable, str(HERE / "tools.py"), tool, str(dst)], capture_output=True, text=True, timeout=1800); l = [l for l in p.stdout.splitlines() if l.startswith("@@")]
        if l: r.update(json.loads(l[0][2:]), ok=True)
        else: r["error"] = f"exit {p.returncode}: " + p.stderr.strip()[-150:]
        rows.append(r); print(tool, rep, r.get("run_s"), r.get("rss_peak_MB"), r.get("verdicts"), r.get("error", ""), flush=True); pd.DataFrame(rows).to_csv(RES / "exp13_real.csv", index=False)
