# Mở rộng và so sánh: DSV+ cho Hmimou et al., *Operationalizing and Automating Data Validation in Data Spaces* (DSE 2025)

Phần này tách riêng với `reproduction/`. Mã gốc: github.com/HealthMesh/Fdatavalidation, commit `9b88655`. Mọi con số dưới đây là số đo được, không ngoại suy. Số đo đến từ hai máy, gọi là **máy X** và **máy K** (mục 3). Nếu không ghi gì thêm thì là máy X; số của máy K nằm riêng ở TN5.

Bản này kiểm lại các kết luận mạnh nhất của bản trước, thêm bảy mệnh đề có chứng minh (mục 5.7), mỗi mệnh đề ứng với một phép đo (TN11 đến TN13).

**Đã sửa so với bản trước:**
1. *"Sai 9,3% so với 32,2%" không phải kết luận chung.* Phần lớn khoảng cách do cách chia ngân sách trong mã của bài B, và nó chỉ có trên dữ liệu nhỏ. Trên 8.830.345 hồ sơ ở 32 bang, với 5 chính sách có khoảng cách tới ngưỡng, khi cả hai bên cùng bỏ các ô nhỏ hơn mức nhiễu thì đều sai khoảng 0,1% (TN12).
2. *Bản trước của DSV+ có lỗi thiết kế.* Nhiễu tạo ra "nhóm ma" ở những ô không có ai. Trên dữ liệu Mexico nó báo sai k-ẩn danh (tuổi, giới) trong 97% số lần. k-ẩn danh nay thuộc loại phải gộp chính xác, các chỉ số tỉ lệ thì bỏ ô nhỏ hơn mức nhiễu.
3. *Bảo đảm riêng tư của bản trước chỉ đúng khi mọi bên có mặt và không ai thông đồng.* Thiếu 1 trong 4 bệnh viện thì ε = 0,2 thật ra là 0,395. Đã sửa (mệnh đề M4, TN11).
4. *Hai chính sách viết ngược: đứng vững*, và có thêm bằng chứng từ lịch sử mã của tác giả (TN7b).

**Đã sửa sau vòng soát độc lập (29/12/2026):**
1. *Lỗi mã:* hai chính sách nhiều cột trên cùng một tập cột (A → B cùng với B → A, hoặc k-ẩn danh trên A, B cùng với A → B) đè lên nhau, và chính sách bị đè có thể đạt sai. Đã sửa, và mã nay báo lỗi nếu một biểu đồ không đếm đủ số dòng. Không thí nghiệm nào ở đây dùng bộ chính sách trùng tập cột; chạy lại TN8, TN9a, TN9c, TN9d, TN10, TN11 và TN12 cho đúng các tỉ lệ và kết luận cũ (12f chạy với hạt giống khác, vẫn 0 kết luận sai). TN9b chỉ đo tốc độ nên không chạy lại.
2. *Lỗi mã:* khi thiếu bên, luật dùng toán tử "khác" (`neq`) có thể bị kết luận đạt quá sớm. Đã sửa; không thí nghiệm nào ở đây dùng toán tử đó.
3. *Lời phát biểu* của M5, M6 và M7 đã được viết lại cho chặt hơn. Kiểm thử cho hai lỗi trên: `src/test_ext.py`.
4. *Vòng soát thứ hai, cùng ngày, không đổi số đo nào:* (a) nhiễu `√2/ε` và lợi thế √P chỉ đúng khi số bên góp nhiễu bằng đúng h; đặt h = P/2 để chịu được bên vắng thì nhiễu lớn hơn √2 lần và lợi thế còn khoảng √(P/2) (5.6, M4, M5, TN12d). (b) 262/262 là đúng tổng của **các bên đã gửi**, không phải của mọi bên. (c) Dòng dữ liệu Mexico là hồ sơ, không chắc mỗi hồ sơ là một người riêng. (d) Trên dữ liệu Mexico hai cách chỉ gần 0 khi cùng bỏ ô nhỏ.

**Phạm vi đóng góp.** DSV+ nối chính sách ODRL với các kỹ thuật đếm, gộp an toàn và nhiễu đã biết [1, 2, 10, 11]. Chúng tôi không nhận các công thức nền ở mục 5 là mới; phần của chúng tôi là đường nối từ chính sách tới chúng, cài đặt, và phép đo.

## 1. Kết quả chính
| Câu hỏi | Kết quả đo |
|---|---|
| Planner có nhanh hơn được không? | 1.620 toán tử, mỗi lúc một tiến trình: 512 s (repo hiện nay), 270 s (bản tháng 11/2024), **2,6 s** (DSV+). Không so số giây này với bài báo (xem TN3). Kế hoạch trùng với planner gốc ở 32/32 phép so trên hai bộ chính sách nhỏ hơn (7 và 23 kế hoạch, không so ở cỡ 1.620), trừ một lỗi luật được sửa (TN2D). |
| Vì sao planner gốc chậm? | 60% đến 90% thời gian là phân tích cú pháp SPARQL lặp lại, không phải khớp mẫu đồ thị như bài báo giải thích. |
| So với công cụ khác, cùng 4 luật, 21.987.328 dòng | Mã gốc 129,7 s; Pandera 94,6 s; Great Expectations 37,8 s; pandas viết tay 29,2 s; **DSV+ pandas 15,8 s; DSV+ DuckDB 3,1 s** (4 luồng) hoặc 9,8 s (1 luồng). Nhanh hơn mã gốc 41,8 lần khi chỉ tính đọc và kiểm tra, 29,9 lần khi tính cả khởi động và lập kế hoạch. |
| Dùng GPU thì sao? (máy K, một GPU T4, 21.987.328 dòng) | **DSV+ cuDF 0,85 s**, so với DSV+ DuckDB 6,72 s, DSV+ pandas 21,37 s, mã gốc 152,87 s trên cùng máy. Tính cả khởi động thì 3,4 s, và GPU chỉ có lợi từ khoảng 5,5 triệu dòng. |
| Kết quả có lặp lại trên máy khác không? | Có. Trên Kaggle, thứ tự các công cụ giữ nguyên và mọi kết quả về độ đúng trùng khớp (TN5). |
| Bộ nhớ đỉnh ở cỡ đó | Bốn công cụ đọc cả bảng: 7,8 đến 10,1 GiB. DSV+: 0,2 đến 0,5 GiB. |
| SHACL được viết đúng thì sao? | Ở 343.552 dòng: pySHACL 167,7 s, Jena 12,8 s, TopBraid 11,4 s, mã gốc 2,2 s. **SHACL vẫn chậm hơn, nhưng khoảng 5 đến 6 lần; phần lớn khoảng cách mà bài báo đo là do bộ máy pySHACL** (TN6). |
| Kết luận có đúng không? | 48 ca toán tử ODRL: mã gốc đúng 8, DSV+ đúng 48. Tám chính sách cấm cùng lúc: mã gốc kiểm tra sai ràng buộc cả 8. |
| 32 chính sách trên một data product | Mã gốc 66,5 s; DSV+ pandas 1,3 s; DSV+ DuckDB 0,24 s. |
| Thêm 1% dữ liệu vào 5,5 triệu dòng | Quét lại: 71 đến 77 s (mã gốc), khoảng 5 s (DSV+). Cộng dồn trạng thái: khoảng **0,05 s**. |
| Chính sách của bài báo có đúng nghĩa không? | 0/6 tệp hợp chuẩn ODRL 2.2 hiện hành; DSV+ viết lại thì 6/6, kế hoạch không đổi. Hai chính sách **viết ngược**: p1v2 cho đạt 20/20 khi bảng lộ hẳn cột tuổi, p4 báo trượt mô hình có tỉ lệ dự đoán dương bằng nhau giữa hai nhóm (TN7). |
| Kiểm tra chung nhiều nơi mà không gom dữ liệu? | Lấy VÀ của từng nơi cho kết luận khác ở 2/10 chính sách (4 bệnh viện) và 3/10 (32 bang). Đủ mọi nơi thì gộp an toàn cho đúng kết luận của hợp. Có nơi mất kết nối thì cho đúng tổng của các nơi đã gửi (262/262 lần đủ ngưỡng, TN11); muốn nói về cả hợp phải biết chặn trên của phần thiếu, và có thể phải trả lời "chưa đủ căn cứ" (M7, TN12f). |
| Khi cần riêng tư vi phân thì hơn bài B bao nhiêu? | Tuỳ cỡ dữ liệu và loại chính sách. Với 5 chính sách có khoảng cách tới ngưỡng, UCI (920 bệnh nhân), ε = 1, so cùng cấu hình: cùng giữ ô nhỏ thì DSV+ sai 2,5%, bài B 10,7% (cấu hình có lợi nhất cho họ); cùng bỏ ô nhỏ thì 2,0% so với 12,2%. Trên 8,8 triệu hồ sơ: cùng bỏ ô nhỏ thì cả hai gần 0; cùng giữ ô nhỏ thì cả hai sai 7,8% đến 9,4% (ε = 0,5 đến 2) và không hơn kém rõ. Với 5 chính sách mà một dòng có thể lật kết luận trong trường hợp xấu nhất, nhiễu DP không đáng tin (UCI, ε = 1: trung bình sai từ 21% trở lên), nên DSV+ gộp chính xác, và **kết luận công bố khi đó không có bảo đảm riêng tư vi phân**. Lý thuyết: khoảng cách cần có tới ngưỡng nhỏ hơn khoảng √P lần khi mọi bên góp nhiễu trung thực (h = P), khoảng √(P/2) lần khi chịu được một nửa số bên vắng (TN12). |
| Dữ liệu thật, không nhân bản, 8.830.345 dòng, 40 cột | Mã gốc 86,1 s và 12,9 GiB; DSV+ DuckDB **2,3 s** và 0,5 GiB: 37,5 lần, hoặc 23,0 lần khi tính cả khởi động và lập kế hoạch (TN13). |
| Thêm chính sách công bằng, k-ẩn danh, suy luận thuộc tính? | Thêm một luật SPARQL được 6 chỉ số, khớp thư viện độc lập 1.800/1.800. 9 chính sách trên 21.987.328 dòng: 9,8 s, pandas 46,9 s (TN9). |

## 2. Bảng nối: từ mục tiêu của bài báo đến bằng chứng
Mỗi cải tiến bắt đầu từ một mục tiêu mà bài báo tự đặt ra và một khoảng trống đo được trong mã của họ.

| Mục tiêu của bài báo | Khoảng trống | Nghiên cứu liên quan | Cải tiến trong DSV+ | Bằng chứng |
|---|---|---|---|---|
| Tự động hoá từ chính sách đến mã kiểm tra | Planner mất 512 s cho 1.620 toán tử; mỗi chính sách đọc lại dữ liệu một lần | Deequ [1, 2]: trạng thái khả hợp | Planner tuyến tính, bộ kiểm tra gộp một lần quét | TN3: 2,6 s. TN4: 32 chính sách 0,24 s so với 66,5 s |
| Chính sách có nghĩa rõ ràng, máy hiểu được | ODRL thiếu ngữ nghĩa hình thức; toán tử so sánh bị bỏ qua; p1v2 và p4 viết ngược; 0/6 tệp hợp chuẩn theo công cụ mới nhất | **Bài A [8]** | Ngữ nghĩa phép hội, đại số khoảng, chiều tốt của chỉ số, thử mã bằng bảng đối cực, xuất ODRL 2.2 | TN2: 48/48 toán tử so với 8/48. TN7: 6/6 hợp chuẩn, 4 lỗi nghĩa, 3.000/3.000 luật ngẫu nhiên |
| Bao quát nhiều chiều: chất lượng, riêng tư, công bằng | Mỗi chỉ số nhiều cột phải viết mã riêng; p1v2 phải huấn luyện mô hình nên không ổn định | Bài B [9] có 9 phép kiểm, đều viết tay | Một luật planner mới, một trạng thái chung cho 6 chỉ số | TN9: 1.800/1.800 khớp thư viện độc lập |
| Liên bang, giữ chủ quyền dữ liệu | Mỗi data product được kiểm tra riêng tại nơi giữ nó; không có kết luận chung cho dữ liệu trải trên nhiều nơi | **Bài B [9]**, cộng an toàn [10], nhiễu chia phần [11] | Gộp an toàn chính xác chịu được bên mất kết nối; một nhiễu DP chung; chọn cách công bố theo loại chính sách; kết luận ba giá trị khi thiếu bên | TN8, TN11, TN12; mệnh đề M1 đến M7 |
| Dữ liệu đa dạng, không đổi sang RDF | DICOM ẩn danh bằng giá trị rỗng bị báo là chưa ẩn danh | [13] | Phần đầu DICOM đọc thành bảng, dùng chung bộ kiểm tra | TN10: 3/3 đúng so với 2/3 |
| Quy mô lớn, nhanh hơn SHACL | Baseline SHACL kiểm tra 0 dòng và dùng bộ máy chậm nhất | Jena, TopBraid, rudof | So với 4 bộ máy SHACL và 5 công cụ bảng; chạy trên GPU | TN1, TN5, TN6, TN13 |
| Minh bạch, truy vết | Đã lưu kế hoạch và mã, nhưng kết luận chỉ là true/false, không có số đo hay dòng vi phạm | | Ghi vào nút Report sẵn có, hỏi lại bằng SPARQL; khung nhìn tuân thủ | TN9c, TN9d |

**Còn để ngỏ:** chính sách trong ngôn ngữ tự nhiên, dữ liệu dòng thật sự (mới có cộng dồn theo lô), suy luận thành viên bằng mô hình (p1v2) trong kịch bản liên bang.

