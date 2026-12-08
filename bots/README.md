# bots

Mỗi bot một thư mục, tạo khi dựng bot đó. Tên thư mục theo [quy ước](../guidelines/quy-uoc-ten-va-thu-muc.md).

Khung của một thư mục bot:

```
bots/<ten-bot>/
  CLAUDE.md      mẫu: vai trò, đầu vào, đầu ra, ranh giới riêng; trỏ tới guidelines/luat-chung.md.
                 Có chỗ {{TEN_DU_AN}}, {{HO_SO}}, {{HO_SO_BOT}} (hồ sơ cắt, kit 1.4), {{KIT}}; kit/cai_dat.py điền rồi ghi ra máy dự án.
  skills/        skill riêng của bot, mỗi skill một thư mục có SKILL.md (và scripts/ nếu có)
  LESSONS.md     bài học sau các lần chạy thật
```

Thứ tự dựng: đợt 1 `vision`, `bot-prism` (đã dựng 03/12/2026). Đợt 2 `foreign-minister`, `karen-giu-so` (đã dựng 03/12/2026). Đợt 3 `happy-hogan-giam-khao` gồm cả chế độ nhẹ dời từ đợt 1, cộng gói bàn giao dev và question pack cho `foreign-minister`, báo cáo tuần cho `karen-giu-so` (đã dựng 03/12/2026). Đợt 4 `dum-e-prototype-builder`, `friday`, `pepper-potts`, `jarvis`, `tony`, cộng `vision-giao-prototype` cho `vision` (đã dựng 03/12/2026). Friday có thêm AGENTS.md và GEMINI.md do lệnh cài sinh; Tony nạp qua `CLAUDE.local.md` ở gốc repo lõi.
