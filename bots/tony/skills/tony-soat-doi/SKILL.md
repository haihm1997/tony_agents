---
name: tony-soat-doi
description: Tony (bot) soát sức khoẻ đội bot - chạy soat_kit.py trên repo lõi (khung bot, skill trỏ sai, front matter, độ dài, lộ dữ liệu), rồi đọc tay để tìm bot ôm quá nhiều việc, luật xung đột giữa các bot, automation chạy quá dày; trình anh bảng đề xuất. Dùng khi anh nói "soát đội bot", định kỳ hằng tháng, hoặc trước khi dựng bot mới.
---

# Soát đội bot

## Bước 1: máy kiểm

```
python scripts/soat_kit.py --kit <repo lõi>
```

Script kiểm: mỗi `bots/<x>/` có CLAUDE.md (dòng đầu đúng dạng, có `{{KIT}}`), LESSONS.md, thư mục `skills/`; mỗi skill có front matter `name` trùng thư mục và `description`; skill nhắc trong bảng của CLAUDE.md có thật trong repo hoặc là skill ngoài đã khai; CLAUDE.md và SKILL.md quá dài; lộ email, số điện thoại trong file của repo (trừ miền example.*). LỖI thì sửa trước khi làm bước sau.

## Bước 2: đọc tay

| Hỏi | Dấu hiệu | Đề xuất |
|---|---|---|
| Bot ôm quá nhiều việc? | Bảng "Việc của em" trên 6 dòng; bot đổi vai trong một phiên; anh hay nói "không phải việc của em" | Tách skill sang bot khác, hoặc tách bot (như Vision tách A3, A5 khi ngữ cảnh loãng) |
| Luật xung đột? | Hai CLAUDE.md quy định khác nhau cho cùng một file, cùng một hệ thống ngoài; hai bot cùng ghi một chỗ | Một chủ duy nhất cho mỗi chỗ ghi (Karen ghi Notion, Foreign Minister đăng Jira, Bot PRISM chạy git) |
| Automation quá dày? | Hai automation trùng giờ trên cùng bot; quét nhiều hơn số lần anh đọc kết quả | Giãn nhịp, gộp job (đọc danh sách bằng lệnh trong `python3 <kit>/kit/orca_gui.py huong-dan orca-cli`, chỉ đọc) |
| Cổng bị lách? | Phiếu có "anh đã duyệt" nhưng không dẫn câu của anh | Thêm bước kiểm vào `ban-giao-bot` |
| Bài học treo? | `gom_bai_hoc.py` báo nhiều dòng chưa thành luật | Chạy `tony-ra-bai-hoc` |

## Bước 3: trình anh

Mở đầu 1–3 câu: đội đang khoẻ hay có gì cần sửa. Bảng: vấn đề · bằng chứng (file, dòng) · đề xuất · mức (sửa ngay / theo dõi). Anh duyệt dòng nào thì sửa theo `tony-ra-bai-hoc` bước 4.
