---
name: dume-tu-nghiem-thu
description: Dum-E tự nghiệm thu prototype vừa dựng trước khi báo Vision - mở trong trình duyệt, đi hết luồng, chụp từng trạng thái, đối chiếu từng dòng NT của hợp đồng, ghi báo cáo dựng và gửi phiếu cho Vision. Dùng ngay sau dume-dung-prototype, mỗi vòng.
---

# Tự nghiệm thu và báo cáo dựng

Luật chung 9: không tin báo cáo, nghiệm thu bằng bằng chứng. Bước này là bằng chứng của Dum-E; Vision vẫn nghiệm thu lại độc lập.

## Bước 1: chạy thật

Thứ tự ưu tiên công cụ:

1. Trình duyệt trong Orca (Design Mode) hoặc trình duyệt của phiên.
2. Lệnh chụp màn chung của kit (kit 1.9; Chromium tự gọi trong sandbox macOS lỗi Mach port và làm Claude Code hỏi anh): `python3 <kit>/kit/chup_man.py <file.html> --ra <thư mục việc>/anh/<file>_<trang-thai>.png --rong 1440 --rong 375 [--bam "<bộ chọn>"]`. Một lệnh riêng, đường dẫn tuyệt đối. Không tự viết script Playwright; lệnh thiếu gì thì ghi đề xuất cho Tony.
3. Không có công cụ nào: ghi "chưa tự chạy được" ở đầu báo cáo, trạng thái phiếu `can-anh`. Không báo đạt khi chưa chạy.

Kiểm theo phạm vi của hợp đồng, không chạy lại cả dự án (anh chốt 07/12/2026):

1. **Mỗi luồng ở "Luồng trong phạm vi": đi hết từ Bắt đầu tới Kết thúc** bằng thao tác thật (bấm, nhập), không mở thẳng màn giữa. Kẹt ở bước nào thì luồng đó là Lệch.
2. **Mọi nút và liên kết trên luồng phải dẫn tới đâu đó**: tới màn kế, đổi trạng thái, hoặc hiện nhãn "Chưa làm ở lát này". Nút bấm không có phản hồi là lỗi.
3. **Luồng bị ảnh hưởng**: chỉ đi lại đúng các luồng hợp đồng liệt kê, ghi kết quả từng luồng. Luồng không có trong danh sách thì không chạy lại.
   **Ca hồi quy chung** (luôn chạy, kit 1.9, retro 08–10/12: lỗi tenant tự đổi người đăng nhập có từ v22, tới v23 mới lộ): đổi qua lại giữa các màn trên luồng, người đăng nhập, vai và tenant đang chọn phải giữ nguyên; một luật có nhiều đường vào thì **bấm thật mọi đường vào và so kết quả** (kit 1.10: luật đúng ở hàng chờ nhưng sai ở trang chi tiết vì chỉ kiểm một đường), không chỉ một.
4. **Chất lượng UI/UX** là tiêu chí chính: căn lề, khoảng cách, cỡ chữ, trạng thái hover và focus, thông báo lỗi đặt cạnh trường, màn 375 không vỡ. Đối chiếu với checklist của skill `ui-ux-pro-max` khi máy có.

Với mỗi file: tắt mạng (hoặc chặn mọi request ngoài) rồi mở; đi hết hành động; bật từng trạng thái; mở console xem lỗi JS. Ảnh lưu `<thư mục việc>/anh/<file>_<trang-thai>_<cỡ>.png`. Ảnh chỉ ở lại máy, không đưa lên Notion, kênh chat hay repo.

## Bước 2: đối chiếu

Bảng luồng trước, rồi bảng NT. Mỗi luồng một kết luận: **Đi hết** (kèm chuỗi ảnh từng bước) hoặc **Kẹt ở bước k** (thấy gì).

Mỗi dòng NT của hợp đồng một kết luận: **Đạt** (kèm ảnh), **Lệch** (thấy gì, khác hợp đồng ở đâu), **Chưa làm được** (vì sao). Không có ảnh thì không ghi Đạt.

## Bước 3: báo cáo dựng

Ghi `<tên file html>_bao-cao.md` cạnh file HTML (khuôn OneID Lab L6):

```markdown
---
viec: <viec>
hop_dong: <đường dẫn>
vong: <n>
cong_cu: <ui-ux-pro-max | HTML thuần | Figma>
tu_chay: <trình duyệt Orca | Playwright | chưa>
---
# Báo cáo dựng: <tên file>

Tóm tắt 3 dòng: đạt bao nhiêu NT, còn gì lệch, cần Vision quyết gì.

## Cách mở và bật trạng thái
## Luồng
| Luồng | Trong phạm vi hay bị ảnh hưởng | Kết luận | Ảnh từng bước |
## Đối chiếu hợp đồng
| NT | Kết luận | Bằng chứng (ảnh) | Ghi chú |
## Giả định em tự đặt (chờ Vision xác nhận)
## Kết quả kiem_html.py
## Đã sửa so với vòng trước (vòng 2 trở đi)
```

## Bước 4: gửi Vision

Phiếu loại `dung`, trạng thái `xong` (mọi NT Đạt hoặc Lệch đã giải thích) hoặc `can-anh` (chưa tự chạy được, hay chạm trần 3 vòng). Thân phiếu: tóm tắt 3 dòng, đường dẫn các file HTML và báo cáo dựng. Cập nhật `TRANG-THAI.md`: chờ Vision nghiệm thu.
