# tony_agents

Bộ kit và guideline cho đội bot hỗ trợ công việc Product Manager của anh Tony, chạy trên [Orca](https://github.com/stablyai/orca).

Repo này là **lớp lõi**: luật chung, quy ước, khung từng bot và mẫu hồ sơ dự án. Repo **không chứa dữ liệu dự án**. Xem [guidelines/ranh-gioi-du-lieu.md](guidelines/ranh-gioi-du-lieu.md) trước khi thêm file.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `docs/` | Thiết kế đội bot và sơ đồ. Mở `docs/so-do-doi-bot.html` bằng trình duyệt. |
| `guidelines/` | Luật chung mọi bot phải theo, quy ước tên, ranh giới dữ liệu. |
| `bots/` | Mỗi bot một thư mục: CLAUDE.md, skill, mẫu. Tạo dần theo từng đợt dựng. |
| `profiles/` | Mẫu hồ sơ dự án. Hồ sơ đã điền của dự án thật nằm ngoài repo. |

## Đội bot

| Mã | Tên hiển thị | Làm gì | Đợt | Thư mục |
|---|---|---|---|---|
| A3 + A5 | Vision | Bot Phase 0: brainstorm, phản biện, viết solution brief, linter trước import, trả lời câu hỏi làm rõ | 1 | `bots/vision` |
| A6 | Bot PRISM | Import, kiểm, feedback, validate, commit cục bộ | 1 | `bots/bot-prism` |
| E | Happy Hogan · Giám khảo | Chấm brief và gói bàn giao theo rubric 85/100 | 1 nhẹ, 3 đủ | `bots/happy-hogan-giam-khao` |
| A7 | Foreign Minister | Bot giao tiếp: soạn trả lời QC và Tech Lead, soát DoR, story | 2 | `bots/foreign-minister` |
| A8 | Karen · Giữ sổ | Sổ quyết định, câu hỏi mở, action, đề xuất ghi Notion | 2 | `bots/karen-giu-so` |
| A4 | Dum-E · Prototype builder | Dựng UI chạy được với mock data | 4 | `bots/dum-e-prototype-builder` |
| A2 | Friday | Radar thị trường: research, report tuần mỗi thứ 6, chạy Gemini | 4 | `bots/friday` |
| A1 | Pepper Potts | Thư ký nghiệp vụ: gom yêu cầu và pain point từ họp BO | 4 | `bots/pepper-potts` |
| A0 | Jarvis | Điều phối: nhận việc, chia cho đúng bot | 4 | `bots/jarvis` |
| M | Tony | Kiến trúc sư đội bot: sửa skill và luật từ bài học | 4 | `bots/tony` |

## Trạng thái

02/12/2026: thiết kế đã duyệt, chưa dựng bot nào. Bước tiếp theo là đợt 1: Vision, Bot PRISM và vòng bàn giao giữa hai bot.
