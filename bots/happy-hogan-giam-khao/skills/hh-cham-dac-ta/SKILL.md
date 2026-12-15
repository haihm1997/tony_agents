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

Phiếu loại `cham` từ Vision (hoặc anh nói thẳng). Phiếu phải có: `doi_tuong`, `che_do`, đường dẫn file được chấm, commit ghim (chế độ đủ), đường dẫn kết quả linter (`kiem_brief.py` cho brief, `kiem_goi.py` cho gói đặc tả; còn LỖI thì trả lại ngay, không chấm). Dự án `co_prism: false` không có commit ghim và linter PRISM: thay bằng danh sách nguồn kèm ngày đọc. Thiếu thì trả phiếu `dung-lai`, không đoán.

Phiếu liệt kê file do chính bot thực thi viết (file khám phá, nháp) làm nguồn đối chiếu: chỉ đọc phần hiện trạng có dẫn nguồn gốc trong đó, ghi rõ trong bảng chấm, không dùng phần suy luận của bot làm căn cứ.

**Lưu bản để so vòng sau:** chép file được chấm thành `cham/<việc>/ban-vong-<n>.md` ngay khi nhận phiếu. Vòng 2 trở đi chạy `diff` (hoặc `git diff --no-index`) giữa `ban-vong-<n-1>.md` và bản mới: đọc kỹ mọi đoạn đổi (kể cả chỗ bot không khai), rà chỗ nhắc cùng nội dung với đoạn đổi; phần không đổi chỉ đọc lại khi lỗi vòng trước nằm ở đó. Mỗi gói một thư mục `cham/<việc>/` riêng; hai lát cùng việc thì `cham/<việc>-lat-<k>/`.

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

**Lỗi hay ghi chú** (anh chốt 07/12/2026): chữ lệch không đổi hành vi (từ cũ trong từ điển, chính tả, nhãn ngày) ghi `ghi_chu`, không tính điểm; quá 3 ghi chú ở một tiêu chí thì tiêu chí tối đa 7.5. Lỗi chỉ còn nhỏ và không đổi hành vi: mức 7.5. Lỗi thấy ở vòng 1 thì nêu ngay ở vòng 1; vòng sau thấy lỗi mới ở phần không đổi thì vẫn nêu, ghi "sót từ vòng trước", để gói ĐẠT không còn điểm chưa ai xét.

**Ca tham chiếu ngành** (anh chốt 07/12/2026): khi có `<thư mục bài học>/kien-thuc-nganh/<mảng>.md` (anh đã duyệt), đối chiếu TC3, TC4 với danh sách ca trong đó; ca gói chưa có ghi vào `goi_y_nganh` của bảng chấm kèm nguồn, **chưa trừ điểm** tới khi anh nâng ca đó thành tiêu chí. Thiếu kiến thức về một mảng để chấm chắc tay: gửi Friday phiếu `research` (câu chung, không dữ liệu dự án, theo skill `friday-goi-kien-thuc`), chờ kết quả rồi chấm tiếp; ghi rõ trong bảng chấm phần nào dựa vào kết quả Friday.

Với PRD (proposal trong repo PRISM, chỉ đọc): so với brief đã import và các lô feedback đã duyệt; ý mới không có nguồn tính vào TC1.

## Bước 3: ghi bảng, tính điểm, rà lỗi lặp

Theo `hh-tinh-diem`. Bảng ở `cham/<việc>/vong-<n>.yaml`. Chạy `tinh_diem.py <bảng> --loi --ghi-so <thư mục bài học>`: vòng 1 tự ghi `diem-vong-1`; phần "Còn lỗi theo tiêu chí" là nguồn duy nhất cho câu "đường ngắn nhất để ĐẠT" trong phiếu trả, không viết theo trí nhớ.

## Bước 4: trả kết quả

Phiếu `NN-happy-hogan-den-vision.md`, loại `cham`, trạng thái `xong`:

1. Tóm tắt 3 dòng: ĐẠT hay TRẢ LẠI, điểm, số lỗi cần sửa.
2. Bảng 5 tiêu chí: mức, điểm quy đổi, một câu nhận xét.
3. Danh sách lỗi xếp theo điểm mất nhiều nhất: vị trí, trích, mô tả, sửa đề xuất, nguồn. Lỗi nghiêm trọng lên đầu.
4. Lỗi sửa chưa ăn từ vòng trước (nếu có).
5. Đường dẫn bảng chấm.

Giám khảo **không sửa brief**. Vision sửa rồi gửi lại phiếu chấm vòng mới. Lỗi thuộc loại "anh quyết" (ca biên chưa định nghĩa, chặn hay hoãn) thì ghi rõ "cần anh quyết", để Vision gom vào lô hỏi anh.

ĐẠT CÓ ĐIỀU KIỆN (phần của bot gửi đã đạt, còn lỗi chờ anh hay bên ngoài): trạng thái `xong`, liệt kê điều kiện; Vision đưa các điều kiện này vào lô cho anh, không gửi chấm lại.

## Bước 5: soát quyết định (phiếu `soat-quyet-dinh`)

Bot gửi bảng câu loại B (ma trận đội bot mục 4): mô tả, đề xuất, căn cứ. Với từng câu: mở nguồn được dẫn, đối chiếu gói đã chốt và sổ Quyết định liên quan; trả `dong-y` hoặc `tra-ve` kèm một câu lý do và nguồn. Câu chạm dữ liệu cá nhân, consent, quyền, tiền mà bot xếp loại B: `tra-ve`, ghi "loại D". Không sửa đề xuất thay bot.

Sau vòng 3 vẫn TRẢ LẠI: trạng thái phiếu `can-anh`, báo anh danh sách lỗi còn lại; anh trả lời thì ghi sổ cổng `tran-vong` (chấp nhận thì kết quả `chap-nhan-duoi-nguong`). Anh có thể chấp nhận trình chốt dưới 85 (ghi lý do vào phiếu) hoặc yêu cầu sửa tiếp.

**Đổi hướng theo lời anh** (kit 1.10, V12): anh đổi hướng một phần gói (bỏ luồng, đổi phạm vi) thì phần đổi được đếm lại vòng từ 1, ghi `vong_tinh_lai_tu: <n>` và lời anh kèm giờ trong bảng chấm; phần không đổi giữ số vòng cũ. Không gộp lỗi của hướng cũ vào trần 3 vòng của hướng mới.

**Nối phiên trước mỗi lượt chấm** (V12): trước khi bắt đầu chấm một vòng, cập nhật khối Nối phiên trong `TRANG-THAI.md` (việc, vòng, file bảng chấm vòng trước), để phiên bị nén hay mở lại vẫn chấm tiếp đúng vòng.
