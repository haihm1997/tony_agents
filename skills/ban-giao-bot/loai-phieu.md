# Phiếu theo loại: ai gửi, thân phiếu gồm gì, ghi ở đâu

Phần tra cứu của skill `ban-giao-bot` (tách khỏi SKILL.md ở kit 1.4 để bot chỉ đọc khi gửi hay nhận đúng loại phiếu này).

## Việc không thuộc vòng PRISM (Foreign Minister, Karen)

- Foreign Minister mở thư mục việc `<YYYY-MM-DD>-fm-<issue>` khi gửi phiếu ra ngoài (dòng sổ cho Karen, nháp `feedback: product` cho Vision) và giữ `TRANG-THAI.md` của việc đó.
- Phiếu `ghi-so` gửi Karen: liệt kê dòng đề xuất theo bảng Sổ · Thao tác · Nội dung · Nguồn (link), ghi anh duyệt lúc nào. Karen trả phiếu `xong` khi đã ghi, kèm link dòng.
- Vision gửi Karen phiếu `ghi-so` ở thư mục việc của vòng PRISM đang chạy (khi anh chốt giải pháp, sau mỗi lô anh trả lời, ở phiếu kết thúc).
- Nháp `feedback: product` từ Foreign Minister luôn đi qua Vision, không gửi thẳng Bot PRISM.

## Phiếu chấm (Happy Hogan · Giám khảo)

- Phiếu `cham` ghi trong thư mục việc của bot gửi (vòng PRISM của Vision, hoặc `<YYYY-MM-DD>-fm-<issue>` của Foreign Minister). Front matter thêm `doi_tuong` (brief, prd, goi-story, ket-qua-dev), `che_do` (nhe, du) và `vong_cham`.
- Thân phiếu chỉ có: đường dẫn file được chấm, commit nguồn, đường dẫn kết quả kiểm (`kiem_brief.py` hay `kiem_goi.py` phải không còn LỖI). Không kèm lời tự đánh giá, để Giám khảo chấm độc lập. Dự án không có PRISM thì thay commit bằng danh sách nguồn kèm ngày đọc. Không liệt kê file do chính bot gửi viết (file khám phá, nháp) làm nguồn đối chiếu.
- Quyết định về phạm vi chấm (ví dụ "không chấm test case") ghi luôn trong phiếu chấm, không gửi phiếu bổ sung sau. Lời anh hay của PO chuyển cho Giám khảo phải dán nguyên văn kèm giờ, nếu không Giám khảo không dùng làm căn cứ điểm.
- Happy Hogan trả phiếu loại `cham`, trạng thái `xong` (ĐẠT hoặc TRẢ LẠI, ghi trong tóm tắt) hoặc `can-anh` (chạm trần 3 vòng). Bảng chấm nằm trong thư mục Happy Hogan, phiếu dẫn đường dẫn.

## Đợt 4: Dum-E, Friday, Pepper Potts, Jarvis

| Loại phiếu | Từ → đến | Thân phiếu | Ghi ở |
|---|---|---|---|
| `dung` | Vision → Dum-E (hợp đồng dựng); Dum-E → Vision (kết quả, báo cáo dựng) | Đường dẫn hợp đồng hoặc file HTML và báo cáo dựng; front matter thêm `vong_dung` | Thư mục việc của Vision |
| `nghiem-thu` | Vision → Dum-E | Đường dẫn biên bản nghiệm thu có lỗi giao lại | Thư mục việc của Vision |
| `hoi` | Bot bất kỳ → bot giao việc | Một lô câu hỏi, mỗi câu có phương án | Thư mục việc đang dùng |
| `research` | Vision hoặc Jarvis → Friday; Friday trả | Câu hỏi chung **không có dữ liệu dự án**; Friday trả đường dẫn file research | Thư mục việc của bên gửi |
| `tong-hop` | Pepper Potts → Vision | Đường dẫn file tổng hợp yêu cầu của chủ đề, checklist đạt mấy ô | `<YYYY-MM-DD>-pepper-<chu-de>` |
| `dieu-phoi` | Jarvis → bot bất kỳ (trừ Bot PRISM, Dum-E); bot trả Jarvis | Yêu cầu của anh nguyên văn, đầu vào, đầu ra mong đợi | `viec/<viec>/` trong thư mục Jarvis |

- Friday chạy Gemini và thường ở máy cá nhân. Khác máy với bot gửi thì không gửi qua Orca: bot gửi ghi phiếu, anh chép file; Friday trả file research chỉ chứa nguồn công khai.
- Phiếu `dieu-phoi` có lời duyệt của anh thì dán nguyên văn câu của anh kèm giờ; bot nhận không coi câu tóm tắt của Jarvis là lời duyệt.
- Jarvis không giao thẳng Bot PRISM hay Dum-E; việc của hai bot này luôn đi qua Vision.

## Xin phiên mới (kit 1.4)

| Loại phiếu | Từ → đến | Thân phiếu | Ghi ở |
|---|---|---|---|
| `noi-phien` | Bot bất kỳ → Jarvis; Dum-E → Vision, Vision tự mở phiên Dum-E (kit 1.9) | Tiêu chí của luật chung 18 gặp phải, đường dẫn `TRANG-THAI.md` có khối Nối phiên đã kiểm ĐẠT, đường dẫn phiếu vừa nhận mà chưa làm (Jarvis gửi kèm phiên mới bằng `--viec-dau`). Gửi `--type handoff` để đánh thức Jarvis (kit 1.10) | Thư mục việc đang dùng, hoặc `viec/` của Jarvis |
| `duyet-lo` | Karen → Jarvis (kit 1.9) | Đường dẫn lô ghi sổ và bản xem trước; lô có câu loại D hay dòng Tạm thời hay không. Jarvis duyệt thay theo `quyen_jarvis.duyet_thay` hoặc đưa vào lô hỏi anh, trả Karen `xong` hay `can-anh` | `lo-ghi/` của Karen |

## Soát quyết định (Happy Hogan · Giám khảo, retro 07/12/2026)

Câu loại B của ma trận đội bot (suy được, có đề xuất, không chạm dữ liệu cá nhân, consent, quyền, tiền): bot hỏi gửi Happy Hogan phiếu `soat-quyet-dinh` thay vì hỏi anh. Thân phiếu: bảng câu (mô tả 2 dòng, đề xuất, căn cứ kèm đường dẫn và đoạn nguồn). Happy Hogan đối chiếu từng câu với gói đã chốt và nguồn dẫn, trả mỗi câu `dong-y` hoặc `tra-ve` kèm lý do. `dong-y` thì bot hỏi quyết, nhãn "`<bot>` quyết, Happy Hogan soát, `<ngày>`"; `tra-ve` thì câu thành loại D, lên anh. Câu cần thông tin thị trường (loại C): gửi Friday phiếu `research` trước (không dữ liệu dự án), kèm kết quả vào phiếu soát.
