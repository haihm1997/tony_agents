# bots

Mỗi bot một thư mục, tạo khi dựng bot đó. Tên thư mục theo [quy ước](../guidelines/quy-uoc-ten-va-thu-muc.md).

Khung của một thư mục bot:

```
bots/<ten-bot>/
  CLAUDE.md      mẫu: vai trò, đầu vào, đầu ra, ranh giới riêng; trỏ tới guidelines/luat-chung.md.
                 Có chỗ {{TEN_DU_AN}}, {{HO_SO}}, {{KIT}}; kit/cai_dat.py điền rồi ghi ra máy dự án.
  skills/        skill riêng của bot, mỗi skill một thư mục có SKILL.md (và scripts/ nếu có)
  LESSONS.md     bài học sau các lần chạy thật
```

Thứ tự dựng: đợt 1 `vision`, `bot-prism` (đã dựng 03/12/2026); bản nhẹ của `happy-hogan-giam-khao` dời sau lần chạy thử đầu. Đợt 2 `foreign-minister`, `karen-giu-so` (đã dựng 03/12/2026). Đợt 4 các bot còn lại.
