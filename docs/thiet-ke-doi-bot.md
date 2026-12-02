# Thiết kế đội bot (v0.6, duyệt 02/12/2026)

Bản rút gọn dùng chung. Sơ đồ: [so-do-doi-bot.html](so-do-doi-bot.html).

## Mục tiêu

Đội bot phục vụ 6 bước công việc của PM: (1) thu thập yêu cầu từ BO, (2) research thị trường và UX, (3) brainstorm và prototype, (4) solution brief, (5) PRD, Epic, user story theo PRISM, (6) làm việc với QC và Tech Lead.

Ưu tiên số 1 là bỏ việc PM phải chép tay input và output giữa phiên làm Phase 0 và phiên chạy PRISM. Bot tự bàn giao cho nhau và chỉ dừng ở các cổng cần PM quyết.

## Vòng bàn giao Vision và Bot PRISM, cho mỗi PRD

1. **Trước import.** Vision chốt brief với anh, chạy linter, ghi brief vào thư mục bàn giao.
2. **Import một lần.** Bot PRISM chạy `import product`, các lệnh kiểm, gửi lại báo cáo import và lô câu hỏi làm rõ.
3. **Vài vòng `feedback: product`.** Vision phân loại từng câu: có nguồn thì tự trả lời kèm nguồn; suy được thì đề xuất để anh duyệt; cần quyết định thì gom vào một lô cho anh. Bot PRISM chạy feedback, kiểm lại, commit cục bộ.
4. **Validate.** Bot PRISM chạy `validate user story`. Vision tách finding của phần mình khỏi lỗi có từ trước và lỗi của người khác.
5. **Lặp bước 3 và 4** tới khi hết blocker của phần mình. Trần 5 vòng validate; dừng sớm khi số finding mới không giảm qua 2 vòng.
6. **Cổng của anh.** Bot dừng và trình tóm tắt. Anh soát, push, merge, approve.

## Linter brief trước import

Ngoài phần tự kiểm của mẫu brief, Vision kiểm thêm:

1. Mục "mã hiện có bị chạm" đã liệt kê mọi luật, tiêu chí, story cùng mô tả hành vi bị đổi.
2. Mục đó đã đối chiếu các gói thay đổi đang mở và dải mã đang được giữ.
3. Story bắt buộc còn phụ thuộc câu hỏi mở thì ghi rõ "Chưa sẵn sàng".
4. Phần đầu file khớp phần cuối; mốc thời gian trong quy tắc khớp kịch bản.
5. Persona có trong danh sách; phạm vi áp nói rõ từng cách tích hợp.
6. Vòng đời có trạng thái sau sự kiện lỗi; luồng có nhánh lỗi khi gọi hệ thống ngoài.
7. Mỗi kịch bản một hành động, nhãn đúng; luật nào cũng có kịch bản và câu chữ.
8. KPI đủ số nền, mục tiêu, mốc, người đo.

## Đường bàn giao

| # | Từ | Đến | Thứ được chuyển | Dạng |
|---|---|---|---|---|
| 1 | Pepper Potts | Vision | Bản tổng hợp yêu cầu và pain point | `.md`, mỗi ý ghi nguồn |
| 2 | Friday | Vision | Bản tin research | `.md`, mỗi ý có link nguồn |
| 3 | Vision | Dum-E · Prototype builder | Hợp đồng dựng | `.md` |
| 4 | Dum-E · Prototype builder | Vision | Prototype và báo cáo tự nghiệm thu | HTML hoặc Figma, kèm `.md` |
| 5 | Vision | Bot PRISM | Solution brief đã chốt, đã qua linter | `product.md` trong inbox |
| 6 | Bot PRISM | Vision | Báo cáo import, câu hỏi làm rõ, kết quả kiểm và validate | Một `.md` mỗi vòng |
| 7 | Vision | Bot PRISM | Bộ trả lời có nguồn | Nội dung cho `feedback: product` |
| 8 | Vision | Happy Hogan · Giám khảo | Brief đi, điểm và lỗi về | `.md` |
| 9 | Bot PRISM | Foreign Minister | Spec đã approve | File trong repo dự án |
| 10 | Foreign Minister | Happy Hogan · Giám khảo | Gói bàn giao đi, điểm về | `.md` |
| 11 | Foreign Minister | Karen · Giữ sổ | Quyết định, câu hỏi mở, action | Dòng nháp cho sổ |
| 12 | Foreign Minister | Jira | Đọc comment; đăng trả lời sau khi anh duyệt | Comment |
| 13 | Karen · Giữ sổ | Notion | Bản ghi sạch, bản latest living truth, sau khi anh duyệt | Trang và database |
| 14 | Friday | Anh | Report tổng hợp tuần, mỗi thứ 6 | File report, anh tự đẩy lên NotebookLM |

Dạng file của các dòng 1 đến 4, 8 đến 11 và 14 là đề xuất, chốt khi dựng từng đợt.

## Lộ trình

- **Đợt 1:** Vision, Bot PRISM, vòng bàn giao; bản nhẹ của Happy Hogan · Giám khảo.
- **Đợt 2:** Foreign Minister, Karen · Giữ sổ.
- **Đợt 3:** story và test case, Giám khảo bản đủ, báo cáo tuần.
- **Đợt 4:** Dum-E · Prototype builder, Friday, Pepper Potts, Jarvis, Tony; đóng gói cho máy thứ hai.

Mỗi đợt chỉ qua khi bot chạy thật 3–5 việc và đạt cổng của đợt đó.
