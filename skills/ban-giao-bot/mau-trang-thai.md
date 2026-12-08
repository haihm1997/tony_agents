# Trạng thái vòng: <YYYY-MM-DD>-<ten-ngan>

Vision giữ file này, sửa tại chỗ. Bot PRISM chỉ đọc.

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

## Hiện tại

| Trường | Giá trị |
|---|---|
| Brief | <đường dẫn bản đã chốt trong thư mục Phase 0> |
| Phiên bản brief | <v0.x> |
| Nhánh sprint | <sprint/N> |
| Nhánh làm việc | <docs/JIRA-KEY-ten-ngan> |
| Commit ghim | <hash> |
| Giai đoạn | chuan-bi / kiem-brief / cho-anh-chot-brief / import / feedback / validate / cho-anh / ket-thuc / dung-lai |
| Vòng validate | 0 / 5 |
| Đang chờ | <ai, việc gì, từ phiếu nào> |
| Cách gửi | orchestration / file |
| Run Orca | <run id, nếu có> |

## Số finding theo vòng validate (chỉ phần của mình)

| Vòng | Blocker | Warn | Mới | Đã đóng | Mang sang | Ghi chú |
|---|---|---|---|---|---|---|

Luật dừng: vòng thứ 5 là trần; số "Mới" không giảm qua 2 vòng liên tiếp thì dừng sớm và báo anh.

## Commit cục bộ (chưa push)

| # | Hash | Subject | Ký tự | Vòng |
|---|---|---|---|---|

## Ngoài phần mình (để anh báo Tech Lead hoặc PO khác)

| Mã finding | Luật | Thuộc pack hoặc người | Có từ vòng |
|---|---|---|---|