## 3. Điều kiện đo
- **Máy X** (máy đo chính): Intel Xeon 2.10 GHz, 4 lõi, 15,7 GiB RAM, chỉ CPU. Bài báo dùng i5-8350U, 16 GB RAM, nên chỉ so tỉ lệ giữa các cách làm trên cùng máy, không so số giây với bài báo.
- **Thư viện:** Python 3.11.18, rdflib 7.0.0, pyshacl 0.25.0, pandas 2.2.2, numpy 2.1.0 (đúng `requirements.txt` của tác giả); thêm DuckDB 2.0.1, Pandera 0.37.1, Great Expectations 1.25.0.
- **Máy K** (Kaggle): Intel Xeon 2.00 GHz, 4 vCPU, 31,3 GiB RAM, 2 GPU Tesla T4 (cuDF chỉ dùng một). Phần CPU dùng đúng các phiên bản trên. Phần GPU phải dùng môi trường RAPIDS có sẵn của Kaggle: Python 3.13.16, pandas 2.3.3, numpy 2.1.3; vì vậy mã gốc và DSV+ được đo lại trong chính môi trường đó để so với cuDF.
- **TN6 đến TN13** chỉ chạy trên máy X. Công cụ thêm: Apache Jena 6.4.0, TopBraid SHACL 1.5.0, rudof (pyrudof 0.3.50), Data Contract CLI 1.3.1 (DuckDB 1.5.6), Deequ 2.0.21 (PySpark 3.5.4), odrl-validator 0.1.0, 0.2.0 và bản GitHub `985389c`, fairlearn 0.16.0, pycanon 1.3.7, scikit-learn 1.10.0.
- **Không so số giây giữa hai máy**, và không trộn bảng CPU với bảng GPU của máy K.
- Cấu hình ghi trong `results/machine_*.json` (máy X) và `kaggle/results/machine_*.json` (máy K); TN3 và TN4 chạy trên cùng máy và môi trường.
- **Dữ liệu:** CSV UPENN-GBM 671 dòng trong repo, nhân đôi như bài báo thành 671·2^k dòng.
- **Dữ liệu thứ hai (TN8, TN9d):** UCI Heart Disease, 920 bệnh nhân, 4 bệnh viện, không nhân bản. Dùng bản CSV gộp đăng lại trên GitHub (mã băm ghi trong `exp8_federated.py`); một dòng của Hungary bị gắn nhầm Cleveland đã sửa lại, khớp số bệnh nhân mà UCI công bố.
- **Dữ liệu thứ ba (TN12, TN13):** hồ sơ COVID-19 của Bộ Y tế Mexico, năm 2021, cập nhật 2022-08-09: 8.830.345 dòng, mỗi dòng một mã hồ sơ riêng (`ID_REGISTRO`; dữ liệu không cho biết hai hồ sơ có phải của cùng một người), 40 cột, 32 bang (bang của cơ sở y tế). Dùng bản đăng lại trên Hugging Face [14] (commit và mã băm ghi trong `exp12_robust.py`); chưa đối chiếu được với tệp gốc của Bộ Y tế. Nghĩa của các mã theo hướng dẫn [15]: 97 không áp dụng, 98 không rõ, 99 không khai; mã 98 và 99 được coi là thiếu.
- **Mã gốc dùng để so** là bản chỉ sửa một lỗi: hai đoạn mã trùng `@id` `ab:Imp4Code` (không sửa thì p5 hỏng ngẫu nhiên). Trong TN3, planner gốc không sửa gì.

| Thực nghiệm | Tệp kết quả | Số lần đo | Cách chạy |
|---|---|---|---|
| TN1 | `exp1_summary.csv`, `exp1_failures.csv`, `runs/exp1_*.csv` | 3, lấy trung vị | mỗi lần một tiến trình riêng, tuần tự |
| TN2 | `exp2a_operators.csv`, `exp2b_faults.csv`, `exp2c_monoid.csv`, `exp2d_multi_denial.csv` | 48 ca; 100 ca mỗi công cụ; 200 lần chia; 8 chính sách | không đo thời gian |
| TN3 | `exp3_scale_summary.csv`, `exp3_ablation_summary.csv`, `exp3_equivalence.csv`, `runs/own_*`, `runs/shared_*`, `runs/abl_*` | 3; riêng 1.620 toán tử đo 1 lần; kịch bản dùng chung ở 720 toán tử đo 2 lần với planner gốc | **3 tiến trình song song**, mỗi tiến trình một lõi: chỉ so tỉ lệ giữa các planner, không so số giây với bài báo. Riêng `runs/seq_own_90.csv` chạy một mình |
| TN4 | `exp4a_policies.csv`, `exp4b_incremental.csv`, `exp4c_federated.csv` | 3, lấy trung vị (4c: 1, không đo thời gian) | tuần tự |
| TN5 | `kaggle/results/` (cùng tên tệp như trên; GPU: `exp5_gpu_summary.csv`, `runs/gpu_scale.csv`) | như TN1 đến TN4; GPU: 3, lấy trung vị | cùng mã nguồn với máy X; GPU chạy tuần tự, mỗi lần một tiến trình |
| TN6 | `exp6_summary.csv`, `exp6_faults.csv`, `runs/exp6_*.csv` | 3, lấy trung vị (Jena ở 5,5 triệu dòng: 1) | tuần tự, mỗi lần một tiến trình |
| TN7 | `exp7a_conformance.csv`, `exp7b_*.csv`, `exp7c_*.csv` | 6 chính sách; 20 lần; 3.000 luật | không phụ thuộc tốc độ |
| TN8 | `exp8a_sites.csv` đến `exp8e_cost.csv` | 2.000 lần thử mỗi ô; 200.000 cho 8c | mô phỏng trên một máy, có hạt giống |
| TN9 | `exp9_check.csv`, `exp9_time.csv`, `exp9_trace*.csv`, `exp9_remedy.csv` | 300 bảng; tốc độ 3 lần | tuần tự |
| TN10 | `exp10_dicom.csv`, `exp10_time.csv` | 3 trường hợp; tốc độ 3 lần | tuần tự |
| TN11 | `exp11a_dropout.csv` đến `exp11d_and.csv` | 600 lần chạy giao thức; 1.500 bảng; chi phí 3 lần | mô phỏng các bên trên một máy, khoá và mã hoá thật |
| TN12 | `exp12_mexico_policies.csv`, `exp12a_flip.csv` đến `exp12f_missing.csv` | 400 lần thử mỗi ô; 200.000 cho 12d, 12e | mô phỏng trên một máy, có hạt giống |
| TN13 | `exp13_real.csv` | 3, lấy trung vị | tuần tự, mỗi lần một tiến trình |

## 4. Hai nghiên cứu liên quan nhất
Chỉ chọn hai bài, mỗi bài ứng với một đầu của quy trình *chính sách → kế hoạch → kết luận về dữ liệu* của bài báo. Cả hai đều công bố năm 2026, sau bài báo gốc, và đều có mã nguồn để chạy hoặc đối chiếu.

| | Bài A: Molino-Peña et al. [8] | Bài B: Tomášik et al. [9] |
|---|---|---|
| Bài toán | Chính sách ODRL viết ra có hợp chuẩn và có tự mâu thuẫn không | Đo chất lượng dữ liệu y tế ở nhiều nơi mà không gom dữ liệu, không lộ cá nhân |
| Liên quan tới mục tiêu nào của bài báo | Chính sách có nghĩa rõ ràng trước khi sinh mã kiểm tra | Liên bang, giữ chủ quyền dữ liệu, dữ liệu y tế |
| Cách làm | Chuẩn hoá chính sách về dạng nguyên tử, kiểm tra hợp chuẩn bằng SHACL (52 yêu cầu trong bài), rồi tìm mâu thuẫn bằng luật Notation3 | Tác tử ở mỗi nơi chạy 9 phép kiểm viết sẵn (CQL hoặc Java trên FHIR), cộng nhiễu Laplace độ nhạy 1 vào từng số đếm, chỉ gửi số đã nhiễu về máy chủ |
| Điểm mạnh | Dùng đúng chuẩn W3C cho cả hai bước; tách bạch "sai chuẩn" và "mâu thuẫn"; có gói npm và bản chạy thử | Có bảo đảm riêng tư vi phân; không cần các bên cùng trực tuyến; vẫn thấy được từng nơi; xây cho mạng ngân hàng sinh học BBMRI-ERIC, trang mã nguồn tự xếp mức sẵn sàng TRL 7 |
| Điểm yếu do chính bài nêu | Chưa hỗ trợ hồ sơ ODRL, chưa kiểm tra toán hạng với toán tử, luật tìm mâu thuẫn còn hẹp, chưa có bộ kiểm thử và số đo thời gian | Mẫu nhỏ bị nhiễu làm lệch; hợp ngân sách tuần tự nên dè dặt; phép kiểm gắn với một mô hình dữ liệu |
| Khoảng trống so với mục tiêu của bài báo | Dừng ở chính sách, **không bao giờ chạm tới dữ liệu**; không biết chỉ số nào cao thì tốt; chỉ xét từng cặp ràng buộc | Phép kiểm **viết tay, không sinh từ chính sách**; không nói cách gộp số của nhiều nơi thành một kết luận; nhiễu tăng theo số nơi |
| DSV+ lấy gì | Bước kiểm tra chính sách trước khi lập kế hoạch | Mô hình "tính tại chỗ, chỉ gửi số tổng hợp" và ngân sách ε cho mỗi báo cáo |
| DSV+ thêm gì | Đại số khoảng thay cho luật theo cặp, chiều tốt của chỉ số, thử mã bằng hai bảng đối cực, xuất ODRL 2.2 hợp chuẩn (TN7) | Trạng thái sinh từ chính sách, gộp an toàn, một nhiễu cho cả tổng, các ô rời nhau không chia ngân sách (TN8) |

Bài A được đọc qua bản trích nội dung của tệp PDF (môi trường chạy không vào được ceur-ws.org), đối chiếu với tài liệu và mã nguồn trong kho GitHub (commit `985389c`). Bài B đọc trên PubMed Central, đối chiếu với kho GitHub (commit `9615bee`). Mã của cả hai đã đi tiếp sau khi đăng bài: bản mới của công cụ A đã có hồ sơ ODRL và luật so khoảng; bản mới của công cụ B đã chặn số âm và xoá số nhỏ. So sánh dưới đây dùng cả bản của bài lẫn bản mới nhất.

## 5. Lý thuyết
### 5.1. Vì sao planner của bài báo chậm
Bài báo giải thích planner chậm vì khớp mẫu đồ thị là bài toán NP-đầy đủ (mục 4.2.3). Đo trực tiếp cho kết quả khác: 60% đến 90% thời gian của planner hiện tại nằm ở bước **phân tích cú pháp** văn bản SPARQL. Mỗi luật được phân tích lại cho từng chính sách, dù văn bản luật không đổi.

Gọi N là số policy checker, D là số data product, R là số luật (7), |G| là số bộ ba của ∆ (tăng tuyến tính theo N):

- Planner gốc: `T = N·R·(c_phân_tích + c_khớp) + N·c_chép·|G| + D·c_ghi·|G|`. Hai số hạng sau là bậc hai theo quy mô, vì `self.g = self.g + pc` chép cả đồ thị cho mỗi chính sách và ∆ được ghi lại sau mỗi data product.
- DSV+: `T = R·c_phân_tích + (D + P*)·c_khớp + N·c_tạo + c_ghi·|G|`, với P* là số chính sách khác nhau. Tuyến tính theo N.

Bốn tối ưu, giữ nguyên các luật SPARQL và cấu trúc policy checker:
1. **Phân tích cú pháp một lần**: mỗi luật thành truy vấn có tham số, gắn giá trị khi chạy.
2. **Chọn luật theo kiểu chính sách**: chỉ chạy luật có `?policy a X` khớp `rdf:type` của chính sách.
3. **Thêm tại chỗ và ghi ∆ một lần** sau khi lập xong mọi kế hoạch.
4. **Dùng lại kế hoạch**: Layer 1 chỉ phụ thuộc data product, Layer 2 chỉ phụ thuộc chính sách, nên không cần khớp lại cho từng cặp.

### 5.2. Policy checker là trạng thái khả hợp
Với các mẫu độ đầy đủ, ẩn danh (rỗng hết), kiểu dữ liệu và điều cấm trên từng dòng, kết luận chỉ phụ thuộc vào vài số đếm. Đặt h(D) là vectơ số đếm của tập dòng D. Với hai phần rời nhau A, B:

`h(A ⊎ B) = h(A) ⊕ h(B)`, `h(∅) = 0`, kết luận `v(D) = g(h(D))`

Tức (S, ⊕, 0) là một monoid giao hoán. Ý tưởng này đã có trong Deequ [1] và bản kiểm tra vi phân cho dữ liệu phân mảnh [2]. Điểm mới ở đây là **sinh các trạng thái đó tự động từ policy checker có nguồn gốc là chính sách ODRL**, trong bối cảnh data space. Hệ quả:
- **Quét một lần** cho mọi chính sách trên cùng data product.
- **Theo khối**: bộ nhớ phụ thuộc cỡ khối, không phụ thuộc số dòng.
- **Thêm dần**: chỉ quét phần mới, đúng hướng "streaming data" mà bài báo để lại cho tương lai.
- **Liên bang**: mỗi bên gửi vài số đếm thay vì dữ liệu.

**Mẫu cần nhiều hơn vài số đếm** (công bằng, k-ẩn danh, phụ thuộc hàm) được xử lý ở mục 5.4 bằng biểu đồ tần suất. Mẫu không có trạng thái nhỏ là tấn công phải huấn luyện mô hình (p1v2).

### 5.3. Ngữ nghĩa của điều cấm
ODRL 2.2 [3] quy định nhiều ràng buộc trong một luật là phép hội, và một prohibition có hiệu lực khi **mọi** ràng buộc được thoả. Vậy dữ liệu vi phạm khi có dòng t với `c1(t) ∧ c2(t)`, đúng dạng denial constraint `∀t ¬(c1(t) ∧ c2(t))` mà bài báo nhắc tới. Mã gốc lại trả về true khi có một ràng buộc đúng với mọi dòng, và luôn so bằng `>=`. DSV+ có cả hai chế độ: `semantics="odrl"` (dùng trong TN2A) và `semantics="paper"` (dùng khi so tốc độ, để kết luận trùng với mã gốc).

### 5.4. Kết luận không gộp được, trạng thái thì gộp được
Nếu mỗi bệnh viện tự kết luận rồi lấy phép VÀ, kết quả có thể khác với kết luận trên hợp dữ liệu, **theo cả hai chiều**:
- *Từng nơi trượt, hợp đạt:* k-ẩn danh với k = 5, hai nơi mỗi nơi có 3 bệnh nhân cùng nhóm. Từng nơi có nhóm cỡ 3, hợp có nhóm cỡ 6.
- *Từng nơi đạt, hợp trượt:* nơi A có 100 nam và 10 nữ, dự đoán dương 80% ở cả hai giới; nơi B có 10 nam và 100 nữ, 20% ở cả hai giới. Chênh lệch ở mỗi nơi bằng 0, còn trên hợp là 74,5% so với 25,5%.

Vậy cái cần gộp là trạng thái h(D), không phải kết luận. Ba lớp mẫu chính sách theo cỡ trạng thái:

| Lớp | Trạng thái | Mẫu |
|---|---|---|
| 1 | vài số đếm, O(1) | đầy đủ, rỗng hết, kiểu, điều cấm trên từng dòng |
| 2 | biểu đồ tần suất H(X, Y), O(số nhóm) | công bằng, k-ẩn danh, lợi thế suy luận thuộc tính, phụ thuộc hàm, duy nhất |
| 3 | không có trạng thái nhỏ | tấn công phải huấn luyện mô hình (p1v2) |

