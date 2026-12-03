# Cài lên máy chạy dự án: đợt 1 (Vision, Bot PRISM) và đợt 2 (Foreign Minister, Karen · Giữ sổ)

Đọc trong 1 phút: kéo repo này về máy công ty, điền một hồ sơ dự án nằm ngoài repo, chạy lệnh cài (in kế hoạch trước, ghi thật sau), cài hai skill của Orca, bật orchestration, rồi mở Vision trong thư mục Phase 0. Từ đó anh chỉ nói chuyện với Vision; Vision tự giao việc cho Bot PRISM và chỉ dừng ở các cổng của anh.

Lệnh dưới đây viết cho **PowerShell** trên Windows. Đường dẫn trong ví dụ là giả, thay bằng đường dẫn thật.

## 0. Cần có sẵn

| Thứ | Kiểm bằng |
|---|---|
| Orca, đã dùng làm IDE chạy Claude Code | Mở được Orca |
| Python 3.10 trở lên, có `pyyaml` (máy chạy PRISM đã có) | `python -c "import yaml, sys; print(sys.version)"` |
| git | `git --version` |
| Node.js (để chạy `npx skills add`) | `node --version` |
| Repo PRISM của dự án đã clone, hook PRISM nạp được trong Claude Code | Mở repo bằng Claude Code thấy dòng "newest unsealed sprint" |

## 1. Kéo repo lõi

```powershell
cd C:\Users\<user>
git clone https://github.com/haihm1997/tony_agents.git
```

Cập nhật về sau: `git -C C:\Users\<user>\tony_agents pull`, rồi chạy lại bước 4 để chép skill mới.

## 2. Tạo hồ sơ dự án (ngoài repo)

```powershell
mkdir C:\Users\<user>\tony-agents-ho-so
copy C:\Users\<user>\tony_agents\profiles\_mau\ho-so-du-an.yaml C:\Users\<user>\tony-agents-ho-so\oneid.yaml
```

Điền file vừa chép. Với OneID, bản nháp đã điền sẵn từ instruction Phase 0 nằm ở thư mục `local/ho-so/` trên máy cá nhân của anh; anh soát rồi chép sang. Tối thiểu cần: `du_an`, `ten_hien_thi`, `thu_muc.phase0`, `thu_muc.repo_prism`, `thu_muc.mau_brief`, `prism.nhanh_sprint`, `prism.lenh_kiem` (đường dẫn script thật), `commit.*`, `kenh_trao_doi`.

**Việc anh làm ở bước này (OneID):** hồ sơ nháp còn 3 chỗ `[CHƯA CÓ]` chỉ điền được trên máy công ty:

- [ ] `prism.lenh_kiem`: đường dẫn thật của `effective_truth.py`, `validate_proposal.py`, `scan_drift.py` trong repo PRISM.
- [ ] `kenh_ten`: tên kênh Slack của dự án.
- [ ] `thu_muc.mau_brief` (và `thu_muc.checklist_import`): tên file mẫu Solution brief đang dùng trong `00_project-setup`.

Bước 3 (`kiem`) sẽ báo lại nếu còn trống.

## 3. Kiểm hồ sơ và máy

```powershell
python C:\Users\<user>\tony_agents\kit\cai_dat.py kiem --ho-so C:\Users\<user>\tony-agents-ho-so\oneid.yaml
```

Hết LỖI mới đi tiếp. CẢNH BÁO thì đọc và quyết.

## 4. Cài

```powershell
# in kế hoạch, chưa ghi gì
python C:\Users\<user>\tony_agents\kit\cai_dat.py cai --ho-so C:\Users\<user>\tony-agents-ho-so\oneid.yaml
# ghi thật
python C:\Users\<user>\tony_agents\kit\cai_dat.py cai --ho-so C:\Users\<user>\tony-agents-ho-so\oneid.yaml --that
```

Lệnh cài làm 4 việc:

| Việc | Ghi ở đâu |
|---|---|
| CLAUDE.md của Vision | `<thư mục Phase 0>\CLAUDE.md` |
| Hướng dẫn Bot PRISM | `~\.claude\tony-agents\<du_an>\bot-prism.md` |
| Nối Bot PRISM vào repo PRISM | `<repo PRISM>\CLAUDE.local.md` chỉ có một dòng import, đã thêm vào `.git\info\exclude` nên không bao giờ hiện trong `git status` và không bị commit |
| 7 skill của đợt 1 | `~\.claude\skills\` |
| Thư mục bàn giao | `<thư mục Phase 0>\_ban-giao\` (hoặc `thu_muc.ban_giao`) |

File đã có mà không do kit sinh ra thì lệnh cài không ghi đè, chỉ ghi bản mới cạnh nó (đuôi `.tony-agents-moi`) và báo anh.

## 5. Orca

1. Cài skill của Orca (một lần mỗi máy):
   ```powershell
   npx skills add https://github.com/stablyai/orca --skill orca-cli --global
   npx skills add https://github.com/stablyai/orca --skill orchestration --global
   ```
2. Bật **Settings → Experimental → Orchestration**.
3. Thêm hai chỗ làm việc vào Orca: thư mục Phase 0 (Vision) và repo PRISM (Bot PRISM).
4. Mở một phiên Claude Code trong thư mục Phase 0. Đặt tên pane là **Vision**. Bot PRISM không cần mở tay: Vision khởi động Bot PRISM làm worker trong repo PRISM cho từng phiếu.

Orchestration còn là tính năng thử nghiệm. Nếu chưa bật được hoặc lỗi, vòng vẫn chạy bằng **cách B**: Vision đưa anh một dòng `Bot PRISM: làm phiếu <đường dẫn>` để dán vào một phiên Claude Code mở trong repo PRISM (đặt tên pane **Bot PRISM**). Anh chỉ chuyển đường dẫn, không chép nội dung.

## 6. Kênh trao đổi (checklist cài đặt dòng 3–4)

Đợt 1 bot báo anh trong Orca; Orca đẩy thông báo lên máy và app di động khi bot chờ anh. Khi đã nối Slack (dự tính cho bot đầu tiên) hoặc Telegram, bot gửi thêm tin ngắn: việc gì, cần anh làm gì, đường dẫn phiếu. Không dán nội dung brief hay PRD vào kênh. Ghi tên kênh vào `kenh_ten` của hồ sơ; token để ngoài hồ sơ và ngoài repo.

## 7. Chạy thử

1. Hỏi Vision: "Đọc hồ sơ dự án và tóm tắt vai của em, các cổng của anh." Kiểm Vision trả lời đúng tên dự án, đúng thư mục, đúng 4 cổng.
2. Với Epic chạy thử đầu tiên: đưa Vision brief đã có (hoặc bắt đầu từ bước 1 khám phá). Nói "chạy linter brief này". Vision chạy `vision-kiem-brief`.
3. Anh chốt brief, nói "bàn giao". Vision mở việc trong `_ban-giao\`, giao phiếu chuẩn bị cho Bot PRISM, và dẫn vòng tới khi hết blocker hoặc chạm trần 5 vòng validate.
4. Cuối vòng anh nhận phiếu kết thúc: danh sách commit cục bộ, việc của anh (soát, push, merge, `approve product`).

Cổng qua đợt 1 (bản thiết kế v0.6): brief qua linter, `validate user story` qua trong 1–2 vòng, và anh không phải chép tay giữa hai phiên.

## Đợt 2: Foreign Minister và Karen · Giữ sổ

Đọc trong 1 phút: bật hai bot trong hồ sơ, điền phần Jira và Notion, chạy lại lệnh cài, thêm hai thư mục mới vào Orca, mở mỗi bot một phiên. Foreign Minister gom câu hỏi của QC, dev, Tech Lead và bot DoR, soạn trả lời để anh duyệt từng comment. Karen giữ 4 sổ và là bot duy nhất ghi Notion, mỗi lô trình anh một lần.

### 8. Kéo bản mới và sửa hồ sơ

```powershell
git -C C:\Users\<user>\tony_agents pull
```

Mở hồ sơ dự án (ví dụ `oneid.yaml`), chép thêm các khối mới từ `profiles\_mau\ho-so-du-an.yaml`: `thu_muc.foreign_minister`, `thu_muc.karen`, `jira`, `dor`, `notion` (bản mới có thêm `so_action`, `so_cai_tien`, `trang_kham_pha`, `trang_know_house`), `so_sach`. Rồi bật:

```yaml
bot_bat:
  foreign_minister: true
  karen: true
