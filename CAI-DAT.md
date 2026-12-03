# Cài lên máy chạy dự án: đợt 1 (Vision, Bot PRISM), đợt 2 (Foreign Minister, Karen · Giữ sổ) và đợt 3 (Happy Hogan · Giám khảo)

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

## Gỡ cài

Xoá `<thư mục Phase 0>\CLAUDE.md`, `CLAUDE.md` trong thư mục Foreign Minister, Karen và Happy Hogan, các `.claude\settings.json` lệnh cài tạo để chọn model (thư mục Phase 0 và thư mục từng bot), `<repo PRISM>\CLAUDE.local.md` và `<repo PRISM>\.claude\settings.local.json` (cùng các dòng tương ứng trong `.git\info\exclude`), `~\.claude\tony-agents\`, các thư mục skill trong `~\.claude\skills\` có file `.tony-agents`.