Lớp 2 là phần mở rộng lần này. Deequ [1] đã dùng trạng thái tần suất cho tính duy nhất và entropy; phần thêm ở đây là dùng nó cho công bằng, k-ẩn danh và suy luận thuộc tính, sinh từ chính sách ODRL và gộp được giữa nhiều bên. Với H(X, Y) = số dòng theo từng cặp giá trị, H(A ⊎ B) = H(A) + H(B), và mọi chỉ số trong lớp là hàm của H. Với x là tổ hợp giá trị của X, n là tổng số dòng:
- k-ẩn danh: `min_x Σ_y H(x, y)`; duy nhất: `số x / n`;
- lợi thế suy luận: `(Σ_x max_y H(x, y) − max_y Σ_x H(x, y)) / n`, tức kẻ tấn công biết X đoán đúng Y hơn bao nhiêu so với đoán mò; đây cũng là một trừ sai số g3 của phụ thuộc hàm X → Y, trừ đi mức đoán mò;
- công bằng: `max_x r(x) − min_x r(x)` với `r(x) = H(x, 1) / Σ_y H(x, y)`.

Nhiều chính sách dùng nhiều bộ cột khác nhau vẫn chỉ cần một lần quét, nhờ `GROUPING SETS`.

### 5.5. Chính sách là một tập khoảng
Mỗi luật được quy về một cặp *(đại lượng, tập giá trị cho phép)*. Sáu toán tử so sánh của ODRL cho sáu tập con của trục số; duty lấy giao, prohibition trên từng dòng lấy phần bù. Gọi M là miền giá trị của đại lượng (ví dụ 0 đến 100 với phần trăm). Khi đó:
- không thể đạt ⇔ `S ∩ M = ∅`; luôn đúng ⇔ `M ⊆ S`;
- hai chính sách mâu thuẫn ⇔ `S1 ∩ S2 ∩ M = ∅`; thừa ⇔ một tập chứa tập kia.

Cách này là đủ và đúng cho mọi tổ hợp ràng buộc số trên cùng đại lượng. Luật xét từng cặp thì không: `≥ 5`, `≤ 5`, `≠ 5` từng đôi một đều thoả được, cả ba cùng lúc thì không, vì `≠` cho một tập không lồi.

*Chiều tốt* của chỉ số không suy ra được từ ODRL, nên DSV+ khai báo nó cùng chỉ số (đầy đủ: cao là tốt; chênh lệch nhân khẩu: thấp là tốt).

### 5.6. Riêng tư khi gộp giữa nhiều bên
Có P bên, mỗi số đếm được cấp ngân sách ε, thêm hay bớt một bệnh nhân làm số đếm đổi nhiều nhất 1.
- **Nhiễu tại chỗ (bài B):** mỗi bên cộng Laplace(1/ε). Tổng có độ lệch chuẩn `√(2P)/ε`, tăng theo số bên.
- **DSV+:** mỗi bên cộng *một phần* nhiễu, là hiệu hai biến nhị thức âm [11], rồi che bằng mặt nạ của cộng an toàn [10]. Các mặt nạ triệt tiêu. Gọi h là số phần đủ thành một nhiễu và m là số bên thật sự góp: tổng có nhiễu với độ lệch chuẩn khoảng `√(m/h)·√2/ε`. Khi m = h thì đó là đúng **một** nhiễu Laplace rời rạc, khoảng `√2/ε` dù P bằng bao nhiêu. Chọn h nhỏ hơn P thì chịu được bên vắng hoặc thông đồng nhưng nhiễu lớn hơn; điều kiện nằm ở mệnh đề M4.
- **Biểu đồ tần suất:** mỗi bệnh nhân nằm ở đúng một ô, nên các ô hợp *song song* và mỗi ô dùng trọn ε. Mã của bài B chia đều ε cho các ô.

**Giới hạn không vượt được.** Với luật không dung thứ (0 dòng vi phạm là đạt, 1 dòng là trượt), mọi cơ chế ε-DP có một trong hai loại sai ít nhất `1/(1 + e^ε)`. Chứng minh: gọi α là xác suất báo trượt khi có 0 dòng, β là xác suất báo đạt khi có 1 dòng. Hai tập dữ liệu kề nhau nên `1 − β ≤ e^ε·α` và `1 − α ≤ e^ε·β`; cộng lại được `α + β ≥ 2/(1 + e^ε)`. Với ε = 1 là 26,9%. Vì vậy luật không dung thứ phải dùng gộp an toàn **chính xác** và chỉ công bố kết luận, còn nhiễu DP dành cho các con số được công bố. Mệnh đề M5 mở rộng kết quả này cho mọi chính sách.

### 5.7. Bảy mệnh đề dùng trong báo cáo
Ký hiệu: D là bảng, mỗi dòng là một bệnh nhân (với dữ liệu Mexico: một hồ sơ; người có nhiều hồ sơ thì bảo đảm DP là cho từng hồ sơ); ⊎ là hợp có giữ lặp; P là số bên; hai bảng *kề nhau* nếu khác đúng một dòng (thêm hoặc bớt).

**M1. Trạng thái gộp được, một lần quét là đủ.**
*Giả định:* mỗi dòng nằm ở đúng một nơi (một bệnh nhân khám hai nơi sẽ bị đếm hai lần).
*Phát biểu:* với mọi tập chính sách lớp 1 và 2 có hàm h(D) và hàm kết luận g sao cho kết luận = g(h(D)), và h(D₁ ⊎ D₂) = h(D₁) + h(D₂). Do đó kết luận từ tổng các trạng thái bằng kết luận trên hợp dữ liệu, không phụ thuộc cách chia hay thứ tự gộp.
*Chứng minh:* lấy h(D) = Σ_{t ∈ D} φ(t), với φ(t) là véc-tơ 0/1 đánh dấu các bộ đếm và ô biểu đồ mà dòng t rơi vào. Tổng trên hợp là tổng của các tổng, và phép cộng trên ℕ giao hoán, kết hợp. Mọi chỉ số ở mục 5.4 viết được theo n và H(X, Y), đều là toạ độ của h. ∎
*Chi phí:* n dòng, c bộ đếm, s bộ cột: O(n(c + s)) phép băm và đếm cho một lần quét, thay cho một lần đọc mỗi chính sách; bộ nhớ O(c + số ô khác 0); thêm Δ dòng tốn O(Δ(c + s)).
*Kiểm chứng:* TN2C 200 lần chia, TN9a 300/300 lần gộp, TN4B (thêm dữ liệu), TN9b (thời gian).

**M2. Khi nào lấy VÀ của từng nơi là đủ.**
*Phát biểu:* (a) luật không dung thứ: VÀ của các nơi luôn bằng kết luận trên hợp. (b) Ngưỡng dưới của một tỉ lệ dòng, và k-ẩn danh: mọi nơi đạt thì hợp đạt, chiều ngược lại sai. (c) Chênh lệch nhân khẩu và lợi thế suy luận: cả hai chiều đều sai.
*Chứng minh:* (a) tổng các số không âm bằng 0 khi và chỉ khi mọi số bằng 0. (b) Nếu aᵢ ≥ τnᵢ với mọi i thì Σaᵢ ≥ τΣnᵢ. Với k-ẩn danh, một nhóm có mặt trong hợp thì có mặt ở ít nhất một nơi, nơi đó đã có ≥ k người. Phản ví dụ cho chiều ngược: mục 5.4. (c) Phản ví dụ cho chênh lệch nhân khẩu: mục 5.4; cho lợi thế suy luận: các bảng ngẫu nhiên ở TN11d. ∎
*Kiểm chứng:* TN11d, và hai bộ dữ liệu thật ở TN8, TN12.

**M3. Gộp an toàn cho đúng tổng, kể cả khi có bên mất kết nối.**
*Giả định:* các bên và máy chủ làm đúng giao thức nhưng tò mò; máy chủ và các bên thông đồng có tổng cộng ít hơn t mảnh; mỗi số đếm nhỏ hơn 2⁶³.
*Phát biểu:* gọi U là tập bên đã gửi véc-tơ. Nếu ít nhất t bên của U trả lời ở vòng cuối, máy chủ thu được đúng Σ_{i ∈ U} hᵢ; nếu không thì không thu được gì. Ngoài tổng này, máy chủ không học thêm được gì về từng hᵢ.
*Chứng minh:* bên i gửi yᵢ = hᵢ + G(bᵢ) + Σ_{j>i} G(sᵢⱼ) − Σ_{j<i} G(sᵢⱼ) mod 2⁶⁴. Cộng trên U, với mỗi cặp nằm trong U thì G(sᵢⱼ) xuất hiện hai lần trái dấu nên triệt tiêu. Còn lại G(bᵢ) với i ∈ U và G(sᵢⱼ) với i ∈ U, j ∉ U; t mảnh Shamir dựng lại đúng các hạt giống này nên trừ đi được. Về bí mật: với mỗi bên, chỉ một trong hai loại mảnh được mở, nên véc-tơ của từng bên luôn còn ít nhất một mặt nạ chưa biết; mặt nạ là đầu ra của bộ sinh giả ngẫu nhiên nên không phân biệt được với ngẫu nhiên đều. Lập luận đầy đủ theo Bonawitz et al. [10]. ∎
*Chi phí:* mỗi bên O(P² + PK) tính toán và O(P + K) dữ liệu gửi, K là số khoá; máy chủ O(PK) khi không ai mất, O(PK + dPK) khi mất d bên, cộng phần dựng khoá.
*Kiểm chứng:* TN11a, TN11b.

**M4. Một nhiễu chung vẫn đủ riêng tư khi có bên vắng hoặc thông đồng.**
*Phát biểu:* mỗi bên góp X − Y với X, Y ~ NB(1/h, 1 − e^(−ε)). Nếu có ít nhất h bên trung thực trong U thì số đếm công bố là ε-DP, kể cả với máy chủ và mọi bên còn lại. Khi có m bên góp, phương sai bằng m/h lần phương sai của một nhiễu. Vì vậy muốn chịu được c bên thông đồng thì mỗi bên chỉ mở mặt nạ khi còn ít nhất h + c bên (tham số `need`).
*Chứng minh:* NB chia được vô hạn: tổng r phần NB(1/h) là NB(r/h). Với r = h, X và Y là hai biến hình học, hiệu của chúng là Laplace rời rạc có P(k) ∝ e^(−ε|k|). Số đếm đổi nhiều nhất 1 giữa hai bảng kề nhau nên tỉ số xác suất không quá e^ε. Với r > h, NB(r/h) = NB(1) + NB(r/h − 1), hai phần độc lập, nên kết quả là hậu xử lý của một số đã ε-DP. ∎
*Chiều ngược lại:* nếu chỉ còn r < h phần thì bảo đảm **mất**: hàm khối của NB(r/h) nhọn hơn ở 0. Bản trước của DSV+ dùng h = P nên rơi vào trường hợp này ngay khi thiếu một bên.
*Cả báo cáo:* một bệnh nhân ảnh hưởng tới n, mỗi bộ đếm, và đúng một ô của mỗi biểu đồ. Cộng ngân sách theo nhóm phát hành là đủ, không cần chia theo ô.
*Kiểm chứng:* TN11c.

**M5. Khoảng cách lật quyết định chính sách nào dùng được với DP.**
*Định nghĩa:* δ(D) là số dòng ít nhất phải thêm hay bớt để kết luận trên D đổi. Nó phụ thuộc vào bảng, không chỉ vào chính sách.
*Giả định cho (b) và (c):* kết luận là so một số đếm với một ngưỡng cố định, và mỗi dòng thêm hay bớt trên đường từ bảng này sang bảng kia làm số đếm đổi đúng 1. Nếu δ dòng chỉ làm số đếm lệch d < δ thì phải thay δ bằng d.
*Phát biểu:* (a) với hai bảng bất kỳ cách nhau δ dòng và có kết luận khác nhau, mọi cơ chế ε-DP sai với xác suất ít nhất 1/(1 + e^(δε)) trên một trong hai bảng. Muốn sai không quá β trên cả hai thì cần δ ≥ ln((1−β)/β)/ε. (b) Với một số đếm và ngưỡng đặt chính giữa, một nhiễu Laplace đạt mức sai β khi δ ≥ 2·ln(1/(2β))/ε, dù có bao nhiêu bên; ở M4 đó là trường hợp số bên góp m = h. (c) Nhiễu tại chỗ cần δ ≈ 2z√(2P)/ε, với z là phân vị chuẩn mức 1 − β.
*Chứng minh:* (a) đi qua δ bảng kề nhau, tính chất DP cho 1 − β₁ ≤ e^(δε)·α₀ và 1 − α₀ ≤ e^(δε)·β₁, với α₀ và β₁ là xác suất sai trên hai bảng; cộng lại được α₀ + β₁ ≥ 2/(1 + e^(δε)). (b) P(Laplace(1/ε) ≥ m) = ½e^(−εm), cho bằng β thì m = ln(1/(2β))/ε, và mỗi phía cần m. (c) Tổng P nhiễu Laplace có phương sai 2P/ε², xấp xỉ chuẩn khi P lớn. ∎
*Hệ quả 1:* ở β = 5%, (b) là 4,61/ε và (a) là 2,94/ε: một nhiễu chung (m = h) cách tối ưu không quá 1,6 lần với mọi P (dưới 2 lần với mọi β < ½). Nhiễu tại chỗ kém hơn khoảng √P lần. Khi m > h, lợi thế này còn khoảng √h lần, vì tỉ số độ lệch chuẩn là √(2m)/√(2m/h) = √h.
*Hệ quả 2:* với luật không dung thứ, **mọi bảng đạt** có δ(D) = 1, vì thêm một dòng vi phạm là trượt. Với k-ẩn danh, mọi bảng đạt mà miền công khai còn nhóm trống cũng vậy (thêm một người vào nhóm trống). Vì có những cặp bảng kề nhau với kết luận khác nhau như thế, không cơ chế DP nào đáng tin trên *mọi* bảng ở ε nhỏ. Điều này không nói rằng mọi bảng đều khó: bảng có 3 dòng vi phạm có δ(D) = 3, và bảng có hàng trăm dòng vi phạm thì nhiễu gần như không đổi được kết luận. Với chỉ số tỉ lệ, bảng nằm sát ngưỡng cũng có δ nhỏ, nhưng với cùng khoảng cách tương đối tới ngưỡng thì δ tăng theo số dòng. Riêng chênh lệch nhân khẩu chỉ như vậy khi đã quy ước bỏ qua nhóm quá nhỏ.
*Hệ quả 3:* `fedsafe.release` chọn cách công bố theo **loại luật**, tức theo trường hợp xấu nhất, không tính δ(D). Chọn theo δ(D) của dữ liệu thật thì chính lựa chọn đó làm lộ dữ liệu.
*Kiểm chứng:* TN8c (δ = 1), TN12a, TN12b, TN12d.

**M6. Chặn dưới 0 ở từng nơi làm lệch tổng.**
*Phát biểu:* nếu một ô trống ở cả P nơi và mỗi nơi công bố max(0, Laplace(1/ε)), tổng có kỳ vọng P/(2ε) thay vì 0. Nếu đúng một nơi có 1 người thì kỳ vọng là 1 + (P − 1 + e^(−ε))/(2ε) thay vì 1.
*Chứng minh:* E[max(0, L)] = ∫₀^∞ x·(ε/2)·e^(−εx) dx = 1/(2ε); cộng P nơi. Với nơi có 1 người, E[max(0, 1 + L)] = 1 + E[max(0, −1 − L)] = 1 + ∫₁^∞ (x − 1)·(ε/2)·e^(−εx) dx = 1 + e^(−ε)/(2ε). ∎
*Kiểm chứng:* TN12e.

