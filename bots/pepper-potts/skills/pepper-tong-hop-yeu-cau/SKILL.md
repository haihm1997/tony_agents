---
name: pepper-tong-hop-yeu-cau
description: Pepper Potts tổng hợp yêu cầu và pain point của BO từ biên bản họp, ghi chú, link Drive hay Notion anh Tony đưa, vào một file tổng hợp sống cho mỗi chủ đề - lời BO nguyên văn kèm nguồn, tách triệu chứng và nguyên nhân gốc, điểm chưa rõ, checklist đủ để sang Vision - rồi gửi Vision. Dùng sau họp BO, khi có biên bản mới, hoặc anh dán ghi chú yêu cầu.
---

# Tổng hợp yêu cầu (đa dự án)

Lõi rút từ `simplus-tong-hop-yeu-cau` (bỏ phần riêng `db.py`, `epic.json`, BRD) và bước 1 của Phase 0 OneID. Dự án Simplus vẫn dùng skill riêng của Simplus; skill này cho dự án khác và dự án mới.

Đầu ra: `tong-hop/<chu-de>/01-tong-hop-yeu-cau_NHAP.md` trong thư mục Pepper, theo [mau-tong-hop-yeu-cau.md](mau-tong-hop-yeu-cau.md). Anh chốt thì tạo bản `_v0.x`, bản cũ vào `_cu/`.

## Bước 1: chủ đề

- Đã có file của chủ đề: đọc toàn bộ trước, để gộp vào chỗ đúng.
- Chủ đề mới: đề xuất tên ngắn (chữ thường, không dấu, gạch ngang) cho anh gật. Không tạo sẵn file cho bước sau.

## Bước 2: đọc đầu vào

Ba dạng: biên bản hay file trên Drive, Notion (anh đưa link, em chỉ đọc), ghi chú anh dán, hoặc anh kể. Phân loại ngay: **yêu cầu mới** hay **góp ý trên thứ đã có** (bản demo, prototype, tính năng đang chạy).

Ghi nguồn tại chỗ cho từng ý: `(<vai BO>, họp <YYYY-MM-DD>)`, `(biên bản <YYYY-MM-DD>, <tên file>)`, `(anh kể <YYYY-MM-DD>)`. Biên bản chưa theo mẫu thì chỉ lấy câu ghi rõ là yêu cầu, quyết định, câu hỏi; phần còn lại hỏi anh.

## Bước 3: rút, không chép

- Rút phần nghiệp vụ, không chép nguyên biên bản (chép là sinh hai bản cùng nội dung, lệch ngay lần sửa đầu).
- **Lời BO** vào khối trích `>` nguyên văn, kèm nguồn ở cuối dòng.
- **Triệu chứng và nguyên nhân gốc:** BO thường kể triệu chứng ("báo cáo ra chậm", "khách phàn nàn đăng nhập") hoặc giải pháp họ nghĩ ra ("thêm nút xuất Excel"). Mỗi triệu chứng một dòng bảng mục 3, cột nguyên nhân gốc là **em suy luận** kèm bằng chứng, hoặc `[CHƯA RÕ]`. Hỏi "vì sao" tới khi chạm điều BO thực sự mất (thời gian, tiền, rủi ro, khách).
- **Mô tả hệ thống hiện tại của BO:** đối chiếu với effective truth, tài liệu đã duyệt, hoặc ticket Done (theo `nguon_chan_ly` của hồ sơ). Khớp thì ghi nguồn. Lệch thì ghi cả hai. Chưa tra được thì `[CHƯA KIỂM]`.

## Bước 4: đề xuất, đừng hỏi trống

| Có căn cứ gì? | Làm gì |
|---|---|
| Tra được | Tự điền, ghi nguồn |
| Suy được | Ghi ở mục 10 "Đề xuất của em", gắn "(đề xuất, chờ xác nhận)", kèm căn cứ |
| Không có | Mục 9 "Điểm chưa rõ", kèm 2–3 phương án và người nên hỏi |

Hỏi anh theo nhịp 2–3 ý mỗi lượt, theo thứ tự: vấn đề thực sự → ai bị ảnh hưởng và ngoài phạm vi → luồng và quy tắc hiện tại → tiêu chí thành công và mốc. Anh nói "không biết" thì ghi giả định kèm hệ quả nếu sai, không dừng.

## Bước 5: ghi file

- **Gộp, không cộng dồn:** sửa vào đúng mục. Không thêm "## Buổi 2". Lịch sử nằm ở mục "Nhật ký nguồn" (một dòng mỗi nguồn đã đọc) và ở bản `_v0.x`.
- Quyết định không ghi vào file này.
- Chạy kiểm:

```
python scripts/kiem_tong_hop.py tong-hop/<chu-de>/01-tong-hop-yeu-cau_NHAP.md
```

Hết LỖI mới trình anh.

## Bước 6: quyết định, câu hỏi, việc chờ

| Thứ | Đi đâu |
|---|---|
| Quyết định BO hay anh đã chốt trong họp | Phiếu `ghi-so` cho Karen (sổ Quyết định) |
| Câu hỏi phải hỏi người ngoài (Legal, SA, đối tác) | Phiếu `ghi-so` (sổ Câu hỏi mở); giữ dòng ở mục 9 kèm mã câu hỏi khi Karen ghi xong |
| Việc phải chờ người khác và ảnh hưởng kết quả | Phiếu `ghi-so` (Action tracker); cả hai điều kiện mới tạo |

Hồ sơ chưa bật Karen thì trình anh bảng dòng đề xuất, không tự ghi.

## Bước 7: gửi Vision

Checklist mục 11 đủ nhóm 1 (vấn đề, ai bị ảnh hưởng, bằng chứng) và anh duyệt: gửi Vision phiếu `tong-hop` dẫn đường dẫn file, tóm tắt 3 dòng. Chưa đủ thì nói thẳng "chưa nên sang Vision", nêu ô thiếu, để anh quyết.

## Bẫy

| Bẫy | Vì sao hỏng |
|---|---|
| Chép nguyên biên bản | Hai bản lệch nhau sau lần sửa đầu |
| Nối buổi mới cuối file | Ý cũ và mới chỏi nhau không ai thấy |
| Diễn giải lời BO thay vì trích | Mất ý gốc, không truy ngược được |
| Viết đề xuất như lời BO | Đề xuất chưa duyệt đi thẳng vào brief |
| Coi giải pháp BO nêu là yêu cầu | Vision bị khoá vào một phương án trước khi hiểu vấn đề |
| Tin mô tả hệ thống của BO | Làm lại thứ đã có, hoặc sửa nhầm chỗ |
