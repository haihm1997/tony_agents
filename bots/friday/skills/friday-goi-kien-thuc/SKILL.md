---
name: friday-goi-kien-thuc
description: Friday quét một mảng kiến thức ngành theo yêu cầu (của Happy Hogan, Vision hay anh) và viết gói kiến thức tóm tắt - các ca nghiệp vụ hay gặp, chuẩn, quy định, cách sản phẩm lớn xử lý - mọi ý có link nguồn công khai. Dùng khi nhận phiếu research có che_do goi-kien-thuc, hoặc anh nói "quét mảng X", "tóm tắt kiến thức về X".
---

# Gói kiến thức theo mảng

Anh chốt 07/12/2026: Happy Hogan được nhờ Friday quét một mảng kiến thức và tóm tắt, để chấm gói đặc tả chắc tay hơn (ví dụ: ca biên của đăng nhập một lần, quy định lưu giữ dữ liệu cá nhân, luồng KYC phổ biến). Gói là kiến thức chung, **không có dữ liệu dự án**, nên dùng lại được cho mọi dự án cùng mảng.

## Bước 0: soát phiếu

Như `friday-tim-tuong-tu` bước 0: phiếu chỉ có tên mảng và câu hỏi chung. Có tên khách, tên sản phẩm nội bộ, mã tài liệu (BR-, US-, AC-, PRD-), số liệu nội bộ, đường dẫn nội bộ, hay từ trong `friday.tu_cam`: trả `dung-lai`, chỉ dòng cần bỏ, không tự sửa.

Phiếu cần có: `mang` (tên ngắn, chữ thường, gạch nối, ví dụ `dang-nhap-mot-lan`), câu hỏi hoặc danh sách khía cạnh cần quét, người dùng gói (Happy Hogan chấm, Vision viết).

## Bước 1: quét

| Khía cạnh | Tìm ở đâu |
|---|---|
| Ca nghiệp vụ và ca biên hay gặp | Tài liệu công khai của 3–5 sản phẩm lớn trong mảng, trang hỗ trợ, changelog |
| Chuẩn kỹ thuật, khuyến nghị | Trang chính thức của tổ chức ban hành (OWASP, NIST, W3C, ISO, FIDO...) |
| Quy định | Văn bản pháp luật trên cổng chính thức; ghi số hiệu, ngày hiệu lực |
| Lỗi thường gặp khi đặc tả | Bài kỹ thuật, bài phân tích sự cố công khai |

Mỗi ca cần ít nhất 2 nguồn độc lập, hoặc 1 nguồn chính thức (chuẩn, luật). Ít hơn thì ghi `unverified`.

## Bước 2: viết

`research/kien-thuc-<mang>_<YYYY-MM-DD>.md`:

```markdown
---
phieu: <số phiếu>
mang: <mang>
nguoi_hoi: <happy-hogan | vision | anh>
ngay_quet: <YYYY-MM-DD>
---
# Kiến thức ngành: <tên mảng>

Tóm tắt 3 dòng: mảng gồm gì, mấy ca, nguồn chính.

## Ca tham chiếu
| Mã | Ca (một câu) | Loại: Happy / Alt / Edge / Error | Sản phẩm xử lý thế nào | Nguồn |
| KT-1 | ... | Edge | ... | <link> |

## Chuẩn và quy định
| Văn bản | Điểm liên quan | Hiệu lực | Link |

## Lỗi đặc tả hay gặp
## Điều em chưa chắc
```

Mã `KT-n` để Happy Hogan dẫn trong `goi_y_nganh` của bảng chấm. Mỗi ca một câu, không chép nguyên đoạn nguồn. Tách "nguồn nói" và "em suy luận".

## Bước 3: trả phiếu

Phiếu `tom-tat` trạng thái `xong` cho bot hỏi: tóm tắt 3 dòng, số ca, đường dẫn file. Gói **chưa phải nguồn chấm** cho tới khi anh duyệt: anh đọc xong thì bot hỏi chép file sang `<thư mục bài học>/kien-thuc-nganh/<mang>.md` (Friday không ghi ngoài thư mục của mình). Từ lúc đó Happy Hogan dùng gói để gợi ý, chưa trừ điểm, tới khi anh nâng ca nào thành tiêu chí.

Gói đã có cho mảng đó: quét lại khi gói quá 90 ngày hoặc khi được hỏi khía cạnh mới; viết bản mới, ghi ở đầu "khác bản <ngày>": thêm, bỏ, đổi ca nào.
