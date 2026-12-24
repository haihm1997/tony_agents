---
name: dume-tu-nghiem-thu
description: Dum-E tự nghiệm thu prototype vừa dựng trước khi báo Vision - mở trong trình duyệt, đi hết luồng, chụp từng trạng thái, đối chiếu từng dòng NT của hợp đồng, ghi báo cáo dựng và gửi phiếu cho Vision. Dùng ngay sau dume-dung-prototype, mỗi vòng.
---

# Tự nghiệm thu và báo cáo dựng

Luật chung 9: không tin báo cáo, nghiệm thu bằng bằng chứng. Bước này là bằng chứng của Dum-E; Vision vẫn nghiệm thu lại độc lập.

## Bước 1: chạy thật

Thứ tự ưu tiên công cụ:

1. Trình duyệt trong Orca (Design Mode) hoặc trình duyệt của phiên.
2. Lệnh chụp màn chung của kit (kit 1.9; Chromium tự gọi trong sandbox macOS lỗi Mach port và làm Claude Code hỏi anh): `python3 <kit>/kit/chup_man.py <file.html> --ra <thư mục việc>/anh/<file>_<trang-thai>.png --rong 1440 --rong 375 [--bam "<bộ chọn>"]`. Một lệnh riêng, đường dẫn tuyệt đối.
3. Bộ kiểm tự động của việc (script Playwright trong `kiem/`): **luôn chạy qua** `python3 <kit>/kit/kiem_chay.py <thư mục kiểm> --ho-so <hồ sơ> ...` (kit 1.12), không gọi `python3 ntNN.py` từng file, không viết `final.sh`/`runall.sh` chạy lần lượt. Lệnh chạy song song, chạy ngoài sandbox không hỏi anh, ghi log ra `out/` và chỉ in tóm tắt.
4. Không có công cụ nào: ghi "chưa tự chạy được" ở đầu báo cáo, trạng thái phiếu `can-anh`. Không báo đạt khi chưa chạy.

Kiểm theo phạm vi của hợp đồng, không chạy lại cả dự án (anh chốt 07/12/2026). **Hai tầng** (kit 1.12; đợt v29–v31 bộ hồi quy 354 ca × 2 cỡ chạy ở mọi vòng, chiếm ~60% thời gian):

| Tầng | Khi nào | Lệnh | Cỡ màn |
|---|---|---|---|
| Vòng dựng | Mỗi lần sửa xong, kể cả vòng sửa theo biên bản | `kiem_chay.py ... --nhan <vùng chạm>`: ca `smoke` + ca `vung` có nhãn trùng màn trong Phạm vi và **mọi nhãn trong Bản đồ ảnh hưởng** (kit 1.13) | một cỡ (cỡ đầu trong nhãn, mặc định 1440) |
| Vòng cuối | Một lần, ngay trước khi gửi phiếu `xong` cho Vision | `kiem_chay.py ... --file <bản.html> --file-cu <bản trước> --day-du` | mọi cỡ trong nhãn |

Vòng sửa chỉ đổi câu chữ hay CSS một chỗ: tầng vòng dựng với nhãn của màn đó là đủ, rồi vòng cuối. Ca Lệch thì sửa và chạy lại đúng ca đó bằng `--chi <script>`, không chạy lại cả lượt. Bộ kiểm cũ lệch chỉ vì bố cục mới (không phải lỗi chức năng): sửa helper dùng chung một chỗ hoặc hạ ca đó xuống `tang=day-du` kèm ghi chú trong báo cáo, không viết bộ mới cho từng bản.

**Bộ ca bắt buộc** (kit 1.16, retro 24/12: bộ kiểm đạt hết mà anh mở ra vẫn thấy lỗi). Việc nào cũng chép [scripts/ca_bat_buoc.py](scripts/ca_bat_buoc.py) vào thư mục kiểm, sửa khối CẦN SỬA (đủ màn trong Phạm vi và Bản đồ ảnh hưởng). Ca này bấm mọi dòng của mọi danh sách, mở bản mới trên dữ liệu bản cũ, đo canh hàng, đường kẻ, tương phản. `--day-du` từ chối chạy khi thiếu ca này.

