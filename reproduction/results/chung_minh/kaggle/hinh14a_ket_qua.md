# Hình 14a: kết quả phép thử (29/12/2026, 13:27 đến 13:51 UTC)
Nguồn: log https://www.kaggle.com/code/huynd2174/fdatavalidation-14a-do-thi (riêng tư). Xeon 2.20 GHz, Python 3.11.18, 8 vòng, 576 lần đo, không thiếu. Quy tắc viết trước: hinh14a_quy_tac.md.

| Đồ thị | Số bộ ba | Lượt 1 (ms) | So với G0, trung vị | Từng vòng |
|---|---|---|---|---|
| G0 hiện tại | 801 | 702,9 | 1 | |
| G1 commit 16/12/2024 | 1.269 | 707,0 | 1,005 | 0,994 1,010 0,970 1,002 1,007 1,153 1,021 0,913 |
| G2 thêm 5 lượt | 1.456 | 719,0 | 1,017 | 1,013 0,994 0,982 1,020 1,027 1,037 1,074 0,883 |
| G3 thêm 20 lượt | 3.421 | 727,1 | 1,008 | 0,994 1,043 1,008 0,996 1,093 1,005 1,008 1,018 |

Lượt 1 chia lượt 2 và 3 ở G0: 0,996 (0,980 đến 1,080). Kết luận: cả hai cách giải thích đều không có tác dụng.