```

**Việc anh làm ở bước này (OneID):**

- [ ] `jira.cach_noi`: `orca` nếu anh nối Jira trong Orca (**Tasks → Jira → Connect Jira**, token cần quyền đọc và ghi comment), hoặc `mcp` nếu máy công ty đã có MCP Jira.
- [ ] `jira.jql_quet`: JQL lấy các story của sản phẩm cần theo dõi.
- [ ] `jira.ten_po` và `jira.vai`: tên hiển thị Jira của anh, của QC, dev, Tech Lead. Chỉ ghi trong hồ sơ, không vào repo.
- [ ] `notion.*`: link 4 sổ, trang "Khám phá giải pháp", nơi lưu know-house. Bỏ trống và để `notion.dung: false` thì Karen giữ sổ cục bộ trong thư mục của Karen.
- [ ] `so_sach.chu_de`: các giá trị Chủ đề đang có trên sổ, để Karen báo khi gặp chủ đề mới.
- [ ] Duyệt **Checklist DoR bản 0** (`bots\foreign-minister\skills\fm-soat-dor\checklist-dor-ban-0.md`). Có checklist hay prompt thật của bot DoR thì đặt ngoài repo và trỏ `dor.checklist` tới đó.

Hai thư mục làm việc mặc định nằm **cạnh** thư mục Phase 0 (`<du_an>-foreign-minister`, `<du_an>-karen-giu-so`). Không đặt chúng bên trong thư mục Phase 0 hay repo PRISM: Claude Code nạp cả CLAUDE.md của thư mục cha, bot sẽ nhận nhầm vai Vision. Lệnh `kiem` báo LỖI nếu đặt sai.

### 9. Kiểm và cài lại

Chạy lại bước 3 và bước 4. Lệnh cài thêm:

| Việc | Ghi ở đâu |
|---|---|
| CLAUDE.md của Foreign Minister, thư mục `hang-doi\`, `the\`, `soat-dor\`, `TRANG-THAI.md` | `thu_muc.foreign_minister` |
| CLAUDE.md của Karen, thư mục `lo-ghi\`, `doi-chieu\`, `trang\` (và `so\` khi không dùng Notion), `TRANG-THAI.md` | `thu_muc.karen` |
| 7 skill của đợt 2 | `~\.claude\skills\` |

`TRANG-THAI.md` chỉ tạo lần đầu; chạy lại lệnh cài không ghi đè file bot đang dùng.

### 10. Orca

1. Thêm hai thư mục vào Orca. Mở một phiên Claude Code ở mỗi thư mục, đặt tên pane đúng **Foreign Minister** và **Karen · Giữ sổ** (bot tìm nhau theo tên pane để gửi tin bằng `orca orchestration send`).
2. Nối MCP Notion cho phiên của Karen (Settings của Orca, áp cho phiên mới), nếu dùng Notion. Trên máy cá nhân chỉ nối vùng Notion dùng chung.
3. Nhịp quét tự động (tuỳ chọn, tạo ở trạng thái tắt rồi bật sau khi chạy tay ổn). Cờ lệnh theo `orca skills get orca-cli`; ví dụ:
   ```powershell
   orca automations create --name "Foreign Minister quét Jira" --trigger "0 9,15 * * 1-5" --prompt "Quét comment mới theo skill fm-gom-cau-hoi, soạn thẻ cho câu ưu tiên cao, dừng chờ anh duyệt" --provider claude --workspace <thư mục Foreign Minister> --disabled
   orca automations create --name "Karen rà sổ" --trigger weekly --time 08:30 --prompt "Rà sổ theo skill karen-doi-chieu, trình đề xuất, không ghi khi anh chưa duyệt" --provider claude --workspace <thư mục Karen> --disabled
   ```
   Em chưa kiểm automation chạy được trên thư mục không phải git worktree; nếu Orca từ chối thì chạy tay bằng câu "quét" và "rà sổ".

### 11. Chạy thử đợt 2

1. Hỏi Foreign Minister: "Đọc hồ sơ dự án và tóm tắt vai của em, các cổng của anh."
2. Nói "quét". Kiểm hàng đợi có đúng các comment chưa trả lời, comment của anh bị bỏ, comment bot DoR lên đầu.
3. Chọn một câu thật, để Foreign Minister soạn thẻ. Duyệt hoặc sửa, rồi để em đăng. Kiểm link comment trên Jira.
4. Kiểm Karen nhận phiếu `ghi-so`, trình bản xem trước đúng cột của sổ, chỉ ghi sau khi anh duyệt.
5. Nói với Karen "rà sổ". Kiểm mỗi đề xuất đổi trạng thái đều có link bằng chứng.

Cổng qua đợt 2 (bản thiết kế v0.6): anh duyệt câu trả lời mà không phải viết lại; sổ khớp với các database Notion hiện có.

## Gỡ cài

Xoá `<thư mục Phase 0>\CLAUDE.md`, `CLAUDE.md` trong thư mục Foreign Minister và Karen, `<repo PRISM>\CLAUDE.local.md` (và dòng tương ứng trong `.git\info\exclude`), `~\.claude\tony-agents\`, các thư mục skill trong `~\.claude\skills\` có file `.tony-agents`.
