# Khuôn `PROMPT-PRISM.md` (kit 1.14)

Jarvis soạn file này cho mỗi luồng, theo mục "Brief theo luồng" của `jarvis-dieu-phoi`. Anh dán phần dưới đường kẻ cho Bot PRISM ở máy chạy PRISM. Chỗ trong `<...>` thay bằng giá trị thật.

Luật đường dẫn: mọi đường dẫn **tính từ thư mục dự án của kho** (thư mục anh pull về), viết theo kiểu đường dẫn của máy PRISM. Không ghi đường dẫn tuyệt đối, không ghi tên tài khoản máy. Tên file, tag, bản prototype lấy từ phiếu final check của Vision và mở file kiểm lại, không ghi theo trí nhớ.

```markdown
# Prompt gửi Bot PRISM — luồng <tên luồng>

Trước khi dán: `git pull` kho bàn giao. Đường dẫn dưới đây tính từ thư mục `<du-an>` của kho (thư mục anh pull về ở máy PRISM).

Dán nguyên phần dưới cho Bot PRISM:

---

Nhận solution brief luồng **<tên luồng>** của <tên dự án>. Brief đã được PO duyệt, đã qua chấm độc lập. Phase design đã xong bằng prototype HTML, **không làm lại phase design**.

**Đầu vào** (trong thư mục `<du-an>` của kho đã pull về; brief dựa trên prototype tag `<tag>`):
1. Solution brief: `<solution-brief/<luong>/<file brief>>`
2. Mô tả từng màn trong prototype (đường đi tới màn, vai, trạng thái): `<solution-brief/<luong>/man-hinh.md>`
3. PRD bản chốt của màn: `<solution-brief/<luong>/<file PRD>>`
4. Prototype đầy đủ (bản <bản>): `<prototype/<file>.html>`. Mở bằng trình duyệt, đi theo `man-hinh.md`.

Trong file, đường dẫn máy ghi tên tài khoản là `<user>`: dùng đúng thư mục kho đã pull về trên máy này.

**Việc cần làm:**
1. Đọc brief, mô tả màn và PRD. Hoàn thiện tài liệu theo quy trình PRISM.
2. Tách EPIC và User Story cho luồng. Mỗi US có acceptance criteria, lấy từ mục 6.3 (quy tắc nghiệp vụ), 6.4 (quyền theo vai), 10 (kịch bản nghiệm thu) và 11 (câu chữ hiển thị) của brief.
3. Mỗi US ghi màn tương ứng trong prototype theo `man-hinh.md` (Màn 1 đến <n>).
4. Tạo ticket Jira cho team làm dần theo các EPIC.

**Lưu ý:**
- Brief mục 5 có bảng "Chỗ brief khác prototype": ở những chỗ này dev làm theo brief, không theo prototype. Ghi rõ vào US tương ứng.
- Mục "Có trong prototype nhưng không làm" là công cụ xem của prototype. Không tạo US cho các mục này.
- <ràng buộc phạm vi anh đã chốt cho đợt này, nếu có>. Câu mở ở brief mục 15 giữ là câu mở, hỏi PO, không tự quyết.
- Thiếu thông tin hay thấy mâu thuẫn giữa brief, PRD và prototype thì liệt kê lại hỏi PO trước khi tạo ticket.
```

Số mục (6.3, 6.4, 10, 11, 15) theo khung mẫu brief; brief của dự án đánh số khác thì sửa theo brief thật.
