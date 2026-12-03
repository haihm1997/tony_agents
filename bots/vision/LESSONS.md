# Bài học sau các lần chạy thật

Mỗi dòng là một điều anh đã sửa bot hoặc một lỗi lặp. Bot đề xuất dòng mới, anh duyệt mới ghi. Lỗi gặp lần thứ hai thì đề xuất biến thành bước kiểm trong script (luật chung số 12).

Cột Mã (`BH-xxx`, đánh số tăng dần trên cả đội) do Tony (bot) cấp khi dòng được duyệt. Bot ghi mã này vào sổ sự kiện mỗi khi anh phải sửa lại đúng lỗi đó (luật chung 15), để sổ tuần đếm được luật nào đã có mà vẫn lặp.

Không ghi dữ liệu dự án vào đây: thay tên người, mã Jira, tenant bằng ký hiệu như `<PO>`, `JIRA-01`, `app-A`.

| Ngày | Tình huống | Bài học | Đã thành luật ở đâu | Mã |
|---|---|---|---|---|
| 02/12/2026 | Rà 3 PRD cũ (vòng trung chuyển thread A, B): 3–7 vòng validate | §16 Mã hiện có bị chạm liệt kê thiếu BR, AC, US cùng hành vi và pack DRAFT đang mở (SEM-1, XS-1) | kiem_brief.py K10; vision-kiem-brief bước 2 dòng 1–2 | BH-007 |
| 02/12/2026 | Rà 3 PRD cũ | Story Must phụ thuộc câu hỏi chặn sprint mà không ghi Chưa sẵn sàng (PROD-1) | kiem_brief.py K09; vision-kiem-brief bước 2 dòng 3 | BH-008 |
| 02/12/2026 | Rà 3 PRD cũ | Đếm nhãn Industry Lens lệch (PROD-5); mục ngoài phạm vi thiếu nhãn (PROD-6) | kiem_brief.py K06, K07 | BH-009 |
| 02/12/2026 | Rà 3 PRD cũ | KPI thiếu số nền, mục tiêu, mốc mà không ghi Open Risk (PROD-2) | kiem_brief.py K08 | BH-010 |