**M7. Kết luận chắc chắn khi thiếu bên.**
*Giả định:* biết một chặn trên m cho tổng số dòng của các bên vắng.
*Phát biểu:* giá trị thật trên hợp đầy đủ nằm trong khoảng sau; vì vậy nếu cả khoảng cùng đạt hoặc cùng trượt thì kết luận chắc chắn đúng, ngược lại phải trả lời "chưa đủ căn cứ".

| Chính sách | Khoảng chứa giá trị thật |
|---|---|
| tỉ lệ đầy đủ a/n | từ a/(n+m) đến (a+m)/(n+m) |
| số dòng vi phạm c | từ c đến c + m |
| k-ẩn danh, nhóm nhỏ nhất g | từ min(g, 1) đến g + m; cận dưới là g nếu mọi nhóm của miền công khai đã có người |
| tỉ lệ dương của một nhóm a/b | từ a/(b+m) đến (a+m)/(b+m); lấy hiệu cho chênh lệch nhân khẩu |
| lợi thế suy luận A/n | từ (A−m)/(n+m) đến (A+m)/(n+m) |

*Chứng minh:* các bên vắng có v ≤ m dòng, trong đó u ≤ v dòng góp vào tử số. (a+u)/(n+v) nhỏ nhất ở u = 0, v = m và lớn nhất ở u = v = m vì a ≤ n. Số đếm chỉ tăng. Với lợi thế suy luận, thêm một dòng làm mỗi hạng Σₓ max_y H và max_y Σₓ H tăng 0 hoặc 1, nên hiệu A đổi nhiều nhất 1. ∎
*Hệ quả:* luật không dung thứ đã có vi phạm thì trượt chắc chắn dù thiếu bao nhiêu bên; chưa có vi phạm thì không kết luận đạt được chừng nào m > 0. Khi m = 0 thì kết luận như bình thường. Với toán tử "khác", hai đầu khoảng cùng đạt là chưa đủ; phải xét cả giá trị ở giữa.
*Kiểm chứng:* TN12f.


## 6. Kết quả từng thực nghiệm
### TN1. Cùng 4 luật trên các công cụ
R1: ID rỗng hết (p1). R2: ít nhất 99% Age khác rỗng (p2). R3: ID là chuỗi (p3). R4: mọi dòng có Age từ 10 trở lên (p5 theo nghĩa của mã gốc). Thời gian gồm đọc CSV và kiểm tra, không gồm lập kế hoạch và khởi động.

Trung vị 3 lần đo, giây:

| Số dòng | Mã gốc (4 UDF) | Pandera | Great Expectations | pandas viết tay | DSV+ pandas | DSV+ DuckDB 1 luồng | DSV+ DuckDB 4 luồng |
|---|---|---|---|---|---|---|---|
| 343.552 | 2,17 | 1,26 | 0,89 | 0,45 | 0,31 | 0,30 | 0,25 |
| 1.374.208 | 7,37 | 5,86 | 3,87 | 1,86 | 1,14 | 0,99 | 0,36 |
| 5.496.832 | 32,80 | 23,98 | 17,00 | 7,94 | 4,12 | 2,58 | 0,90 |
| 21.987.328 | 129,75 | 94,58 | 37,78 | 29,19 | 15,77 | 9,77 | 3,10 |
| Bộ nhớ đỉnh ở cỡ cuối (MB) | 8.711 | 10.340 | 7.974 | 8.211 | 188 | 319 | 533 |

| Số dòng | SHACL của bài báo | SHACL sửa shape, RDFS | SHACL sửa shape, không suy diễn |
|---|---|---|---|
| 5.368 | 8,03 | 4,33 | 2,36 |
| 42.944 | 67,57 | 34,61 | 20,04 |
| 85.888 | không đo | 74,39 | không đo |
| 343.552 | không đo | không đo | 167,72 |

Cách đọc:
- Mã gốc chậm hơn pandas viết tay khoảng 4,4 lần vì mỗi UDF tự đọc lại CSV và ghi lại ∆, tức đọc 4 lần cho 4 luật.
- DSV+ pandas nhanh hơn pandas viết tay là nhờ chỉ đọc 2 cột cần thiết và đọc theo khối. Người viết tay có thể làm như vậy; DSV+ làm tự động từ chính sách.
- **Tính cả khởi động và lập kế hoạch** (`prep_s` trong tệp thô: nạp thư viện, lập kế hoạch, sinh mã), ở 21.987.328 dòng: mã gốc 133,3 s, DSV+ DuckDB 4 luồng 4,5 s, tức 29,9 lần thay vì 41,8 lần; DSV+ pandas 17,3 s, tức 7,7 lần thay vì 8,2 lần.
- Ở dữ liệu nhỏ (dưới khoảng 43.000 dòng), DuckDB chậm hơn pandas vì chi phí khởi động.
- Số bộ nhớ dưới khoảng 176 MB không đáng tin, vì số đo ở đợt này thừa hưởng bộ nhớ của tiến trình cha. Mã trong notebook đã sửa cách đo; so sánh ở cỡ lớn không bị ảnh hưởng.

Hình: `figures/tn1_time.png`, `figures/tn1_memory.png`.

**Kiểm tra lại số đo ở cỡ lớn nhất** (`src/check_fullscan.py`):
- *Mọi công cụ có đọc đến cuối tệp không?* Tệp 21.987.328 dòng chỉ có dòng cuối vi phạm R4: cả 6 công cụ đều báo R4 sai và ba luật còn lại không đổi. Tệp 1.374.208 dòng chỉ có 2% dòng cuối rỗng: cả 6 đều báo R2 và R4 sai (`exp1_fullscan_check.csv`).
- *Great Expectations có xét đủ dòng không?* Có. Đặt 5 tuổi nhỏ và 3 tuổi rỗng vào 8 dòng cuối của bảng 21.987.328 dòng, nó báo đã xét 21.987.328 dòng cho từng luật, tìm ra đúng 5 và 3, không có ngoại lệ (`exp1_gx_check.csv`).
- *Vì sao Great Expectations chỉ tăng 2,2 lần khi số dòng tăng 4 lần (17,00 lên 37,78 s)?* Vì các cỡ nhỏ chịu thêm một chi phí. Phiên bản 1.25.0 băm cả bảng hai lần mỗi lượt kiểm tra, nhưng chỉ khi pandas báo bảng nhỏ hơn 1 GB (`HASH_THRESHOLD` trong `pandas_execution_engine.py`). Bảng của ta là 528 MB ở 5,5 triệu dòng và 1.055 MB ở 11 triệu dòng. Bật và tắt riêng bước này cho thấy đúng nguyên nhân (`exp1_gx_cause.csv`, chỉ tính bước kiểm tra, không gồm đọc CSV, nên không trộn với bảng trên):

| Số dòng | Cỡ bảng | Có băm (s) | Không băm (s) | Mặc định của công cụ |
|---|---|---|---|---|
| 5.496.832 | 528 MB | 7,88 | 2,24 | băm |
| 10.993.664 | 1.055 MB | 15,45 | 4,47 | không băm |

Trung vị 3 lần đo.

**Baseline SHACL kiểm tra gì:** `shacl_paper` dùng nguyên mã, shape và suy diễn RDFS của tác giả; shape nhắm `tb:ID` trong khi dữ liệu dùng `ab:ID` nên **không kiểm tra dòng nào**. `shacl_fair_rdfs` và `shacl_fair` kiểm tra đúng R1 đến R4 và chỉ chuyển 2 cột cần thiết sang RDF; bản sau tắt suy diễn RDFS.

### TN2. Độ đúng
**2A. Toán tử ODRL.** 6 toán tử (`gteq, gt, lteq, lt, eq, neq`), 2 cách viết (chuỗi `"odrl:x"` như trong repo, IRI chuẩn), 1 ca đạt và 1 ca vi phạm, trên 2 mẫu:

| Mẫu | Mã gốc | DSV+ |
|---|---|---|
| Độ đầy đủ (p2) | 4 đúng, 20 không ra kết luận (`None`) | 24 đúng |
| Điều cấm hai ràng buộc (p5) | 4 đúng, 6 sai, 14 báo lỗi | 24 đúng |

Mã gốc chỉ xử lý được chuỗi `"odrl:gteq"` và IRI `odrl:lt` cho độ đầy đủ. Với điều cấm, nó bỏ qua toán tử và luôn dùng `>=`; khi mọi dòng thoả ràng buộc đầu, bước sau nhận một giá trị boolean thay vì bảng nên báo `IndexError`. Bốn ca đúng của điều cấm là do kết quả luôn true trùng với đáp án. Trong 2A, p5 được gỡ khỏi ∆ để không lẫn với lỗi ở 2D.

**2B. Tiêm lỗi vào dữ liệu.** 5 loại lỗi, có và không có lỗi, 10 hạt ngẫu nhiên, kể cả ca sát ngưỡng (98,96% so với 99%). Cả 7 công cụ, gồm mã gốc, Pandera, Great Expectations và SHACL sửa shape, đều đúng 100/100. Vậy với đúng bốn chính sách của repo thì mã gốc cho kết luận đúng; khác biệt nằm ở việc đổi chính sách.

**2C. Tính khả hợp.** 200/200 lần chia ngẫu nhiên rồi hợp trạng thái cho kết quả bằng quét toàn bộ; 20/20 lần DuckDB bằng pandas.

**2D. Nhiều chính sách cấm cùng lúc.** Thêm 8 DCPolicy với 8 ngưỡng khác nhau: planner gốc sinh **cả 8 policy checker với ràng buộc của p5** (25 và 10), không báo lỗi. Nguyên nhân: truy vấn con `LIMIT 1` trong `DataCorrectness.sparql` không gắn với chính sách đang xét. DSV+ thêm một mẫu bộ ba vào truy vấn con đó, đúng 8/8.

Hình: `figures/tn2_operators.png`.

### TN3. Planner
> **Không so số giây ở mục này với bài báo.** Ba cấu hình được đo song song, mỗi tiến trình giữ một lõi, và cả ba planner dùng `dp1.json` hiện tại (3 ánh xạ), trong khi bản tháng 11/2024 của bài báo có 2 ánh xạ. Chỉ tỉ lệ giữa các planner trong cùng một lần chạy là có nghĩa. Để đối chiếu với Hình 14c của bài báo, dùng số đo tuần tự trong `reproduction/README.md`.

Lưới của Hình 14c: n data product, n//10 chính sách mỗi product. Khối đo giống `ecosystem_simulation.py`. Trung vị, giây:

| Data product | Toán tử | Repo hiện nay | Tháng 11/2024 | DSV+ | Tỉ lệ phân tích cú pháp (repo hiện nay) |
|---|---|---|---|---|---|
| 10 | 20 | 4,60 | 3,11 | 0,49 | 90% |
| 30 | 180 | 50,36 | 29,67 | 0,74 | 86% |
| 60 | 720 | 258,57 | 151,25 | 2,02 | 73% |
| 90 | 1.620 (đo 1 lần) | 546,98 | 277,71 | 3,05 | 60% |
| 150 | 4.500 | không đo | không đo | 6,96 | |

Thời gian dao động giữa các lần đo: ở 720 toán tử, repo hiện nay từ 209,5 đến 260,2 s, DSV+ từ 1,49 đến 2,32 s.

**Chạy song song làm lệch bao nhiêu?** Đo lại ca 1.620 toán tử với mỗi lúc một tiến trình, không có việc nặng nào khác trên máy (1 lần, `runs/seq_own_90.csv`):

| 1.620 toán tử | Repo hiện nay | Tháng 11/2024 | DSV+ | Repo hiện nay / DSV+ | Tháng 11/2024 / DSV+ |
|---|---|---|---|---|---|
| 3 tiến trình song song | 546,98 | 277,71 | 3,05 | 179 lần | 91 lần |
| Chạy một mình | 512,15 | 270,01 | 2,62 | 195 lần | 103 lần |

Trên máy X, số đo song song cao hơn 3% đến 16%, cỡ tương đương dao động giữa các lần đo, nên kết luận không đổi. Mỗi cấu hình ở cỡ này chỉ đo một lần, vì vậy nên nói "khoảng 180 đến 195 lần" và "khoảng 90 đến 100 lần", không nêu một con số chính xác; tính cả máy K thì xem TN5. Số đo chạy một mình vẫn không so trực tiếp được với bài báo vì khác `dp1.json` và khác máy.

**Bỏ từng tối ưu** (60 data product, 6 chính sách mỗi product, giây):

| | DSV+ đầy đủ | không dùng lại kế hoạch | không chọn luật theo kiểu | ghi ∆ sau mỗi product | chép đồ thị mỗi chính sách | phân tích cú pháp mỗi lần |
|---|---|---|---|---|---|---|
| Chính sách riêng từng product | 1,93 | 2,13 | 2,68 | 21,53 | 40,70 | 71,76 |
| Chính sách dùng chung | 1,48 | 2,37 | 1,25 | 18,17 | 33,13 | 3,75 |

Dùng lại kế hoạch gần như không giúp gì khi mỗi product có chính sách riêng; nó chỉ có ích khi liên bang ban hành chính sách dùng chung. Chọn luật theo kiểu chỉ giúp ít sau khi đã phân tích cú pháp một lần. Ba tối ưu còn lại tạo ra phần lớn mức tăng tốc.

**Kế hoạch có giữ nguyên không?** So dạng chuẩn (bỏ UUID) của 7 PC trên ∆ gốc và 23 PC trên DP1, với 16 tổ hợp bật/tắt: 32/32 giống planner gốc. Khi có từ hai DCPolicy thì cố ý khác, vì đã sửa lỗi 2D.

Hình: `figures/tn3_planner.png`.

### TN4. Nhiều chính sách, thêm dần, liên bang
**4a. Số chính sách** (1.374.208 dòng, giây):

| Chính sách | Mã gốc | DSV+ gộp, đọc mọi cột | DSV+ pandas | DSV+ DuckDB 1 luồng | DSV+ DuckDB |
|---|---|---|---|---|---|
| 1 | 1,85 | 1,81 | 0,73 | 0,43 | 0,18 |
| 8 | 15,73 | 2,32 | 1,14 | 0,68 | 0,24 |
| 32 | 66,48 | 2,20 | 1,29 | 0,54 | 0,24 |

Cột "gộp, đọc mọi cột" tách riêng tác dụng của việc gộp: với 1 chính sách nó bằng mã gốc, với 32 chính sách nhanh hơn 30 lần.

**4b. Dữ liệu thêm dần** (nền 5.496.832 dòng, 10 lô, mỗi lô khoảng 1%, 8 chính sách): mã gốc quét lại mất 71,2 s ở lô 1 và 77,4 s ở lô 10; DSV+ quét lại mất 4,6 đến 6,1 s; cộng dồn mất 0,046 đến 0,072 s mỗi lô, sau khi đã tốn 5,8 s tạo trạng thái ban đầu. Kết luận trùng nhau ở mọi lô.

