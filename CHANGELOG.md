# Nhật ký thay đổi của kit

Mỗi lần đổi hành vi bot (CLAUDE.md, SOUL.md, skill, script, luật, lệnh cài) thì tăng `VERSION` và thêm một mục ở đầu file này, trong cùng PR. Đổi tài liệu thuần (README, CAI-DAT) không cần tăng.

Quy ước số `X.Y`:

- **Tăng Y** khi thay đổi không đụng hồ sơ dự án, hoặc chỉ thêm trường mới có mặc định. Máy chạy `cap-nhat` là xong.
- **Tăng X** khi hồ sơ phải đổi theo: đổi tên, bỏ, đổi nghĩa một trường. Phải kèm một bước migrate trong `kit/migrate_ho_so.py` (tăng `PHIEN_BAN_HO_SO`) và test.

Mỗi mục có ba dòng cố định để lệnh `cap-nhat` in cho anh:

- **Hồ sơ:** không đổi / thêm trường ... / migrate lên bản N.
- **Mở chat mới:** những bot cần mở chat mới để nạp bản mới (mặc định: mọi bot có CLAUDE.md hay skill đổi).
- **Anh làm tay:** việc lệnh không tự làm được, hoặc "không".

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
