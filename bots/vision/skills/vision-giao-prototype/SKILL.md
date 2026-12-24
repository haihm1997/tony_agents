---
name: vision-giao-prototype
description: Vision viết hợp đồng dựng prototype cho Dum-E · Prototype builder sau khi anh chốt phần A, gửi phiếu dung, rồi nghiệm thu độc lập kết quả và ghi biên bản nghiệm thu để anh duyệt. Dùng khi anh nói "dựng prototype", "làm bản demo", hoặc khi một Epic cần prototype trước brief. Chỉ dùng khi hồ sơ bật Dum-E.
---

# Giao prototype cho Dum-E và nghiệm thu

Vai theo OneID Lab L11: Vision chuẩn bị đầu vào và nghiệm thu, Dum-E dựng, anh duyệt cuối. Vision **không tự sửa** file của Dum-E; lỗi ghi vào biên bản và giao lại.

Hồ sơ chưa bật Dum-E (`bot_bat.dum_e: false`) hoặc `prototype.duong: tat`: không dùng skill này; nếu anh cần hình dung giao diện thì làm wireframe trong proposal HTML như cũ.

## Bước 1: hợp đồng dựng

Sau khi anh chốt giải pháp (cổng 1). Mở thư mục việc trong thư mục bàn giao (hoặc dùng thư mục của vòng PRISM đang chạy), chép khuôn `mau-hop-dong-dung.md` của skill `dume-hop-dong-dung` thành `hop-dong-dung_v<vòng>.md`.

- Mục Mỗi màn, Quy tắc, Câu chữ lấy từ phần A đã chốt và nháp brief, **không thêm điều anh chưa chốt**. Câu chữ chưa duyệt thì để trống mục đó; Dum-E sẽ hiện `[CHƯA CÓ CÂU CHỮ]`.
- Bố cục chính thức theo thiết kế của PD nếu đã có; ghi link Figma vào Ràng buộc design và ghi rõ "prototype chỉ kiểm chứng luồng".
- **Luồng trong phạm vi:** luồng của lát này, mỗi luồng đi hết được từ đầu tới cuối. Anh chốt 07/12/2026: quan trọng nhất là chất lượng UI/UX và đi full được một luồng; không dựng màn rời.
- **Bản đồ ảnh hưởng** (kit 1.13, anh chốt 16/12/2026): tra `FEATURE-MAP.md` (mục dưới), liệt kê mọi màn và thành phần dùng chung đã có mà lát này đụng tới, ngoài màn trong Phạm vi. Mỗi dòng một Loại:
  - `đổi kỳ vọng`: lát này cố ý đổi bố cục, câu chữ hay luật ở đó; ghi rõ đổi gì nhìn thấy được (ví dụ "panel mở sẵn lần đầu nên dưới 1440 px thanh giỏ thu thành nút"). Dum-E sửa ca kiểm cũ trước khi dựng.
  - `giữ nguyên`: không được đổi, chỉ kiểm lại; lệch là lỗi.
  Cách tra: (1) màn có chung trường hay quy tắc với lát mới; (2) màn cùng dùng thành phần lát này sửa (cột Thành phần dùng chung); (3) màn mở từ, hay dẫn tới, màn trong Phạm vi. Nhãn viết thường gạch nối, đúng tên màn trong FEATURE-MAP (nhãn ca kiểm của Dum-E dùng cùng tên). Chỉ các dòng này được kiểm lại; không chạy lại cả dự án.
- **Phạm vi góp ý** (kit 1.16): góp ý của anh chỉ áp màn anh nêu. Màn khác có cùng chỗ đó thì ghi vào phiếu trả "có áp luôn cho <màn> không", không đưa vào hợp đồng khi anh chưa trả lời.
- **Bản gửi dev** không có nút, thanh giả lập trạng thái; điều khiển giả lập chỉ ở bản nội bộ.
- Nút trên luồng mà lát này chưa làm: ghi vào Ngoài phạm vi, Dum-E hiện nhãn "Chưa làm ở lát này".
- **AC là chuẩn:** khi đang có AC hay gói đặc tả đã chốt mà prototype lệch, sửa prototype theo AC.
- Dữ liệu mẫu dùng chung: dùng đúng persona và ví dụ sẽ dùng ở mục 10–11 của brief, để brief và prototype khớp nhau.
- **Trường `prototype:`** (kit 1.12): tên nguyên mẫu không ngày, không `_vN` (ví dụ `admin-portal-gop-day-du`). Bản kế tiếp của cùng nguyên mẫu giữ đúng tên này dù mở thư mục việc mới, để Dum-E giữ phiên.
- Chạy `kiem_hop_dong.py` của skill đó. Hết LỖI mới gửi.

**Phiên Dum-E** (kit 1.9, 1.12): bản kế tiếp của cùng nguyên mẫu (cùng `prototype:`) gửi vào phiên Dum-E đang mở, kể cả khi là thư mục việc mới. Đổi nguyên mẫu, hay Dum-E gửi phiếu `noi-phien`, thì Vision tự mở phiên mới, không qua Jarvis: `python3 <kit>/kit/mo_phien.py --ho-so <hồ sơ> --bot dum_e --viec "<việc>" --chi-khi-noi-phien-dat --viec-dau <phiếu giao> --dong-cu --that` (đường dẫn tuyệt đối, một lệnh riêng). Kit 1.10: ghi phiếu trước rồi mới mở; Dum-E làm phiếu đó ngay khi mở, Vision không gửi thêm tin, không chờ lời chào. Pane cũ được đóng; địa chỉ pane mới ghi ở `DANH-BA-PANE.json`.