**4c. Nhiều bên**: chia bảng 135,8 MB cho 2 đến 32 bên, mỗi bên chỉ gửi trạng thái. Tổng dữ liệu gửi đi là 222 đến 3.424 byte, kết luận trùng với khi gom toàn bộ dữ liệu. Đây là mô phỏng trên một máy, chưa đo mạng.

Hình: `figures/tn4_fusion_incremental.png`.

### TN5. Chạy lại trên Kaggle và đo GPU
Notebook `extension_kaggle.ipynb` chạy hết một lượt trên máy K ngày 25/12/2026, không có lần đo nào lỗi (243/243 lần đo của TN1 và GPU thành công). Các trung vị dưới đây được tính lại từ tệp thô trong `kaggle/results/runs/` và khớp với tệp tổng hợp.

**5a. GPU.** Cùng một bộ kiểm tra gộp, chỉ đổi nền chạy sang cuDF. Thời gian đọc CSV và kiểm tra 4 luật, trung vị 3 lần, giây:

| Số dòng | Mã gốc (4 UDF) | DSV+ pandas | DSV+ DuckDB 4 luồng | DSV+ cuDF (GPU) |
|---|---|---|---|---|
| 42.944 | 0,697 | **0,056** | 0,162 | 0,120 |
| 343.552 | 2,713 | 0,352 | 0,252 | **0,146** |
| 1.374.208 | 9,901 | 1,352 | 0,593 | **0,192** |
| 5.496.832 | 39,287 | 5,335 | 1,841 | **0,349** |
| 21.987.328 | 152,872 | 21,367 | 6,721 | **0,846** |
| Nạp thư viện và lập kế hoạch (không tính ở trên) | 2,24 | 1,40 | 1,40 | 2,63 |

- Ở 21.987.328 dòng, cuDF nhanh hơn DSV+ DuckDB 7,9 lần, DSV+ pandas 25 lần và mã gốc 181 lần. Con số 181 gồm hai phần: khoảng 7 lần nhờ gộp luật và đọc ít cột (mã gốc so với DSV+ pandas), khoảng 25 lần nhờ GPU.
- **GPU không phải lúc nào cũng đáng dùng.** Ở 42.944 dòng, cuDF chậm hơn DSV+ pandas. Nếu mỗi lần kiểm tra là một tiến trình mới, phải cộng khoảng 2,6 s khởi động: ở 1.374.208 dòng cuDF mất 2,8 s, thua DuckDB (2,0 s); ở 5.496.832 dòng thì 3,0 s so với 3,2 s; ở 21.987.328 dòng thì 3,4 s so với 8,1 s.
- Kết luận của cả bốn cách trùng nhau ở mọi cỡ.
- Lập kế hoạch (rdflib, SPARQL) không chạy trên GPU.

Hình: `kaggle/figures/tn5_gpu.png`.

**5b. Các công cụ trên CPU của máy K**, trung vị 3 lần, giây. Cột máy X nhắc lại từ TN1 để so thứ tự, không phải để so số giây:

| Công cụ, 21.987.328 dòng | Máy K | Nhanh hơn mã gốc (máy K) | Máy X | Nhanh hơn mã gốc (máy X) |
|---|---|---|---|---|
| Mã gốc (4 UDF) | 141,96 | 1 | 129,75 | 1 |
| Pandera | 127,03 | 1,1 lần | 94,58 | 1,4 lần |
| Great Expectations | 46,98 | 3,0 lần | 37,78 | 3,4 lần |
| pandas viết tay | 36,96 | 3,8 lần | 29,19 | 4,4 lần |
| DSV+ pandas | 18,62 | 7,6 lần | 15,77 | 8,2 lần |
| DSV+ DuckDB 1 luồng | 12,67 | 11 lần | 9,77 | 13 lần |
| DSV+ DuckDB 4 luồng | 7,18 | 20 lần | 3,10 | 42 lần |

Thứ tự giống nhau trên hai máy. Khác biệt lớn nhất là DuckDB 4 luồng: từ 1 lên 4 luồng, máy K chỉ nhanh 1,8 lần, máy X nhanh 3,1 lần. Có thể vì 4 vCPU của Kaggle dùng chung lõi vật lý; chúng tôi chưa kiểm tra. Great Expectations cũng chỉ tăng 2,4 lần từ 5,5 lên 22 triệu dòng, đúng nguyên nhân đã tìm ra ở TN1.

SHACL trên máy K: shape của bài báo 69,58 s và shape đã sửa, không suy diễn, 21,58 s ở 42.944 dòng; bản đã sửa mất 179,47 s ở 343.552 dòng, so với 2,49 s của mã gốc. Kết luận về SHACL không đổi.

Bộ nhớ đỉnh ở cỡ cuối: bốn công cụ đọc cả bảng 7.956 đến 10.317 MB, DSV+ 162 đến 521 MB. Đợt này đã dùng cách đo bộ nhớ đã sửa.

**5c. Độ đúng (TN2), kế hoạch tương đương (TN3) và nhiều bên (4c):** sáu tệp kết quả trùng từng byte với máy X: ca toán tử DSV+ đúng 48/48, mã gốc 8/48; tiêm lỗi 100/100 cho cả 7 công cụ; 200/200 lần chia; chính sách cấm DSV+ đúng 8/8, mã gốc 0/8; 32/32 kế hoạch giống nhau.

**5d. Planner.**
> **Không so số giây ở mục này với bài báo.** Notebook chạy 3 cấu hình song song và dùng `dp1.json` hiện tại. Trên máy K, ảnh hưởng của việc chạy song song là lớn: cùng ca 720 toán tử, ba lần đo planner hiện nay cho 377, 226 và 373 s, tuỳ tiến trình nào chạy bên cạnh. Bản tuần tự để đối chiếu với Hình 14c nằm trong `reproduction/README.md`.

| Toán tử | Repo hiện nay | Tháng 11/2024 | DSV+ | Repo hiện nay / DSV+ | Tháng 11/2024 / DSV+ |
|---|---|---|---|---|---|
| 20 | 5,34 | 3,50 | 0,60 | 9 lần | 6 lần |
| 180 | 82,10 | 53,91 | 1,62 | 51 lần | 33 lần |
| 720 | 372,96 | 232,51 | 3,24 | 115 lần | 72 lần |
| 1.620 (đo 1 lần) | 993,09 | 577,07 | 6,03 | 165 lần | 96 lần |

Gộp cả hai máy ở 1.620 toán tử, DSV+ nhanh hơn planner hiện nay khoảng 165 đến 195 lần và nhanh hơn bản tháng 11/2024 khoảng 90 đến 105 lần. Phân tích cú pháp chiếm 61% đến 88% thời gian của planner hiện nay, và thứ tự tác dụng của các tối ưu giống máy X (`exp3_ablation_summary.csv`).

**5e. Nhiều chính sách và thêm dần (TN4).** 32 chính sách trên 1.374.208 dòng: mã gốc 71,96 s, DSV+ pandas 1,22 s, DSV+ DuckDB 0,37 s. Thêm từng lô 1% vào 5.496.832 dòng: mã gốc quét lại 72,9 đến 79,3 s, DSV+ quét lại 5,2 đến 5,6 s, cộng dồn trạng thái 0,06 đến 0,07 s mỗi lô sau 5,1 s tạo trạng thái ban đầu.

### TN6. Các bộ máy SHACL khác và hai công cụ bảng
Bài báo so với SHACL bằng pySHACL. Câu hỏi: chậm do SHACL hay do bộ máy? Cùng shape đã sửa và cùng 4 luật R1 đến R4 của TN1, thời gian tính từ tệp CSV đến kết luận (gồm đổi sang N-Triples bằng DuckDB), trung vị 3 lần, giây, máy X:

| Số dòng | pySHACL (TN1) | rudof | Jena | TopBraid | Mã gốc (TN1) | DSV+ DuckDB 1 luồng (TN1) |
|---|---|---|---|---|---|---|
| 5.368 | 2,36 | 0,30 | 0,57 | 1,11 | 0,37 | 0,10 |
| 42.944 | 20,04 | 2,53 | 2,30 | 2,68 | 0,74 | 0,14 |
| 343.552 | 167,72 | 22,38 | 12,82 | 11,40 | 2,17 | 0,30 |
| 1.374.208 | không đo | hết bộ nhớ | 45,38 | 44,06 | 7,37 | 0,99 |
| 5.496.832 | không đo | không đo | 169,37 (1 lần) | không đo | 32,80 | 2,58 |

Hai công cụ bảng, chạy trên chính tệp CSV:

| Số dòng | Data Contract CLI | Deequ | Bộ nhớ đỉnh (MB) của hai công cụ |
|---|---|---|---|
| 42.944 | 0,95 | 1,29 | 213; 607 |
| 343.552 | 1,02 | 1,88 | 257; 872 |
| 1.374.208 | 1,17 | 2,37 | 338; 1.076 |
| 5.496.832 | 1,69 | 4,45 | 593; 1.670 |
| 21.987.328 | 3,83 | 9,43 | 1.165; 1.778 |

- **Phần lớn khoảng cách mà bài báo gán cho SHACL là của pySHACL.** Ở 343.552 dòng, thay pySHACL bằng TopBraid hoặc Jena thì từ 167,7 s còn 11,4 và 12,8 s. So với mã gốc (2,17 s), SHACL chậm hơn khoảng 5 đến 6 lần, không phải 77 lần. Con số 1.782 lần của bài báo là so với cấu hình pySHACL kiểm tra 0 dòng.
- SHACL vẫn đắt: cần 3 bộ ba cho mỗi dòng, Jena dùng 10,6 GiB ở 5,5 triệu dòng, rudof hết bộ nhớ ở 1,4 triệu dòng. So với DSV+ DuckDB một luồng, Jena và TopBraid chậm hơn 38 đến 66 lần, từ 343.552 dòng trở lên.
- Cả 5 công cụ cho kết luận khớp đáp án trên 5 tệp cài lỗi biết trước (25/25, `exp6_faults.csv`). Có một chỗ đáp án để trống: khi cột ID rỗng hết, luật R3 (ID là chuỗi) không có câu trả lời duy nhất. Ở ca đó Jena, TopBraid, rudof và Data Contract CLI báo đạt (không có giá trị nào sai kiểu), còn Deequ báo trượt (không có giá trị nào là chuỗi). Ngoài chỗ này, năm công cụ trùng nhau ở mọi luật.
- Data Contract CLI cũng chạy trên DuckDB và nhanh gần bằng DSV+ 4 luồng (3,8 so với 3,1 s). Deequ cần thêm khoảng 5 s khởi động Spark, không tính trong bảng.

Hình: `figures/tn6_shacl_engines.png`.

### TN7. Đọc đúng nghĩa của chính sách trước khi chạy (so với bài A)
**7a. Hợp chuẩn.** Sáu tệp chính sách của bài báo, kiểm tra bằng `odrl-validator`: bản 0.1.0 (bản của bài): 1/6 tệp hợp chuẩn, bản 0.2.0: 0/6 tệp hợp chuẩn, bản GitHub 985389c: 0/6 tệp hợp chuẩn. Sau khi DSV+ viết lại theo ODRL 2.2 (từ vựng riêng đưa vào một hồ sơ), cả ba phiên bản đều nhận 6/6. Đọc ngược bản viết lại rồi lập kế hoạch cho **đúng 7/7 kế hoạch như cũ**, nên không mất nghĩa. Vì vậy chính sách của bài báo dùng được với hệ sinh thái ODRL.

**7b. Lỗi nghĩa trong chính sách của bài báo.** Sau khi hợp chuẩn, `odrl-validator` báo 0 mâu thuẫn trên cả sáu chính sách. DSV+ báo 4 vấn đề khi chỉ đọc chính sách, và phép thử mã trên hai bảng đối cực báo thêm lỗi ngược chiều của p1v2:

| Chính sách | Phát hiện | Kiểm chứng |
|---|---|---|
| p4 (công bằng) | Ngược chiều: đòi chênh lệch nhân khẩu **≥ 0,1**, trong khi càng thấp càng công bằng | Gọi đúng hàm fairlearn của bài báo với mô hình có tỉ lệ dự đoán dương bằng nhau giữa hai nhóm: chênh lệch 0, chính sách báo trượt |
| p1v2 (suy luận thành viên) | Không nói kẻ tấn công biết những cột nào | Mã trả về tỉ lệ đoán **sai** rồi đòi < 50. Bảng có sẵn bản sao cột tuổi: đạt 20/20 lần. Bảng độc lập với tuổi: chỉ đạt 9/20. Trên dữ liệu thật: trung vị 44,3 (36,3 đến 53,0) |
| p5 (điều cấm) | Ràng buộc `≥ 10` thừa vì đã có `≥ 25` | Tính tập khoảng. Ngoài ra, đọc theo ODRL thì p5 cấm mọi bệnh nhân từ 25 tuổi; mã gốc lại chạy theo nghĩa ngược (mục 5.3) |
| p1 và p3 | Mâu thuẫn trên cùng cột ID: p1 đòi rỗng hết, p3 đòi kiểu chuỗi | Theo cách mã gốc suy kiểu bằng pandas: cột ID rỗng hết có kiểu float64, nên p1 đạt thì p3 trượt. Bộ kiểm tra khác có thể không thấy mâu thuẫn, vì cột rỗng không có giá trị nào sai kiểu (TN6) |

**Có phải tác giả cố ý không?** Đã kiểm lại trong lịch sử mã và sổ tay của chính họ:
- *p4:* trước commit `9918558` (16/12/2024) chính sách là `FairnessDegree ≥ 99`, càng cao càng tốt. Commit đó đổi chỉ số sang `DemographicParity` và số sang `0,1` nhưng giữ nguyên `gteq`. Sổ tay `fairnessAssesment.ipynb` của họ in ra chênh lệch 0,027 cho mô hình của họ: khá công bằng, nhưng theo p4 hiện nay thì trượt. Nhiều khả năng đây là sót khi sửa.
- *p1v2:* trong `PrivacyAssesment.ipynb`, đúng biểu thức này được đặt tên là `privacy_score` và in ra 50,6, tức tác giả hiểu là càng cao càng riêng tư. Chính sách lại gọi nó là `MembershipInferenceAccuracy` và đòi < 50. Tên và dấu hợp với độ chính xác của kẻ tấn công, còn giá trị là độ sai của kẻ tấn công. Với số 50,6 của chính họ, chính sách báo trượt.

Hai lỗi ở p4 và p1v2 là nặng nhất: chính sách công bằng và chính sách riêng tư đang **khen trường hợp xấu và phạt trường hợp tốt**.

**7c. Tìm luật không thể thoả mãn.** 3.000 luật ngẫu nhiên, mỗi luật 2 đến 4 ràng buộc trên một tỉ lệ phần trăm; đáp án tính bằng vét cạn:

