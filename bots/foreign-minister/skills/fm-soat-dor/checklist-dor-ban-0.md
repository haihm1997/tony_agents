# Checklist DoR bản 0

**Nguồn:** em suy từ 6 nhóm câu bot DoR của Tech Lead đã hỏi trên Jira (survey 02/12/2026, mục 6). Anh chốt 02/12 là không lấy được checklist gốc. **Bản 0 chờ anh duyệt.** Khi có checklist hay prompt thật của bot DoR, thay bản này bằng bản đó (đặt ngoài repo nếu là tài liệu công ty, trỏ `dor.checklist` của hồ sơ tới file đó).

Foreign Minister và Happy Hogan · Giám khảo soát story theo các dòng dưới đây trước khi bot DoR chạy. Cột "Script" cho biết dòng nào `kiem_story.py` kiểm được tự động; dòng còn lại bot đọc và xét.

| # | Dòng kiểm | Script | Cách xét khi không tự kiểm được |
|---|---|---|---|
| D1 | Mọi AC có kết quả kiểm được. AC chưa chốt thì tách ticket hoặc ghi rõ ngoài phạm vi sprint | Có: trường "Kết quả" trống, còn TBD, `[CHƯA CÓ]`, "chờ" | Kết quả phải là điều QC nhìn thấy hoặc đo được, không phải "hệ thống xử lý đúng" |
| D2 | Cách tính từng trạng thái, từng trường suy ra được nêu rõ phạm vi tính | Không | Tìm trạng thái, cờ, số đếm trong Nguyên tắc chính và AC; mỗi cái phải nói tính trên tập nào (toàn hồ sơ, theo app, theo mục đích) |
| D3 | Phạm vi ticket rõ: phần nào của đội nào; phần đang chờ bên khác (ví dụ Security) đã tách riêng | Một phần: mục "Không làm trong ticket này" có nội dung; mục "Còn chờ xác nhận" có dòng thì báo | AC nào phụ thuộc điểm còn chờ thì đề xuất tách ticket |
| D4 | Ticket có đủ issue link tới story cũ và ticket theo dõi US | Có: `issue_links` trống | Đối chiếu "Kèm sửa US cũ": mỗi US cũ bị sửa có link tới story cũ |
| D5 | AC khớp quyết định mới nhất của SA và PO; quyết định đổi thì AC đã viết lại | Không | Tra sổ Quyết định theo Chủ đề của Epic, các dòng có ngày sau lần sửa story cuối |
| D6 | Câu chữ hiển thị đủ cho từng trường lỗi và các ca hết phiên, lỗi mạng | Một phần: mục "Câu chữ hiển thị" trống; không nhắc hết phiên hay lỗi mạng thì cảnh báo | Mỗi AC lỗi có câu hiển thị nguyên văn trong ngoặc kép |

Thêm từ khung story Jira v0.2 (6 dòng tự kiểm của mẫu story):

| # | Dòng kiểm | Script |
|---|---|---|
| S1 | Title đúng quy tắc (`US-xxx: <tên>`, `[US-a + US-b] <tên>`, `US-xxx (+ Enhance): <tên>`, `[S<n>-Enhance] US-xxx: <tên>`) | Có |
| S2 | Description đủ mục theo đúng thứ tự | Có |
| S3 | Mỗi tình huống dẫn tới ít nhất một AC | Có |
| S4 | Không có mã tự đặt: mọi mã có ở bản đang hiệu lực | Có, khi truyền `--ma-hop-le` |
| S5 | Priority khớp quy đổi (Must → High, Should → Medium, Could → Low) | Có, khi front matter có `moscow` |
| S6 | Số AC hợp lý (khoảng 10–15 mỗi story), trường không vượt 32.000 ký tự | Có (cảnh báo) |

## Thêm dòng mới

Khi bot DoR hỏi một loại câu chưa có ở trên, Foreign Minister đề xuất một dòng mới (nội dung, ví dụ đã làm sạch, script kiểm được không) trong lô trình anh. Anh duyệt thì thêm vào bảng, kèm ngày. Không thêm khi chưa duyệt.

| Ngày | Dòng | Lý do |
|---|---|---|
