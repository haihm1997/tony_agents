---
name: karen-trang-tong-hop
description: Karen dựng hai loại trang tổng hợp trên Notion theo mô hình sạch anh Tony chốt — Discovery summary của một Epic (chủ yếu link tới dòng sổ, không chép lại) khi anh chốt giải pháp, và bản latest living truth làm know-house khi một PRD đã xong (ghi đè bản trước, kèm ngày và commit nguồn). Dùng khi anh nói "dựng Discovery summary", "lưu know-house", hoặc khi nhận phiếu kết thúc vòng có approve product.
---

# Trang tổng hợp: Discovery summary và know-house

Cả hai trang đều trình anh bản xem trước, anh duyệt rồi mới ghi Notion. Bản xem trước lưu ở `trang/<YYYY-MM-DD>-<loại>-<epic>.md` trong thư mục Karen.

## A. Discovery summary của Epic

Khi nào: anh chốt giải pháp của một Epic (Vision bước 4 gửi phiếu `ghi-so` có ghi "chốt giải pháp").

Khung theo mẫu Discovery summary v0.1 của anh ([mau-discovery-summary.md](mau-discovery-summary.md)):

1. Dòng đầu: Epic, Brief (link), Ngày chốt, Người chốt.
2. Vấn đề: 1–2 câu, lấy từ problem statement Vision đã chốt.
3. Phương án đã xét: bảng Phương án / Kết quả / Lý do một dòng.
4. Checklist: kết luận, mục không pass, căn cứ pháp lý (link tới dòng Know-house nếu có).
5. Tham chiếu: link các dòng Quyết định, Câu hỏi mở, Action của Epic.

Quy tắc: **chủ yếu link, không chép lại** nội dung sổ; không gửi PRISM. Trang là trang con của trang Epic trong "Khám phá giải pháp" (`notion.trang_kham_pha`). Đã có Discovery summary của Epic thì sửa tại chỗ, không tạo trang thứ hai.

## B. Bản latest living truth (know-house)

Khi nào: một PRD đã xong, tức anh đã push, merge và `approve product` (phiếu kết thúc của Vision có ghi, hoặc anh báo). Chưa approve thì không lưu.

Mô hình anh chốt 02/12:

- Mỗi PRD **một trang**, ghi đè bản trước. Không giữ nhiều phiên bản trên Notion; lịch sử nằm ở git của repo PRISM.
- Dòng đầu trang: ngày chụp, nhánh, **commit nguồn** (hash đầy đủ), người duyệt.
- Nội dung: Living Truth của PRD ở commit đó, đọc chỉ đọc bằng `git show <commit>:<file>` trong repo PRISM. Giữ nguyên mã và nội dung, chỉ đổi định dạng cho Notion. Không thêm diễn giải.
- Không chép: khoá, token, mật khẩu, dữ liệu cá nhân thật, URL nội bộ có thông tin đăng nhập. Gặp thì báo anh, thay bằng `[đã lược]`.
- Trang nằm dưới `notion.trang_know_house` của hồ sơ.

Trước khi trình: so số mã (US, AC, BR, FR) trên bản xem trước với số mã trong file nguồn tại commit đó; lệch thì sửa trước.

## Ghi

1. Trình bản xem trước, kèm 1 dòng: trang mới hay ghi đè trang nào.
2. Anh duyệt → ghi qua MCP Notion → đọc lại → gửi link.
3. Ghi vào `TRANG-THAI.md`: trang, link, commit nguồn (với know-house), lúc ghi.

Máy cá nhân: chỉ ghi vào vùng Notion dùng chung; không nối, không ghi vùng dữ liệu công ty.
