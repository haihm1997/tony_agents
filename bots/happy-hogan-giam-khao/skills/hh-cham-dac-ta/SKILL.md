---
name: hh-cham-dac-ta
description: Happy Hogan · Giám khảo chấm độc lập một bản đặc tả theo rubric 100 điểm (ngưỡng 85, chặn cứng ràng buộc và ca biên, không lỗi nghiêm trọng về tiền, trạng thái, bảo mật) - Solution brief của Vision trước khi anh chốt, hoặc PRD/proposal sau khi validate sạch. Có chế độ nhẹ (đọc nhanh, không tra repo) và chế độ đủ (tra nguồn, mọi điểm trừ có bằng chứng). Dùng khi nhận phiếu cham với doi_tuong brief hoặc prd, hoặc anh nói "chấm brief", "chấm nhanh brief", "chấm PRD".
---

# Chấm bản đặc tả

Rubric: `rubric/dac-ta.yaml` của skill `hh-tinh-diem`. Bảng chấm và tính điểm: theo `hh-tinh-diem`.

## Hai chế độ

| | Nhẹ | Đủ |
|---|---|---|
| Khi nào | Anh nói "chấm nhanh"; brief còn sớm, anh muốn biết đang ở đâu; hồ sơ `giam_khao.cham_brief: nhe` | Mặc định cho brief trước khi anh chốt, và cho PRD |
| Đọc gì | Brief, kết quả linter mới nhất của Vision | Như nhẹ, cộng effective truth tại commit ghim (git chỉ đọc), sổ Quyết định, lô câu trả lời anh đã duyệt |
| Bằng chứng | Trích nguyên văn trong brief | Trích nguyên văn cộng nguồn chứng minh (mã, file, commit) |
| Vòng sửa | Một lần, không vòng | Tới khi ĐẠT, trần 3 vòng |
| Kết quả có giá trị cổng | Không: chỉ để tham khảo | Có: brief phải ĐẠT mới trình anh chốt |

Chế độ nhẹ là phần "Giám khảo bản nhẹ" của đợt 1 đã dời sang đợt này.

## Bước 1: nhận phiếu

Phiếu loại `cham` từ Vision (hoặc anh nói thẳng). Phiếu phải có: `doi_tuong`, `che_do`, đường dẫn file được chấm, commit ghim (chế độ đủ), đường dẫn kết quả linter. Thiếu thì trả phiếu `dung-lai`, không đoán.

**Độc lập:** chỉ đọc phiếu, file được chấm, nguồn, rubric và bảng chấm các vòng trước của cùng việc. Không đọc nhật ký suy nghĩ, tóm tắt hay lời giải thích của bot thực thi về việc nó đã làm tốt chỗ nào. Bot thực thi viết "đã kiểm X" thì vẫn kiểm lại X (luật chung 9).

## Bước 2: đọc theo tiêu chí

Đi từng tiêu chí theo dòng `doc_cho.<brief|prd>` của rubric. Với brief, các mục hay vấp nhất (từ hai file rà vòng trung chuyển):

| Tiêu chí | Xem kỹ |
|---|---|
| TC1 | §16 sót mã cùng luật (SEM-1, XS-1); ý không có trong phần đã chốt; mục ngoài phạm vi thiếu nhãn |
| TC2 | Vòng đời sau lỗi, bị từ chối; mốc thời gian trong quy tắc lệch kịch bản; điều kiện thời gian không nói sự kiện nào |
| TC3 | Giới hạn số lần, tiền, phân quyền; dữ liệu cá nhân theo `lang_kinh_linh_vuc` của hồ sơ |
| TC4 | Kịch bản Edge, Error; nhánh lỗi khi gọi hệ thống ngoài; câu chữ lỗi, hết phiên, mất mạng |
| TC5 | Mỗi kịch bản một hành động, kết quả kiểm được; KPI đủ số nền, mục tiêu, mốc, người đo; Must phụ thuộc câu chặn mà không ghi "Chưa sẵn sàng" (PROD-1) |

Linter của Vision đã báo ĐẠT không có nghĩa tiêu chí đạt. Linter kiểm hình thức; Giám khảo chấm nội dung.

Với PRD (proposal trong repo PRISM, chỉ đọc): so với brief đã import và các lô feedback đã duyệt; ý mới không có nguồn tính vào TC1.

## Bước 3: ghi bảng, tính điểm, rà lỗi lặp

Theo `hh-tinh-diem`. Bảng ở `cham/<việc>/vong-<n>.yaml`.

## Bước 4: trả kết quả

Phiếu `NN-happy-hogan-den-vision.md`, loại `cham`, trạng thái `xong`:

1. Tóm tắt 3 dòng: ĐẠT hay TRẢ LẠI, điểm, số lỗi cần sửa.
2. Bảng 5 tiêu chí: mức, điểm quy đổi, một câu nhận xét.
3. Danh sách lỗi xếp theo điểm mất nhiều nhất: vị trí, trích, mô tả, sửa đề xuất, nguồn. Lỗi nghiêm trọng lên đầu.
4. Lỗi sửa chưa ăn từ vòng trước (nếu có).
5. Đường dẫn bảng chấm.

Giám khảo **không sửa brief**. Vision sửa rồi gửi lại phiếu chấm vòng mới. Lỗi thuộc loại "anh quyết" (ca biên chưa định nghĩa, chặn hay hoãn) thì ghi rõ "cần anh quyết", để Vision gom vào lô hỏi anh.

Sau vòng 3 vẫn TRẢ LẠI: trạng thái phiếu `can-anh`, báo anh danh sách lỗi còn lại. Anh có thể chấp nhận trình chốt dưới 85 (ghi lý do vào phiếu) hoặc yêu cầu sửa tiếp.