| Công cụ | Tìm ra / 1.565 luật không thể thoả mãn | Một cặp ràng buộc mâu thuẫn | Cần biết miền 0 đến 100 | Ba ràng buộc trở lên | Báo nhầm | Trung vị mỗi luật |
|---|---|---|---|---|---|---|
| DSV+ lint | 1.565 | 1.462/1.462 | 102/102 | 1/1 | 0 | 0,025 ms |
| odrl-validator 0.1.0 (bản của bài) | 192 | 192/1.462 | 0/102 | 0/1 | 0 | 67 ms |
| odrl-validator 0.2.0 | 192 | 192/1.462 | 0/102 | 0/1 | 0 | 73 ms |
| odrl-validator GitHub 985389c | 1.462 | 1.462/1.462 | 0/102 | 0/1 | 0 | 122 ms |

- Bản công bố cùng bài A chỉ bắt hai phép bằng có giá trị khác nhau. Bản mới nhất đã có luật so khoảng và bắt đủ mọi mâu thuẫn theo cặp. Đây là tiến bộ thật của họ, nên phần DSV+ hơn chỉ còn 103 luật (6,6%).
- 103 luật đó đúng là chỗ lý thuyết mục 5.5 chỉ ra: 102 luật chỉ sai khi biết phần trăm nằm trong 0 đến 100, và 1 luật phải xét ba ràng buộc cùng lúc.
- Khác biệt đáng kể hơn nằm ở 7b: công cụ A không có khái niệm "luôn đúng", "thừa", "ngược chiều", và không nối chính sách với mã sẽ chạy.
- Ngược lại, công cụ A kiểm tra hợp chuẩn đầy đủ hơn hẳn DSV+, nên hai bên bổ sung cho nhau: DSV+ xuất ODRL 2.2 rồi giao phần hợp chuẩn cho công cụ A. Thời gian trong bảng không cùng phạm vi: của họ gồm cả bước hợp chuẩn.

### TN8. Kiểm định chung giữa nhiều bệnh viện (so với bài B)
> TN8 giữ nguyên số đo của bản trước. Phạm vi đúng của nó và các chỗ phải sửa nằm ở TN11 và TN12.

**Dữ liệu mới:** UCI Heart Disease [12], 920 bệnh nhân của 4 bệnh viện (Cleveland 303, Hungary 294, Thuỵ Sĩ 123, VA Long Beach 200). Dữ liệu không nhân bản, và giá trị thiếu là thật. Mười chính sách; ngưỡng lấy từ nguồn có sẵn (90% là mức cảnh báo 10% lỗi của bài B, 0,1 là ngưỡng của p4 nhưng đúng chiều, k = 5). Các cột được chọn sau khi đã xem tỉ lệ thiếu ở từng nơi, nên con số 2/10 dưới đây là ví dụ, không phải ước lượng cho dữ liệu khác.

**8a. Từng nơi tự kết luận có đủ không?** Không. Với 2/10 chính sách, lấy VÀ của bốn nơi cho kết luận khác với hợp dữ liệu:

| Chính sách | Cleveland | Hungary | Thuỵ Sĩ | VA | VÀ của 4 nơi | Hợp dữ liệu |
|---|---|---|---|---|---|---|
| đủ huyết áp ≥ 90% | 100 | 99,7 | 98,4 | **72,0** | trượt | 93,6, đạt |
| đủ nhịp tim tối đa ≥ 90% | 100 | 99,7 | 99,2 | **73,5** | trượt | 94,0, đạt |

Cả tám chính sách còn lại trùng nhau, nhưng con số thì khác nhiều: nhóm nhỏ nhất theo (tuổi, giới) là 1, 2, 1, 3 ở từng nơi và 4 trên hợp. Chiều ngược lại cũng cần lưu ý: kết luận chung **che mất** VA đang thiếu 28% dữ liệu, nên mỗi nơi vẫn phải xem kết luận của riêng mình. Dữ liệu cũng cho thấy cholesterol bằng 0 ở cả 123 bệnh nhân Thuỵ Sĩ, tức giá trị thiếu bị ghi thành 0: luật độ đầy đủ cho đạt 100%, chỉ luật cấm `chol ≤ 0` bắt được.

**8b. Kết luận có còn đúng sau khi thêm nhiễu không?** Tỉ lệ kết luận sai, trung bình 10 chính sách, 2.000 lần thử mỗi ô, chia ngân sách theo đúng mã của bài B (10% cho tổng số bệnh nhân, 80% chia đều cho các phép kiểm):

| Cơ chế | ε = 0,5 | ε = 1 | ε = 2 | ε = 3 | ε = 10 |
|---|---|---|---|---|---|
| Nhiễu tại chỗ, chia ô (bài B) | 42,1% | 36,8% | 32,2% | 29,4% | 20,6% |
| Như trên, thêm xoá số < 10 (mã hiện nay của bài B) | 42,6% | 38,0% | 34,7% | 33,7% | 31,1% |
| Nhiễu tại chỗ, không chia ô | 26,0% | 17,7% | 11,3% | 10,2% | 9,3% |
| Gộp an toàn, một nhiễu, chia ô | 34,6% | 29,5% | 26,1% | 23,0% | 11,8% |
| **DSV+: gộp an toàn, một nhiễu, không chia ô** | 17,1% | 12,1% | 9,3% | 8,8% | 6,3% |

- Gộp an toàn chính xác cho sai số 0 theo định nghĩa: tổng khớp tuyệt đối với trạng thái của hợp.
- **Với 4 bệnh viện, phần lớn lợi ích đến từ việc không chia ngân sách cho từng ô**, phần còn lại đến từ một nhiễu chung. Lợi ích của một nhiễu chung tăng theo số bên (8d).
- Với đúng loại phép kiểm mà bài B nhắm tới (độ đầy đủ, ngưỡng 10%), cơ chế của họ đã khá tốt: ở ε = 2, sai 0,3 đến 6,1%, DSV+ sai 0 đến 0,4%. Khoảng cách lớn nằm ở các chính sách mà bài B không có: với k-ẩn danh (tuổi, giới), nhiễu theo cách chia ô báo "đạt" sai trong 87% số lần, DSV+ 2,7%.
- Có một chính sách mà nhiễu tại chỗ ít sai hơn: cấm huyết áp ≤ 0 (7,8% so với 45,9%). Lý do là nó gần như luôn báo trượt, vì tổng của bốn nhiễu đã chặn dưới 0 hiếm khi bằng 0. Ở luật cùng loại mà đáp án là đạt (cấm tuổi < 18) nó sai 91,9%, DSV+ 44,2%. Cả hai đều không dùng được cho loại luật này, xem 8c.
- Đây là chúng tôi áp cơ chế nhiễu của bài B lên chính sách của mình; bài B không nói cách gộp số của nhiều nơi, phép cộng là cách hiểu của chúng tôi.

**8c. Luật không dung thứ.** Có đúng 1 bệnh nhân (ở VA) có huyết áp bằng 0. Xác suất kết luận sai nhỏ nhất đạt được khi phân biệt 0 với 1 dòng vi phạm:

| ε của số đếm | 0,1 | 0,2 | 0,5 | 1 | 2 | 3 | 5 |
|---|---|---|---|---|---|---|---|
| Cận dưới 1/(1+e^ε) | 47,5% | 45,0% | 37,8% | 26,9% | 11,9% | 4,7% | 0,7% |
| DSV+, một nhiễu | 47,5% | 45,0% | 37,7% | 26,9% | 12,0% | 4,6% | 0,7% |
| Nhiễu tại chỗ, ngưỡng tốt nhất | 49,2% | 48,4% | 46,0% | 41,4% | 31,6% | 22,4% | 10,4% |
| Gộp an toàn chính xác | 0,0% | 0,0% | 0,0% | 0,0% | 0,0% | 0,0% | 0,0% |

DSV+ một nhiễu chạm đúng cận dưới của mục 5.6, tức không cơ chế ε-DP nào tốt hơn. Ngay cả vậy vẫn sai 45% ở ε = 0,2 (mặc định mỗi phép kiểm trong lược đồ gốc của bài B), nên luật loại này phải dùng gộp an toàn chính xác.

**8d. Theo số bên** (một số đếm, ε = 0,2): sai số của nhiễu tại chỗ tăng từ 9,9 dòng (2 bên) lên 80,3 dòng (128 bên), đúng `√(2P)/ε`. DSV+ giữ nguyên khoảng 7,1 dòng.

**8e. Chi phí:** 178 khoá, mỗi bệnh viện gửi 1,4 kB và tính dưới 0,5 ms. Với một triệu khoá và 16 bên: 8 MB và 0,2 s mỗi bên. Đo trên một máy, chưa tính mạng và trao khoá.

Hình: `figures/tn8_federated.png`.

### TN9. Chính sách nhiều cột trên một trạng thái chung
Thêm **một** luật SPARQL (`rules_ext/JointMetric.sparql`) vào planner của bài báo là có sáu chỉ số mới: k-ẩn danh, duy nhất, chênh lệch nhân khẩu, độ chính xác và lợi thế suy luận thuộc tính, sai số phụ thuộc hàm. Mã planner không đổi.

**9a. Độ đúng.** 300 bảng ngẫu nhiên, 6 chỉ số, đáp án từ thư viện độc lập (fairlearn, pycanon, cây quyết định của scikit-learn, pandas): **1.800/1.800 khớp**. Chia mỗi bảng thành 2 đến 5 phần rồi gộp trạng thái: 300/300 bảng cho đúng trạng thái của cả bảng. Phép thử này không có hai chính sách trên cùng tập cột nên đã bỏ sót lỗi đè nhau nêu ở đầu tài liệu; `src/test_ext.py` thử riêng trường hợp đó trên 300 bảng, so với pandas và với cách chạy từng chính sách.

**9b. Tốc độ** (4 luật của bài báo và 5 chính sách nhiều cột, trung vị 3 lần, giây, DuckDB 4 luồng, trong một tiến trình đã khởi động, nên không trộn với bảng TN1):

| Số dòng | 4 luật, một lần quét | 9 chính sách, một lần quét | 9 chính sách, 9 lần quét | 9 chính sách, pandas |
|---|---|---|---|---|
| 343.552 | 0,11 | **0,25** | 0,86 | 0,71 |
| 5.496.832 | 0,68 | **2,63** | 5,10 | 12,16 |
| 21.987.328 | 2,49 | **9,84** | 15,76 | 46,90 |

Một lần quét nhanh hơn chín lần quét 1,6 lần ở cỡ lớn nhất, ít hơn nhiều so với tỉ lệ 9:1, vì phần lớn thời gian là gom nhóm. Kết luận khớp pandas ở mọi cỡ.

**9c. Lưu vết.** Bài báo đã lưu kế hoạch, mã và kết luận true/false vào đồ thị tri thức. DSV+ ghi thêm vào nút `tb:Report` sẵn có: câu truy vấn đã sinh, băm của trạng thái, giá trị đo được và 5 dòng vi phạm đầu tiên. Một truy vấn SPARQL trả lời được "chính sách nào trượt, đo được bao nhiêu, dòng nào vi phạm" (`exp9_trace.csv`). Ở 343.552 dòng, kiểm tra mất 0,23 s, ghi vết mất thêm 0,11 s vì phải quét lại để lấy dòng vi phạm; mỗi lượt thêm 36 bộ ba.

**9d. Khung nhìn tuân thủ.** Bài báo để lại hướng "biến đổi dữ liệu để đạt chính sách". DSV+ sinh khung nhìn SQL từ chính đặc tả đã dùng để kiểm tra. Trên 920 bệnh nhân, 6 chính sách đang trượt cả 6; sau một lượt sửa đạt cả 6, còn 671 dòng. Cái giá là mất 27% số dòng, nên việc chọn sửa hay không vẫn thuộc về con người.

### TN10. Ảnh DICOM
Chính sách ẩn danh p1 trên `0002.DCM` của bài báo. Chuẩn DICOM cho phép ẩn danh mã bệnh nhân bằng cách để giá trị độ dài 0 [13].

| Cách xử lý thẻ PatientID | Đáp án | Mã gốc | DSV+ |
|---|---|---|---|
| Còn mã bệnh nhân | chưa ẩn danh | đúng | đúng |
| Để giá trị độ dài 0, giữ thẻ | đã ẩn danh | **sai** | đúng |
| Xoá hẳn thẻ | đã ẩn danh | đúng | đúng |

DSV+ đọc phần đầu tệp thành bảng (mỗi tệp một dòng, thẻ độ dài 0 là ô rỗng), nên dùng lại cùng bộ kiểm tra và cùng cách gộp như dữ liệu bảng. Về tốc độ thì không hơn: 2.000 tệp mất 0,94 s, mã gốc 1,03 s.

### TN11. Gộp an toàn khi có bên vắng hoặc thông đồng (M2, M3, M4)
Bài B có một ưu điểm mà bản trước của DSV+ không có: các nơi không cần cùng trực tuyến. Ở bản trước, chỉ cần một trong bốn bên biến mất thì tổng thành số vô nghĩa (đúng 0/100 lần thử). Bản mới cài giao thức hai lớp mặt nạ của Bonawitz et al. [10]: khoá cặp X25519, mặt nạ ChaCha20, chia bí mật Shamir, mảnh khoá được mã hoá khi đi qua máy chủ (`src/fedsafe.py`).

**11a. Đúng.** 600 lần chạy ngẫu nhiên, 3 đến 10 bên, ngưỡng và bên mất (trước hoặc sau khi gửi) chọn ngẫu nhiên: đủ ngưỡng thì **262/262** lần cho đúng tổng của các bên đã gửi (không phải của mọi bên; phần thiếu xử lý ở TN12f), không đủ thì **338/338** lần từ chối. Không lần nào ra số sai.

**11b. Chi phí** (trung vị 3 lần, 1.000 khoá; bộ 10 chính sách ở TN12 cần chưa đến 1.000 khoá):

| Số bên | Mỗi bên tính | Máy chủ, không ai mất | Máy chủ, mất 1/4 số bên | Mỗi bên gửi |
|---|---|---|---|---|
| 4 | 0,5 ms | 0,1 ms | 0,2 ms | 8,8 kB |
| 16 | 2,2 ms | 0,7 ms | 3,1 ms | 11,3 kB |
| 32 | 4,4 ms | 3,6 ms | 12,9 ms | 14,8 kB |
| 64 | 8,8 ms | 26,6 ms | 60,6 ms | 21,6 kB |

Với 100.000 khoá, 64 bên, mất 16 bên: mỗi bên 22 ms, máy chủ 300 ms, mỗi bên gửi 0,8 MB. Chưa tính mạng.

**11c. Riêng tư thật khi thiếu phần nhiễu.** ε thật tính trực tiếp từ hàm khối của nhiễu, với ε danh nghĩa 0,2:

