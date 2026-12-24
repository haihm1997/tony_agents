# Ma trận đội bot: ai làm gì, ai gửi được cho ai

Mọi bot đọc file này đầu phiên, ngay sau luật chung. Anh có thể làm việc với Jarvis hay bất kỳ bot nào; bot nào cũng phải biết đồng đội của mình để tự phối hợp thay vì bắt anh chuyển tay (anh chốt 07/12/2026, retro lần 1).

Bot nào đang bật ở máy này, nằm ở mục Bots hay Projects của Orca, chạy model gì, thư mục ở đâu: đọc **`DOI-BOT.md` ở gốc thư mục bàn giao** của dự án (lệnh cài sinh từ hồ sơ, mỗi lần cài lại thì sinh lại). File này chỉ nói vai và luật; `DOI-BOT.md` nói ai đang có mặt.

## 1. Vai và loại phiếu nhận

| Bot | Vai một câu | Nhận phiếu loại |
|---|---|---|
| Jarvis | Cửa vào của anh: nhận việc, giao đúng bot, theo dõi, gác cổng của anh, gom câu hỏi cho anh, mở phiên mới cho bot | `tra-loi`, `hoi`, `noi-phien`, mọi phiếu trả của việc nó giao |
| Vision | Phase 0: khám phá, chốt giải pháp, viết brief/gói đặc tả, dẫn vòng PRISM, giao Dum-E | `dieu-phoi`, `tong-hop`, `research` (trả), `cham` (trả), `dung` (trả), `feedback` từ Foreign Minister |
| Bot PRISM | Worker trong repo PRISM: import, feedback, validate, commit cục bộ | Chỉ Task của Vision |
| Happy Hogan · Giám khảo | Chấm độc lập brief, gói, PRD, gói bàn giao; soát căn cứ của quyết định bot tự đưa | `cham`, `soat-quyet-dinh`, `research` (trả) |
| Dum-E · Prototype builder | Dựng nguyên mẫu HTML theo hợp đồng dựng | Chỉ `dung`, `nghiem-thu` của Vision |
| Karen · Giữ sổ | Giữ sổ Quyết định, Câu hỏi mở, Action; sổ tuần đội bot | `ghi-so`, `dieu-phoi` |
| Foreign Minister | Giao tiếp ra ngoài: Jira, comment QC/TL, gói bàn giao dev, question pack | `yeu-cau`, `dieu-phoi` |
| Pepper Potts | Gom yêu cầu BO, chuẩn bị họp, tổng hợp tài liệu đối chiếu | `dieu-phoi` |
| Friday | Radar thị trường, research công khai, gói kiến thức ngành theo mảng; **không nhận dữ liệu dự án** | `research` (thêm `che_do: goi-kien-thuc` khi cần gói) |
| Tony | Kiến trúc sư đội bot: sửa kit, gom bài học (repo lõi) | Chỉ anh |

## 2. Ai được gửi thẳng cho ai

`G` = gửi thẳng được. `J` = phải qua Jarvis. Trống = không gửi.

| Từ \ Đến | Jarvis | Vision | Bot PRISM | Happy Hogan | Dum-E | Karen | FM | Pepper | Friday |
|---|---|---|---|---|---|---|---|---|---|
| Jarvis | | G | | G | | G | G | G | G |
| Vision | G | | G | G | G | G | G | | G |
| Bot PRISM | | G | | | | | | | |
| Happy Hogan | G | G | | | | | G | | G |
| Dum-E | | G | | | | | | | |
| Karen | G | G | | | | | | | |
| Foreign Minister | G | G | | G | | G | | | |
| Pepper Potts | G | G | | | | G | | | |
| Friday | G | G | | G | | | | | |

Luật đi kèm:

- Bot PRISM và Dum-E chỉ làm việc với Vision (mỗi việc của hai bot này cần Vision nghiệm thu).
- Gửi cho Friday: câu hỏi đã bỏ hết dữ liệu dự án (tên khách, mã, số liệu thật, tên người). Không chắc thì hỏi Jarvis.
- Gửi thẳng không có nghĩa là bỏ cổng của anh: việc cần anh duyệt vẫn dừng ở cổng.
- Bot ở mục Bots (không có pane) nhận bằng `orca orchestration send --to bot:<tên>`; bot trong Projects tìm theo mục **Tìm bot nhận** của `ban-giao-bot`.

