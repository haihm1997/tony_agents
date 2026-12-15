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
- **Luồng bị ảnh hưởng:** tra `FEATURE-MAP.md` (mục dưới), liệt kê luồng cũ có màn, trường hoặc quy tắc mà lát này đổi. Chỉ các luồng này được kiểm lại; không chạy lại cả dự án.
- Nút trên luồng mà lát này chưa làm: ghi vào Ngoài phạm vi, Dum-E hiện nhãn "Chưa làm ở lát này".
- **AC là chuẩn:** khi đang có AC hay gói đặc tả đã chốt mà prototype lệch, sửa prototype theo AC.
- Dữ liệu mẫu dùng chung: dùng đúng persona và ví dụ sẽ dùng ở mục 10–11 của brief, để brief và prototype khớp nhau.
- Chạy `kiem_hop_dong.py` của skill đó. Hết LỖI mới gửi.

**Phiên Dum-E** (kit 1.9): bản kế tiếp của cùng việc gửi vào phiên Dum-E đang mở. Đổi việc, hay Dum-E gửi phiếu `noi-phien`, thì Vision tự mở phiên mới, không qua Jarvis: `python3 <kit>/kit/mo_phien.py --ho-so <hồ sơ> --bot dum_e --viec "<việc>" --chi-khi-noi-phien-dat --viec-dau <phiếu giao> --dong-cu --that` (đường dẫn tuyệt đối, một lệnh riêng). Kit 1.10: ghi phiếu trước rồi mới mở; Dum-E làm phiếu đó ngay khi mở, Vision không gửi thêm tin, không chờ lời chào. Pane cũ được đóng; địa chỉ pane mới ghi ở `DANH-BA-PANE.json`.

**Góp ý UX chưa rõ tương tác** (tooltip, hướng dẫn, onboarding): hỏi anh một câu có phương án trước khi giao Dum-E. Góp ý sau final check thì giao như bản MVP mới, không sửa đè bản đã chốt.

Gửi Dum-E phiếu loại `dung` theo `ban-giao-bot`. Nhánh `figma` cần anh duyệt đúng lần này; ghi "anh duyệt lúc <giờ>" trong phiếu.

## Bước 2: nghiệm thu

Khi Dum-E trả phiếu `dung` trạng thái `xong`:

1. Mở từng file HTML (trình duyệt của phiên), đi hết từng luồng trong phạm vi bằng thao tác thật, rồi các luồng bị ảnh hưởng; bật từng trạng thái theo mục "Cách mở" của báo cáo dựng. Không chỉ đọc báo cáo, không kiểm luồng ngoài hai danh sách.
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

| Luồng | Tính năng hay PRD | Các màn | Quy tắc, trường chính | File prototype mới nhất | Gói đặc tả |
|---|---|---|---|---|---|

- Thêm hoặc sửa dòng mỗi khi một lát prototype được anh duyệt.
- Khi viết hợp đồng mới: tìm các dòng có chung màn, trường hoặc quy tắc với lát mới; đó là "Luồng bị ảnh hưởng".
- Cột "Gói đặc tả" cho biết luồng nào đã có gói chốt, để biết nguyên mẫu nào phải khớp AC của gói nào.

Gửi Karen phiếu `ghi-so` khi nghiệm thu làm lộ ra quyết định hay câu hỏi mở mới.
