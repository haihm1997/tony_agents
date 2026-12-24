# Cài lên máy chạy dự án: đợt 1 (Vision, Bot PRISM), đợt 2 (Foreign Minister, Karen · Giữ sổ), đợt 3 (Happy Hogan · Giám khảo) và đợt 4 (Dum-E, Friday, Pepper Potts, Jarvis, Tony)

Đọc trong 1 phút: kéo repo này về máy công ty, điền một hồ sơ dự án nằm ngoài repo, chạy lệnh cài (in kế hoạch trước, ghi thật sau), cài hai skill của Orca, bật orchestration, rồi mở Vision trong thư mục Phase 0. Từ đó anh chỉ nói chuyện với Vision; Vision tự giao việc cho Bot PRISM và chỉ dừng ở các cổng của anh.

Lệnh dưới đây viết cho **PowerShell** trên Windows. Đường dẫn trong ví dụ là giả, thay bằng đường dẫn thật.

**macOS (zsh):** gọi `python3` thay cho `python`, dùng `~/...` thay cho `C:\Users\<user>\...`, `cp` thay cho `copy`. Python cài từ python.org thường chưa có pyyaml: `python3 -m pip install pyyaml`. Hồ sơ đặt ở thư mục không lên git (ví dụ `local/ho-so/` cạnh repo lõi), ghi `may.he_dieu_hanh: macos`, `may.shell: zsh`, `may.python: python3`.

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

Cập nhật về sau: một lệnh `python kit\cap_nhat.py --ho-so <hồ sơ> --that` (kéo bản mới, migrate hồ sơ, cài lại), xem [CAP-NHAT.md](CAP-NHAT.md).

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
| Skill | Từ bản 1.4: `ban-giao-bot` và skill Bot PRISM ở `~\.claude\skills\`; skill của Vision ở `<thư mục Phase 0>\.claude\skills\`, của bot khác ở `<thư mục bot>\.claude\skills\` |
| Hồ sơ cắt theo bot (bản 1.4) | `~\.claude\tony-agents\<du_an>\ho-so\<bot>.yaml` |
| Thư mục bàn giao | `<thư mục Phase 0>\_ban-giao\` (hoặc `thu_muc.ban_giao`) |

File đã có mà không do kit sinh ra thì lệnh cài không ghi đè, chỉ ghi bản mới cạnh nó (đuôi `.tony-agents-moi`) và báo anh.

## 5. Orca

1. Cài skill của Orca (một lần mỗi máy):
   ```powershell
   npx skills add https://github.com/stablyai/orca --skill orca-cli --global
   npx skills add https://github.com/stablyai/orca --skill orchestration --global
   ```
2. Mở **Settings → Orchestration** (nhóm AI Capabilities). Kiểm dòng Orchestration skill báo Installed và Agent coverage có Claude Ready; chưa có thì cài ngay trong trang đó. Giữ tắt mục "Let coordinators approve worker permission prompts": quyền của worker vẫn do anh duyệt. Bản Orca từ 12/2026 không còn công tắc trong Settings → Experimental (tài liệu Orca vẫn ghi cách cũ).
3. Thêm hai chỗ làm việc vào Orca: thư mục Phase 0 (Vision) và repo PRISM (Bot PRISM). Dự án `co_prism: false` chỉ thêm thư mục Phase 0. Thêm đúng thư mục của từng bot, không thêm thư mục cha chứa nhiều bot.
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
- [ ] `jira.chi_doc_khi_tag` (mặc định `false`): dự án nhiều comment không dành cho anh thì bật `true`, Foreign Minister chỉ gom comment tag anh. Tên được tag ghi ở `jira.ten_tag` (trống = `ten_po`). Comment bot DoR vẫn gom trừ khi đặt `jira.gom_bot_dor_khi_tag: false`.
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

## Đợt 3: Happy Hogan · Giám khảo, gói bàn giao dev, question pack, báo cáo tuần

Đọc trong 1 phút: bật Happy Hogan trong hồ sơ, điền khối `giam_khao`, `story`, `bao_cao_tuan`, chạy lại lệnh cài, thêm thư mục Happy Hogan vào Orca. Từ đây brief của Vision và gói story Jira của Foreign Minister đi qua Giám khảo (rubric 100 điểm, ngưỡng 85) trước khi tới anh. Foreign Minister có thêm gói bàn giao dev và question pack; Karen có thêm báo cáo tuần.

| Bot | Thêm gì | Skill |
|---|---|---|
| Happy Hogan · Giám khảo (mới) | Chấm brief (chế độ đủ hoặc nhẹ), PRD, gói story Jira + test case, kết quả dev lúc nghiệm thu; đề xuất luật cứng khi lỗi lặp | `hh-cham-dac-ta`, `hh-cham-ban-giao`, `hh-tinh-diem` |
| Vision | Gửi brief cho Giám khảo trước khi trình anh chốt; cuối vòng gửi Foreign Minister phiếu soạn gói bàn giao | sửa `vision-kiem-brief`, `vision-chay-vong` |
| Foreign Minister | Gói bàn giao dev (story qua skill của dự án, test case nháp, Giám khảo chấm); question pack theo đầu mối | `fm-goi-ban-giao`, `fm-question-pack` |
| Karen · Giữ sổ | Báo cáo tuần theo mẫu v0.1 | `karen-bao-cao-tuan` |

### 12. Kéo bản mới và sửa hồ sơ

```powershell
git -C C:\Users\<user>\tony_agents pull
```

Chép thêm vào hồ sơ dự án các khối mới từ `profiles\_mau\ho-so-du-an.yaml`: `thu_muc.happy_hogan`, `giam_khao`, `story`, `question_pack`, `bao_cao_tuan`. Rồi bật:

```yaml
bot_bat:
  happy_hogan: true
