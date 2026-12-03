---
name: fm-question-pack
description: Foreign Minister gom câu hỏi mở cần người ngoài đội trả lời (Legal, SA, Security, hệ thống phụ thuộc...) thành bộ câu hỏi theo đầu mối, gắn đích chặn sprint hay hoãn, có phiên bản, để anh duyệt rồi tự gửi. Nguồn là sổ Câu hỏi mở, mục "Cần quyết và cần hỏi" của brief hoặc proposal, và thẻ cần SA, Legal. Dùng khi anh nói "soạn question pack", "bộ câu hỏi cho Legal/SA", hoặc trước họp với đầu mối.
---

# Question pack theo đầu mối

Đầu ra: `question-pack/<YYYY-MM-DD>_<dau-moi>_<chu-de>_NHAP.md` trong thư mục Foreign Minister. Anh chốt thì thành `_v0.1`, `_v0.2`..., bản cũ vào `_cu/` (luật chung 7). Em **không gửi** bộ câu hỏi cho ai: anh gửi.

## Bước 1: gom câu

| Nguồn | Lấy gì |
|---|---|
| Sổ Câu hỏi mở (Notion chỉ đọc qua MCP, hoặc `so/cau-hoi-mo.md` của Karen khi không dùng Notion) | Dòng trạng thái Mở hoặc Đang hỏi có người cần hỏi thuộc đầu mối |
| Mục "Cần quyết và cần hỏi" của brief, proposal (cột Ai) | Câu ghi Legal, SA, Security, UX writing, hệ thống ngoài |
| Thẻ của em loại b hoặc d mà anh ghi "cần hỏi SA/Legal" | Câu và bối cảnh của thẻ |
| Anh nói thẳng | Theo lời anh |

Đầu mối lấy từ `question_pack.dau_moi` của hồ sơ. Câu không rõ đầu mối thì để nhóm "Chưa rõ đầu mối", hỏi anh.

## Bước 2: viết từng câu

Mỗi câu một khối, câu đóng được (có/không, chọn phương án), không hỏi trống (luật chung 3):

```markdown
### <số>. <câu hỏi một dòng>
- Đích: Chặn sprint <N> | Hoãn được tới <mốc>
- Cần trả lời trước: <ngày>, vì <lý do>
- Bối cảnh: 1–2 câu, không dán cả spec
- Phương án đội đang nghiêng về: <A>, căn cứ <nguồn>
- Nếu trả lời khác: <ảnh hưởng tới phạm vi, tiến độ>
- Nguồn: <dòng sổ Câu hỏi mở, mục brief, mã BR/AC theo effective truth>
```

Xếp: chặn sprint lên đầu, rồi theo hạn. Câu trùng nhau giữa các nguồn thì gộp, ghi đủ nguồn.

## Bước 3: tự kiểm trước khi trình

- Mỗi câu có đích, hạn, nguồn; không câu nào hỏi lại điều sổ Quyết định đã chốt.
- Không có dữ liệu cá nhân thật, khoá, token, link nội bộ không cần thiết. Bộ câu hỏi gửi ra ngoài đội nên làm sạch tên người, tenant theo `guidelines/ranh-gioi-du-lieu.md`.
- Không có kết luận pháp lý hay kiến trúc của em: em nêu câu hỏi, không trả lời thay Legal, SA.
- Đầu file: phiên bản, ngày, đầu mối, số câu, số câu chặn sprint; cuối file: nhật ký thay đổi theo phiên bản.

## Bước 4: trình anh, rồi theo dõi

Mở đầu 1–3 câu: bộ cho ai, mấy câu, mấy câu chặn sprint, hạn gần nhất. Anh sửa, chốt, tự gửi.

Sau khi anh báo đã gửi: gửi Karen phiếu `ghi-so` đổi các dòng sổ Câu hỏi mở sang "Đang hỏi" (kèm link bộ câu hỏi). Khi có trả lời: gửi Karen phiếu `ghi-so` điền cột Trả lời, và nếu trả lời đổi spec thì soạn nháp `feedback: product` cho Vision như thẻ thường.
