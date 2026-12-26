"""Đóng gói src/ thành notebook Kaggle tự chứa."""
import json, sys
from pathlib import Path
src = Path(__file__).parent / "src"
md = lambda s: dict(cell_type="markdown", metadata={}, source=s.splitlines(True))
code = lambda s: dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s.splitlines(True))
cells = [md("""# DSV+: mở rộng và so sánh cho *Operationalizing and Automating Data Validation in Data Spaces* (DSE 2025)
Notebook này tách riêng với notebook tái hiện. Nó đo bốn thực nghiệm mở rộng và phần GPU:

| Thực nghiệm | Câu hỏi | Script |
|---|---|---|
| TN1 | Cùng 4 luật, công cụ nào nhanh và tốn ít bộ nhớ? | `exp1_scale.py` |
| TN2 | Kết luận có đúng khi đổi toán tử và khi dữ liệu có lỗi? | `exp2_correctness.py` |
| TN3 | Planner nhanh hơn bao nhiêu, nhờ tối ưu nào, kế hoạch có giữ nguyên? | `exp3_planner.py`, `exp3_equiv.py` |
| TN4 | Nhiều chính sách, dữ liệu thêm dần, dữ liệu ở nhiều bên | `exp4_fusion.py` |
| GPU | Cùng bộ kiểm tra gộp trên cuDF | `exp1_scale.py` với `dsv_cudf` |

**Cách chạy trên Kaggle:** Settings → *Internet: On*, *Accelerator: GPU T4 x2* → *Save & Run All*. Kết quả: `/kaggle/working/ext/results`, hình: `/kaggle/working/ext/figures`, gói tải về: `extension_results.zip`.

Lập kế hoạch (rdflib, SPARQL), pySHACL, Pandera và Great Expectations chạy trên CPU. Chỉ phần quét dữ liệu của DSV+ có bản GPU."""),
 code("""import os
BASE = "/kaggle/working" if os.path.isdir("/kaggle/working") else os.getcwd()
WORK = "/kaggle/tmp/ext" if os.path.isdir("/kaggle") else f"{BASE}/ext_work"
SRC = f"{BASE}/ext/src"
os.makedirs(SRC, exist_ok=True); os.makedirs(WORK, exist_ok=True); os.chdir(SRC)
os.environ.update(EXT_OUT=f"{BASE}/ext", EXT_WORK=WORK, PY=f"{WORK}/env/bin/python", MPLBACKEND="Agg", PYTHONUNBUFFERED="1")
QUICK = os.environ.get("EXT_QUICK") == "1"      # chỉ dùng để thử notebook, số liệu không dùng cho báo cáo
!mkdir -p $EXT_OUT/results/runs; nproc; free -g | head -2; nvidia-smi -L""")]
for f in ["common.py", "dsvplus.py", "tools.py", "exp1_scale.py", "run_exp1.sh", "exp2_correctness.py", "exp3_planner.py", "exp3_equiv.py", "run_exp3.sh", "exp4_fusion.py", "report.py"]:
    cells.append(code(f"%%writefile {f}\n" + (src / f).read_text()))