**Góp ý UX chưa rõ tương tác** (tooltip, hướng dẫn, onboarding): hỏi anh một câu có phương án trước khi giao Dum-E. Góp ý sau final check thì giao như bản MVP mới, không sửa đè bản đã chốt.

Gửi Dum-E phiếu loại `dung` theo `ban-giao-bot`. Nhánh `figma` cần anh duyệt đúng lần này; ghi "anh duyệt lúc <giờ>" trong phiếu.

## Bước 2: nghiệm thu

Khi Dum-E trả phiếu `dung` trạng thái `xong`:

1. **Dựa vào bộ kiểm của Dum-E, soát bằng mắt** (kit 1.12, anh chốt 16/12/2026: Vision chạy lại script riêng sau Dum-E là kiểm hai lần cùng một thứ):
   - Đối chiếu bảng "Bản đồ ảnh hưởng" của báo cáo dựng với hợp đồng: dòng nào cũng có kết luận và ca kiểm.
   - Dòng `Đang kiểm:` trong `out/tom-tat.md` có md5 trùng file đang nghiệm thu, và có ca `ca_bat_buoc.py` (kit 1.16); thiếu thì Trả lại.
   - Đọc `out/tom-tat.md` của lượt `--day-du` trong báo cáo dựng: đủ ca của mọi dòng NT, mọi ca Đạt, giờ chạy sau lần sửa file HTML cuối. Thiếu ca, có ca Lệch hay lượt chạy cũ hơn file thì Trả lại, không tự chạy bù.
   - Mở file HTML (trình duyệt của phiên hoặc ảnh `chup_man.py`), đi bằng mắt luồng chính trong phạm vi và soát điều script không bắt được: vị trí và nhãn hành động chính, câu chữ, bố cục, cảm giác dùng thật. Đối chiếu ảnh trong báo cáo với hợp đồng.
   - Chỉ chạy lại ca của dòng NT em nghi (ảnh và kết luận không khớp, ca viết sai ý hợp đồng): `python3 <kit>/kit/kiem_chay.py <thư mục kiểm> --ho-so <hồ sơ> --chi <script>`. Không viết bộ kiểm riêng của Vision, không chạy lại cả bộ.
2. Đối chiếu từng dòng NT với hợp đồng, với phần A đã chốt, với effective truth (AC đã ship) và quyết định mới nhất trong sổ. Lỗi đã gặp ở dự án công ty: đặt sai vị trí một nút hành động, trái định hướng sản phẩm và AC đã ship; vì vậy luôn kiểm vị trí và nhãn của hành động chính.
3. Ghi biên bản `<tên file html>_nghiem-thu.md` cạnh file HTML:

```markdown
---
viec: <viec>
vong: <n>
ket_luan: Đạt | Trả lại | Cần anh
---
# Biên bản nghiệm thu: <tên file>

Tóm tắt 3 dòng.

| NT | Kết luận | Em thấy gì | Nguồn đối chiếu |
## Lỗi giao lại Dum-E (nếu Trả lại)
## Điều prototype chứng minh (để đưa vào brief bằng chữ)
```

4. Trả lại: gửi Dum-E phiếu `nghiem-thu` dẫn biên bản. Trần 3 vòng; vòng 3 vẫn Trả lại thì dừng, trình anh.
5. Đạt: trình anh biên bản (cổng mới: duyệt prototype). Anh duyệt thì ghi phần "Điều prototype chứng minh" vào brief bằng chữ (bố cục, trường, trạng thái, câu chữ), vì brief phải tự đứng được khi không kèm HTML.

## Feature map

`FEATURE-MAP.md` đặt ở thư mục Phase 0 của dự án, Vision giữ. Một bảng, mỗi dòng một luồng:

| Luồng | Tính năng hay PRD | Các màn (nhãn) | Thành phần dùng chung | Quy tắc, trường chính | File prototype mới nhất | Gói đặc tả |
|---|---|---|---|---|---|---|

- Thêm hoặc sửa dòng mỗi khi một lát prototype được anh duyệt.
- Khi viết hợp đồng mới: tìm các dòng có chung màn, trường, quy tắc hoặc thành phần dùng chung với lát mới; các màn đó vào "Bản đồ ảnh hưởng".
- Cột "Các màn (nhãn)" ghi nhãn viết thường gạch nối (ví dụ `trang-tenant`, `tao-tenant`); cột "Thành phần dùng chung" ghi thanh, panel, menu, hộp thoại mà màn đó dùng chung với màn khác (kit 1.13; FEATURE-MAP cũ thì bổ sung dần khi viết hợp đồng).
- Báo cáo dựng có mục "Ảnh hưởng em thấy thêm": nghiệm thu xong thì thêm vào FEATURE-MAP để lần sau không sót.
- Cột "Gói đặc tả" cho biết luồng nào đã có gói chốt, để biết nguyên mẫu nào phải khớp AC của gói nào.

Gửi Karen phiếu `ghi-so` khi nghiệm thu làm lộ ra quyết định hay câu hỏi mở mới.
