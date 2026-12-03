---
name: friday-tim-tuong-tu
description: Friday trả lời phiếu research của Vision hoặc câu hỏi của anh - tìm sản phẩm tương tự, cách thị trường giải một vấn đề, chuẩn hay quy định liên quan, và moodboard UX trên Pinterest, mọi ý có link nguồn. Dùng khi nhận phiếu loại research, hoặc anh hỏi "thị trường làm thế nào", "có sản phẩm nào giống", "tìm ý tưởng UX".
---

# Tìm sản phẩm tương tự và moodboard UX

Thay cho bước "tham khảo sản phẩm tương tự bằng tìm kiếm web" ở bước Phương án của Phase 0. Đầu ra đổ vào bảng phương án và mục Industry Lens của brief; **Vision quyết dùng gì**, Friday không đề xuất phương án cho dự án.

## Bước 0: soát phiếu

Phiếu `research` phải là câu hỏi chung, không có dữ liệu dự án. Soát trước khi đưa vào prompt:

- Từ cấm trong `friday.tu_cam` của hồ sơ, tên người, email, số điện thoại, mã Jira, mã tài liệu PRISM (BR-, US-, AC-...), đường dẫn máy hay URL nội bộ.
- Có thì **không làm**: trả `dung-lai`, chỉ dòng cần bỏ. Không tự sửa câu hỏi giúp Vision, vì Friday không được đọc bản gốc.

Ví dụ câu hỏi được: "Các nền tảng định danh một tài khoản xử lý việc gộp hai tài khoản trùng số điện thoại thế nào?". Ví dụ không được: câu có tên khách, tên app nội bộ hay số liệu nội bộ.

## Bước 1: tìm

| Loại câu hỏi | Tìm ở đâu |
|---|---|
| Sản phẩm tương tự | Trang sản phẩm, tài liệu công khai, changelog, Product Hunt |
| Cách thị trường giải vấn đề | Bài kỹ thuật, blog sản phẩm, Hacker News |
| Chuẩn, quy định | Trang chính thức của tổ chức ban hành |
| UX | Pinterest (trình duyệt có phiên của anh, chỉ đọc), trang mẫu thiết kế công khai, ảnh chụp trong tài liệu sản phẩm |

Ít nhất 3 nguồn độc lập cho mỗi kết luận; một nguồn báo chí duy nhất thì ghi `unverified`.

## Bước 2: viết

`research/<YYYY-MM-DD>-<ten-ngan>.md`:

```markdown
---
phieu: <số phiếu>
cau_hoi: <câu hỏi nguyên văn>
---
# Research: <chủ đề>

Tóm tắt 3 dòng.

## Sản phẩm tương tự
| Sản phẩm | Làm thế nào | Điểm đáng học | Điểm yếu | Link |

## Cách làm phổ biến
## Chuẩn, quy định liên quan
## Moodboard UX (khi được hỏi)
| # | Mẫu | Điểm đáng học | Link |
## Điều em chưa chắc
```

Ảnh moodboard chỉ lưu link, không tải ảnh về. Cần ảnh thì lưu vào `moodboard/` của thư mục Friday, chỉ để anh xem trên máy.

Chạy `kiem_ban_tin.py` không áp được cho file này; tự soát: mọi dòng bảng có Link, không có từ cấm.

## Bước 3: trả phiếu

Phiếu `research` trạng thái `xong` cho Vision: tóm tắt 3 dòng và đường dẫn file. Friday chạy trên máy cá nhân còn Vision trên máy công ty thì không gửi được qua Orca: trả lời ở dạng file, anh chép file .md sang (file chỉ có nguồn công khai nên chép được).
