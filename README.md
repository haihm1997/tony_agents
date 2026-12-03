# tony_agents

Bộ kit và guideline cho đội bot hỗ trợ công việc Product Manager của anh Tony, chạy trên [Orca](https://github.com/stablyai/orca).

Repo này là **lớp lõi**: luật chung, quy ước, khung từng bot và mẫu hồ sơ dự án. Repo **không chứa dữ liệu dự án**. Xem [guidelines/ranh-gioi-du-lieu.md](guidelines/ranh-gioi-du-lieu.md) trước khi thêm file.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `docs/` | Thiết kế đội bot và sơ đồ. Mở `docs/so-do-doi-bot.html` bằng trình duyệt. |
| `guidelines/` | Luật chung mọi bot phải theo, quy ước tên, ranh giới dữ liệu. |
| `bots/` | Mỗi bot một thư mục: CLAUDE.md, skill, mẫu. Tạo dần theo từng đợt dựng. |
| `profiles/` | Mẫu hồ sơ dự án (`profiles/_mau/`). Hồ sơ đã điền của dự án thật nằm ngoài repo. |
| `skills/` | Skill dùng chung cho mọi bot, hiện có `ban-giao-bot` (giao thức bàn giao). |
| `kit/` | Lệnh cài `cai_dat.py`: kiểm hồ sơ, sinh CLAUDE.md, chép skill. |
| `tests/` | Test trên dữ liệu giả: `python -m unittest discover -s tests -v`. |

Cài lên máy chạy dự án: xem [CAI-DAT.md](CAI-DAT.md).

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

03/12/2026: đã dựng đợt 1, đợt 2 và đợt 3, chờ chạy thử trên máy công ty.

| Bot | Skill | Ghi chú |
|---|---|---|
| Vision | `vision-viet-brief`, `vision-kiem-brief` (có script linter), `vision-xu-ly-cau-hoi`, `vision-chay-vong` | Coordinator của vòng bàn giao |
| Bot PRISM | `bot-prism-van-hanh` (script kiểm `git status`, so blocker), `bot-prism-commit-cuc-bo` (script kiểm message) | Worker; commit cục bộ, không push |
| Foreign Minister | `fm-gom-cau-hoi` (script lọc comment), `fm-soan-tra-loi`, `fm-soat-dor` (Checklist DoR bản 0, script soát story), `fm-dang-jira`, `fm-goi-ban-giao` (script sinh test case nháp), `fm-question-pack` | Đăng Jira chỉ sau khi anh duyệt từng comment; không tạo issue |
| Karen · Giữ sổ | `karen-ghi-so` (cấu trúc 4 sổ, script kiểm lô), `karen-doi-chieu`, `karen-trang-tong-hop`, `karen-bao-cao-tuan` (script kiểm báo cáo) | Bot duy nhất ghi Notion; mỗi lô anh duyệt một lần |
| Happy Hogan · Giám khảo | `hh-cham-dac-ta`, `hh-cham-ban-giao`, `hh-tinh-diem` (2 rubric, script tính điểm, script tìm lỗi lặp) | Chỉ đọc, không sửa đầu ra của bot khác; trần 3 vòng chấm |
| Dùng chung | `ban-giao-bot` | Phiếu, nhật ký, trạng thái vòng; gửi qua orchestration của Orca, dự phòng bằng file |

Chưa dựng: đợt 4 (Dum-E, Friday, Pepper Potts, Jarvis, Tony). Bước tiếp theo: anh cài theo CAI-DAT.md, gửi danh sách Epic chạy thử, duyệt Checklist DoR bản 0 và cột `doc_cho` của hai rubric.
