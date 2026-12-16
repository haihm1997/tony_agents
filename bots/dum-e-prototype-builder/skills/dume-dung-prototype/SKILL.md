---
name: dume-dung-prototype
description: Dum-E dựng prototype UI chạy được với dữ liệu giả từ hợp đồng dựng đã đủ, bằng skill ui-ux-pro-max (hoặc HTML thuần khi máy chưa có), mỗi màn hay luồng một file HTML tự chứa, rồi chạy kiem_html.py. Dùng sau dume-hop-dong-dung, hoặc khi sửa theo biên bản nghiệm thu của Vision.
---

# Dựng prototype

## Bước 1: chọn công cụ

1. Đọc `prototype.duong` và `prototype.skill_dung` của hồ sơ (mặc định `html`, `ui-ux-pro-max`).
2. Kiểm skill dựng có trên máy (`~/.claude/skills/<skill_dung>/SKILL.md`, hoặc plugin `<skill_dung>@...` đã cài, thấy trong danh sách skill của phiên). Có thì nạp và theo hướng dẫn của skill đó cho phần thẩm mỹ, bố cục, component. Không có thì dựng HTML, CSS, JS thuần và ghi "không có <skill_dung>" ở đầu báo cáo dựng.
3. Nhánh `figma` chỉ khi hồ sơ cho phép **và** phiếu có dòng anh duyệt đúng lần này. Thiếu một trong hai: dừng, hỏi Vision. Nhánh Figma theo skill Figma của dự án, nghiệm thu bằng Figma MCP.

Hợp đồng của dự án có design system hay token (`prototype.design_system`) thì dùng token đó, không tự chọn màu, font.

## Bước 2: dựng

- Mỗi dòng Phạm vi một file, đúng tên trong hợp đồng, lưu ở `<thư mục prototype>/<viec>/`. Vòng sửa thì tăng `_vN`, bản cũ chuyển vào `_cu/`, không xoá.
- **Tự chứa:** CSS, JS, icon (SVG nội tuyến), dữ liệu giả nhúng trong file. Không `<script src="http...">`, không `<link href="http...">`, không font từ mạng, không `fetch` hay `XMLHttpRequest` tới URL ngoài. Mở bằng đường dẫn file khi tắt mạng vẫn chạy.
- **Đủ trạng thái:** mỗi trạng thái trong hợp đồng có cách bật thấy được (nút chuyển trạng thái ở góc, hoặc tham số `?trang-thai=loi`). Ghi cách bật vào báo cáo dựng.
- **Câu chữ:** dán nguyên văn từ mục Câu chữ đã duyệt. Chỗ chưa có câu chữ thì để `[CHƯA CÓ CÂU CHỮ]` thấy rõ trên màn, không tự viết.
- **Dữ liệu giả:** chỉ từ mục Dữ liệu mẫu dùng chung. Email dạng `@example.com`, số điện thoại dạng `0900 000 0xx`, mã định danh có tiền tố `GIA-`.
- **Đánh số chú thích:** mỗi thành phần ứng với một dòng NT-n có nhãn số nhỏ bật tắt được, để Vision đối chiếu.
- Responsive theo `nen_tang` của hợp đồng (web 1440, mobile 375).
- **Script dựng không ghi đè** (kit 1.10, retro 16/12: chạy lại script dựng từ nền cũ đè mất bản đang dở): script vá hay dựng lại ghi ra tên tạm, so khác biệt rồi mới đổi tên; hoặc tự chép bản hiện tại thành `_truoc_<giờ>` trước khi ghi.
- Script Python của việc chạy bằng `python3 <script>` (không thêm `-I`: mất PyYAML của máy).
- Đổi hướng bỏ một kịch bản kiểm thì gỡ nó khỏi lệnh chạy trọn bộ (`final.sh` hay tương đương) ngay lúc đổi.
- Phần lặp giữa các bản (điểm trắng, cuộn tới phần tử, bật trạng thái, đặt trước trạng thái lần đầu của người dùng) gom vào một file trợ giúp dùng chung của việc, không chép vào từng script.
- Bản kế tiếp của cùng nguyên mẫu (kit 1.12): chép tiếp script dựng và bộ kiểm còn dùng, không chép bản HTML gốc của các bản cũ (`vNN_goc.html`), file gỡ lỗi, log `out_*`. Ca kiểm gắn nhãn theo `dume-tu-nghiem-thu` để `kiem_chay.py` chọn được.

## Bước 3: kiểm tĩnh

```
python scripts/kiem_html.py <thư mục việc>/*.html
```

LỖI (tài nguyên ngoài, gọi mạng, dữ liệu trông như thật, tên file sai) thì sửa rồi chạy lại. Không qua bước này thì không sang `dume-tu-nghiem-thu`.

## Khi sửa theo biên bản nghiệm thu

Chỉ sửa đúng dòng biên bản ghi lỗi. Mỗi dòng sửa ghi vào báo cáo dựng vòng mới: dòng NT nào, đã đổi gì. Dòng biên bản mâu thuẫn với hợp đồng thì hỏi Vision, không chọn bên nào.
