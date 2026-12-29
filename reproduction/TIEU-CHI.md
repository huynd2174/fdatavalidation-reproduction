# Tiêu chí "tái hiện được", viết trước khi đo

Viết ngày 29/12/2026, trước khi các lần đo chính thức bắt đầu; thời điểm commit của tệp này là bằng chứng. Tiêu chí không được sửa sau khi có kết quả. Nếu phải sửa vì lỗi, phần sửa được ghi thêm ở cuối.

## Cách đo
- **Mã:** hai script của Hình 14b là nguyên bản của tác giả (`framework_benchmark.py` ở commit `4819bfd`, `shacl_benchmark.py` ở commit `9b88655`). Hình 14c dùng planner và khối lệnh bấm giờ của tác giả ở commit `c5f519e`. Bảng 2 và Hình 12 dùng mã công bố sau khi sửa ba lỗi (`PATCHES` trong `common.py`). Hình 13a dùng commit `fe91780`.
- **Máy và số lần chạy, chốt trước:**

| Thực nghiệm | Máy Linux của GitHub, Python dựng như của tác giả | Máy Intel thế hệ 8 (Core i7-8700B, cùng thế hệ với i5-8350U), macOS | Cùng loại máy Intel, máy ảo Linux, Python như của tác giả |
|---|---|---|---|
| Hình 14b | 9 máy x 3 lần | 3 máy x 3 lần | 1 máy x 3 lần |
| Hình 14c | 3 máy, đủ 100 điểm | 1 máy x 2 lần, ở 10, 20, ... 100 data product | không đo |
| Hình 14a | 3 máy x 10 lần | 3 máy x 10 lần | không đo |
| Cỡ dữ liệu bị hỏng ở Hình 14b | 1 máy x 1 lần, giới hạn 14 GB cho tiến trình | không đo | không đo |
| Bảng 2, Hình 12, Hình 13 | 3 máy; Hình 13a mỗi điều kiện 10 lần mỗi máy | không đo | không đo |

- Bài báo đo mỗi điểm một lần. Vì vậy ở Hình 14b, mỗi lần chạy của chúng tôi cho một tỉ số, tính đúng như bài báo: một lần RDFValidator chia cho một lần framework.
- Mọi lần chạy đều được báo cáo, kể cả lần hỏng. Job hỏng vì hạ tầng được chạy lại và ghi rõ.

## Xếp mức cho từng con số
| Mức | Điều kiện |
|---|---|
| **Trùng** | Giá trị rời rạc (kết luận true/false, số phép toán, cỡ dữ liệu bị hỏng) giống hệt bài báo |
| **Tương đương** | Giá trị của bài báo nằm giữa lần chạy thấp nhất và cao nhất của chúng tôi trên ít nhất một loại máy (nêu rõ loại nào) |
| **Gần** | Không đạt mức trên, nhưng trung vị lệch không quá 25% trên ít nhất một loại máy |
| **Chưa khớp** | Còn lại |

Với xu hướng: hệ số góc log-log của thời gian theo cỡ dữ liệu lệch không quá 0,05 so với hệ số góc tính từ CSV của tác giả thì xếp **tương đương**.

## Các con số được xét
1. Hình 14b ở 343.552 dòng: thời gian RDFValidator (793,93 s), thời gian framework (0,4455 s), mức nhanh hơn (1.782 lần), tỉ lệ thời gian SHACL (69,7%).
2. Hình 14b ở 21.987.328 dòng: thời gian framework (27,58 s).
3. Hình 14b: hệ số góc của hai đường.
4. Hình 14c ở 30, 60 và 90 data product: 30,7 / 129,5 / 307,8 s; số phép toán ở mọi điểm.
5. Hình 14a: planner mỗi policy (526 đến 616 ms, đọc từ hình; xét trung vị các policy với trung vị của bài báo).
6. Hình 12: false. Hình 13a: false. Hình 13b: hàm `(data[attr].count()/len(data))*100`. Bảng 2: 5 mẫu policy chạy được.
7. Cỡ dữ liệu bị hỏng: RDFValidator ở 687.104 dòng, framework ở 43.974.656 dòng (log của tác giả).

## Ghi thêm sau khi bắt đầu đo
- 15h45 ngày 29/12/2026: job máy ảo Linux trên máy Intel (lần chạy 52480351688) hỏng vì hạ tầng: Homebrew cài máy ảo quá 25 phút, chưa đo được điểm nào. Chạy lại với bản dựng sẵn của Lima, tham số đo giữ nguyên.
- 16h03 ngày 29/12/2026: lần chạy thứ hai (52484538454) cũng hỏng vì hạ tầng: máy ảo khởi động được, nhưng biên dịch Python bên trong bị lỗi, chưa đo được điểm nào. Chạy lại lần ba với bản Python dựng trên máy Linux của GitHub (cùng công thức) rồi chép vào, tham số đo giữ nguyên.
- 16h32 ngày 29/12/2026: thêm một phép đo ngoài bảng ban đầu: Hình 14a (2 x 10 lần) và Hình 14c (2 lượt, 10 đến 100 data product) trong máy ảo Linux trên máy Intel thế hệ 8. Lý do: macOS cho số dao động mạnh (hai lượt Hình 14c lệch nhau tới 1,9 lần), còn tác giả dùng Linux. Thêm sau khi đã thấy số trên macOS, nên khi chấm phải ghi rõ là đo thêm.
- 16h45 ngày 29/12/2026, sau khi đã thấy số của một số máy: soát độc lập chỉ ra rằng script chấm tính hệ số góc của framework chỉ từ 85.888 dòng, trong khi tiêu chí ở trên không ghi mốc nào. Đã sửa: mức được xếp theo **mọi cỡ**, đúng chữ của tiêu chí; hệ số góc từ 85.888 dòng chỉ in ra để tham khảo.
- Cùng lúc: script chấm nay in số lần chạy tìm thấy so với dự kiến và liệt kê lần chạy thiếu, và mỗi dòng ghi loại máy đạt mức đó. Các dòng "Tương đương" có thể đạt trên những loại máy khác nhau, nên không được đọc thành "một máy khớp mọi số". "Trùng một phần" là nhãn thêm cho giá trị rời rạc chỉ giống bài báo ở một số lần chạy.

