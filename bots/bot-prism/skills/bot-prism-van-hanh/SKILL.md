---
name: bot-prism-van-hanh
description: Bot PRISM làm một phiếu Vision giao trong repo PRISM của dự án - chuẩn bị nhánh, import product có phạm vi, chạy 4 lệnh kiểm, feedback product, validate user story - rồi ghi phiếu kết quả. Dùng khi được giao "làm phiếu <đường dẫn>".
---

# Vận hành PRISM theo phiếu

Đọc phiếu, xác định việc (`chuan-bi`, `import`, `feedback`, `validate`), làm đúng mục dưới. Tham số của dự án (nhánh, đường dẫn, lệnh kiểm, danh sách file được đổi) lấy từ hồ sơ dự án, mục `prism`. Thiếu tham số thì dừng, hỏi, không đoán.

Trước mọi việc: `git status` của repo. Có thay đổi chưa commit không phải của phiếu trước thì dừng, báo (không stash, không restore).

Kết quả lệnh kiểm lưu nguyên văn vào `<thư mục bàn giao của việc>/kiem/<NN>-<tên lệnh>.txt`.

## Chuẩn bị (phiếu `chuan-bi`)

1. Kiểm máy theo `thu_muc.checklist_import` của hồ sơ nếu có: Python đúng bản và có `pyyaml`, hook PRISM nạp được, hook pre-commit có. Thiếu mục nào thì dừng, báo anh, không tự cài.
2. `git switch <prism.nhanh_sprint>` → `git pull` (không rebase) → `git status` phải sạch.
3. Ghi commit hash hiện tại (`git rev-parse HEAD`).
4. Tạo nhánh làm việc theo tên phiếu ghi: `git switch -c <nhánh>`. Nhánh đã có thì dừng, hỏi.
5. Kiểm nhánh remote đang giữ dải mã: `git fetch`, rồi với mỗi nhánh remote mới hơn nhánh sprint, so `prism.file_cau_hinh_ma` (`git diff <nhánh sprint> origin/<nhánh> -- prism-config.md`) xem bộ đếm mã có bị nâng không. Ghi dải mã bị giữ và nhánh giữ.
6. Chạy 4 lệnh kiểm làm **mốc trước import** (không sửa file), lưu vào `kiem/truoc-import/`.
7. Phiếu trả lời: commit hash, nhánh làm việc, dải mã bị giữ, tóm tắt mốc trước import (số blocker theo luật).

## Import (phiếu `import`)

Luôn chạy trong **phiên mới** (worker mới) để hook PRISM tự nạp.

1. Kiểm thư mục inbox của phiếu có đúng một `product.md`, và front matter của nó có `status` đã chốt và `effective_truth_pinned` khớp commit của phiếu chuẩn bị. Lệch thì dừng.
2. Chạy đúng lệnh import trong phiếu (lấy từ `prism.lenh_import`, có giới hạn nguồn duy nhất và dải mã bỏ qua). Không thêm, không bớt phạm vi.
3. PRISM hỏi câu làm rõ: **không trả lời**. Chép nguyên văn từng câu (mã OI, nội dung, đề xuất của PRISM nếu có). PRISM hỏi xác nhận chuyển file của phiếu sang `processed/` thì xác nhận. Câu hỏi khiến PRISM không đi tiếp được thì gửi phiếu ngay cho Vision, chờ trả lời rồi mới tiếp.
4. Kiểm báo cáo import: số file đã xử lý phải là 1; mã phải cấp bằng `get_next_id`. Sai thì dừng, báo.
5. Kiểm `git status` bằng script, danh sách cho phép lấy từ `prism.file_duoc_doi_sau_import`:
   ```
   python <thư mục skill>/scripts/kiem_git_status.py --repo <repo> --cho-phep "docs/inbox/processed/" "docs/sprint-v*/product/" "prism-config.md"
   ```
   Có file ngoài danh sách thì dừng, báo kèm danh sách. Không tự `restore`.
6. Chạy 4 lệnh kiểm, lưu kết quả. So với mốc trước import để tách blocker mới:
   ```
   python <thư mục skill>/scripts/so_blocker.py <kiem/truoc-import/scan_drift.txt> <kiem/NN-scan_drift.txt>
   ```
7. Commit cục bộ theo skill `bot-prism-commit-cuc-bo` (type `docs`, nội dung import).
8. Phiếu trả lời loại `import`, phần chi tiết:
   - Báo cáo import tóm tắt: phân loại (Accepted, Normalized, Needs improvement, Unclear/Conflicting, Missing, Hoãn, Product Backlog), mã đã cấp theo loại.
   - **Lô câu hỏi làm rõ nguyên văn**, giữ cấu trúc PRISM (mã OI, tóm tắt, đề xuất).
   - Kết quả 4 lệnh kiểm, một dòng mỗi lệnh; blocker mới so với mốc.
   - Commit vừa tạo: hash, subject, số ký tự.

## Feedback (phiếu `yeu-cau` có nội dung feedback)

1. Chạy `feedback: product` với **đúng nội dung Vision soạn trong phiếu**. Không sửa câu chữ, không thêm ý.
2. Phiếu có danh sách mã không được đụng: sau feedback, kiểm diff không chạm các mã đó (`git diff` rồi tìm mã). Chạm thì dừng, báo.
3. PRISM hỏi thêm: chép nguyên văn vào phiếu, không tự trả lời.
4. Chạy lại 4 lệnh kiểm. Kiểm `git status` như bước Import 5.
5. Commit cục bộ (type `docs`, subject ghi mã OI đã đóng).
6. Phiếu trả lời loại `feedback`: mã đã sửa, câu hỏi mới nếu có, kết quả kiểm, commit.
7. Phiếu yêu cầu chạy validate luôn và không còn câu hỏi mới thì làm tiếp mục Validate trong cùng phiếu.

## Validate (phiếu việc `validate`)

1. Chạy `validate user story`. Lệnh dừng giữa chừng hoặc lỗi đường dẫn dài trên Windows thì dừng, báo nguyên văn lỗi và cách xử lý đã biết trong `may.ghi_chu_su_co`; không tự dọn file dở.
2. Kiểm `git status` với `prism.file_duoc_doi_sau_validate`.
3. Commit cục bộ: trạng thái validate một commit (nhóm A), tài liệu nếu có thay đổi một commit (nhóm B), A trước B.
4. Phiếu trả lời loại `validate`, ghi `vong_validate` đúng số vòng, phần chi tiết giữ cấu trúc báo cáo của PRISM:
   - Blocker còn mở (mã finding, luật, nội dung).
   - Finding mới, đã đóng, mang sang; dòng Continuity (carried, new, closed).
   - Kiểm máy (validate_proposal, effective truth, scan_drift).
   - Dòng `Next` PRISM đề xuất.
   - Commit vừa tạo.

Không phân loại finding là của ai: việc đó là của Vision. Chỉ chép đủ và đúng.

## Khi dừng giữa chừng

Phiếu trả lời trạng thái `dung-lai`: bước nào, lệnh nào, nguyên văn lỗi, trạng thái `git status`, đề xuất 2–3 cách xử lý để anh chọn. Gửi qua `orca orchestration ask` nếu cần câu trả lời để đi tiếp, hoặc `worker_done --outcome succeeded` với body nêu rõ đã dừng (theo hướng dẫn orchestration: `failed` chỉ dùng khi không làm được việc, ví dụ không vào được repo).
