---
issue: JIRA-01
title: "US-010: Đăng nhập trên thiết bị mới"
priority: High
moscow: Must
issue_links: ["JIRA-00 (story cũ)"]
---
## Description
### Nguồn PRISM
Nhánh sprint/2 @ abc123, US-010.
### Câu US
Là người dùng, tôi muốn được hỏi lại khi đăng nhập trên thiết bị mới.
### Nguyên tắc chính
1. Thiết bị nhận ra bằng mã cài đặt, tính trên từng app.
### Các tình huống
- Thiết bị mới: hỏi lại (AC-101)
- Hết phiên khi đang nhập OTP: về màn đăng nhập (AC-102)
### Câu chữ hiển thị
- "Phiên đăng nhập đã hết hạn" (hết phiên)
- "Không có kết nối mạng" (lỗi mạng)
### Không làm trong ticket này
Phần mini-app tách sang ticket khác.
### Còn chờ xác nhận
### Tài liệu
Living Truth US-010.
## Acceptance criteria
### US mới
#### AC-101
- Tình huống: đăng nhập trên thiết bị mới
- Khi: nhập đúng mật khẩu
- Kết quả: hiện màn xác nhận OTP
- Ghi chú:
#### AC-102
- Tình huống: hết phiên khi đang nhập OTP
- Khi: bấm Xác nhận
- Kết quả: về màn đăng nhập, hiện "Phiên đăng nhập đã hết hạn"
- Ghi chú:
