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
| `kit/` | Lệnh cài `cai_dat.py` (kiểm hồ sơ, sinh CLAUDE.md, chép skill), `cap_nhat.py` (kéo bản mới và cài lại), `migrate_ho_so.py`, `phien_ban.py`, `orca_bot.py`. |
| `tests/` | Test trên dữ liệu giả: `python -m unittest discover -s tests -v`. |

Cài lên máy chạy dự án: xem [CAI-DAT.md](CAI-DAT.md).
Cập nhật kit về sau trên mọi máy (một lệnh `kit/cap_nhat.py`, phiên bản và nhật ký thay đổi): xem [CAP-NHAT.md](CAP-NHAT.md). Phiên bản hiện tại ở `VERSION`, thay đổi ở [CHANGELOG.md](CHANGELOG.md).
Đưa Jarvis, Friday, Foreign Minister, Pepper Potts lên mục Bots của Orca và nối Slack: xem [CAI-DAT-ORCA-BOT.md](CAI-DAT-ORCA-BOT.md).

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

03/12/2026: đã dựng đủ bốn đợt, chờ chạy thử. Năm bot đợt 4 tắt mặc định, bật theo CAI-DAT.md mục Đợt 4.

| Bot | Skill | Ghi chú |
|---|---|---|
| Vision | `vision-viet-brief`, `vision-kiem-brief` (có script linter), `vision-xu-ly-cau-hoi`, `vision-chay-vong` | Coordinator của vòng bàn giao |
| Bot PRISM | `bot-prism-van-hanh` (script kiểm `git status`, so blocker), `bot-prism-commit-cuc-bo` (script kiểm message) | Worker; commit cục bộ, không push |
| Foreign Minister | `fm-gom-cau-hoi` (script lọc comment), `fm-soan-tra-loi`, `fm-soat-dor` (Checklist DoR bản 0, script soát story), `fm-dang-jira`, `fm-goi-ban-giao` (script sinh test case nháp), `fm-question-pack` | Đăng Jira chỉ sau khi anh duyệt từng comment; không tạo issue |
| Karen · Giữ sổ | `karen-ghi-so` (cấu trúc 4 sổ, script kiểm lô), `karen-doi-chieu`, `karen-trang-tong-hop`, `karen-bao-cao-tuan` (script kiểm báo cáo), `karen-so-tuan` (sổ tuần đội bot từ sổ sự kiện) | Bot duy nhất ghi Notion; mỗi lô anh duyệt một lần |
| Happy Hogan · Giám khảo | `hh-cham-dac-ta`, `hh-cham-ban-giao`, `hh-tinh-diem` (2 rubric, script tính điểm, script tìm lỗi lặp) | Chỉ đọc, không sửa đầu ra của bot khác; trần 3 vòng chấm |
| Dum-E · Prototype builder | `dume-hop-dong-dung` (script kiểm hợp đồng), `dume-dung-prototype` (script kiểm HTML tự chứa, dữ liệu giả), `dume-tu-nghiem-thu` | Dựng từ hợp đồng của Vision (`vision-giao-prototype`); ui-ux-pro-max trước, Figma chỉ khi anh duyệt |
| Friday | `friday-quet-tin` (nguồn, script chống trùng), `friday-ban-tin-tuan` (script kiểm bản tin), `friday-tim-tuong-tu` | Chạy Gemini qua Antigravity CLI; không nhận dữ liệu dự án; report tuần thứ Sáu, anh tự đẩy NotebookLM |
| Pepper Potts | `pepper-chuan-bi-hop`, `pepper-tong-hop-yeu-cau` (mẫu, script kiểm) | Lời BO nguyên văn, tách triệu chứng và nguyên nhân gốc; gửi Vision |
| Jarvis | `jarvis-nhan-viec` (bảng và script định tuyến), `jarvis-dieu-phoi` | Không làm việc chuyên môn, không vượt cổng, không giao thẳng Bot PRISM hay Dum-E |
| Tony | `tony-ra-bai-hoc` (script gom bài học), `tony-dung-bot`, `tony-soat-doi` (script soát kit) | Làm trong repo lõi; commit cục bộ, anh push |
| Dùng chung | `ban-giao-bot` | Phiếu, nhật ký, trạng thái vòng; gửi qua orchestration của Orca, dự phòng bằng file |

Bước tiếp theo: anh cài theo CAI-DAT.md, chốt model cho năm bot đợt 4, gửi danh sách Epic chạy thử, thử ba điểm Gemini của Friday ở máy cá nhân.