| Số bên | Bên vắng hoặc thông đồng | Bản trước: góp NB(1/P) | Bản mới: góp NB(1/h), h = P/2 | Độ lệch chuẩn bản mới, đo (công thức) | Nhiễu tại chỗ, công thức |
|---|---|---|---|---|---|
| 4 | 0 | **0,200** | ≤ 0,200 | 10,0 (10,0) | 14,1 |
| 4 | 1 | **0,395** | ≤ 0,200 | 8,6 (8,6) | 12,2 |
| 4 | 2 | **0,765** | ≤ 0,200 | 7,1 (7,1) | 10,0 |
| 32 | 0 | **0,200** | ≤ 0,200 | 9,9 (10,0) | 40,0 |
| 32 | 1 | **0,218** | ≤ 0,200 | 9,8 (9,8) | 39,4 |
| 32 | 8 | **0,395** | ≤ 0,200 | 8,6 (8,6) | 34,6 |
| 32 | 16 | **0,765** | ≤ 0,200 | 7,1 (7,1) | 28,3 |

Vậy bản trước hứa nhiều hơn những gì nó bảo đảm. Bản mới giữ đúng ε với giá là nhiễu lớn hơn √2 lần khi mọi bên đều có mặt (h = P/2), vẫn nhỏ hơn nhiễu tại chỗ.

**11d. Lấy VÀ sai theo chiều nào** (1.500 bảng ngẫu nhiên, mỗi bảng 2 đến 4 nơi):

| Chính sách | Có nơi trượt nhưng hợp đạt | Mọi nơi đạt nhưng hợp trượt |
|---|---|---|
| tỉ lệ đầy đủ >= 85% | 520 | 0 |
| không dung thứ | 0 | 0 |
| k-ẩn danh >= 5 | 1038 | 0 |
| chênh lệch nhân khẩu <= 0,1 | 503 | 56 |
| lợi thế suy luận <= 10 | 624 | 60 |

Đúng như M2: luật không dung thứ không sai chiều nào; tỉ lệ và k-ẩn danh chỉ sai theo chiều "quá khắt khe"; công bằng và suy luận thuộc tính sai theo cả hai chiều.

### TN12. Kết quả so với bài B có đứng vững không (M5, M6, M7)
**Thiết kế.** Mười chính sách cùng cơ cấu với TN8, chạy trên UCI (920 bệnh nhân, 4 nơi) và trên dữ liệu COVID-19 Mexico (8.830.345 hồ sơ, 32 bang). Các nơi được mô phỏng trên một máy; ε ghi trong các bảng 12a đến 12c là của cả báo cáo; B1 đến B5 là cơ chế nhiễu của bài B do chúng tôi cài lại và cộng qua các nơi, không phải số của bài B. Bài B được thử với năm cấu hình, gồm cả những cấu hình có lợi hơn mã của họ. Kết luận thật trên hợp của Mexico:

| Chính sách | Giá trị trên hợp | Hợp | Số bang đạt | VÀ của 32 bang |
|---|---|---|---|---|
| đủ INDIGENA >= 90% | 91,93 | đạt | 28/32 | trượt (**khác**) |
| đủ NEUMONIA >= 90% | 98,62 | đạt | 31/32 | trượt (**khác**) |
| đủ DIABETES >= 90% | 99,34 | đạt | 32/32 | đạt |
| cấm EDAD > 120 | 3641 | trượt | 20/32 | trượt |
| cấm chết trước khi nhập viện | 74 | trượt | 10/32 | trượt |
| cấm nam mang thai | 0 | đạt | 32/32 | đạt |
| k-ẩn danh (tuổi, giới) >= 5 | 93 | đạt | 4/32 | trượt (**khác**) |
| k-ẩn danh (tuổi, giới, cơ sở) >= 5 | 1 | trượt | 0/32 | trượt |
| chênh tỉ lệ nhập viện theo giới <= 0,1 | 0,02 | đạt | 32/32 | đạt |
| lợi thế đoán tử vong từ nhập viện <= 10 điểm | 0 | đạt | 32/32 | đạt |

Dữ liệu thật có lỗi thật: 3.641 người được ghi trên 120 tuổi, lớn nhất 266; 3.527 trong số đó nằm ở Thành phố Mexico. 74 người có ngày mất trước ngày nhập viện.

**12a. Tỉ lệ kết luận sai** (400 lần thử mỗi ô). Một con số trung bình trên mười chính sách, như ở TN8, trộn hai loại khác hẳn nhau, nên tách ra:

*Chính sách có khoảng cách tới ngưỡng* (độ đầy đủ, chênh lệch nhân khẩu, lợi thế suy luận; 5 chính sách):

| Cơ chế | UCI, ε = 0,5 | UCI, ε = 1 | UCI, ε = 2 | Mexico, ε = 0,5 | Mexico, ε = 1 | Mexico, ε = 2 |
|---|---|---|---|---|---|---|
| B1. Nhiễu tại chỗ, đúng cách chia ô trong mã của bài B | 24,8% | 18,1% | 10,5% | 19,6% | 19,9% | 19,8% |
| B2. B1, thêm xoá số < 50 (mặc định của họ) | 26,1% | 17,5% | 8,7% | 19,4% | 19,4% | 18,8% |
| B3. Nhiễu tại chỗ, không chia theo ô | 20,7% | 11,8% | 2,4% | 19,9% | 19,9% | 19,8% |
| B4. B3, bỏ chặn dưới 0 (có lợi hơn cho bài B) | 20,3% | 10,7% | 2,4% | 8,6% | 9,3% | 9,3% |
| B5. B4, thêm bỏ ô nhỏ hơn mức nhiễu | 42,5% | 12,2% | 2,2% | 0,3% | 0,0% | 0,1% |
| D1. DSV+ như ở TN8 | 9,8% | 2,5% | 0,0% | 9,4% | 7,8% | 8,8% |
| D2. DSV+, chịu được 1/4 số bên vắng hoặc thông đồng | 11,2% | 2,8% | 0,2% | 8,7% | 8,4% | 8,1% |
| **D3. D1, thêm bỏ ô nhỏ hơn mức nhiễu** | 11,5% | 2,0% | 0,3% | 0,1% | 0,2% | 0,1% |

*Chính sách mà một bệnh nhân lật được* (điều cấm không dung thứ, k-ẩn danh; 5 chính sách). Tên này nói về loại luật trong trường hợp xấu nhất, không phải về từng bảng: ví dụ `cấm chol ≤ 0` trên UCI có 172 dòng vi phạm nên trên thực tế gần như không cơ chế nào sai (nhiều nhất 1%):

| Cơ chế | UCI, ε = 0,5 | UCI, ε = 1 | UCI, ε = 2 | Mexico, ε = 0,5 | Mexico, ε = 1 | Mexico, ε = 2 |
|---|---|---|---|---|---|---|
| B1. Nhiễu tại chỗ, đúng cách chia ô trong mã của bài B | 58,5% | 56,6% | 55,1% | 40,0% | 40,0% | 40,0% |
| B2. B1, thêm xoá số < 50 (mặc định của họ) | 60,8% | 59,8% | 60,0% | 39,1% | 38,5% | 39,5% |
| B3. Nhiễu tại chỗ, không chia theo ô | 30,0% | 25,8% | 20,6% | 40,0% | 40,0% | 40,0% |
| B4. B3, bỏ chặn dưới 0 (có lợi hơn cho bài B) | 33,5% | 28,6% | 24,4% | 19,4% | 18,9% | 19,1% |
| B5. B4, thêm bỏ ô nhỏ hơn mức nhiễu | 48,5% | 58,0% | 58,6% | 36,6% | 33,1% | 30,2% |
| D1. DSV+ như ở TN8 | 25,8% | 21,1% | 19,5% | 25,6% | 27,4% | 28,9% |
| D2. DSV+, chịu được 1/4 số bên vắng hoặc thông đồng | 29,4% | 21,6% | 19,2% | 23,3% | 26,7% | 28,8% |
| **D3. D1, thêm bỏ ô nhỏ hơn mức nhiễu** | 53,2% | 60,6% | 58,1% | 30,2% | 29,6% | 29,4% |

- **Loại thứ nhất, dữ liệu nhỏ:** DSV+ hơn rõ khi so cùng cấu hình. UCI, ε = 1: cùng giữ ô nhỏ, D1 sai 2,5% và B4 sai 10,7%; cùng bỏ ô nhỏ, D3 sai 2,0% và B5 sai 12,2%. Kết quả này chỉ cho 5 chính sách của bảng thứ nhất. Với 5 chính sách của bảng thứ hai, cũng ở UCI và ε = 1, D1 sai 21,1% và B4 28,6%, còn D3 sai 60,6% và B5 58,0%: bỏ ô nhỏ làm cả hai bên tệ hơn, vì nó che mất chính các nhóm nhỏ mà k-ẩn danh phải tìm.
- **Loại thứ nhất, dữ liệu lớn:** khi cả hai cùng bỏ ô nhỏ hơn mức nhiễu (B5 và D3) thì đều gần 0. Giữ ô nhỏ thì B4 sai 9,3% và D1 7,8% ở ε = 1, còn ở ε = 0,5 thì ngược lại, 8,6% và 9,4%, nên không bên nào hơn rõ. Toàn bộ phần sai này đến từ một chính sách, chênh lệch tỉ lệ nhập viện theo giới, vì nhóm ma: một nhóm giới tính không có ai được nhiễu cho vài người, và tỉ lệ nhập viện của nhóm đó là ngẫu nhiên.
- **Loại thứ hai:** không cơ chế DP nào đáng tin trên mọi bảng, và DSV+ có lúc còn sai nhiều hơn (Mexico, ε = 2: D1 28,9% so với B4 19,1%). Từng luật thì khác nhau nhiều: `cấm EDAD > 120` không cơ chế nào sai, còn `cấm nam mang thai` sai gần một nửa. Cận dưới ở M5 áp cho *ít nhất một trong hai* bảng của một cặp, không áp cho từng bảng hay cho các số trung bình ở đây. DSV+ nay chọn gộp chính xác cho loại này theo loại luật (`fedsafe.release`) và sai 0% khi đủ mọi bên; đổi lại, **kết luận công bố không có bảo đảm DP**.

**12b. Theo cỡ dữ liệu.** Lấy một ngày (27.621 người), một tuần, một tháng, cả năm của Mexico, ε = 2, loại thứ nhất: D3 sai 0,1%, 0,1%, 0,1%, 0,2%; B5 sai 0,1%, 0,1%, 0,1%, 0,3%. Từ khoảng 27 nghìn người trở lên, bộ chính sách này không còn phân biệt được hai cách.

**12c. Đúng loại phép kiểm của bài B** (tỉ lệ dòng lỗi so với ngưỡng cảnh báo 10%, 6 phép kiểm):

| Dữ liệu | Cơ chế | ε = 0,5 | ε = 1 | ε = 2 | ε = 3 |
|---|---|---|---|---|---|
| UCI | tại chỗ | 12,37% | 2,44% | 0,09% | 0,00% |
| UCI | DSV+ | 1,86% | 0,16% | 0,00% | 0,00% |
| Mexico | tại chỗ | 0,00% | 0,00% | 0,00% | 0,00% |
| Mexico | DSV+ | 0,00% | 0,00% | 0,00% | 0,00% |

Ở ε mặc định của họ (3) hai bên đều sai 0%. **Với mục đích mà bài B đặt ra, cơ chế của họ là đủ tốt**; với loại phép kiểm này, trên hai bộ dữ liệu đã thử, DSV+ chỉ hơn khi dữ liệu nhỏ và ε nhỏ.

**12d. Khoảng cách tới ngưỡng cần có để sai không quá 5%** (số dòng, ε = 0,2 mỗi số đếm). Đây là phát biểu không phụ thuộc vào bộ dữ liệu hay cách chọn chính sách:

| Số bên | Nhiễu tại chỗ, đo (công thức) | DSV+, đo (công thức) | Tỉ số | √P | Cận dưới của mọi cơ chế DP, mỗi phía |
|---|---|---|---|---|---|
| 2 | 16,4 (16,4) | 11 (11,5) | 1,5 | 1,4 | 7,4 |
| 4 | 23,0 (23,3) | 11 (11,5) | 2,1 | 2,0 | 7,4 |
| 8 | 32,9 (32,9) | 11 (11,5) | 3,0 | 2,8 | 7,4 |
| 16 | 46,3 (46,5) | 12 (11,5) | 3,9 | 4,0 | 7,4 |
| 32 | 65,6 (65,8) | 12 (11,5) | 5,5 | 5,7 | 7,4 |
| 225 | 183,3 (174,5) | 12 (11,5) | 15,3 | 15,0 | 7,4 |

Dòng cuối là 225 cặp (bang, hệ thống y tế) có thật. Với 32 bang, nhiễu tại chỗ cần cách ngưỡng khoảng 66 dòng, DSV+ 12 dòng. Cột DSV+ ở đây là trường hợp h = P (mọi bên góp nhiễu trung thực). Nếu đặt h = P/2 để chịu được một nửa số bên vắng hoặc thông đồng, DSV+ cần 17 dòng khi mọi bên có mặt (tính từ hàm khối, `fedsafe.gap`), tức vẫn ít hơn nhiễu tại chỗ khoảng 3,9 lần ở 32 bang, và 1,4 lần ở 4 bên. So với 920 bệnh nhân thì khác biệt này lớn, so với 8,8 triệu hồ sơ thì không đáng kể.

Hình: `figures/tn12_robust.png`.

**12e. Chặn dưới 0 ở từng nơi làm lệch số đếm** (M6). Một nhóm có đúng 1 người, đáng ra phải làm k-ẩn danh (k = 5) trượt. Ở 32 bên và ε = 1 mỗi ô, trung bình số công bố là 16,7 người (công thức M6: 16,7), và vi phạm bị che 99,9% số lần; không chặn dưới thì 32,9%; DSV+ 1,4%. Bài B không cộng số của nhiều nơi, nên đây là cảnh báo cho ai muốn cộng.

**12f. Kết luận khi thiếu bên** (M7). Bỏ từng nơi hoặc nhiều nơi, chỉ biết chặn trên số dòng của phần thiếu (đúng, hoặc rộng gấp đôi). DSV+ trả lời đạt, trượt, hoặc chưa đủ căn cứ:

| Dữ liệu | Số lần hỏi | Trả lời dứt khoát | Trong đó sai | Nếu bỏ qua phần thiếu mà cứ kết luận thì sai |
|---|---|---|---|---|
| UCI | 320 | 11,2% | **0** | 48 |
| Mexico | 10.640 | 43,5% | **0** | 14 |

Với UCI, thiếu một trong bốn bệnh viện là thiếu 13% đến 33% dữ liệu, nên phần lớn câu trả lời phải là chưa đủ căn cứ. Với Mexico, thiếu một bang vẫn kết luận được 75% số câu hỏi.

### TN13. Bốn luật của TN1 trên dữ liệu thật, không nhân bản
TN1 theo bài báo nên nhân đôi 671 dòng nhiều lần; mỗi cột chỉ có vài trăm giá trị khác nhau. TN13 dùng 8.830.345 dòng thật, 40 cột, 8.830.345 mã hồ sơ khác nhau (tệp CSV 1,43 GB). Chỉ đổi tên hai cột để mã gốc chạy nguyên vẹn.

