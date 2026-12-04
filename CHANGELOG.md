# Nhật ký thay đổi của kit

Mỗi lần đổi hành vi bot (CLAUDE.md, SOUL.md, skill, script, luật, lệnh cài) thì tăng `VERSION` và thêm một mục ở đầu file này, trong cùng PR. Đổi tài liệu thuần (README, CAI-DAT) không cần tăng.

Quy ước số `X.Y`:

- **Tăng Y** khi thay đổi không đụng hồ sơ dự án, hoặc chỉ thêm trường mới có mặc định. Máy chạy `cap-nhat` là xong.
- **Tăng X** khi hồ sơ phải đổi theo: đổi tên, bỏ, đổi nghĩa một trường. Phải kèm một bước migrate trong `kit/migrate_ho_so.py` (tăng `PHIEN_BAN_HO_SO`) và test.

Mỗi mục có ba dòng cố định để lệnh `cap-nhat` in cho anh:

- **Hồ sơ:** không đổi / thêm trường ... / migrate lên bản N.
- **Mở chat mới:** những bot cần mở chat mới để nạp bản mới (mặc định: mọi bot có CLAUDE.md hay skill đổi).
- **Anh làm tay:** việc lệnh không tự làm được, hoặc "không".

## 1.2 — 04/12/2026

Foreign Minister chỉ đọc comment tag anh (đề xuất từ buổi cài máy công ty 04/12/2026).

- Hồ sơ thêm `jira.chi_doc_khi_tag` (mặc định `false`), `jira.ten_tag` (trống = `jira.ten_po`) và `jira.gom_bot_dor_khi_tag` (mặc định `true`).
- `loc_comment.py`: khi bật, chỉ giữ comment mention một tên trong `ten_tag` (chữ `@<tên>` hoặc trường `mention`), hoặc reply (trường `tra_loi_cho`, nhiều tầng) trong thread của comment tag anh hay của comment của anh. Comment bot DoR vẫn gom khi `gom_bot_dor_khi_tag: true`. Cờ `--chi-khi-tag` để chạy thử. `@<tên>` so khớp trọn tên (`@hai` không còn khớp `@hailey`).
- Thẻ trả lời có nhãn `trả lời được, có nguồn` / `cần anh chốt` / `chỉ báo tin`; script gợi ý, `fm-soan-tra-loi` chốt sau khi tra nguồn. Vẫn duyệt từng comment trước khi đăng (luật chung 8), nhãn không đăng lên Jira.
- `cai_dat.py kiem` cảnh báo khi bật chế độ tag mà `ten_tag` và `ten_po` đều trống.

- **Hồ sơ:** thêm trường `jira.chi_doc_khi_tag`, `jira.ten_tag`, `jira.gom_bot_dor_khi_tag`, đều có mặc định; không migrate.
- **Mở chat mới:** Foreign Minister.
- **Anh làm tay:** muốn bật thì thêm `chi_doc_khi_tag: true` (và `ten_tag` nếu cần) vào khối `jira` của hồ sơ dự án.

## 1.1 — 03/12/2026

Sổ tuần đội bot và vòng học khép kín (phương án C anh chọn 03/12/2026).

- Luật chung 15: mỗi lần anh duyệt, sửa hay chen vào, bot ghi một dòng sổ sự kiện kèm câu của anh và một nhãn lý do. Script `skills/ban-giao-bot/scripts/ghi_su_kien.py`, hướng dẫn `skills/ban-giao-bot/so-su-kien.md`.
- Ba chỉ số đo vào cùng sổ: Vision ghi số vòng validate mỗi PRD, Happy Hogan ghi điểm vòng 1, Foreign Minister ghi số câu hỏi lại mỗi story.
- Karen có skill mới `karen-so-tuan` (script `so_tuan.py`): file tuần gồm tỉ lệ duyệt ngay theo bot, can thiệp theo nhãn, chỉ số đo, luật đã có mà còn lặp, can thiệp chưa thành bài học.
- `LESSONS.md` thêm cột Mã (`BH-xxx`). Nạp sẵn 10 bài học: 5 vướng khi cài kit, 1 của Jarvis (tìm bot ở Projects), 4 lỗi lặp của brief rút từ vòng trung chuyển của 3 PRD cũ.
- Tony: `gom_bai_hoc.py --so-tuan` đọc file tuần; `tony-ra-bai-hoc` cấp mã bài học và có bước rà sổ tuần cùng anh.
- `vision-kiem-brief` ghi bài học vào thư mục bài học của dự án, không sửa `LESSONS.md` trong repo nữa (khớp luật chung 13).

- **Hồ sơ:** không đổi.
- **Mở chat mới:** mọi bot (luật chung đổi).
- **Anh làm tay:** tạo automation Karen sổ tuần đội bot ở trạng thái tắt nếu muốn (CAI-DAT.md mục 21).

## 1.0 — 03/12/2026

Mốc đầu tiên đánh số. Gồm toàn bộ bốn đợt bot đã merge tới PR #9.

- Thêm `VERSION`, `CHANGELOG.md`, lệnh `kit/cap_nhat.py` (kéo bản mới, migrate hồ sơ, kiểm, cài lại, ghi SOUL.md, báo bot cần mở chat mới).
- Hồ sơ có trường `phien_ban_ho_so`; `kit/migrate_ho_so.py` nâng hồ sơ cũ, có sao lưu.
- Lệnh cài ghi dấu đã cài `~/.claude/tony-agents/<du_an>/da-cai.json` và thêm một hook đầu phiên vào `~/.claude/settings.json`: bot tự nhắc khi bản đã cài cũ hơn repo.
- Bài học ở máy chạy dự án ghi vào `thu_muc.bai_hoc` (ngoài repo lõi). Repo lõi ở máy dự án chỉ kéo về, không sửa. Tony gom bằng `gom_bai_hoc.py --bai-hoc`.
- Lệnh cài thôi báo thừa về model khi `.claude/settings.json` đã ghi đúng model.

- **Hồ sơ:** migrate lên bản 1 (thêm dòng `phien_ban_ho_so: 1`). Trường mới không bắt buộc: `thu_muc.bai_hoc`, `nhac_ban_moi`.
- **Mở chat mới:** mọi bot.
- **Anh làm tay:** lần đầu chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` thay cho `cai_dat.py cai` (xem CAP-NHAT.md).
