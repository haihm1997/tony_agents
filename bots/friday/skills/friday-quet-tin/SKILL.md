---
name: friday-quet-tin
description: Friday quét các nguồn công khai trong nguon.yaml (Techmeme, Hacker News, This Week in Startups, Product Hunt), lọc theo bốn mảng của anh Tony, bỏ tin đã gửi bằng chong_trung.py, và ghi bản tin ngày mỗi mục có link nguồn. Dùng khi anh nói "quét tin" hoặc automation hằng ngày chạy.
---

# Quét tin (pm-radar)

Đầu ra: `ban-tin/<YYYY-MM-DD>.md` trong thư mục Friday, theo [mau-ban-tin.md](mau-ban-tin.md).

## Bước 1: đọc nguồn

Danh sách nguồn ở [nguon.yaml](nguon.yaml); hồ sơ `friday.nguon_them` thêm nguồn riêng. Mỗi nguồn đọc theo `cach` ghi trong file (RSS trước, trang sau). Chỉ lấy bài trong `cua_so_gio` (mặc định 36 giờ cho bản tin ngày). Nguồn lỗi thì ghi vào `TRANG-THAI.md` rồi đi tiếp, không dừng cả lượt.

## Bước 2: lọc

Giữ mục khi trả lời "có" cho ít nhất một câu:

| Câu | Ví dụ giữ |
|---|---|
| Có chạm một trong bốn mảng `friday.linh_vuc`? | SSO, định danh, KYC, ví, thanh toán, CRM, POS, ERP, quản trị doanh nghiệp |
| Có ra mắt, đổi giá, đổi chính sách của sản phẩm cùng loại? | Một nền tảng định danh đổi cách tính phí |
| Có cách làm UX hay quy trình sản phẩm đáng học? | Luồng onboarding mới, mẫu duyệt hai người |
| Có quy định, chuẩn mới ảnh hưởng mảng tài chính hay dữ liệu cá nhân? | Chuẩn xác thực mới, luật bảo vệ dữ liệu |

Bỏ: tin gọi vốn không kèm sản phẩm, tin tuyển dụng, tin đồn không nguồn, bài chỉ là ý kiến không có dữ kiện.

Tối đa `friday.toi_da_muc_ngay` mục (mặc định 10). Xếp theo mức đáng đọc, không theo nguồn.

## Bước 3: chống trùng

```
python scripts/chong_trung.py kiem ban-tin/<ngày>.md --lich-su da-gui.jsonl
```

Bỏ các mục script báo trùng (cùng link sau khi chuẩn hoá, bỏ `utm_*`, `#`, dấu `/` cuối). Cùng một sự kiện từ hai nguồn thì gộp một mục, ghi cả hai link.

## Bước 4: viết

Mỗi mục theo mẫu: tiêu đề, Link, Nguồn, Ngày, Mảng, Tóm tắt (tối đa 2 câu, nguồn nói), Vì sao liên quan (em suy luận, ghi rõ), Dùng cho (nhãn trong `friday.goi_y_dung_cho`, không ghi tên khách hay dự án thật nếu anh chưa đặt nhãn).

Rồi chạy kiểm và ghi lịch sử:

```
python ../friday-ban-tin-tuan/scripts/kiem_ban_tin.py ban-tin/<ngày>.md --tu-cam "<friday.tu_cam, ngăn bằng dấu phẩy>"
python scripts/chong_trung.py ghi ban-tin/<ngày>.md --lich-su da-gui.jsonl
```

Hết LỖI mới báo anh. Báo bằng 1–3 câu và đường dẫn file.
