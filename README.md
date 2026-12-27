# Tái hiện và mở rộng: Data Validation in Data Spaces (DSE 2025)

Repo này chạy lại toàn bộ thực nghiệm của bài báo Hmimou et al., [*Operationalizing and Automating Data Validation in Data Spaces*](https://link.springer.com/article/10.1007/s41019-025-00317-7) (Data Science and Engineering, 2025), rồi đo một phần mở rộng tên là DSV+. Đây là bài làm độc lập, không phải repo của tác giả. Mã của tác giả nằm ở [HealthMesh/Fdatavalidation](https://github.com/HealthMesh/Fdatavalidation).

## Kết quả tái hiện
Mọi số là số đo thật, không chỉnh cho khớp. Cột "container" là trung vị 3 lần chạy với bản Python dựng lại giống của tác giả.

| Phép đo | Bài báo | Container | Kaggle |
|---|---|---|---|
| Hình 14b, RDFValidator, 343.552 dòng | 793,9 s | 534,4 s | 731,3 s |
| Hình 14b, framework (UDF), 343.552 dòng | 0,446 s | 0,372 s | 0,684 s |
| Hình 14b, framework (UDF), 21.987.328 dòng | 27,58 s | 23,5 s | 44,3 s |
| Hình 14c, 30 / 60 / 90 data product | 30,7 / 129,5 / 307,8 s | 20,9 / 94,6 / 203,4 s | 36,4 / 155,2 / 361,1 s |
| Hình 14c, số phép toán khớp | | | 100/100 điểm |
| Cỡ dữ liệu mà RDFValidator và framework hỏng | 687.104 và 43.974.656 dòng | trùng | |
| Framework nhanh hơn RDFValidator, 343.552 dòng | 1.782 lần | 1.436 lần | 1.069 lần |
| Hình 14a, planner mỗi policy | 526 đến 616 ms | 271 đến 316 ms | 537 đến 642 ms |
| **Hình 13a, P2 trên DP1** | **false** | **true (không khớp)** | **true (không khớp)** |

Kết luận và xu hướng khớp với bài báo, trừ Hình 13a. Số giây khác nhau, và chỉ giải thích được một phần: một phần do bản Python (đã kiểm chứng), phần còn lại hợp với việc khác máy nhưng không thử trực tiếp được. Khi đo xen kẽ mọi phần trong cùng một buổi, sáu tỉ lệ giữa các phần bằng 0,84 đến 1,17 lần bài báo; riêng tỉ lệ 1.782 lần thì đổi theo máy: từ 1.004 đến 1.688 lần. Giá trị false ở Hình 13a sinh ra được từ một bản mã cũ của tác giả (21/11/2024) có hàm đếm sai, khi dữ liệu bị nhân bản tới 10.736 dòng. Bảng đầy đủ các chỗ lệch, nguyên nhân và mức chắc chắn nằm trong [reproduction/README.md](reproduction/README.md).

Phần mở rộng và các giới hạn của nó nằm trong [extension/README.md](extension/README.md).

## Chạy
Cần Linux, `git` và [`uv`](https://docs.astral.sh/uv/). Muốn chạy đủ cỡ thì cần khoảng 16 GB RAM.

```bash
./setup.sh     # clone mã tác giả ở commit 9b88655 vào work/ và dựng các môi trường Python
./check.sh     # chạy thử nhanh từng phần với cỡ nhỏ; kết quả ghi vào work/check, không phải số đo
```

Chạy đầy đủ dễ nhất là trên Kaggle: mở [reproduction_kaggle.ipynb](reproduction/reproduction_kaggle.ipynb) hoặc [extension_kaggle.ipynb](extension/extension_kaggle.ipynb), bật Internet, chọn GPU T4 x2, rồi **Save & Run All**. Khi đo thời gian, chỉ chạy một tiến trình mỗi lúc.

| Hình, bảng | Script trong `reproduction/scripts/` |
|---|---|
| Hình 12, Hình 13, Bảng 2 | `e1_workflow.py`, `e1b_fig13_paper.py` |
| Hình 13a: dò lịch sử mã, và dò điều kiện cho ra false | `e7_*`, `e14_fig13a_conditions.py` |
| Hình 14a | `e2_policy_times.py` |
| Hình 14b | `e3_framework_vs_rdf.py`; script gốc của tác giả: `e8_authors_scripts.sh`, `e12_authors_python.sh` |
| Hình 14c | `e4_ecosystem.py` |
| Tìm nguyên nhân lệch số giây | `e10_cause_probe.py`, `e11_build_python.sh`, `e13_cause_table.py`, `e15_one_machine_factor.py` |
| Số chính xác của Hình 14a, và các phiên bản mã | `e16_digitize_fig14a.py`, `e17_policy_times_versions.py` |
| Đo xen kẽ trong cùng một buổi | `e18_interleaved.sh`, `e19_ratios_between_workloads.py`, `e20_headline_interleaved.sh` |
| Đo trên máy GitHub và laptop, so từng cỡ với bài báo | `e21_other_machine.py`, `e26_compare_machines.py`, `.github/workflows/other-machines.yml` |
| P5 và P3 trả lời được gì | `e22_p5_semantics.py`, `e23_p3_types.py` |
| Nguồn của giá trị false ở Hình 13a | `e24_old_framework_version.py`, `e25_fig13a_false.sh` |
| Bổ sung, không có trong bài báo: GPU | `e5_gpu.py` |

Các script `.sh` dùng thư mục `work/`, đổi được bằng biến `REPRO_BASE`. `e8`, `e12` và `e17` cần chạy `e7_prepare_history.sh` trước. `e12`, `e18` và `e20` còn cần bản Python dựng bằng `e11_build_python.sh`, với mã nguồn CPython 3.11.9 giải nén sẵn vào `work/fpy/cpython-3.11.9`, và hai môi trường `flatpak`, `flatpakml` tạo từ bản Python đó. `setup.sh` không tự làm bước này.

## Cấu trúc
- `reproduction/`: script, notebook, số liệu thô (`results/`) và kết quả các lần chạy Kaggle (`kaggle/`).
- `extension/`: mã DSV+ (`src/`), notebook, số liệu và hình.
- `requirements/`: phiên bản thư viện của từng môi trường.

## Nguồn và giấy phép
Xem [NOTICE.md](NOTICE.md).