cells += [
 md("## 0. Môi trường\nPython 3.11, đúng phiên bản thư viện trong `requirements.txt` của tác giả, thêm DuckDB, Pandera, Great Expectations."),
 code("""%%bash
set -e
pip install -q uv
[ -d $EXT_WORK/env ] || uv venv -q --python 3.11 $EXT_WORK/env
uv pip install -q --python $PY rdflib==7.0.0 owlrl==6.0.2 pyshacl==0.25.0 pyparsing==3.1.4 pandas==2.2.2 numpy==2.1.0 scipy==1.14.1 matplotlib==3.9.2 Jinja2==3.1.4 autopep8==2.3.1 psutil==6.0.0 pydicom==2.4.4 duckdb==2.0.1 pandera==0.37.1 great_expectations==1.25.0
$PY -c "import common; common.repo(); common.repo(True); print(common.env_info())"
"""),
 md("## TN2. Độ đúng\n2A: 6 toán tử ODRL, 2 cách viết, ca đạt và ca vi phạm. 2B: tiêm lỗi vào dữ liệu, 7 công cụ. 2C: trạng thái cộng dồn. 2D: 8 chính sách cấm cùng lúc."),
 code("""%%bash
for x in a b c d; do $PY exp2_correctness.py $x 2>&1 | grep -v -i warn; done"""),
 md("## TN3. Planner\nLưới của Hình 14c (n data product, n//10 chính sách mỗi product), planner hiện tại, planner tháng 11/2024 và DSV+; bỏ từng tối ưu; kiểm tra kế hoạch tương đương.\n\n**Không so số giây ở mục này với bài báo.** Tối đa 3 cấu hình chạy song song, mỗi tiến trình một lõi, và cả ba planner dùng `dp1.json` hiện tại (3 ánh xạ, bản tháng 11/2024 có 2). Chỉ so tỉ lệ giữa các planner trong cùng lần chạy."),
 code("""if QUICK:
    os.environ["LINES_"] = "own 10 head,nov2024,DSV+ 1 own_10.csv\\nown 20 head,nov2024,DSV+ 1 own_20.csv\\nown 20 DSV+,-inplace,-dispatch,-prepared,-memo,-batch 1 abl_own_20.csv\\nshared 20 head,DSV+ 1 shared_20.csv"
os.environ["J"] = str(max(1, min(3, os.cpu_count() - 1)))
!$PY exp3_equiv.py
!bash run_exp3.sh; ls $EXT_OUT/results/runs"""),
 md("## TN4. Gộp nhiều chính sách, dữ liệu thêm dần, nhiều bên"),
 code("""os.environ.update(dict(K="5", KB="7", R="1") if QUICK else dict(K="11", KB="13", R="3"))
!$PY exp4_fusion.py a $K $R
!$PY exp4_fusion.py b $KB $R
!$PY exp4_fusion.py c $K 1"""),
 md("## TN1. Thời gian và bộ nhớ theo số dòng\nMỗi lần đo là một tiến trình riêng, chạy tuần tự. Luật R1 đến R4 giống nhau ở mọi công cụ, trừ `shacl_paper` là shape gốc (không kiểm tra dòng nào)."),
 code("""if QUICK:
    !$PY exp1_scale.py 1 exp1_quick.csv original:0,3 dsv_pandas:0,3 dsv_duckdb:0,3 dsv_duckdb1:0,3 pandas_manual:0,3 pandera:0,3 great_expectations:0,3 shacl_paper:0 shacl_fair_rdfs:0 shacl_fair:0,3
else:
    !bash run_exp1.sh 15"""),
 md("## GPU. Bộ kiểm tra gộp trên cuDF\nMôi trường RAPIDS có sẵn của Kaggle; chạy lại DSV+ pandas, DuckDB và mã gốc trong cùng môi trường để so."),
 code("""%%bash
if nvidia-smi -L >/dev/null 2>&1 && python -c "import cudf" 2>/dev/null; then
  [ -d $EXT_WORK/gpu ] || uv venv -q --system-site-packages --python $(which python) $EXT_WORK/gpu
  uv pip install -q --python $EXT_WORK/gpu/bin/python rdflib==7.0.0 owlrl==6.0.2 pyshacl==0.25.0 autopep8 pydicom duckdb==2.0.1
  $EXT_WORK/gpu/bin/python exp1_scale.py 3 gpu_scale.csv dsv_cudf:6,9,11,13,15 dsv_pandas:6,9,11,13,15 dsv_duckdb:6,9,11,13,15 original:6,9,11,13,15
else echo "Không có GPU hoặc cuDF: bỏ qua mục này"; fi"""),
 md("## Tổng hợp"),
 code("""!$PY report.py && cat $EXT_OUT/results/summary.json
from IPython.display import Image, display
import glob
for f in sorted(glob.glob(f"{BASE}/ext/figures/*.png")): display(Image(f, width=900))
!cd {BASE} && zip -qr extension_results.zip ext/results ext/figures && ls -la extension_results.zip""")]
nb = dict(cells=cells, nbformat=4, nbformat_minor=5, metadata=dict(kernelspec=dict(name="python3", display_name="Python 3", language="python"),
          language_info=dict(name="python"), kaggle=dict(accelerator="gpu", isInternetEnabled=True, isGpuEnabled=True)))
for i, c in enumerate(cells): c["id"] = f"c{i:02d}"
(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "extension_kaggle.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1))
