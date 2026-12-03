---
name: bot-prism-commit-cuc-bo
description: Bot PRISM commit cục bộ trên nhánh làm việc sau mỗi bước import, feedback hoặc validate, theo quy ước commit của dự án, không push. Dùng mỗi khi một bước PRISM xong và kiểm git status đã đạt.
---

# Commit cục bộ, không push

Anh chốt 02/12/2026: bot commit cục bộ sau mỗi vòng; anh soát rồi push một lần ở cuối bằng skill push của dự án (ví dụ skill push riêng của anh, có xử lý LFS và đồng bộ remote). Skill này **không có bước push**.

## Điều kiện trước khi commit

- Đang ở nhánh làm việc của phiếu (`git branch --show-current`), không phải nhánh sprint.
- Script `kiem_git_status.py` vừa chạy đạt cho bước này.
- Không có merge hay rebase dở.

## Các bước

1. **Phân nhóm** file đã đổi:
   - A: trạng thái validate do PRISM ghi (`tempo/`, `.prism/validation/`).
   - B: tài liệu PRISM (proposal, `processed/`, `prism-config.md`).
   - C: mọi thứ khác: **không commit**, ghi vào phiếu để anh xem.
   Có cả A và B thì commit A trước, B sau.
2. **File lớn:** file nào vượt `commit.file_lon_mib` của hồ sơ thì vẫn commit cục bộ, nhưng ghi tên và dung lượng vào phiếu để anh xử lý LFS khi push. Không tự chạy `git lfs migrate`.
3. **Soạn message** theo `commit.mau_subject` của hồ sơ. Ví dụ dạng (dữ liệu giả): `JIRA-01 docs(product): import "<tên ngắn>" US-1xx…US-1yy vào gói Product sprint-vN`.
   - `<JIRA-KEY>` lấy từ tên nhánh làm việc hoặc phiếu. Không có thì dừng, hỏi; không bịa.
   - type: `docs` cho import, feedback, trạng thái validate; `chore` cho cấu hình.
   - Body: dải mã mới và mã bị sửa; câu hỏi mở đã đóng; mục Backlog đã thêm; kết quả 4 lệnh kiểm, một dòng mỗi lệnh. Với commit trạng thái validate: vòng mấy, số blocker, warn.
   - Không thêm dòng nào ngoài quy định dự án: không dòng ghi công AI, không link phiên chat.
4. **Ghi message ra file tạm** UTF-8 không BOM (ngoài repo, ví dụ trong thư mục `kiem/` của việc). Trên Windows dùng Python để ghi file, không dùng `Set-Content` của PowerShell 5.1.
5. **Kiểm message bằng script:**
   ```
   python <thư mục skill>/scripts/kiem_commit.py <file message> --ho-so <hồ sơ dự án>
   ```
   Không đạt thì sửa message, kiểm lại. Ghi số ký tự script in ra.
6. **Commit:** `git add <đúng file của nhóm>` (không `git add -A`), rồi `git commit -F <file message>`. Hook pre-commit từ chối thì đọc nguyên văn, dừng, báo; không dùng `--no-verify`.
7. **Ghi vào phiếu:** hash ngắn, subject, số ký tự, số file, file lớn nếu có, file nhóm C còn lại.

## Không làm

`git push` dưới mọi hình thức; `commit --amend` commit đã báo trong phiếu trước; sửa lịch sử; commit lên nhánh sprint.
