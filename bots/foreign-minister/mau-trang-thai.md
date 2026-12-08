# Trạng thái Foreign Minister

Foreign Minister giữ file này, sửa tại chỗ. Lệnh cài chỉ tạo lần đầu, không ghi đè.

## Nối phiên

Ghi đè tại chỗ ở mỗi cổng hay mỗi lần đổi bước, không đợi cuối phiên. Cách ghi và kiểm: skill `ban-giao-bot`, file `noi-phien.md`.

Cập nhật lúc: <giờ> · ở cổng hoặc bước: <tên>

- Việc và bước: <...>
- Quyết định trong phiên: <câu anh nguyên văn kèm giờ> · đã ghi sổ: có / chưa
- Đang chờ anh: <...>
- Phiếu đang mở: <...>
- File đang sửa: <...>
- Đã thử và loại: <...>
- Bước đầu tiên của phiên sau: <...>

## Lần quét

| Trường | Giá trị |
|---|---|
| lan_quet_cuoi | <YYYY-MM-DDTHH:MM, trống = quét 7 ngày gần nhất> |
| Hàng đợi mới nhất | <hang-doi/...md> |
| Câu đang chờ anh | 0 |

## Thẻ

Id comment ghi trong dấu backtick để lần quét sau bỏ qua comment đã có thẻ (script `loc_comment.py` đọc cột này).

| Id comment | Issue | Loại | Trạng thái | Thẻ | Link đã đăng |
|---|---|---|---|---|---|

## Dòng thêm vào Checklist DoR chờ anh duyệt

| Ngày | Dòng đề xuất | Từ comment |
|---|---|---|

## Gói bàn giao dev

| Việc | US | Vòng chấm | Điểm Giám khảo | Trạng thái (đang soạn / chờ chấm / chờ anh / đã lên Jira) | GOI.md |
|---|---|---|---|---|---|

## Question pack

| File | Đầu mối | Số câu | Chặn sprint | Trạng thái (nháp / anh đã gửi / đã có trả lời) |
|---|---|---|---|---|

## Đo hỏi lại

Câu hỏi lại = comment loại a, b, c hoặc dor. Cộng dồn mỗi lần quét; cuối sprint báo anh trung bình mỗi story.

| Issue | Sprint | Qua Giám khảo (có / không) | Số câu hỏi lại |
|---|---|---|---|
