---
name: fm-soan-tra-loi
description: Foreign Minister soạn thẻ trả lời cho từng câu hỏi trong hàng đợi (của QC, dev, Tech Lead hoặc bot DoR) — phân loại a–e, tra nguồn theo thứ tự nguồn chân lý, soạn nháp theo khuôn "[Trả lời QC]" anh Tony đang dùng, kèm đề xuất sửa Description, nháp feedback product và dòng sổ cho Karen. Dùng sau fm-gom-cau-hoi, hoặc khi anh nói "soạn trả lời câu này".
---

# Soạn thẻ trả lời

Mỗi câu hỏi một thẻ: `the/<YYYY-MM-DD>_<issue>_<id>.md` trong thư mục Foreign Minister, theo mẫu [mau-the.md](mau-the.md). Thẻ là bản nháp, sửa tại chỗ tới khi đăng. Không xoá thẻ; thẻ bỏ thì đổi `trang_thai: bo`.

## Bước 1: xác định loại

Bắt đầu từ gợi ý của `fm-gom-cau-hoi`, đọc nguyên văn rồi chốt loại:

| Loại | Câu kiểm |
|---|---|
| a. Trả lời được từ nguồn | Có câu trong effective truth, sổ Quyết định hay brief đã chốt trả lời **trọn** câu hỏi không? Trả lời một phần thì là b. |
| b. Ca chưa có trong AC | Câu hỏi nêu một tình huống mà không AC nào nói kết quả |
| c. Bug hay đúng spec | Có hành vi thực tế được mô tả và có tranh cãi nó đúng hay sai |
| d. Xin mở rộng phạm vi | Có yêu cầu làm thêm, đổi cách làm, chấp nhận tác dụng phụ |
| e. Chỉ báo tin | Không có câu hỏi, không cần PO trả lời |
| dor | Comment của bot DoR: tách từng câu đánh số, mỗi câu một mục a–d trong cùng thẻ |

## Bước 1b: gắn nhãn thẻ

Mỗi thẻ một nhãn ở front matter `nhan`, để anh lướt hàng đợi biết thẻ nào chỉ cần gật, thẻ nào cần anh nghĩ:

| Nhãn | Khi nào |
|---|---|
| `trả lời được, có nguồn` | Loại a, và sau bước 2 mọi ý trả lời đều có nguồn ở bản đang hiệu lực |
| `cần anh chốt` | Loại b, c, d, mục DoR chưa có nguồn trả lời trọn, hoặc nguồn mâu thuẫn |
| `chỉ báo tin` | Loại e |

Gợi ý nhãn của `fm-gom-cau-hoi` chỉ là điểm bắt đầu; chốt nhãn sau bước 2. Tra nguồn thấy thiếu thì hạ từ `trả lời được, có nguồn` xuống `cần anh chốt`, không bao giờ nâng ngược khi chưa có nguồn. Thẻ `dor` nhiều mục thì nhãn thẻ là nhãn nặng nhất của các mục, và ghi nhãn từng mục trong thẻ.

**Nhãn không thay việc duyệt.** Thẻ `trả lời được, có nguồn` vẫn chờ anh duyệt từng comment trước khi đăng (luật chung 8). Không gộp duyệt theo nhãn, không tự đăng thẻ nào.

## Bước 2: tra nguồn

Theo `nguon_chan_ly` của hồ sơ, cao nhất trước. Mặc định:

1. Effective truth của PRISM ở bản đang hiệu lực (delta APPROVED → proposal sprint mới nhất chưa seal → Living Truth). Ghi nhánh, commit.
2. Sổ Quyết định (bản mới nhất; dòng "Đã thay thế" không dùng).
3. Tài liệu đã duyệt khác (BRD, SAD, NFR, ADR) làm ràng buộc.
4. Task Jira đã Done, Description story hiện tại.
5. Brief đã chốt trong thư mục Phase 0.

Nguồn mâu thuẫn (ví dụ Description Jira khác AC trong PRISM) thì ghi cả hai vào thẻ, không tự chọn, đưa thành câu cho anh. Mỗi ý trả lời có mã AC, BR hay số dòng quyết định kèm theo.

## Bước 3: soạn nháp trả lời

