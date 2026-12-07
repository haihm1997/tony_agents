---
goi: PRD-A
nhac: PRD-Z chỉ ở front matter, không tính
---
# Gói đặc tả giả (PRD-A)

## B6. Quy tắc

**Quy tắc 1** Mã xác thực hết hạn sau 5 phút.
Kịch bản: 10.1.1–10.1.3

Ràng buộc kế thừa: theo PRD-B, mật khẩu không đổi.

## B7. Phụ thuộc

- PRD-B: dùng chung màn đăng nhập.

## B10. Kịch bản

| # | Nhãn | Bối cảnh | Hành động | Kết quả |
|---|---|---|---|---|
| 10.1.1 | Happy | Người dùng giả có mã còn hạn | Nhập mã | Vào trang chủ |
| 10.1.2 | Error | Mã đã hết hạn | Nhập mã | Hiện câu 11.1 |
| 10.1.3 | Edge | Mã sai 5 lần | Nhập mã | Khoá 15 phút |

## B11. Câu chữ

| # | Chỗ | Câu | Kịch bản |
|---|---|---|---|
| 11.1 | Dưới ô mã | Mã đã hết hạn | 10.1.2 |

## C1. Đối chiếu

- C1.1 Giả định thời hạn 5 phút theo chuẩn chung.
