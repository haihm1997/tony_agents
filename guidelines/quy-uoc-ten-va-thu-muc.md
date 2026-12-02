# Quy ước tên và thư mục

## Tên bot

Dùng đúng tên hiển thị anh Tony chốt ngày 02/12/2026. Ba tên có đuôi chức năng sau dấu "·" làm gợi ý. Bảy tên còn lại không có đuôi.

| Mã | Tên hiển thị trên Orca | Thư mục và worktree |
|---|---|---|
| A3 + A5 | Vision | `vision` |
| A6 | Bot PRISM | `bot-prism` |
| E | Happy Hogan · Giám khảo | `happy-hogan-giam-khao` |
| A7 | Foreign Minister | `foreign-minister` |
| A8 | Karen · Giữ sổ | `karen-giu-so` |
| A4 | Dum-E · Prototype builder | `dum-e-prototype-builder` |
| A2 | Friday | `friday` |
| A1 | Pepper Potts | `pepper-potts` |
| A0 | Jarvis | `jarvis` |
| M | Tony | `tony` |

Dòng đầu CLAUDE.md của mỗi bot ghi tên hiển thị và một câu chức năng. Mã (A1, A6, E) giữ để tra trong tài liệu thiết kế.

## Tên file và thư mục

- Chữ thường, không dấu, nối bằng gạch ngang: `luat-chung.md`.
- Tài liệu có phiên bản thêm đuôi `_v0.1`. Bản đang sửa thêm `_NHAP`.
- File bàn giao giữa hai bot: `<ngày>-<tên việc>/<thứ tự>-<từ>-den-<đến>.md`, ví dụ `2026-12-05-ten-viec/02-bot-prism-den-vision.md`.

## Ba lớp của bộ kit

| Lớp | Ở đâu | Chứa gì |
|---|---|---|
| Lõi | Repo này | Luật chung, khung bot, skill dùng chung, mẫu hồ sơ dự án |
| Hồ sơ dự án | Ngoài repo, trên từng máy | Nguồn chân lý, quy ước, tracker, đường design của một dự án |
| Dữ liệu dự án | Ở lại máy chạy dự án đó | Brief, spec, file bàn giao, kết quả kiểm |