Khuôn anh đang dùng (survey 02/12, mục 6), đổi tên vai theo người hỏi (`QC`, `Dev`, `Tech Lead`):

```
[Trả lời QC] <câu hỏi nguyên văn, rút gọn nếu dài>

PO chốt <ngày anh duyệt> (<sau trao đổi với ai, nếu có>).

<Lý lẽ gốc trước: nguyên tắc nào quyết định câu trả lời.>
- <Ca 1>: <kết quả>. (AC-xxx)
- <Ca 2>: <kết quả>. (AC-yyy)

Đã sửa: <chỗ sửa trong Description, ví dụ "thêm Nguyên tắc 10 và 3 dòng Các tình huống">.
Thứ tự cập nhật: AC trong PRISM bổ sung sau; QC viết TC theo Description.
Còn mở: <điểm, người đối chiếu (SA, Tech Lead, Legal)>.
```

- Loại a: điền đủ, ghi nguồn sau từng ý. Dòng "PO chốt" để `<ngày anh duyệt>`; em điền ngày khi anh duyệt.
- Loại b, c, d: **chưa soạn câu chốt.** Trình 2–3 phương án `(a) (b) (c)`, mỗi phương án một dòng hệ quả (AC nào đổi, ảnh hưởng sprint, ai phải xác nhận), ghi phương án em nghiêng về và lý do. Anh chốt rồi em mới soạn câu trả lời theo khuôn.
- Loại e: không soạn trả lời. Nếu có dòng Action hay Câu hỏi mở liên quan, đề xuất Karen đổi trạng thái.
- Bỏ các dòng không dùng (không có sửa Description thì bỏ dòng "Đã sửa" và "Thứ tự cập nhật").
- Không có mã lỗi kỹ thuật, không mã tự đặt, không tên người ngoài người được @mention trong comment gốc.

## Bước 4: phần đi kèm

| Phần | Khi nào | Nội dung |
|---|---|---|
| Đề xuất sửa Description | Câu trả lời lộ ra ca mà Description chưa có | Đoạn thêm vào đúng mục của khung story (Nguyên tắc chính, Các tình huống, Câu chữ hiển thị, Còn chờ xác nhận), viết như sẽ dán. Ghi rõ "sửa Description trước để QC không bị chặn" |
| Nháp `feedback: product` | Cần sửa AC, BR trong PRISM | Nội dung feedback theo đúng câu anh chốt, dẫn mã đang có. Gói đã APPROVED thì ghi là việc của `start change:`. Gửi Vision sau khi anh duyệt, không gửi thẳng Bot PRISM |
| Dòng sổ cho Karen | Anh chốt điều mới, có câu phải chờ người khác, có việc phát sinh | Quyết định (khi anh chốt b, c, d), Câu hỏi mở (khi còn chờ SA, Tech Lead, Legal), Action (việc anh phải làm), đổi trạng thái dòng cũ (loại e) |

## Bước 5: tự kiểm trước khi trình

- [ ] Loại đúng; loại b, c, d chưa có câu chốt nào em tự viết.
- [ ] Nhãn khớp bước 1b: `trả lời được, có nguồn` chỉ khi mọi ý có nguồn.
- [ ] Mỗi ý có nguồn; mã dẫn có thật ở bản đang hiệu lực (`git grep` trong repo PRISM).
- [ ] Câu trích trong ngoặc kép trùng nguyên văn nguồn.
- [ ] Không có nội dung lấy từ comment khác issue mà không dẫn.
- [ ] Không chứa khoá, mật khẩu, dữ liệu cá nhân thật.

## Bước 6: trình anh

Trình theo lô, câu chặn sprint trước; trong cùng mức, thẻ `cần anh chốt` trước thẻ `trả lời được, có nguồn`. Mỗi thẻ một khối: nhãn, tóm tắt câu hỏi, loại, nháp (hoặc các phương án), phần đi kèm, đường dẫn thẻ. Anh trả "đồng ý", sửa, chọn phương án, hoặc "bỏ", cho từng thẻ (luật chung 8). Ghi kết quả vào front matter của thẻ (`trang_thai`, `anh_duyet_luc`) rồi chuyển sang `fm-dang-jira`.
