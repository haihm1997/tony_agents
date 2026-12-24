# Đưa bot lên mục Bots của Orca và nối Slack

Anh chốt 03/12/2026: bốn bot làm việc trực tiếp với anh lên mục **Bots** của Orca và nối Slack để anh gọi: **Jarvis, Friday, Foreign Minister, Pepper Potts**. Các bot còn lại (Vision, Bot PRISM, Karen · Giữ sổ, Happy Hogan · Giám khảo, Dum-E · Prototype builder, Tony) giữ như cũ trong Projects.

Làm sau khi đã cài kit theo `CAI-DAT.md`. Kiểm trên mã nguồn Orca bản 02/12/2026.

## Cách hoạt động

| | Bot trong Projects (như cũ) | Orca Bot (mục Bots) |
|---|---|---|
| Ở đâu | Thư mục làm việc của bot + một phiên Claude Code | Nhà bot `~/.orca/bots/<tên>/` + khung Chat cố định |
| Vai đọc từ | `CLAUDE.md` trong thư mục làm việc | `SOUL.md` trong nhà bot, trỏ về đúng `CLAUDE.md` đó |
| Anh gọi | Mở pane trong Orca | Khung Chat, hoặc @tên bot trên Slack |
| Nhận phiếu từ bot khác | `--to <handle pane>` | `--to bot:<tên>` |

Vai, skill, `TRANG-THAI.md`, file việc **vẫn ở thư mục làm việc của bot**. Nhà bot chỉ giữ SOUL.md (lối vào) và MEMORY.md (cách anh muốn làm việc với bot qua Slack). Orca tự ghi lại `AGENTS.md`, `CLAUDE.md`, `bot.json` trong nhà bot, nên đừng sửa ba file đó.

## Chuẩn bị (một lần)

1. **Đăng nhập Orca Cloud.** Slack đi qua Orca Cloud. Thấy dòng "Signed out of Orca · Slack, events, sharing off" ở mục Bots thì bấm vào để đăng nhập.
2. **Chọn workspace Slack.** Máy cá nhân: dùng workspace riêng của anh (tạo miễn phí ở slack.com). Workspace công ty thường cần admin duyệt app mới; để lúc cài ở máy công ty.
3. **Hồ sơ dự án.** Thêm bot vào `orca_bot` và bật bot đó trong `bot_bat`:
   ```yaml
   orca_bot: [jarvis, friday, pepper_potts]   # foreign_minister khi dự án có Jira
   bot_bat:
     jarvis: true
   ```
   Rồi chạy lại lệnh cài để thư mục làm việc của bot có `CLAUDE.md`:
   ```bash
   python3 kit/cai_dat.py cai --ho-so <file hồ sơ> --that
   ```
4. **Đóng pane cũ** của bot đó trong Projects nếu đang mở. Một bot chỉ chạy một chỗ, kẻo hai bản cùng ghi `TRANG-THAI.md`.

## Mỗi bot: tạo, ghi SOUL.md, nối Slack

### Bước 1. Xem câu Identity

```bash
python3 kit/orca_bot.py --ho-so <file hồ sơ>
```

Bot chưa có trong Orca thì lệnh in ra tên đúng, agent, model và câu Identity để dán ở bước 2.

### Bước 2. Tạo bot trong Orca

Mục **Bots** ở thanh bên → **New bot**:

| Ô | Jarvis | Friday | Foreign Minister | Pepper Potts |
|---|---|---|---|---|
| Name (gõ đúng, kể cả hoa thường) | `Jarvis` | `Friday` | `Foreign Minister` | `Pepper Potts` |
| Identity | Câu lệnh ở bước 1 in ra | như trái | như trái | như trái |
| Agent | Claude Code | Antigravity | Claude Code | Claude Code |
| Model | Opus (từ bản 1.3) | mặc định | Sonnet | Opus |
| Permission (quyền) | **Approve for me** (auto mode, từ bản 1.9) | mặc định | mặc định | mặc định |

Quyền của Jarvis chọn ở Orca, không ở file settings: Claude Code bỏ qua `defaultMode: auto` trong `settings.local.json`, và chat của Orca tự truyền chế độ quyền của chat (kit 1.9). Bot đã có thì mở bot → chỗ chọn quyền → **Approve for me**; chat đang chạy thì đổi ở ô chọn quyền cạnh khung gõ. Lệnh `orca_bot.py` kiểm và nhắc nếu chưa đúng: đọc `profile-state.db` của Orca trước (Windows: `%APPDATA%/orca/profiles/local-default/profile-state.db`, chỉ thẳng bằng `--profile-db` nếu cần), rồi mới tới `bot.json`; không đọc được thì báo "không xác định" để anh tự kiểm (kit 1.10.1). Hồ sơ `quyen.auto_mode: []` thì giữ mặc định.

Bấm **Create**. Bot chạy lượt đầu và có thể tự viết SOUL.md từ câu Identity; bước 3 thay bằng bản của kit.

### Bước 3. Ghi SOUL.md của kit

```bash
python3 kit/orca_bot.py --ho-so <file hồ sơ>          # xem kế hoạch
python3 kit/orca_bot.py --ho-so <file hồ sơ> --that   # ghi thật
```

Bản SOUL.md bot tự viết được lưu lại thành `SOUL.truoc-kit-<ngày>.md` cạnh đó. Chạy lại bao nhiêu lần cũng được.

### Bước 4. Nối Slack

Mở bot → **Connectors** → **Connect Slack** → chọn workspace.

Lần đầu với một workspace, Orca xin **configuration refresh token**:

1. Bấm **Open Slack app settings** (trang api.slack.com/apps).
2. Tìm mục "Your App Configuration Tokens" → **Generate Token** → chọn workspace của anh.
3. Copy **Refresh Token** (bắt đầu bằng `xoxe-`), không phải Access Token, dán vào Orca.

Orca Cloud giữ token này (mã hoá), các bot sau trong cùng workspace dùng lại, không phải làm lại.

Tiếp theo: **Create Slack app** → **Approve in Slack** → đăng nhập Slack bằng tài khoản của anh và duyệt → **Done**. Mỗi bot có Slack app riêng, nên làm bước 4 cho từng bot.

### Bước 5. Chỉ anh được gọi

Mở bot → Settings → **Who can ask**: chỉ để anh. Tin Slack của người khác bot không làm theo (SOUL.md cũng ghi vậy).

### Bước 6. Thử

Trên Slack, DM bot hoặc @tên bot ở một kênh:

- `@Jarvis đọc vai của em và cho anh biết đang có việc nào mở` → Jarvis trả lời ngắn, có đường dẫn `TRANG-THAI.md`.
- `@Jarvis nhờ Vision tóm tắt brief đang làm` → pane Vision trong Projects nhận phiếu; Vision trả bằng `orca orchestration reply`, Jarvis báo lại trên Slack.
- `@Friday quét tin hôm nay` → Friday báo 2 dòng và đường dẫn bản tin.

Tin trả lời phải ngắn, chỉ có đường dẫn file, không có nội dung brief hay PRD. Thấy bot dán nội dung thì báo bot Tony sửa SOUL.md.

## Friday: report thứ Sáu bằng automation

Nhắn Friday trong khung Chat (không cần nhớ lệnh):

> Tạo automation mỗi thứ Sáu 16:00 giờ Việt Nam: chạy bản tin tuần, báo kết quả vào kênh #<tên kênh> trên Slack.

Friday tự chạy `orca automations trigger-options` rồi `orca automations create`. Tạo ở trạng thái tắt, anh bấm **Run now** thử một lần, ổn thì bật.

## Jarvis: nhịp kiểm treo (kit 1.10, giãn ở 1.11)

Workflow không đứng im chờ anh đi gỡ: Jarvis được đánh thức khi có phiếu quá 20 phút chưa trả, câu anh đã trả chưa chuyển bot. Hai đường, cùng `--precheck` chạy `kit/kiem_treo.py` (không có gì treo thì lượt bị bỏ qua, không tốn token):

- Mỗi lần giao phiếu, Jarvis tự hẹn một lần kiểm 25 phút sau. Hết việc thì không còn lần kiểm nào.
- Lưới an toàn mỗi giờ, 8h–22h, cho lúc chính Jarvis kẹt hay phiếu bot khác gửi Jarvis treo. Chạy `python3 kit/orca_bot.py --ho-so <hồ sơ>`: lệnh in sẵn dòng `orca automations create --bot Jarvis --name "Kiểm treo mỗi giờ" --trigger "0 8-22 * * *" --precheck "..."`. Chép chạy một lần trong terminal, hoặc để lệnh tự tạo: thêm `--tao-automation --that` (kit 1.16, tránh lỗi chữ tiếng Việt khi chép trên Windows). Muốn các lượt kiểm dùng chung một chat thì thử `orca automations edit` với cờ `--reuse-session`; em chưa kiểm cờ này trên automation của Bot. Đã tạo "Kiểm treo 15 phút" của bản 1.10 thì xoá nó trong Orca.

## Pepper Potts: tắt Look around (kit 1.10)

Lượt Look around của Orca chạy nền ở chế độ chỉ đọc; mỗi lần nó thử lệnh ngoài sandbox thì Claude Code hỏi quyền và Orca tự từ chối, nên sổ đếm hàng chục lần hỏi quyền vô ích. Mở bot → Settings → tắt **Look around** cho bot trong `quyen.tat_look_around` (mặc định Pepper Potts). `orca_bot.py` nhắc nếu còn bật.

## Lưu ý

- **Dữ liệu công ty.** Slack chỉ mang tin ngắn và đường dẫn. Đừng đính kèm biên bản họp hay file dự án công ty vào workspace Slack cá nhân; đưa bot đường dẫn file trên máy.
- **Foreign Minister** chỉ có ích khi dự án có Jira. Lab OneID trên máy cá nhân không có Jira, nên để Foreign Minister tới lúc cài máy công ty.
- **Friday chạy Antigravity**: ba điểm cần thử ở `CAI-DAT.md` mục Đợt 4 (quota, nạp AGENTS.md, giao việc qua Orca) vẫn áp dụng.
- **Gỡ một bot khỏi mục Bots**: xoá bot trong Orca, bỏ tên khỏi `orca_bot`, mở lại pane trong Projects như cũ. Thư mục làm việc và file trạng thái không mất.