**Đúng bản đang kiểm**: ca đọc đường dẫn từ biến `KIEM_FILE` (bản trước: `KIEM_FILE_CU`), không ghi cứng tên file. `kiem_chay.py` soát cú pháp mọi ca và script trước khi chạy, in tên file kèm md5, dừng khi ca trỏ bản khác. Vừa đổi tên màn hay thuật ngữ thì thêm `--tu-cu "tên cũ"`.

Viết ca kiểm mới: dòng nhãn trong 15 dòng đầu, ví dụ `# kiem: tang=vung; nhan=trang-tenant,huong-dan; co=1366,1440`. Nhãn là tên luồng hay màn theo `FEATURE-MAP.md` (chữ thường, gạch nối). Mỗi việc giữ 3–6 ca `smoke` (mở được, đổi màn, giữ người đăng nhập và tenant, 0 lỗi JS, 0 request ngoài). Script nhận cỡ màn ở tham số đầu, in `LỆCH ...` cho ca hỏng. Script cũ còn dùng thì thêm dòng nhãn; script gỡ lỗi (`dbg*.py`) không gắn nhãn.

1. **Mỗi luồng ở "Luồng trong phạm vi": đi hết từ Bắt đầu tới Kết thúc** bằng thao tác thật (bấm, nhập), không mở thẳng màn giữa. Kẹt ở bước nào thì luồng đó là Lệch.
2. **Mọi nút và liên kết trên luồng phải dẫn tới đâu đó**: tới màn kế, đổi trạng thái, hoặc hiện nhãn "Chưa làm ở lát này". Nút bấm không có phản hồi là lỗi.
3. **Bản đồ ảnh hưởng** (kit 1.13): kiểm đúng các màn và thành phần hợp đồng liệt kê, ghi kết quả từng dòng. Dòng `đổi kỳ vọng`: thấy đúng thay đổi ghi ở cột "Đổi gì". Dòng `giữ nguyên`: không đổi gì so với bản trước, lệch là lỗi. Màn không có trong bản đồ thì không chạy lại (trừ ca smoke và lượt `--day-du` vòng cuối, là lưới an toàn cho chỗ Vision đọc tài liệu không thấy).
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
tu_chay: <kiem_chay.py | trình duyệt Orca | chưa>
---
# Báo cáo dựng: <tên file>

Tóm tắt 3 dòng: đạt bao nhiêu NT, còn gì lệch, cần Vision quyết gì.

## Cách mở và bật trạng thái
## Luồng
| Luồng | Trong phạm vi hay bị ảnh hưởng | Kết luận | Ảnh từng bước |
## Đối chiếu hợp đồng
| NT | Kết luận | Bằng chứng (ảnh) | Ghi chú |
## Bản đồ ảnh hưởng
| Nhãn | Loại | Kết luận | Ca kiểm |
## Ảnh hưởng em thấy thêm (ngoài bản đồ, để Vision bổ sung FEATURE-MAP)
## Giả định em tự đặt (chờ Vision xác nhận)
## Kết quả kiểm (bảng `out/tom-tat.md` của lượt `--day-du`, dán nguyên; kèm kết quả kiem_html.py)
## Đã sửa so với vòng trước (vòng 2 trở đi)
```

## Bước 4: gửi Vision

Phiếu loại `dung`, trạng thái `xong` (mọi NT Đạt hoặc Lệch đã giải thích) hoặc `can-anh` (chưa tự chạy được, hay chạm trần 3 vòng). Thân phiếu: tóm tắt 3 dòng, đường dẫn các file HTML và báo cáo dựng. Cập nhật `TRANG-THAI.md`: chờ Vision nghiệm thu.
