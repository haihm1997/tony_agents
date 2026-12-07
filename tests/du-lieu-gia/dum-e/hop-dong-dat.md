---
viec: 2026-12-05-viec-a
tu: vision
den: dum-e
vong: 1
duong: html
nen_tang: [web, mobile]
---

# Hợp đồng dựng: luồng đăng nhập giả

## Mục đích

Kiểm chứng luồng đăng nhập hai bước với anh trước khi viết brief.

## Phạm vi

| # | Màn hoặc luồng | Tên file |
|---|---|---|
| 1 | Đăng nhập | 2026-12-05_dang-nhap_v1.html |

## Luồng trong phạm vi

| Luồng | Bắt đầu | Các bước (màn → hành động) | Kết thúc |
|---|---|---|---|
| L1 | Đăng nhập | Đăng nhập · nhập số · bấm Tiếp tục | Đăng nhập, trạng thái thành công |

## Luồng bị ảnh hưởng

Không có.

## Mỗi màn

### 1. Đăng nhập

- Thành phần: ô số điện thoại, nút Tiếp tục
- Trạng thái: rỗng · đang tải · lỗi · thành công

## Câu chữ đã duyệt

| Chỗ | Câu chữ nguyên văn |
|---|---|
| Nút chính | Tiếp tục |

## Dữ liệu mẫu dùng chung

| Persona hoặc đối tượng | Giá trị giả |
|---|---|
| Người dùng A | user-a@example.com |

## Quy tắc thấy được trên UI

- Nút Tiếp tục khoá khi ô trống.

## Ràng buộc design

- Cỡ màn: 1440 và 375

## Ngoài phạm vi

- Quên mật khẩu.

## Tiêu chí nghiệm thu

| Mã | Đối chiếu gì |
|---|---|
| NT-1 | Nút Tiếp tục khoá khi ô trống |
