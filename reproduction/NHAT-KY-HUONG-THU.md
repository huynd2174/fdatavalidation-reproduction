# Nhật ký các hướng thử thêm (29/12/2026)
Ghi giả thuyết trước khi đo, và ghi cả hướng không có tác dụng.

| Hướng | Căn cứ | Cách thử | Kết quả |
|---|---|---|---|
| RAM của laptop bị đầy, làm RDFValidator chậm ở cỡ lớn | Log của tác giả ghi RAM đã dùng 84% và 92% | Tính từ CSV của tác giả: thời gian RDFValidator trên mỗi dòng | Loại: 2,2 ms mỗi dòng ở 42.944 dòng, 2,3 ms ở 343.552 dòng, tức không chậm đi ở cỡ lớn |
| Hai lần đo của chính tác giả chênh nhau nhiều | Lịch sử git có hai bản CSV của RDFValidator | So bản ngày 21/11 với bản cuối | Loại: ở 171.776 dòng là 370,3 s và 380,7 s, lệch 3% |
| Trang nhớ lớn (THP) bật cho mọi tiến trình | Log của tác giả ghi nhân Debian 12 (6.1.0-26-amd64). Máy GitHub dùng Ubuntu | Đo xen kẽ hai chế độ, 4 vòng, trên 2 máy (`.github/workflows/thu-thp.yml`) | đang đo |
