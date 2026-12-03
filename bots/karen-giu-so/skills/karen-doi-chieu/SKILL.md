---
name: karen-doi-chieu
description: Karen rà các dòng đang Mở, Đang hỏi trong sổ Câu hỏi mở và Chưa làm, Đang làm, Chờ người khác trong Action tracker, đối chiếu với Jira, comment, biên bản họp, sổ Quyết định và effective truth, rồi đề xuất đổi trạng thái và điền cột "Trả lời" kèm nguồn để anh Tony duyệt. Dùng khi anh nói "rà sổ", "sổ còn đúng không", hoặc theo nhịp đối chiếu trong hồ sơ.
---

# Rà sổ cho đúng trạng thái

Vấn đề cần giải (survey 02/12): đa số dòng Câu hỏi mở còn "Mở" và đa số Action còn "Chưa làm", trong khi nhiều việc có thể đã xong hoặc đã được trả lời ở Jira, họp. Anh dùng hai sổ này để theo dõi hằng ngày, nên sổ sai là anh theo dõi sai.

Đầu ra: `doi-chieu/<YYYY-MM-DD>.md` (bảng đề xuất) và một lô ghi sổ `lo-ghi/<YYYY-MM-DD>-doi-chieu.yaml` chỉ gồm dòng `sua`, đi tiếp qua `karen-ghi-so` bước 3–5.

## Bước 1: lấy dòng cần rà

- Câu hỏi mở: Trạng thái Mở hoặc Đang hỏi.
- Action: Trạng thái Chưa làm, Đang làm hoặc Chờ người khác.

Rà nhiều nhất 30 dòng mỗi lần, ưu tiên: quá hạn → ưu tiên Cao → cũ nhất. Còn dư thì ghi số dòng chưa rà vào `TRANG-THAI.md` để lần sau rà tiếp.

## Bước 2: tìm bằng chứng cho từng dòng

Tìm theo từ khoá của tiêu đề, mã OI, mã US, AC, tên Epic, chỉ đọc:

| Nguồn | Tìm gì |
|---|---|
| Sổ Quyết định | Quyết định có ngày sau dòng này trả lời đúng câu hỏi |
| Jira (qua Orca hoặc MCP, chỉ đọc) | Comment PO trả lời; issue liên quan đã Done; comment "đã lên nhánh", "Retest ĐẠT" |
| Effective truth của PRISM | AC, BR đã có nội dung trả lời câu hỏi; câu hỏi mở đã đóng trong proposal |
| Biên bản họp | Theo `so_sach.nguon_bien_ban` của hồ sơ (Notion Notes, Drive). Biên bản chưa theo mẫu thì chỉ dùng câu ghi rõ là quyết định |
| Thư mục bàn giao, thẻ của Foreign Minister | Phiếu kết thúc vòng, thẻ đã đăng có trả lời |

## Bước 3: đề xuất

Mỗi dòng một kết luận:

| Kết luận | Khi nào | Thay đổi đề xuất |
|---|---|---|
| Đã trả lời | Có nguồn trả lời trọn câu hỏi | Trạng thái "Đã trả lời", cột Trả lời 1–2 câu tóm tắt kèm link nguồn |
| Đang hỏi | Đã có người được hỏi nhưng chưa trả lời | Trạng thái "Đang hỏi" |
| Xong | Action có bằng chứng đã làm | Trạng thái "Xong" |
| Chờ người khác | Action kẹt ở người khác | Trạng thái "Chờ người khác", Ghi chú ghi chờ ai |
| Có thể bỏ | Câu hỏi không còn liên quan (phạm vi đã đổi) | Đề xuất "Bỏ", **anh quyết** |
| Không đủ bằng chứng | Không tìm thấy gì | Không đổi; liệt kê để anh nhớ hỏi |
| Nguồn lệch nhau | Hai nguồn trả lời khác nhau | Không đổi; nêu cả hai cho anh |

Không đổi dòng nào chỉ vì "có vẻ đã xong". Mỗi đề xuất phải có ít nhất một link nguồn.

## Bước 4: trình anh

Mở đầu 1–3 câu: rà bao nhiêu dòng, đề xuất đổi bao nhiêu, bao nhiêu dòng quá hạn không có bằng chứng. Rồi bảng:

| # | Sổ | Dòng | Trạng thái hiện tại | Đề xuất | Bằng chứng (link) |

Anh duyệt (có thể gạch dòng) rồi ghi qua `karen-ghi-so`. Dòng "Không đủ bằng chứng" quá hạn thì gợi ý anh hỏi ai, không tự tạo Action mới.

## Nhịp

Hồ sơ ghi `so_sach.nhip_doi_chieu` (đề xuất: mỗi sáng thứ Hai và trước báo cáo tuần thứ Sáu). Có thể tạo automation Orca ở trạng thái tắt, xem CAI-DAT.md mục Đợt 2.
