---
name: dume-hop-dong-dung
description: Dum-E đọc hợp đồng dựng prototype Vision gửi (phiếu loại dung), kiểm đủ đầu vào bằng khuôn hợp đồng dùng chung, trả một lô câu hỏi nếu thiếu. Dùng khi Dum-E nhận phiếu dung, hoặc khi Vision cần biết hợp đồng dựng phải có những gì.
---

# Hợp đồng dựng

Hợp đồng dựng là **đầu vào duy nhất** của Dum-E. Rút từ OneID Lab L6, L11: phiên tư duy chuẩn bị đầu vào, bên dựng chạy skill dựng từ đầu vào đó, ghi báo cáo dựng, bên tư duy nghiệm thu và ghi biên bản. Ở đội bot: Vision viết hợp đồng, Dum-E dựng, Vision nghiệm thu, anh duyệt.

Vision viết hợp đồng theo [mau-hop-dong-dung.md](mau-hop-dong-dung.md), lưu trong thư mục việc ở thư mục bàn giao, gửi phiếu `dung` dẫn đường dẫn.

## Bước 1: kiểm đủ

| Mục bắt buộc của hợp đồng | Thiếu thì |
|---|---|
| Mục đích: prototype chứng minh điều gì, cho ai xem (anh, leader, BO) | Hỏi |
| Phạm vi: danh sách màn hoặc luồng, mỗi dòng một file | Hỏi |
| Luồng trong phạm vi: mỗi luồng có bắt đầu, các bước, kết thúc | Hỏi; không dựng màn rời không thuộc luồng nào |
| Luồng bị ảnh hưởng: luồng cũ lát này đụng tới, lấy từ `FEATURE-MAP.md` | Ghi "không có" nếu Vision ghi vậy; trống thì hỏi |
| Mỗi màn: thành phần, trường, hành động, trạng thái (rỗng, đang tải, lỗi, thành công, không có quyền) | Hỏi phần thiếu, đề xuất trạng thái hay gặp |
| Câu chữ hiển thị đã duyệt, nguyên văn | Hỏi; không tự viết câu chữ nghiệp vụ |
| Dữ liệu mẫu dùng chung (persona, ví dụ) | Đề xuất bộ dữ liệu giả, chờ Vision gật |
| Quy tắc cần thấy được trên UI (ẩn hiện, khoá, tính toán) | Hỏi |
| Ràng buộc design: design system hay token, nền tảng (web, mobile), cỡ màn | Dùng `prototype.design_system` của hồ sơ; trống thì mặc định web 1440 và mobile 375, ghi giả định |
| Ngoài phạm vi | Ghi "không có" nếu Vision không nêu |
| Tiêu chí nghiệm thu: các dòng Vision sẽ đối chiếu | Lấy từ mục Mỗi màn và Quy tắc, đánh số NT-1, NT-2... |

Chạy [`scripts/kiem_hop_dong.py`](scripts/kiem_hop_dong.py) trên file hợp đồng; LỖI thì không dựng.

**Hai kiểm thêm trước khi dựng** (kit 1.10, mỗi cái đã lặp 2 lần):
- **Persona probe**: mỗi dòng NT có tên persona; đối chiếu với dữ liệu nền xem persona đó có thấy nút, có quyền thao tác đó không. Lệch thì đưa vào lô hỏi Vision, không vá logic cho khớp hợp đồng.
- **Quét thuật ngữ**: chạy script quét thuật ngữ của việc (ví dụ `thong_nhat_thuat_ngu.py --dem`) trên bảng nội dung và câu chữ của PRD; chữ trong danh sách cấm còn sót thì gộp vào lô hỏi đầu vòng, không đợi cuối vòng mới phát hiện.

## Bước 2: hỏi một lô

Thiếu từ 1 mục bắt buộc trở lên: gửi Vision phiếu `hoi` gồm mọi câu, mỗi câu có 2–3 phương án và phương án em đề xuất. Không dựng dở rồi hỏi từng câu.

## Bước 3: nhận

Hợp đồng đủ: ghi dòng mới vào `TRANG-THAI.md` (vòng 1), chuyển sang `dume-dung-prototype`.

## Hợp đồng sai vai

Hợp đồng yêu cầu gọi API thật, dùng dữ liệu thật, ghi vào Figma của PD, hay quyết nghiệp vụ thay anh: trả phiếu `dung-lai`, nêu dòng nào sai vai.