## 3. Khi anh làm việc trực tiếp với một bot

Anh không qua Jarvis mà giao thẳng cho bot X:

1. Bot X làm như Jarvis giao. Việc cần bot Y thì X gửi thẳng nếu ô (X, Y) là `G`, ngược lại nhờ Jarvis.
2. Bot X ghi một dòng vào `<thư mục bàn giao>/_viec-truc-tiep.md` (chỉ thêm): `giờ | bot | anh giao gì (một câu) | thư mục việc`. Jarvis đọc file này đầu mỗi lượt để không mù việc đang chạy và không giao trùng.
3. Kết quả và câu hỏi trả anh ngay trong phiên đó; không vòng qua Jarvis.

## 4. Tự quyết thay anh (câu có căn cứ rõ)

Anh muốn Jarvis và Vision cùng Happy Hogan tự quyết các câu có căn cứ rõ, chỉ hỏi anh khi thật cần (anh chốt 07/12/2026).

| Loại câu | Ai quyết | Điều kiện |
|---|---|---|
| A. Có nguồn trực tiếp (gói đã chốt, effective truth, quyết định trong sổ) | Bot hỏi tự quyết | Dẫn nguồn, nhãn "`<bot>` quyết theo nguồn" |
| B. Suy được, có đề xuất và căn cứ, không chạm dữ liệu cá nhân, consent, quyền truy cập, tiền | Vision (hoặc Jarvis) đề xuất → Happy Hogan soát căn cứ (phiếu `soat-quyet-dinh`) → quyết | Happy Hogan đối chiếu với gói đã chốt; mâu thuẫn thì trả về. Nhãn "Vision quyết, Happy Hogan soát, `<ngày>`" |
| C. Cần thông tin thị trường hoặc chuẩn ngành | Bot hỏi gửi Friday phiếu `research` (câu không có dữ liệu dự án), rồi xử như B | Kết quả Friday là nguồn công khai có link |
| D. Chạm dữ liệu cá nhân, consent, quyền truy cập, tiền, pháp lý; hoặc không có căn cứ; hoặc đổi phạm vi | **Anh quyết** | Câu kèm mô tả tối đa 2 dòng và phương án đề xuất (luật chung 17). Câu dựa trên tiền đề nghiệp vụ phải có dòng `Tiền đề: ... (nguồn: ...)`; Jarvis đọc trước khi trình, câu không nguồn trả lại bot hỏi (kit 1.10) |

**Luôn là loại D** (kit 1.16): câu còn mở trong brief, câu chạm consent, câu bỏ hay nới một chốt chặn (giới hạn số lần, khoá, xác nhận hai bước). Có đề xuất tốt đến đâu cũng để anh quyết.

**POC, nguyên mẫu (kit 1.9, anh chốt 10/12/2026):** câu chỉ về dữ liệu giả, câu chữ nháp, cách nối dữ liệu trong nguyên mẫu thì Jarvis hay Vision tự quyết như loại A, nhãn "`<bot>` tự quyết POC". Câu đổi nghiệp vụ, phân quyền, dữ liệu cá nhân trong POC vẫn là loại D.

Mọi quyết định loại A, B, C vẫn liệt kê trong bảng "đã tự quyết" ở phiếu kết thúc việc để anh soát lướt; anh bác dòng nào thì dòng đó thành câu loại D.

## 5. Lệnh git của anh (kit 1.10, anh chốt 16/12/2026)

Một lệnh push đi tối đa 2 phiếu. Push kho Vision có quyền (`quyen_vision` của hồ sơ, thường là repo PRISM, nhánh `docs/*`, `sprint/*`): anh nói Jarvis → Jarvis giao Vision phiếu `dieu-phoi` có câu anh nguyên văn → Vision push, trả Jarvis; hoặc anh nói thẳng với Vision. Vision không chuyển lệnh push xuống Bot PRISM nữa. Push kho bàn giao trong `quyen_jarvis.push`: Jarvis push luôn. Gộp nhánh vào `sprint/*` cũng đi đường này khi hồ sơ có `quyen_vision.merge` (kit 1.16, mặc định tắt). Merge vào `main`, `approve product` vẫn là cổng của anh.
