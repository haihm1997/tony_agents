---
viec: <YYYY-MM-DD>-<ten-ngan>
prototype: <ten-nguyen-mau>   # kit 1.12: tên nguyên mẫu không ngày, không _vN (ví dụ admin-portal-gop-day-du); cùng tên = cùng việc, Dum-E giữ phiên
tu: vision
den: dum-e
vong: 1
duong: html            # html | figma (figma cần anh duyệt đúng lần này)
nen_tang: [web]        # web | mobile
---

# Hợp đồng dựng: <tên luồng>

## Mục đích

<Prototype chứng minh điều gì, cho ai xem.>

## Phạm vi

| # | Màn hoặc luồng | Tên file |
|---|---|---|
| 1 | <màn> | <YYYY-MM-DD>_<man-hoac-luong>_v1.html |

## Luồng trong phạm vi

Mỗi luồng phải đi hết được từ đầu tới cuối trên prototype (anh chốt 07/12/2026: chất lượng UI/UX và đi full một luồng là quan trọng nhất).

| Luồng | Bắt đầu | Các bước (màn → hành động) | Kết thúc |
|---|---|---|---|
| L1 | <màn đầu> | <màn 1 · bấm X → màn 2 · ...> | <màn cuối, trạng thái> |

## Luồng bị ảnh hưởng

Luồng đã có ở lát trước mà lát này đụng tới, lấy từ `FEATURE-MAP.md` của dự án. Chỉ kiểm lại các luồng này, không chạy lại cả dự án. Không có thì ghi "không có".

| Luồng | File prototype | Vì sao bị ảnh hưởng |
|---|---|---|

## Mỗi màn

### 1. <màn>

- Thành phần: <...>
- Trường: <tên trường · kiểu · bắt buộc · ví dụ giả>
- Hành động: <nút · kết quả>
- Trạng thái: rỗng · đang tải · lỗi · thành công · không có quyền

## Câu chữ đã duyệt

| Chỗ | Câu chữ nguyên văn |
|---|---|

## Dữ liệu mẫu dùng chung

| Persona hoặc đối tượng | Giá trị giả |
|---|---|

## Quy tắc thấy được trên UI

- <quy tắc>

## Ràng buộc design

- Design system hoặc token: <...>
- Cỡ màn: <1440 · 375>

## Ngoài phạm vi

- <...>

Nút hay liên kết trên luồng mà lát này chưa làm: vẫn bấm được và hiện nhãn "Chưa làm ở lát này". Không dùng chữ "Ngoài phạm vi" trên giao diện.

## Tiêu chí nghiệm thu

| Mã | Đối chiếu gì |
|---|---|
| NT-1 | <...> |
