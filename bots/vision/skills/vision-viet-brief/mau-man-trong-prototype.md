# Khuôn cho brief theo luồng (kit 1.15)

Dùng với mục "Brief theo luồng" của `vision-viet-brief`. Ba khuôn: phần thêm vào brief, file `man-hinh.md`, và cây thư mục luồng. Chỗ trong `<...>` thay bằng giá trị thật; ví dụ dưới đây dùng ký hiệu, không phải dữ liệu dự án.

Quy ước đường dẫn, dùng cho cả ba khuôn:

- **Trong kho:** tính từ gốc kho bàn giao, gạch chéo xuôi, ví dụ `<du-an>/prototype/<file>.html`.
- **Trên máy PRISM:** `thu_muc.ban_giao_may_prism` của hồ sơ nối với phần sau thư mục dự án, viết theo kiểu đường dẫn của máy đó. Tên tài khoản luôn viết `<user>`, kể cả khi hồ sơ ghi tên thật.

## 1. Phần thêm vào brief

Mẫu brief của dự án đã có các chỗ này thì điền; chưa có thì chèn đúng vị trí ghi dưới đây. Tiêu đề không đánh số để khung mục 0–16 giữ nguyên.

**Front matter**, thêm một trường:

```yaml
design_handoff: "Prototype <bản> trong kho bàn giao, tag `<tag>` (commit <hash ngắn>), file `<đường dẫn trong kho>`. Màn, đường đi, vai, trạng thái: file `man-hinh.md` cùng thư mục. PRISM bỏ qua phase design."
```

**Mục 0**, thêm một gạch đầu dòng: design đã có ở prototype nào (bản, tag, file), PRISM bỏ qua phase design, dev dựng theo bản prototype mới nhất anh đồng bộ.

**Ngay sau mục 0**, chèn:

```markdown
## Màn trong prototype

Brief dựa trên prototype <bản>, anh duyệt <ngày>: kho bàn giao, tag `<tag>` (commit <hash ngắn>). Anh pull kho về máy PRISM tại `<thu_muc.ban_giao_may_prism, tài khoản viết <user>>` (tương ứng `<du-an>/` trong kho). Không có ảnh chụp: mở file prototype bằng trình duyệt và đi theo `man-hinh.md`.

| Tài liệu | Đường dẫn trên máy PRISM | Đường dẫn trong kho |
|---|---|---|
| Prototype <bản> (tag `<tag>`) | | |
| Solution brief | | |
| Mô tả màn | | `<du-an>/solution-brief/<luong>/man-hinh.md` |
| PRD bản chốt của màn | | |

| Màn | Đường đi tới màn | Vai cần chọn | Trạng thái chính | Chi tiết |
|---|---|---|---|---|
| 1. <tên màn> | <menu → mục → nút> | <vai> | <2–4 trạng thái> | `man-hinh.md` Màn 1 |

Prototype có bản mới hơn thì anh báo PRISM bản nào là mốc.
```

**Mục 5**, câu mở đầu trước bảng tính năng: "Bố cục, trường, trạng thái và câu chữ của từng tính năng có trong prototype <bản> (đường đi tới màn: `man-hinh.md`). Dev dựng theo prototype; brief mô tả luật."

**Cuối mục 5**, sau "Ngoài phạm vi", chèn hai khối:

```markdown
#### Chỗ brief khác prototype <bản>

Dev làm theo brief; prototype giữ nguyên tới bản sau.

| # | Chỗ | Prototype <bản> | Brief (chuẩn) | Nguồn của brief |
|---|---|---|---|---|
| 1 | | | <hành vi, kèm Quy tắc và kịch bản> | <anh chốt ngày nào, hay mục nào của PRD đã chốt> |

#### Có trong prototype nhưng không làm

- <công cụ xem của nguyên mẫu: chỗ đổi vai, bảng giả lập, nút "Giả lập: ..."> `[rejected]`
- <màn của luồng khác nằm chung file prototype> `[scheduled <gói nào>]`
```

Không có chỗ khác thì ghi một dòng "Không có chỗ khác (đã đối chiếu <ngày>)", không bỏ khối.

## 2. File `man-hinh.md`

```markdown
---
tai_lieu: Mô tả màn luồng <luồng> trong prototype <bản>
di_kem: <tên file brief> (cùng thư mục)
ngay: <YYYY-MM-DD>
trang_thai: Nháp
---

# Màn luồng <luồng> trong prototype <bản>

## Tóm tắt

- File này chỉ chỗ xem từng màn của luồng trong prototype, để PRISM và dev đọc đúng chỗ. Luật nghiệp vụ nằm ở brief cùng thư mục. Brief và prototype lệch nhau thì làm theo brief, mục 5 "Chỗ brief khác prototype".
- Prototype: tag `<tag>` (commit <hash ngắn>), file `<đường dẫn trong kho>`. Mở bằng trình duyệt; dữ liệu là dữ liệu giả.
- Không có ảnh chụp. Mỗi màn ghi: đường đi, vai cần chọn, trạng thái chính và cách xem.

## Đường dẫn trên máy PRISM

<cùng bảng đường dẫn như mục "Màn trong prototype" của brief>

## Cách dùng prototype

| Việc | Cách làm |
|---|---|
| Mở | |
| Chọn vai | <vai dùng cho luồng; vai nào chỉ để xem nguyên mẫu, không làm> |
| Công cụ giả lập | <cách bật; ghi rõ đây là công cụ của prototype, không dựng lên sản phẩm> |

## Màn 1. <tên màn>

- Đường đi: <menu → mục → nút>.
- Vai: <vai nào thấy gì>.
- Thành phần: <khối, nút, thanh; kèm số Quy tắc của brief>.
- Trạng thái chính và cách xem:

| Trạng thái | Cách xem (thao tác, dữ liệu giả, mã tình huống) | Brief (Quy tắc, kịch bản) |
|---|---|---|
| | | |

- Prototype khác brief ở màn này (làm theo brief): <tóm tắt, dẫn số dòng bảng ở mục 5>.
```

Mỗi màn của luồng một mục, kể cả hộp thoại và panel. Màn thuộc gói khác mà luồng chỉ dùng một phần thì ghi rõ phần nào luồng dùng.

## 3. Thư mục luồng

```
<thu_muc.kho_ban_giao>/solution-brief/<luong>/
  <YYYY-MM-DD>_<epic>_<luong>_solution-brief_v0.x.md    brief đã chốt
  man-hinh.md                                            mô tả từng màn
  <tên file PRD bản chốt của màn>                        chép nguyên, để thư mục tự đủ
  PROMPT-PRISM.md                                        Jarvis soạn, Vision chép vào cùng commit
```

Không có file HTML riêng cho từng màn, không có ảnh chụp.
