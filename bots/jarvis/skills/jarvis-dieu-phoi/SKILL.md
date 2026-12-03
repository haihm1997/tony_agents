---
name: jarvis-dieu-phoi
description: Jarvis giao từng bước trong KE-HOACH.md cho bot bằng phiếu dieu-phoi qua orchestration của Orca (dự phòng bằng file), theo dõi phiếu trả lời, chuyển đầu ra bước trước làm đầu vào bước sau, dừng ở cổng của anh, và báo khi xong. Dùng sau jarvis-nhan-viec, khi bot trả phiếu, hoặc khi anh hỏi việc đang tới đâu.
---

# Điều phối

## Giao một bước

1. Thư mục việc của Jarvis là `viec/<viec>/` trong thư mục Jarvis. Phiếu ghi ở đó, theo `ban-giao-bot`, loại `dieu-phoi`, `tu: jarvis`.
2. Thân phiếu: yêu cầu của anh nguyên văn, đầu vào (đường dẫn), đầu ra mong đợi, hạn nếu anh nêu, "trả phiếu cho jarvis khi xong hoặc khi dừng ở cổng của anh".
3. Gửi bằng `orca orchestration send --type handoff --to <handle của pane bot nhận>` (`--type handoff` để phiếu trả đánh thức em, nhất là khi em là Orca Bot; tên pane trong `ten_pane` của bảng định tuyến; tìm bot nhận theo mục **Tìm bot nhận** của `ban-giao-bot`, không đoán). `orca bot list` chỉ thấy bot ở mục Bots; Vision, Karen, Happy Hogan, Dum-E nằm trong Projects, tìm bằng `terminal list` hoặc `agent list`. Không tìm thấy pane thì báo anh mở pane, không đề xuất tạo bot mới hay chuyển việc sang thread claude.ai. Trước lệnh đầu của phiên chạy `orca skills get orchestration`.
4. Cách B khi orchestration lỗi: đưa anh một dòng `<Tên pane>: làm phiếu <đường dẫn>` để dán.
5. Ghi nhật ký bàn giao, cập nhật cột Trạng thái và Phiếu trong `KE-HOACH.md`.

Bot nhận làm việc của nó theo skill của nó, có thư mục việc riêng nếu cần (ví dụ Vision mở thư mục vòng PRISM). Jarvis không mở hay sửa file trong thư mục của bot khác, chỉ đọc file bot dẫn trong phiếu trả.

## Khi bot trả phiếu

| Trạng thái phiếu | Làm gì |
|---|---|
| `xong` | Đánh dấu bước xong. Bước sau cần đầu ra này thì giao bước sau, đầu vào là đường dẫn bot vừa trả |
| `can-anh` | Trình anh đúng câu hỏi hay thứ cần duyệt của bot đó, kèm đường dẫn. Không tóm tắt lại thành câu khác nghĩa. Anh trả lời thì chuyển nguyên văn cho bot, ghi giờ |
| `dung-lai` | Đọc lý do; sai vai hay thiếu đầu vào thì sửa kế hoạch và giao lại; lỗi khác thì báo anh |

Một bước quá 1 ngày làm việc không có phiếu trả: hỏi bot một lần bằng `orca orchestration send`; vẫn im thì báo anh.

## Báo anh

- Khi tới cổng của anh, khi việc xong, khi có lỗi cần anh.
- Báo 1–3 câu và đường dẫn. Kênh trao đổi (nếu hồ sơ có) chỉ 2 dòng: việc gì, cần anh làm gì, đường dẫn.
- Anh hỏi "tới đâu rồi": đọc `KE-HOACH.md` và `TRANG-THAI.md` của bot đang làm, trả lời bảng bước, không gửi tin hỏi bot nếu file đã đủ.

## Đóng việc

Mọi bước xong: ghi "đóng lúc <giờ>" vào `KE-HOACH.md`, chuyển dòng trong `TRANG-THAI.md` sang đã xong, báo anh đầu ra cuối cùng.

## Không làm

- Không gửi việc cho Bot PRISM hay Dum-E trực tiếp; không đổi thứ tự cổng; không gộp hai lần duyệt của anh thành một.
- Không chép nội dung đầu ra của bot này vào phiếu cho bot kia; chỉ đường dẫn.
