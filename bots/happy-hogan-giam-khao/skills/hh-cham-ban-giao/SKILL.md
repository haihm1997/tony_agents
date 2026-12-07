---
name: hh-cham-ban-giao
description: Happy Hogan · Giám khảo chấm độc lập gói bàn giao dev theo rubric bàn giao 100 điểm (ngưỡng 85, bắt buộc có bằng chứng, không lỗi nghiêm trọng) ở hai thời điểm - goi-story (story Jira và test case nháp của Foreign Minister, trước khi đưa dev) và ket-qua-dev (nghiệm thu dựa trên comment dev, PR, retest của QC). Dùng khi nhận phiếu cham với doi_tuong goi-story hoặc ket-qua-dev, hoặc anh nói "chấm gói bàn giao", "chấm nghiệm thu <issue>".
---

# Chấm bàn giao dev

Rubric: `rubric/ban-giao.yaml` của skill `hh-tinh-diem`. Bảng chấm và tính điểm: theo `hh-tinh-diem`. Luôn chế độ đủ.

## Hai thời điểm

| | goi-story | ket-qua-dev |
|---|---|---|
| Ai gửi | Foreign Minister (skill `fm-goi-ban-giao`) | Anh nói "chấm nghiệm thu <issue>", hoặc Foreign Minister gợi ý khi thấy QC báo "Retest ... ĐẠT" |
| Đọc gì | File story `.story.md`, test case nháp, bản hiệu lực của US và AC trong repo PRISM (git chỉ đọc, commit ghi trong story), kết quả `kiem_story.py` | Story trên Jira, comment của dev và QC, PR hoặc commit dev dẫn tới, ảnh và log đính kèm. Jira chỉ đọc (Orca `orca-jira` hoặc MCP), không comment |
| Câu hỏi chính | Dev và QC nhận gói này có làm đúng mà không phải hỏi lại không | Phần dev giao có khớp spec, có bằng chứng chạy thật không |

## Bước 1: nhận phiếu

Phiếu loại `cham` phải có `doi_tuong`, đường dẫn file hoặc mã issue, commit nguồn PRISM. Thiếu thì trả `dung-lai`. Giữ độc lập như `hh-cham-dac-ta`: không dựa vào lời tự đánh giá của bot gửi.

## Bước 2: đọc theo tiêu chí

Theo dòng `doc_cho.<goi-story|ket-qua-dev>` của rubric. Điểm cần soi:

**goi-story**

- TC1: so từng AC với bản hiệu lực, **từng chữ**. Lệch một chữ là lỗi. Mỗi tình huống trong Description phải dẫn tới AC; tình huống không có AC là ý thêm.
- TC2: **không chấm test case** (việc của QC, quy ước PO 06/12/2026; hồ sơ `story.tc_nhap: false` hoặc phiếu ghi rõ). Chấm: mỗi AC có kết quả quan sát được; ca Edge, Error, hết phiên, mất mạng có AC; nguồn (commit PRISM) dev đọc được. Nguồn chỉ có ở máy (chưa push) là lỗi `ai_sua: anh`, không tính vào bot gửi. Dự án vẫn giữ test case nháp thì chấm như cũ.
- TC3: product chỉ nghiệp vụ. Ràng buộc kiến trúc chỉ cần có AC; Description nêu bằng lời nghiệp vụ. Không đòi trạng thái kỹ thuật hay thứ tự ghi trong Description.
- Câu chờ SA, Legal mà anh đã cho dev bắt đầu: lỗi ghi `anh_chap_nhan` (câu anh kèm giờ), không hạ mức. Chờ người khác (SA, người dựng sơ đồ): `ai_sua: ben-ngoai`; kết luận có thể là ĐẠT CÓ ĐIỀU KIỆN.
- Loại lỗi thuộc tiêu chí nào: theo bảng đầu file `rubric/ban-giao.yaml`, để cùng một kiểu lỗi không lúc TC1 lúc TC5.
- So AC với PRISM bằng script của Giám khảo (`so_ac.py` trong `cong-cu/` của em, đúc thành skill khi đã ổn), không dùng kết quả so của bot gửi.
- TC4: story vượt 32.000 ký tự, gom nhiều mục tiêu, phần chờ Security hay bên khác chưa tách.
- TC5: câu chữ hiển thị đủ; vai được phép; Còn chờ xác nhận có người và hạn.
- Đối chiếu Checklist DoR (`dor.checklist` của hồ sơ, hoặc bản 0 trong skill `fm-soat-dor`): dòng DoR không đạt thì ghi lỗi vào tiêu chí gần nhất, `loai_loi` bắt đầu bằng `dor-`. Dòng DoR cần sổ Quyết định mà Notion tắt: đọc sổ cục bộ của Karen; không có thì ghi "không kiểm được" thay vì bỏ trống.

**ket-qua-dev**

- TC2 là tiêu chí chặn: chỉ có câu "đã xong", "đã lên nhánh" mà không có kết quả từng ca thì mức 0.
- Mỗi AC phải có một ca retest ĐẠT có bằng chứng; AC không có bằng chứng thì liệt kê.
- Thấy dấu hiệu hồi quy (QC báo lỗi ở luồng cũ) thì TC3 tối đa mức 5.
- Không tự chạy thử trên môi trường QC trong đợt này. Thiếu bằng chứng thì ghi thiếu, không suy ra là đạt.

## Bước 3: ghi bảng, tính điểm, rà lỗi lặp

Theo `hh-tinh-diem`. Bảng ở `cham/<việc>/vong-<n>.yaml`; việc của Foreign Minister đặt tên `<YYYY-MM-DD>-fm-<issue hoặc US>`.

## Bước 4: trả kết quả

- goi-story: phiếu `NN-happy-hogan-den-foreign-minister.md`, cùng khung với `hh-cham-dac-ta` bước 4. Lỗi ở AC (AC trong PRISM sai hoặc thiếu) ghi rõ "phải sửa ở PRISM": Foreign Minister không được tự sửa AC, việc đó đi qua Vision bằng `feedback: product`.
- ket-qua-dev: báo anh trực tiếp (phiếu `NN-happy-hogan-den-anh.md`): kết luận, bảng điểm, AC thiếu bằng chứng, đề xuất câu hỏi cho dev hoặc QC. Anh quyết comment gì; nếu cần comment, Foreign Minister soạn thẻ.

Trần 3 vòng mỗi gói rồi báo anh. Giám khảo không đăng gì lên Jira và không chuyển trạng thái ticket.
