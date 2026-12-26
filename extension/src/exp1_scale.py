"""TN1. Thời gian (đọc CSV + kiểm tra 4 luật R1-R4) và RSS đỉnh; mỗi lần đo là một tiến trình riêng, chạy tuần tự.
dùng: exp1_scale.py <số lần> <tệp kết quả> <công cụ:k1,k2,...> ..."""
import subprocess, sys, time
import pandas as pd
from common import *
reps, out, rows = int(sys.argv[1]), sys.argv[2], []
LIMIT = int(os.environ.get("EXT_TIMEOUT", 900))
for arg in sys.argv[3:]:
    tool, ks = arg.split(":")
    for k in map(int, ks.split(",")):
        f = data(k)
        with open(f, "rb") as h:                      # làm nóng bộ đệm tệp để công cụ chạy trước không bị thiệt
            while h.read(1 << 24): pass
        for rep in range(reps):
            r = dict(tool=tool, k=k, rows=671 * 2 ** k, rep=rep, ok=False)
            try:
                p = subprocess.run([sys.executable, str(HERE / "tools.py"), tool, str(f)], capture_output=True, text=True, timeout=LIMIT)
                line = [l for l in p.stdout.splitlines() if l.startswith("@@")]
                if line: r.update(json.loads(line[0][2:]), ok=True)
                else: r["error"] = f"exit {p.returncode}: " + p.stderr.strip()[-150:]
            except subprocess.TimeoutExpired:
                r["error"] = f"quá {LIMIT} s"
            rows.append(r); print(tool, k, rep, r.get("run_s"), r.get("rss_peak_MB"), r.get("error", ""), flush=True)
            pd.DataFrame(rows).to_csv(RES / "runs" / out, index=False)
            if not r["ok"]: break
        if not r["ok"]: break
json.dump(env_info(), open(RES / f"machine_{Path(out).stem}.json", "w"), indent=1)
