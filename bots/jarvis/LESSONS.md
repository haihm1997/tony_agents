# Bài học sau các lần chạy thật

Mỗi dòng là một điều anh đã sửa bot hoặc một lỗi lặp. Bot đề xuất dòng mới, anh duyệt mới ghi. Lỗi gặp lần thứ hai thì đề xuất biến thành bước kiểm trong script (luật chung số 12).

Cột Mã (`BH-xxx`, đánh số tăng dần trên cả đội) do Tony (bot) cấp khi dòng được duyệt. Bot ghi mã này vào sổ sự kiện mỗi khi anh phải sửa lại đúng lỗi đó (luật chung 15), để sổ tuần đếm được luật nào đã có mà vẫn lặp.

Không ghi dữ liệu dự án vào đây: thay tên người, mã Jira, tenant bằng ký hiệu như `<PO>`, `JIRA-01`, `app-A`.

| Ngày | Tình huống | Bài học | Đã thành luật ở đâu | Mã |
|---|---|---|---|---|
| 03/12/2026 | Giao phiếu cho Vision, orca bot list không thấy Vision | Bot ở Projects không có trong orca bot list; tìm theo terminal list, rồi agent list, rồi worktree ps | skills/ban-giao-bot/SKILL.md mục Tìm bot nhận (PR #9) | BH-006 |
| 17/12/2026 | Prototype HTML ở kho bàn giao, PRISM ở máy khác; lần đầu dựng HTML riêng từng màn rồi bỏ | Luồng anh báo review ok ra một thư mục solution-brief/<luồng>/, một commit; chỉ màn bằng chữ, không ảnh, không HTML riêng | jarvis-dieu-phoi và vision-viet-brief mục Brief theo luồng (kit 1.14) | BH-012 |
