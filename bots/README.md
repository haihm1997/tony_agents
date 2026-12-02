# bots

Mỗi bot một thư mục, tạo khi dựng bot đó. Tên thư mục theo [quy ước](../guidelines/quy-uoc-ten-va-thu-muc.md).

Khung của một thư mục bot:

```
bots/<ten-bot>/
  CLAUDE.md      vai trò, đầu vào, đầu ra, ranh giới riêng; trỏ tới guidelines/luat-chung.md
  skills/        skill riêng của bot
  templates/     mẫu tài liệu bot dùng
  LESSONS.md     bài học sau các lần chạy thật
```

Thứ tự dựng: đợt 1 `vision`, `bot-prism`, bản nhẹ của `happy-hogan-giam-khao`. Đợt 2 `foreign-minister`, `karen-giu-so`. Đợt 4 các bot còn lại.
