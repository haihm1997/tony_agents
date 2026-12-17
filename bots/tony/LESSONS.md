# Bài học sau các lần chạy thật

Mỗi dòng là một điều anh đã sửa bot hoặc một lỗi lặp. Bot đề xuất dòng mới, anh duyệt mới ghi. Lỗi gặp lần thứ hai thì đề xuất biến thành bước kiểm trong script (luật chung số 12).

Cột Mã (`BH-xxx`, đánh số tăng dần trên cả đội) do Tony (bot) cấp khi dòng được duyệt. Bot ghi mã này vào sổ sự kiện mỗi khi anh phải sửa lại đúng lỗi đó (luật chung 15), để sổ tuần đếm được luật nào đã có mà vẫn lặp.

Không ghi dữ liệu dự án vào đây: thay tên người, mã Jira, tenant bằng ký hiệu như `<PO>`, `JIRA-01`, `app-A`.

| Ngày | Tình huống | Bài học | Đã thành luật ở đâu | Mã |
|---|---|---|---|---|
| 03/12/2026 | Cài kit lần đầu trên máy cá nhân macOS | Hướng dẫn chỉ viết cho Windows; macOS cần python3, pyyaml, đường dẫn ~/. Viết hướng dẫn cho cả hai hệ điều hành | CAI-DAT.md ghi chú macOS (PR #7) | BH-001 |
| 03/12/2026 | Bật Orchestration theo hướng dẫn cũ | Orca 12/2026 chuyển Orchestration sang trang riêng trong Settings, tài liệu Orca vẫn ghi cách cũ. Kiểm giao diện Orca thật trước khi viết bước cài | CAI-DAT.md bước Orca (PR #7) | BH-002 |
| 03/12/2026 | Lệnh kiểm báo thiếu ui-ux-pro-max dù đã cài | Skill ngoài có thể cài dạng skill lẻ hoặc plugin; lệnh kiểm phải nhận cả hai | kit/cai_dat.py (PR #7) | BH-003 |
| 03/12/2026 | Lệnh cài cảnh báo model thừa | Không cảnh báo khi .claude/settings.json đã ghi đúng model | kit/cai_dat.py (bản 1.0, PR #10) | BH-004 |
| 03/12/2026 | Máy chưa kéo bản mới, chạy theo hướng dẫn cũ | Máy dự án phải tự biết mình lệch bản kit | VERSION, kit/cap_nhat.py, hook nhắc, luật chung 14 (PR #10) | BH-005 |
| 09/12/2026 | Sửa hồ sơ gốc rồi cài lại, bản hồ sơ cắt của bot không đổi | File kit sinh ra ở định dạng mới (yaml) phải có dấu sinh mà lệnh cài nhận ra; thêm loại file sinh thì thêm test "cài lại sau khi nguồn đổi" | kit/cai_dat.py, tests/test_kit.py (bản 1.6) | BH-011 |
| 17/12/2026 | Thêm dòng vào CLAUDE.md và LESSONS.md của Jarvis làm vượt ngân sách nạp đầu phiên | Trước khi thêm vào CLAUDE.md hay LESSONS.md của bot, chạy `do_ngu_canh.py`; chi tiết để ở skill, CLAUDE.md chỉ giữ một dòng trỏ | tests/test_kit.py `test_do_ngu_canh` (đã có, chặn lúc commit); chưa có bước riêng trong skill | BH-013 |
| 17/12/2026 | Chọn số phiên bản khi chưa fetch, trùng 1.14 với lô khác đã merge trên remote | `git fetch` và xem `VERSION` của `origin/main` trước khi chọn số bản | Chưa | BH-014 |
| 17/12/2026 | Bốn ca test đỏ sẵn nhiều bản vì test đọc trạng thái thật của máy (Orca, đường dẫn tạm) | Test không đọc thư mục nhà thật: truyền `home` giả, `resolve()` thư mục tạm; test phiên bản so "từ bản đó trở lên" | kit/orca_bot.py, tests/test_kit.py (kit 1.15.1) | BH-015 |
