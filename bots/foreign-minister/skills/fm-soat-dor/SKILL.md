---
name: fm-soat-dor
description: Foreign Minister soát một story Jira theo Checklist DoR (bản 0 suy từ comment bot DoR của Tech Lead, hoặc bản anh trỏ tới trong hồ sơ) và khung story Jira v0.2, trước khi bot DoR chạy hoặc sau khi bot DoR kết luận "Chưa Ready". Dùng khi anh nói "soát DoR <issue>", "story này ready chưa", hoặc khi một thẻ có loại dor.
---

# Soát DoR một story

Mục đích: anh tự soát trước khi bot DoR của Tech Lead chạy, để bot DoR không phải hỏi lại. Đầu ra: `soat-dor/<issue>_<YYYY-MM-DD>.md` trong thư mục Foreign Minister.

Checklist dùng: file ở `dor.checklist` của hồ sơ; trống thì [checklist-dor-ban-0.md](checklist-dor-ban-0.md).

## Bước 1: lấy story

Đọc issue bằng Orca (`python3 <kit>/kit/orca_gui.py huong-dan orca-jira`) hoặc MCP Jira, chỉ đọc. Chép về file `soat-dor/<issue>.story.md` theo khung dưới đây, giữ nguyên văn Description và trường AC:

```markdown
---
issue: JIRA-01
title: "US-010: <tên>"
priority: High
moscow: Must            # nếu suy được từ US trong PRISM, không thì bỏ
issue_links: ["JIRA-00 (story cũ)"]
---
## Description
### Nguồn PRISM
### Câu US
### Sơ đồ nghiệp vụ
### Nguyên tắc chính
### Các tình huống
### Câu chữ hiển thị
### Kèm sửa US cũ
### Không làm trong ticket này
### Còn chờ xác nhận
### Tài liệu
## Acceptance criteria
### US mới
#### AC-101
- Tình huống: ...
- Khi: ...
- Kết quả: ...
- Ghi chú: ...
### Sửa US cũ
```

Story không theo khung (đội khác viết) thì vẫn chép, đặt nội dung vào mục gần nhất và ghi "story không theo khung v0.2" vào kết quả.

## Bước 2: chạy script

```
python <thư mục skill>/scripts/kiem_story.py soat-dor/<issue>.story.md --ho-so <hồ sơ> [--ma-hop-le <file mã>]
```

`--ma-hop-le`: file mỗi dòng một mã đang có ở bản hiệu lực. Lấy bằng `git grep -ohE "(US|AC|BR|FR)-[0-9]+" <commit> -- <living_truth> <proposal_sprint>` trong repo PRISM (chỉ đọc), ghi kết quả vào thư mục Foreign Minister.

Script in bảng D1–D6, S1–S6 với ĐẠT / LỖI / CẢNH BÁO / BOT XÉT và thoát mã 1 nếu có LỖI.

## Bước 3: xét các dòng BOT XÉT

Theo cột "Cách xét" của checklist. Mỗi dòng ghi: kết luận, bằng chứng (đoạn nguyên văn), nguồn (mã, dòng sổ). Không đủ căn cứ thì ghi `[CHƯA CÓ]` và đưa thành câu hỏi cho anh.

## Bước 4: kết quả

File `soat-dor/<issue>_<ngày>.md`:

1. Kết luận 1 dòng: **Sẵn sàng cho bot DoR** / **Chưa: n điểm cần sửa**.
2. Bảng từng dòng checklist: kết quả, bằng chứng, đề xuất sửa.
3. Đề xuất sửa Description (viết như sẽ dán), nháp `feedback: product` nếu phải sửa AC trong PRISM.
4. Câu cần anh quyết.

Sửa Description đi qua `fm-dang-jira` sau khi anh duyệt. Sửa AC đi qua Vision (`feedback: product`).

## Khi bot DoR đã kết luận "Chưa Ready"

Đặt comment của bot DoR cạnh kết quả soát. Câu nào của bot DoR **không** khớp dòng nào trong checklist thì đề xuất dòng mới cho checklist (mục "Thêm dòng mới"), anh duyệt rồi mới thêm.