| Công cụ | Thời gian, trung vị (nhỏ nhất đến lớn nhất) | So với mã gốc | Bộ nhớ đỉnh |
|---|---|---|---|
| Mã gốc của bài báo | 86,1 s (85,4 đến 88,1) | 1,0 lần | 12,9 GiB |
| Pandera | 47,7 s (47,4 đến 49,2) | 1,8 lần | 12,4 GiB |
| Great Expectations | 25,8 s (25,1 đến 29,3) | 3,3 lần | 11,9 GiB |
| pandas viết tay | 22,7 s (22,3 đến 22,7) | 3,8 lần | 12,4 GiB |
| DSV+ pandas | 9,9 s (9,8 đến 10,1) | 8,7 lần | 0,2 GiB |
| DSV+ DuckDB, 1 luồng | 7,8 s (7,4 đến 7,8) | 11,0 lần | 0,3 GiB |
| DSV+ DuckDB, 4 luồng | 2,3 s (2,2 đến 2,4) | 37,5 lần | 0,5 GiB |

Thời gian trong bảng gồm đọc CSV và kiểm tra. Tính cả khởi động và lập kế hoạch thì mã gốc 89,8 s, DSV+ DuckDB 4 luồng 3,9 s, tức 23,0 lần thay vì 37,5 lần; DSV+ pandas 11,4 s, tức 7,9 lần thay vì 8,7 lần.

Cả bảy cho cùng kết luận ở cả ba lần đo. Thứ tự và khoảng cách giống TN1, nên kết luận về tốc độ không phải do dữ liệu nhân bản.

## 7. So sánh định tính
| Tiêu chí | Bài báo | DSV+ | RDF + SHACL | Great Expectations | Pandera | Deequ [1, 2] |
|---|---|---|---|---|---|---|
| Luật lấy từ chính sách ODRL | có | có | viết shape riêng | viết suite riêng | viết schema riêng | viết kiểm tra riêng |
| Chuyển dữ liệu sang RDF | không | không | có | không | không | không |
| Lưu vết kế hoạch và mã trong đồ thị tri thức | có | có, thêm số đo và dòng vi phạm | báo cáo RDF | không | không | không |
| Dữ liệu không phải bảng (DICOM, mô hình ML) | có mẫu | DICOM: có; mô hình ML: dùng nhãn dự đoán trong bảng | qua siêu dữ liệu | không thử | không thử | không |
| Nền chạy | pandas | pandas, DuckDB, cuDF | pySHACL, Jena, TopBraid, rudof | pandas, Spark, SQL [5] | pandas, Polars, Ibis, PySpark và khác [6] | Spark |
| Cập nhật khi thêm dữ liệu | quét lại | cộng dồn trạng thái | quét lại | không thử | không thử | cộng dồn trạng thái |

Great Expectations và Pandera là công cụ trưởng thành và **cho cùng độ đúng** trong TN2B. Điều chúng không có là đường đi từ chính sách ODRL tới kiểm tra, và đó mới là đóng góp chính của bài báo. Hướng biên dịch SHACL sang SQL (Jakubowski và Van den Bussche, 2024 [4]) gợi ý rằng một phần chi phí của SHACL đến từ bộ máy thực thi chứ không chỉ từ ngôn ngữ; TN6 xác nhận điều này: đổi pySHACL sang Jena hoặc TopBraid giảm thời gian 13 đến 15 lần. Hướng biên dịch sang SQL vẫn cần dữ liệu ở dạng RDF và chúng tôi chưa đo.

Năm 2026 nhóm tác giả có bài tiếp theo gửi W3C ODRL Workshop [7], đề xuất hồ sơ DQVP cho chính sách chất lượng: nhiều ràng buộc là phép hội, có tên cột đích và bộ lọc dòng. Cách hiểu phép hội ở mục 5.3 khớp với đề xuất đó.

So với hai bài ở mục 4:

| Tiêu chí | Bài báo gốc | Bài A [8] | Bài B [9] | DSV+ |
|---|---|---|---|---|
| Kiểm tra chính sách trước khi chạy | không | hợp chuẩn và mâu thuẫn | không | mâu thuẫn, luôn đúng, thừa, ngược chiều; hợp chuẩn thì giao cho công cụ A |
| Kiểm tra dữ liệu | có, sinh từ chính sách | không | có, viết tay | có, sinh từ chính sách |
| Kết luận chung cho nhiều nơi | không | không | không nêu cách gộp | có, đúng bằng khi gom dữ liệu |
| Bảo vệ kết quả gửi đi | không | không áp dụng | nhiễu Laplace tại chỗ | gộp an toàn, thêm một nhiễu nếu cần |
| Hoạt động khi một bên mất kết nối | không áp dụng | không áp dụng | **có**, không cần các bên cùng trực tuyến | có, nếu còn đủ ngưỡng t bên trả lời ở vòng cuối; không đủ thì từ chối (TN11) |
| Mức hoàn thiện | nguyên mẫu | gói npm, bản thử trên web | **TRL 7 theo nhóm tác giả**, có giao diện quản trị | nguyên mẫu |

## 8. Giới hạn
- Các phép đo tốc độ, trừ TN13, dùng một bộ dữ liệu nhân bản từ 671 dòng. Dữ liệu lặp có lợi cho nén và từ điển chuỗi của mọi công cụ, và làm mọi nhóm k-ẩn danh to lên, nên ở TN9b chỉ thời gian là có nghĩa.
- TN3 mô phỏng bằng p1 nhân bản như bài báo, không phải chính sách thật đa dạng.
- DSV+ hỗ trợ p1, p2, p3, p5 và DICOM. Với p4, DSV+ tính công bằng từ nhãn dự đoán có sẵn trong bảng, chưa chạy mô hình pycaret của bài báo. p1v2 được thay bằng lợi thế suy luận thuộc tính, là một định nghĩa khác, không phải bản chạy nhanh hơn của p1v2.
- Trạng thái lớp 2 lớn theo số nhóm. Kiểm tra tính duy nhất của một cột khoá trên bảng N dòng cần N ô.
- Giá trị không phải số trong cột so sánh số được coi là rỗng, trong khi mã gốc báo lỗi.
- Gộp an toàn (TN11) giả định các bên và máy chủ làm đúng giao thức nhưng tò mò. Máy chủ gian lận, ví dụ báo cho mỗi bên một danh sách bên còn khác nhau, cần thêm vòng ký xác nhận trong [10], chưa cài. Khoá công khai được coi là đúng của từng bên. Bộ sinh nhiễu dùng numpy, không phải bộ sinh ngẫu nhiên mật mã. Miền giá trị phải công khai trước, và đó là điều kiện của bảo đảm DP. Ở TN8 bản đầu, danh sách loại đau ngực (`cp`) được lấy từ chính dữ liệu, nằm ngoài bảo đảm này; nay thay bằng danh sách mã cố định của bộ UCI, và số đo không đổi. Giá trị nằm ngoài miền làm giao thức báo lỗi, bản thân việc báo lỗi cũng là một thông tin.
- Gộp chính xác vẫn lộ tổng cho máy chủ, kể cả ô nhỏ, và kết luận công bố từ đó không được DP bảo vệ. Công bố nhiều lần trên các tập bên khác nhau có thể làm lộ phần chênh lệch.
- Giao thức cần ít nhất t bên trả lời ở vòng cuối. Cách của bài B không cần các bên cùng trực tuyến, đó vẫn là ưu điểm của họ.
- TN8, TN11 và TN12 mô phỏng các bên trên một máy. Tỉ lệ sai ở TN8 và TN12a phụ thuộc khoảng cách từ số đo đến ngưỡng, nên không suy ra cho bộ chính sách khác; phát biểu dùng chung được là TN12d và mệnh đề M5.
- Các chính sách trên dữ liệu Mexico được chọn sau khi đã xem thống kê từng cột. Các bên ở đó là bang, không phải bệnh viện, vì dữ liệu công khai không có mã bệnh viện.
- Mệnh đề về đại số khoảng (mục 5.5) coi đại lượng là số thực. Với số nguyên như cỡ nhóm, luật `> 4` và `< 5` không thể thoả nhưng lint không báo.
- Chiều tốt của chỉ số do chúng tôi khai báo; phép thử hai bảng đối cực phụ thuộc cách dựng bảng.
- Các ca kiểm thử TN2 do nhóm tự thiết kế, nên 24/24 cho thấy cài đặt đúng đặc tả, không phải bằng chứng cho mọi chính sách ODRL.
- GPU: chỉ một loại GPU (T4) và một lần chạy notebook. Bộ nhớ GPU không được đo, và phiên bản cuDF không được ghi lại. cuDF đọc cả hai cột vào bộ nhớ GPU chứ không theo khối, nên bảng lớn hơn bộ nhớ GPU cần cách làm khác. Tệp CSV đã nằm sẵn trong bộ đệm của hệ điều hành, như ở mọi phép đo TN1.

## 9. Cách chạy
`extension_kaggle.ipynb` tự chứa mọi script: bật Internet, chọn GPU T4 x2, **Save & Run All**. Lượt chạy đầy đủ trên Kaggle ngày 25/12/2026 nằm trong `kaggle/`: `results/` là tệp thô nguyên trạng, `log_kaggle.json` là nhật ký, `figures/` được vẽ lại từ tệp thô bằng `src/report.py` hiện tại (hình planner của lượt chạy đó có vẽ kèm đường của bài báo, dễ gây hiểu nhầm nên không dùng). Notebook trong thư mục này chỉ khác bản đã chạy ở phần vẽ hình và chú thích.

Chạy từng phần: `bash src/run_exp3.sh`, `bash src/run_exp1.sh 15`, `python src/exp2_correctness.py a`, `python src/exp4_fusion.py a 11 3`, rồi `python src/report.py`. Các bước kiểm tra lại: `python src/check_fullscan.py tools 15 last_row 1`, `... gx 9,11,13,15`, `... cause 13 5496832`; planner chạy một mình: `python src/exp3_planner.py own 90 head,nov2024,DSV+ 1 seq_own_90.csv`. `make_notebook.py` đóng gói lại notebook từ `src/`.

TN6 đến TN10 được thêm sau lượt chạy Kaggle nên không nằm trong notebook; chạy từ `src/` trên máy X: `exp6_tools.py run|faults` (cần Jena, TopBraid, Deequ và ba môi trường Python riêng, đường dẫn ở biến `EXT_TOOLS`), `exp7_lint.py` (cần `odrl-validator`, biến `EXT_JS`), `exp8_federated.py 2000`, `exp9_joint.py check|time|remedy|trace`, `exp10_dicom.py`. Phần mở rộng nằm trong `src/dsvx.py` và `src/rules_ext/JointMetric.sparql`. `src/dsvplus.py` khác bản trong notebook một dòng (ánh xạ tên cột cho hai thuộc tính mới); kiểm tra lại 32/32 kế hoạch vẫn trùng với planner gốc.

TN11 đến TN13 cũng chạy từ `src/`: `exp11_secure.py`, `exp12_robust.py 400` (tự tải 1,43 GB dữ liệu Mexico về `EXT_WORK`), `exp12_robust.py 400 f` cho riêng 12f (hạt giống chạy lại từ đầu nên bộ bang bị bỏ khác với lượt chạy đủ; cả hai lượt đều 0 kết luận sai), rồi `exp13_real.py 3`. Giao thức và nhiễu nằm trong `src/fedsafe.py` (cần gói `cryptography` và `scipy`). Kiểm thử: `python test_ext.py`.

## Tài liệu
1. Schelter et al., *Automating Large-Scale Data Quality Verification*, PVLDB 11(12), 2018. https://www.vldb.org/pvldb/vol11/p1781-schelter.pdf
2. Schelter et al., *Differential Data Quality Verification on Partitioned Data*, ICDE 2019. https://cdn.amazon.science/65/22/91b90cfe4f85a6cc995e4d9d3f22/differential-data-quality-verification-for-partitioned-data.pdf
3. W3C, *ODRL Information Model 2.2*, mục 2.5 và 2.6.2. https://www.w3.org/TR/odrl-model/ ; bản nháp ngữ nghĩa hình thức: https://w3c.github.io/odrl/formal-semantics
4. Jakubowski, Van den Bussche, *Compiling SHACL into SQL*, LNCS 15232, 2024. https://documentserver.uhasselt.be/bitstream/1942/45507/2/baltimore.pdf
5. Great Expectations, tài liệu kết nối dữ liệu. https://docs.greatexpectations.io/docs/core/connect_to_data/
6. Pandera, thư viện được hỗ trợ. https://pandera.readthedocs.io/en/stable/supported_libraries.html
7. Hmimou et al., *Bringing Data Quality to ODRL: From Policy to Validation*, W3C ODRL Workshop 2026. https://www.w3.org/2026/ODRLWS/PP/09-hmimou-DQVP.pdf
8. Molino-Peña, Slabbinck, García, Ruiz-Cortés, Esteves, *Automated Validation of ODRL Policies for Usage Control and Data Spaces*, NXDG 2026, CEUR-WS 4327. https://ceur-ws.org/Vol-4327/paper6.pdf ; mã: https://github.com/odrl-force/odrl-validator
9. Tomášik, Kussel, Dudová, Kacová, Hrstka, Lablans, Holub, *Privacy-preserving data quality assessment for federated health data networks*, BMC Medical Informatics and Decision Making 26:49, 2026. https://pmc.ncbi.nlm.nih.gov/articles/PMC12918291/ ; mã: https://github.com/BBMRI-cz/data-quality-agent
10. Bonawitz et al., *Practical Secure Aggregation for Federated Learning on User-Held Data*, 2016. https://arxiv.org/abs/1611.04482
11. *Infinitely Divisible Noise for Differential Privacy: Nearly Optimal Error in the High ε Regime*, 2025 (chia nhiễu Laplace rời rạc thành các phần nhị thức âm). https://arxiv.org/abs/2504.05202
12. Janosi, Steinbrunn, Pfisterer, Detrano, *Heart Disease*, UCI Machine Learning Repository, 1988, CC BY 4.0. https://doi.org/10.24432/C52P4X
13. DICOM PS3.15, phụ lục E, bảng E.1-1: Patient ID có mã xử lý Z/D, Z là thay bằng giá trị độ dài 0 hoặc giá trị giả. https://dicom.nema.org/medical/dicom/2024c/output/chtml/part15/chapter_E.html
14. Secretaría de Salud (Mexico), *Datos abiertos COVID-19*, năm 2021, bản đăng lại trên Hugging Face. https://huggingface.co/datasets/dashelruiz/covid-19-mexico
15. Serendipia, *Guía para entender los datos de COVID-19 de la Secretaría de Salud de México* (nghĩa của các cột và mã). https://serendipia.digital/covid19-mx/guia-para-entender-los-datos-de-covid-19-de-la-secretaria-de-salud-de-mexico/