## Phép thử xác nhận trên AMD EPYC 7763, viết 16h46 ngày 29/12/2026, trước khi chạy
- **Vì sao:** trong 8 máy Linux đã xong của lần đo chính thức, 3 máy có CPU AMD EPYC 7763 cho trung vị 1.795, 1.792 và 1.792 lần ở 343.552 dòng (cả 9 lần chạy từ 1.739 đến 1.829), bài báo 1.782. Các CPU khác cho 1.350 đến 1.752 lần. Nhận ra loại CPU này là sau khi đã xem số, nên cần đo lại trên máy mới.
- **Giả thuyết:** máy mới có cùng loại CPU cho tỉ số có trung vị lệch không quá 5% so với 1.782.
- **Cách làm:** xin 12 máy GitHub; máy nào không phải EPYC 7763 thì dừng ngay và được ghi lại. Mỗi máy đúng loại chạy Hình 14b 3 lần, Hình 14a 10 lần và Hình 14c ở 10 mốc.
- **Cách chấm:** gộp mọi lần chạy của các máy mới, không gộp 3 máy cũ; báo trung vị, thấp nhất, cao nhất. Trung vị của mọi loại CPU vẫn được nêu bên cạnh.
- 16h48: đợt xin đầu chỉ có 1 trên 12 máy là EPYC 7763. Xin thêm từng đợt cho tới khi có ít nhất 3 máy đúng loại; chưa có số đo nào khi quyết định điều này.

## Đo thêm Hình 14b với bộ nhớ đặt như Debian 12, viết 16h59 ngày 29/12/2026, trước khi chạy
- **Vì sao:** log của tác giả ghi nhân `6.1.0-26-amd64` của Debian 12. Debian bật trang nhớ lớn (THP) cho mọi tiến trình, Ubuntu của GitHub thì không (job `mac-dinh-cua-debian` đọc cấu hình trong chính gói nhân đó để kiểm tra). Phép đo xen kẽ trên một máy Intel Xeon 8573C (4 vòng) cho thấy bật THP làm framework nhanh hơn 15% ở 343.552 dòng và 18% ở 1.374.208 dòng, còn RDFValidator gần như không đổi (1%).
- **Đã biết trước khi chạy:** thay đổi này sẽ làm tỉ số tăng khoảng 17%. Vì vậy có máy sẽ tới gần 1.782 hơn, và có máy (EPYC 7763) có thể vượt quá. Cả hai trường hợp đều phải báo.
- **Cách làm và cách chấm:** 9 máy Linux x 3 lần, giống hệt lần đo chính thức, chỉ khác THP. Báo riêng thành loại máy "GitHub Linux, THP như Debian", không trộn với lần đo chính thức, và không bỏ lần nào.
- **Chưa chắc:** tác giả có giữ mặc định của Debian không thì không kiểm tra được.
- 17h01: thêm cùng phép đo đó (1 máy x 3 lần) trong máy ảo Linux trên máy Intel thế hệ 8, với cùng lý do. Kiểm tra gói nhân của Debian đã xong: `CONFIG_TRANSPARENT_HUGEPAGE_ALWAYS=y`.

## Bổ sung lúc 20h21 ngày 29/12/2026 (giờ Việt Nam): Hình 14a, viết trước khi chạy
Hình 14a là chỗ lệch lớn nhất còn lại: 437 đến 507 ms mỗi policy trên EPYC 7763, bài báo 526 đến 616 ms (trung vị 597 ms). Script gốc `policy_times.py` chạy một lần và vẽ đúng lần đó, còn chúng tôi chạy 10 lần trong cùng một tiến trình rồi lấy trung vị. Ba giả thuyết:
1. **Lần chạy đầu của tiến trình chậm hơn các lần sau.** Khi đó số đúng để so là lần đầu của mỗi tiến trình mới.
2. **Đồ thị `sdm.ttl` lúc đo lớn hơn bản công bố.** Mã của tác giả ghi thêm kế hoạch vào tệp này mỗi lần chạy. Thử ba bản mà chính tác giả đã commit: 21/11, 24/11 và 16/12/2024.
3. **Trang nhớ lớn (THP) như Debian 12** làm đổi thời gian planner. Chưa biết theo chiều nào.

Cách đo: 12 máy GitHub Linux, 10 vòng xen kẽ, mỗi lần một tiến trình mới, mọi loại CPU được giữ lại. **Số chính để chấm:** lần chạy đầu, đồ thị công bố cùng hình, THP theo mặc định của Ubuntu, trung vị của năm policy trên hình. Đạt nếu lệch không quá 5% so với 597 ms trên EPYC 7763. Các điều kiện còn lại chỉ để tìm nguyên nhân: dù cho số gần hơn cũng không thay số chính, vì không biết lúc vẽ hình tác giả dùng bản đồ thị nào.

Bản chạy thử một vòng trên container (chỉ để kiểm tra script) cho thấy bản đồ thị 21/11 chỉ có P2 và bản 24/11 chỉ có P2, P3, P4, nên khi so các bản đồ thị chỉ so từng policy có mặt ở cả hai bên.