```

**Việc anh làm ở bước này (OneID):**

- [ ] Khối `model` (anh chốt 03/12/2026): Vision và Bot PRISM chạy Opus, Foreign Minister và Karen chạy Sonnet, Happy Hogan chạy Fable. Lệnh cài tạo `.claude\settings.json` trong thư mục từng bot (repo PRISM: `.claude\settings.local.json`, đã thêm vào `.git\info\exclude`) khi file chưa có; file đã có thì lệnh cài chỉ báo, anh tự thêm dòng `"model"`.
- [ ] Mở phiên Happy Hogan, gõ `/model` xem tài khoản công ty có Fable không. Có thì ghi `model_co_san.happy_hogan: co`. Không có thì ghi `khong`, chạy lại bước 4: Happy Hogan lùi về Opus và `kiem` báo "ĐANG DÙNG DỰ PHÒNG".
- [ ] `giam_khao.cham_brief`: `du` (mặc định, là cổng trước khi anh chốt brief), `nhe` (chỉ tham khảo), hoặc `tat`. `giam_khao.cham_prd`: bật nếu anh muốn chấm cả proposal sau validate.
- [ ] `story.skill_du_an: oneid-prism-to-jira-story` (skill anh đã có trên máy công ty; kiểm nó còn ở `~\.claude\skills\`).
- [ ] `bao_cao_tuan.trang_bao_cao` và `bao_cao_tuan.trang_tom_tat_tuan`: link trang "Báo cáo tuần" và trang "Tóm tắt thay đổi tuần" trên Notion. `bao_cao_tuan.muc_tieu`: các mục tiêu anh báo leader.
- [ ] `question_pack.dau_moi`: sửa danh sách đầu mối nếu OneID khác (mặc định Legal, SA, Security, Hệ thống phụ thuộc).
- [ ] Đọc lướt cột `doc_cho` của hai rubric (`bots\happy-hogan-giam-khao\skills\hh-tinh-diem\rubric\`). Đây là phần em suy từ bộ tiêu chí eval của anh để chấm brief và story; thấy đọc lệch thì sửa thẳng trong yaml.

### 13. Kiểm và cài lại

Chạy lại bước 3 và bước 4. Lệnh cài thêm:

| Việc | Ghi ở đâu |
|---|---|
| CLAUDE.md của Happy Hogan, thư mục `cham\`, `de-xuat-luat\`, `TRANG-THAI.md`, và `.claude\settings.json` chọn model | `thu_muc.happy_hogan` (mặc định `<du_an>-happy-hogan-giam-khao` cạnh thư mục Phase 0) |
| Thư mục `goi-ban-giao\`, `question-pack\` | Thư mục Foreign Minister |
| Thư mục `bao-cao-tuan\` | Thư mục Karen |
| 6 skill mới, và bản mới của `vision-kiem-brief`, `vision-chay-vong`, `ban-giao-bot` | `~\.claude\skills\` |

`TRANG-THAI.md` của Foreign Minister và Karen đã có thì lệnh cài không ghi đè, nên không có sẵn hai bảng mới (gói bàn giao, question pack, báo cáo tuần). Bot tự thêm bảng khi dùng lần đầu; muốn có ngay thì chép từ `mau-trang-thai.md` của bot đó.

### 14. Orca

1. Thêm thư mục Happy Hogan vào Orca, mở một phiên Claude Code, đặt tên pane đúng **Happy Hogan · Giám khảo**.
2. Happy Hogan chỉ đọc repo PRISM, Jira, Notion. Nối MCP Jira hoặc Notion cho phiên này nếu muốn chấm nghiệm thu từ Jira; không cần quyền ghi.
3. Automation báo cáo tuần (tuỳ chọn, tạo ở trạng thái tắt):
   ```powershell
   orca automations create --name "Karen báo cáo tuần" --trigger weekly --time 11:00 --prompt "Rà sổ theo karen-doi-chieu, rồi soạn báo cáo tuần theo karen-bao-cao-tuan, dừng chờ anh duyệt" --provider claude --workspace <thư mục Karen> --disabled
   ```
   Cờ lệnh kiểm lại bằng `orca skills get orca-cli`. Chọn thứ Sáu theo cách Orca cho phép đặt ngày trong tuần; giờ đặt sau job tóm tắt tuần 10:00.

### 15. Chạy thử đợt 3

1. Hỏi Happy Hogan: "Đọc hồ sơ dự án và tóm tắt vai của em, các cổng của anh." Kiểm đúng ngưỡng, đúng model.
2. Với brief của Epic chạy thử: nói với Vision "chạy linter brief này". Kiểm Vision gửi phiếu `cham`, Happy Hogan trả bảng chấm có bằng chứng cho mọi điểm trừ, và `tinh_diem.py` tính ra cùng điểm.
3. Nói với Foreign Minister "soạn gói bàn giao <US>". Kiểm cổng ready-for-dev, file `.story.md`, `.tc.md`, điểm Giám khảo, và `GOI.md`.
4. Nói với Karen "soạn báo cáo tuần". Kiểm `kiem_bao_cao.py` đạt, mỗi số có nguồn, dài không quá một trang.
5. Nói với Foreign Minister "soạn question pack cho Legal".

Cổng qua đợt 3 (bản thiết kế v0.6): story Jira và test case qua rubric bàn giao 85/100; QC và Tech Lead hỏi lại ít hơn. Cách đo "hỏi lại ít hơn" (anh chốt 03/12/2026): Foreign Minister tự đếm số comment hỏi lại trên mỗi story, so 2 sprint trước và sau khi dùng Giám khảo (skill `fm-gom-cau-hoi`, mục Đo hỏi lại). Số không giảm thì sửa rubric hoặc Checklist DoR.

## Đợt 4: Dum-E · Prototype builder, Friday, Pepper Potts, Jarvis, Tony

Đọc trong 1 phút: năm bot mới đều tắt mặc định, bật bot nào thì điền khối của bot đó rồi chạy lại lệnh cài. Thứ tự em đề xuất: Pepper Potts và Dum-E trên máy công ty trước (việc hằng tuần), Friday thử ở máy cá nhân, Tony ở máy anh sửa kit, Jarvis bật sau cùng khi anh bắt đầu phải chép đường dẫn giữa các bot.

| Bot | Làm gì | Skill | Model (anh chốt 03/12/2026) |
|---|---|---|---|
| Dum-E · Prototype builder | Nhận hợp đồng dựng của Vision, dựng HTML chạy được bằng ui-ux-pro-max với dữ liệu giả, tự mở trình duyệt kiểm, ghi báo cáo dựng. Vision nghiệm thu, anh duyệt | `dume-hop-dong-dung`, `dume-dung-prototype`, `dume-tu-nghiem-thu` | Opus (từ kit 1.12; trước là Sonnet) |
| Friday | Quét Techmeme, Hacker News, This Week in Startups, Product Hunt; Pinterest cho UX; bản tin có link nguồn; report tuần mỗi thứ Sáu để anh tự đẩy lên NotebookLM | `friday-quet-tin`, `friday-ban-tin-tuan`, `friday-tim-tuong-tu` | Gemini qua Antigravity CLI (`agy`); dự phòng Sonnet |
| Pepper Potts | Chuẩn bị họp BO; tổng hợp yêu cầu và pain point, lời BO nguyên văn, tách triệu chứng và nguyên nhân gốc; gửi Vision | `pepper-chuan-bi-hop`, `pepper-tong-hop-yeu-cau` | Opus |
| Jarvis | Nhận việc từ anh, chọn bot theo bảng định tuyến, giao phiếu, theo dõi, chỉ gọi anh ở cổng | `jarvis-nhan-viec`, `jarvis-dieu-phoi` | Sonnet |
| Tony | Làm trong repo lõi: gom bài học thành sửa skill hoặc script, dựng bot mới, soát sức khoẻ đội; commit cục bộ, anh push | `tony-ra-bai-hoc`, `tony-dung-bot`, `tony-soat-doi` | Fable, dự phòng Opus |
| Vision (sửa) | Viết hợp đồng dựng, nghiệm thu prototype; đọc bản tổng hợp của Pepper, gửi câu hỏi research cho Friday; nhận việc từ Jarvis | `vision-giao-prototype` (mới) | Giữ Opus |

### 16. Kéo bản mới và sửa hồ sơ

```powershell
git -C C:\Users\<user>\tony_agents pull
```

Chép thêm vào hồ sơ các khối mới từ `profiles\_mau\ho-so-du-an.yaml`: `thu_muc.dum_e`, `thu_muc.friday`, `thu_muc.pepper_potts`, `thu_muc.jarvis`, `thu_muc.tony`, `prototype`, `friday`, `pepper`, năm dòng model mới, năm dòng `bot_bat` mới. Bật bot nào thì đổi dòng đó thành `true`.

**Việc anh làm ở bước này:**

- [ ] Khối `model`: chép năm dòng model mới (anh chốt 03/12/2026: Dum-E Sonnet, Pepper Potts Opus, Jarvis Sonnet, Tony Fable, Friday Gemini). Máy chưa có Fable thì ghi `model_co_san.tony: khong`, Tony lùi về Opus.
- [ ] Dum-E: cài skill ui-ux-pro-max vào `~\.claude\skills\` ở máy công ty (anh đã định cài), hoặc dạng plugin Claude Code (`ui-ux-pro-max@ui-ux-pro-max-skill`, như máy cá nhân của anh); lệnh `kiem` nhận cả hai. `prototype.duong`: `html` cho OneID; `tat` cho Simplus (Simplus có quy tắc không dựng prototype HTML). `prototype.design_system`: link Figma hoặc token của dự án nếu có. `prototype.figma_cho_phep` để `false` cho tới khi anh muốn trả tiền Figma AI Agent.
- [ ] Pepper Potts: `pepper.bo` ghi BO theo vai (OneID: giám đốc sản phẩm khối, giám đốc công nghệ khối); `so_sach.nguon_bien_ban` trỏ nơi để biên bản (Notion Notes hoặc thư mục Drive).
- [ ] Friday (máy cá nhân): tạo một hồ sơ riêng, ví dụ `ca-nhan.yaml`, chỉ bật `friday` (và `tony` nếu máy này sửa kit), `co_prism: false`, `thu_muc.phase0` trỏ thư mục Lab. `friday.tu_cam`: tên dự án, tên khách, tên app nội bộ để script chặn nếu lọt vào bản tin. `friday.goi_y_dung_cho`: nhãn anh muốn Friday dùng thay tên dự án.
- [ ] Tony: `thu_muc.tony` để trống nếu Tony làm ngay trong bản clone đang chạy lệnh cài.
- [ ] Jarvis: chỉ bật khi đã có từ 3 bot khác (lệnh `kiem` cảnh báo nếu chưa đủ).

### 17. Kiểm và cài lại

Chạy lại bước 3 và bước 4. Lệnh cài thêm:

| Việc | Ghi ở đâu |
|---|---|
| CLAUDE.md, `TRANG-THAI.md`, `.claude\settings.json` của Dum-E, Pepper Potts, Jarvis; thư mục `prototype\`, `tong-hop\`, `hop\`, `viec\` | `<du_an>-dum-e-prototype-builder`, `<du_an>-pepper-potts`, `<du_an>-jarvis` cạnh thư mục Phase 0 |
| CLAUDE.md, **AGENTS.md** (cùng nội dung, vì agent Gemini không đọc CLAUDE.md), **GEMINI.md** (từ bản 1.4 chỉ một đoạn trỏ về AGENTS.md, để agent nạp cả hai không bị nạp đôi), `TRANG-THAI.md`; thư mục `ban-tin\`, `ban-tin-tuan\`, `research\`, `moodboard\`. Không tạo `.claude\settings.json` trừ khi `friday.agent: claude` | `<du_an>-friday` |
| Skill của Friday chép thêm vào `~\.agents\skills\` (nơi agent Gemini tìm skill) | `~\.agents\skills\` |
| `CLAUDE.local.md` và `.claude\settings.local.json` của Tony, đã thêm vào `.gitignore` và `.git\info\exclude` | Gốc repo lõi (hoặc `thu_muc.tony`) |
| 13 skill mới và `vision-giao-prototype`; bản mới của `ban-giao-bot` (5 loại phiếu mới) | `~\.claude\skills\` |

### 18. Orca

1. Thêm thư mục từng bot vào Orca, mở một phiên, đặt tên pane đúng **Dum-E · Prototype builder**, **Pepper Potts**, **Jarvis**, **Friday**, **Tony**.
2. Dum-E cần trình duyệt để tự kiểm: dùng trình duyệt trong Orca (Design Mode), hoặc cài Playwright cho Python trên máy.
3. Friday: trong **Settings → Orchestration**, mục Agent coverage, bấm **Install for Antigravity** để agent Antigravity cũng có skill orchestration. Mở phiên bằng **Antigravity CLI (`agy`)**, không phải Claude Code. Gemini CLI đã được Google thay bằng Antigravity CLI từ 18/06/2026, nên `friday.agent` mặc định là `agy`; máy còn Gemini CLI cũ thì ghi `gemini`.
4. Automation report tuần của Friday (tạo ở trạng thái tắt, bật sau 2 tuần chạy tay ổn):
   ```powershell
   orca automations create --name "Friday report tuần" --trigger "0 15 * * 5" --prompt "Làm report tuần theo skill friday-ban-tin-tuan, báo đường dẫn file" --workspace <thư mục Friday> --disabled
   ```
   Cờ chọn agent cho automation (để chạy `agy` thay vì Claude) kiểm bằng `orca skills get orca-cli`; em chưa xác minh tên cờ.

### 19. Friday và Gemini: ba điểm cần anh thử ở máy cá nhân

| Điểm | Em kiểm được gì (03/12/2026) | Anh thử thế nào |
|---|---|---|
| Quota gói Google của anh có dùng qua CLI không | Tài liệu Gemini CLI ghi đăng nhập bằng tài khoản Google cá nhân có gói Google AI Pro (1.500 yêu cầu mỗi ngày) hoặc AI Ultra (2.000) được tính theo gói; gói AI Plus và gói Workspace AI không áp. Nhưng tài liệu đó là của Gemini CLI, nay đã được thay bằng Antigravity CLI, và diễn đàn của Google có phản ánh quota gói AI Pro trên Antigravity CLI rất thấp. Chưa có nguồn chính thức cho quota của Antigravity CLI | Mở `agy` trong thư mục Friday, đăng nhập Google, nói "quét tin". Chạy được đủ một lượt và report tuần thì quota đủ; báo hết quota thì đổi `friday.agent: claude` (dự phòng Sonnet) |
| Skill của kit nạp được cho Gemini không | Gemini CLI theo chuẩn Agent Skills (thư mục có SKILL.md) và tìm skill ở `~/.agents/skills/`, đọc ngữ cảnh từ GEMINI.md (đổi được bằng `context.fileName`), không đọc CLAUDE.md. Lệnh cài đã ghi AGENTS.md, GEMINI.md và chép skill vào `~/.agents/skills/`. Antigravity có trang tài liệu skill riêng nhưng em chưa kiểm đường dẫn nó tìm | Trong phiên `agy`, hỏi "liệt kê skill em có" và "đọc hồ sơ dự án, tóm tắt vai của em". Thiếu skill Friday thì chép thư mục skill vào nơi Antigravity tìm và báo em sửa lệnh cài. Friday đọc file ngoài thư mục của nó (luật chung trong repo lõi) có thể bị hỏi quyền |
| Bot Claude và bot Gemini giao việc cho nhau được không | Orca cho chọn agent riêng cho từng worker (Claude, Codex, Antigravity...), và trang Settings → Orchestration có nút cài skill orchestration cho Antigravity (anh thấy 03/12/2026), nhưng tài liệu ghi chỉ agent có tín hiệu hoàn thành đã kiểm mới đánh thức lượt sau. Chưa thấy nguồn nói worker Antigravity trả kết quả về coordinator Claude | Vì vậy kit không dựa vào điều này: Friday nhận và trả bằng file phiếu. Thử: Vision gửi một phiếu `research`, Friday trả. Hai bot khác máy thì anh chép file (file chỉ có nguồn công khai) |

### 20. Chạy thử đợt 4

1. Hỏi từng bot: "Đọc hồ sơ dự án và tóm tắt vai của em, các cổng của anh."
2. Pepper Potts: đưa một biên bản họp BO cũ, nói "tổng hợp". Kiểm lời BO nguyên văn có nguồn, `kiem_tong_hop.py` không LỖI, phiếu `tong-hop` tới Vision.
3. Vision: với một Epic cần prototype, nói "dựng prototype". Kiểm hợp đồng qua `kiem_hop_dong.py`, Dum-E trả HTML qua `kiem_html.py` và báo cáo dựng có ảnh từng trạng thái, Vision ghi biên bản nghiệm thu.
4. Friday (máy cá nhân): "quét tin", rồi "bản tin tuần". Kiểm mỗi mục có link, `kiem_ban_tin.py` không LỖI, chạy lại không ra mục trùng.
5. Tony: "soát đội bot", rồi "rà bài học" sau khi các bot có vài dòng LESSONS.
6. Jarvis (khi đã bật): giao một việc hai bước, ví dụ "tổng hợp biên bản họp hôm qua rồi ghi sổ". Kiểm `KE-HOACH.md`, phiếu `dieu-phoi`, anh chỉ được gọi ở cổng.

Cổng qua đợt 4 (em đề xuất, theo cách đo của các đợt trước): Vision bắt đầu bước Vấn đề từ bản của Pepper mà không phải hỏi lại điều đã có; prototype qua nghiệm thu trong tối đa 3 vòng; report tuần ra đúng thứ Sáu 2 tuần liền; anh không phải chép đường dẫn giữa các bot trên máy công ty.

## Sổ tuần đội bot (bản 1.1)

Đo bot có khá lên sau thời gian anh làm việc thật (phương án anh chọn 03/12/2026). Mọi bot ghi một dòng sổ sự kiện mỗi lần anh duyệt, sửa hay chen vào (luật chung 15); Karen gom thành file tuần; anh mang file về rà cùng Tony.

### 21. Cập nhật và chạy

1. Kéo bản mới: `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that`. Hồ sơ không đổi. Mở chat mới cho mọi bot để nạp luật 15.
2. Sổ nằm ở `<thư mục bài học>/su-kien.jsonl`, file tuần ở `<thư mục bài học>/so-tuan/`. Thư mục bài học là `thu_muc.bai_hoc` của hồ sơ (trống thì `<cha của Phase 0>/<du_an>-bai-hoc`), ngoài repo lõi.
3. Khi bot trình mà anh không duyệt ngay, anh có thể gõ một nhãn ngắn ở cuối câu trả lời: `sai-nguon`, `thieu-buoc`, `sai-pham-vi`, `sai-giong`, `giao-nham`, `loi-cong-cu`. Không gõ thì bot tự đề xuất nhãn, anh sửa nếu sai.
4. Lần đầu, nhắn Karen "sổ tuần đội bot" để có file đầu tiên. Ổn thì tạo automation 11:30 thứ Sáu (cùng nhịp kiểm treo của Jarvis) bằng một lệnh, kit 1.16:
   ```
   python3 kit/orca_bot.py --ho-so <hồ sơ> --tao-automation --that
   ```
   Lệnh chỉ tạo cái còn thiếu, đọc lại để chắc tên đúng. `cai_dat.py kiem` báo khi một trong hai đang tắt hay không có.
5. Anh đọc file tuần, ghi nhận xét ở mục "Ghi chú của anh", soát lại không còn dữ liệu thật, rồi gửi về thread rà soát. Tony đọc file bằng `gom_bai_hoc.py --so-tuan <file>` và đề xuất lô sửa.

Cách đọc file tuần: tỉ lệ duyệt ngay tăng và số can thiệp giảm qua các tuần là bot đang khá lên. Một nhãn lặp ở cùng bot hai tuần liền là chỗ cần sửa skill. Mục 4 có dòng là luật đã có mà chưa ăn: nâng lên script kiểm.

## Retro lần 1 (bản 1.3)

Các thay đổi từ retro 07/12/2026. Danh sách đủ ở mục 1.3 của `CHANGELOG.md`.

### 22. Cập nhật

1. Sửa hồ sơ dự án:
   - `model.jarvis: opus` (anh chốt Jarvis lên Opus). Jarvis là Orca Bot nên đổi thêm ô Model trong mục Bots → Jarvis → Settings.
   - Khối `quyen_jarvis` (xem hồ sơ mẫu): `push` là danh sách repo Jarvis được push thay anh, `duyet_thay` là danh sách cổng Jarvis được duyệt thay, `tu_chon_viec_tiep` cho phép Jarvis tự mở việc kế tiếp trong kế hoạch. Để trống là Jarvis không có quyền nào trong số đó.
   - Máy công ty, khi PO nói test case là việc của QC: `story.tc_nhap: false`.
2. `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that`. Lệnh cài ghi thêm danh bạ đội `DOI-BOT.md` vào thư mục bàn giao và thư mục `cong-cu/` cho mỗi bot.
3. Mở phiên mới cho cả đội bằng lệnh ở mục 23.

### 23. Mở phiên mới cho cả đội bằng một lệnh

```bash
python3 kit/mo_phien.py --ho-so <hồ sơ>                                    # xem lệnh sẽ chạy
python3 kit/mo_phien.py --ho-so <hồ sơ> --that                             # mở mọi bot trong Projects
python3 kit/mo_phien.py --ho-so <hồ sơ> --bot vision,happy_hogan --viec "PRD-H" --that
```

Mỗi bot mở đúng thư mục, đúng model trong hồ sơ, pane đặt tên `<Bot> · <việc>`. Bot chào một dòng: model đang chạy, bản kit, việc đang mở; model sai thì hook đầu phiên nhắc gõ `/model <model đúng>`. Bot PRISM (Vision mở worker theo phiếu), bot ở mục Bots và Friday chạy Gemini không mở bằng lệnh này. Phiên cũ không tự đóng: đóng tab cũ khi phiên mới đã chào.

Lần đầu một bot mở trong thư mục mới, Claude Code có thể hỏi cho phép nạp CLAUDE.md nằm ngoài thư mục (import từ kit): chọn cho phép một lần.

### 24. Retro lần sau

Nhắn Tony "retro". Tony mở bằng thẻ điểm so với kỳ trước (`bots/tony/skills/tony-ra-bai-hoc/scripts/the_diem.py`, mốc là ngày retro 07/12/2026), rồi danh sách topic để anh chốt một lô.

## Tối ưu ngữ cảnh (bản 1.4)

Anh chốt 08/12/2026 (đánh giá context window, đề xuất P1, P2, P3, P5, P7, P8). Danh sách đủ ở mục 1.4 của `CHANGELOG.md`.

### 25. Cập nhật

1. `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` cho **mọi hồ sơ dự án trên máy** (skill kit ở `~/.claude/skills` bị gỡ, nên dự án nào chưa cài lại sẽ thiếu skill tới khi chạy lệnh này). Có Orca Bot thì lệnh tự chạy `orca_bot.py` để chép skill vào nhà bot.
2. Mở phiên mới cho cả đội (mục 23) và chat mới cho Orca Bot. Bot chào kèm bước đầu tiên theo khối Nối phiên; `TRANG-THAI.md` cũ chưa có khối này thì bot tự thêm ở cổng đầu tiên.
3. Sửa hồ sơ dự án xong thì chạy lại lệnh cài: bot đọc bản cắt, không đọc hồ sơ gốc. Quên thì hook đầu phiên nhắc.
4. Jarvis tự mở phiên mới cho bot (skill `jarvis-mo-phien`): khi đổi PRD, đổi đợt họp, bot xin phiên mới hay kit lên bản. Pane cũ được đổi tên thành `<tên> (cũ)`; anh đóng khi tiện. Không muốn thì ghi `quyen_jarvis.mo_phien: false`. Lần đầu Jarvis chạy `python3` có thể bị hỏi quyền: cho phép lệnh `mo_phien.py`.

### 26. Đo phần nạp đầu phiên

```bash
python3 kit/do_ngu_canh.py --ho-so <hồ sơ>               # bảng mọi bot
python3 kit/do_ngu_canh.py --ho-so <hồ sơ> --chi-tiet    # thêm từng file, lớn trước
```

Lệnh đếm CLAUDE.md Claude Code tự nạp (cả thư mục cha, ví dụ CLAUDE.md của Lab), file bot đọc đầu phiên và mô tả skill bot thấy, đổi ra token ước lượng. Bot vượt `ngan_sach_nap` (mặc định 40000 token) thì dọn lịch sử trước bằng `kit/gon_trang_thai.py`, chưa đủ thì gửi kết quả cho Tony (bot). Không rút luật hay vai cho vừa số; muốn bớt câu nào thì anh duyệt đúng câu đó. Số chính xác: gõ `/context` trong phiên của bot.

## Gỡ cài

Xoá `<thư mục Phase 0>\CLAUDE.md`, `CLAUDE.md` trong thư mục Foreign Minister, Karen, Happy Hogan, Dum-E, Pepper Potts, Jarvis, Friday (cùng `AGENTS.md`, `GEMINI.md`), `CLAUDE.local.md` và `.claude\settings.local.json` ở gốc repo lõi (Tony), các skill trong `~\.agents\skills\` có file `.tony-agents`, các `.claude\settings.json` lệnh cài tạo để chọn model (thư mục Phase 0 và thư mục từng bot), `<repo PRISM>\CLAUDE.local.md` và `<repo PRISM>\.claude\settings.local.json` (cùng các dòng tương ứng trong `.git\info\exclude`), `~\.claude\tony-agents\`, các thư mục skill trong `~\.claude\skills\` và `<thư mục bot>\.claude\skills\` (cả nhà Orca Bot) có file `.tony-agents`.
