# Cập nhật kit trên các máy

Anh có ý tưởng mới cho đội bot: sửa vào repo lõi qua PR, rồi mỗi máy chạy **một lệnh** là các bot dùng bản mới.

## Vòng đời một thay đổi

```
Ý tưởng hoặc bài học
  → Tony (bot) sửa trên nhánh, tăng VERSION, ghi CHANGELOG.md, test xanh, commit cục bộ
  → anh push, mở PR, merge
  → mỗi máy: kit/cap_nhat.py --that
  → mở chat mới cho các bot
```

- Chỉ Tony (bot) sửa repo lõi, và sửa trên máy anh dùng để phát triển kit. Repo lõi ở máy chạy dự án **chỉ kéo về** (luật chung 13).
- Bài học bot gặp ở máy dự án ghi vào thư mục bài học của dự án (hồ sơ `thu_muc.bai_hoc`, ngoài repo). Tony gom bằng `gom_bai_hoc.py --bai-hoc <thư mục>`.
- Số phiên bản `X.Y`: tăng Y khi hồ sơ không phải đổi; tăng X khi hồ sơ phải đổi, kèm bước migrate. Quy ước đầy đủ ở đầu [CHANGELOG.md](CHANGELOG.md).

## Cập nhật một máy

Trong thư mục repo lõi (macOS dùng `python3`, Windows dùng `python`):

```bash
# xem trước: bản đang cài, bản mới, CHANGELOG, file đổi; chưa ghi gì
python3 kit/cap_nhat.py --ho-so ../local/ho-so/oneid-lab.yaml

# cập nhật thật
python3 kit/cap_nhat.py --ho-so ../local/ho-so/oneid-lab.yaml --that
```

Máy có nhiều dự án thì lặp `--ho-so` cho từng hồ sơ trong cùng một lệnh.

Lệnh làm theo thứ tự và dừng ở bước lỗi:

| Bước | Việc | Dừng khi |
|---|---|---|
| 1 | Kiểm repo đang ở `main`, không có file đã theo dõi bị sửa | Có file bị sửa cục bộ: lệnh in tên file, anh `git restore` hoặc chuyển bản sửa cho Tony |
| 2 | `git fetch`, so bản đang cài với `origin/main` | Repo có commit không nằm trên `origin/main` |
| 3 | In mục CHANGELOG từ bản đang cài và nhóm file đổi | |
| 4 | `git merge --ff-only` | Không kéo thẳng được |
| 5 | Với từng hồ sơ, bằng mã vừa kéo về: migrate hồ sơ (sao lưu `_cu/` cạnh hồ sơ), `kiem`, `cai --that`, `orca_bot.py --that` nếu hồ sơ có `orca_bot` | `kiem` có LỖI: hồ sơ đó dừng, hồ sơ khác vẫn chạy |
| 6 | Báo bot cần mở chat mới, việc anh làm tay theo CHANGELOG | |

Lệnh cài vẫn giữ các bảo vệ cũ: không ghi đè CLAUDE.md không do kit sinh (ghi bản `.tony-agents-moi` cạnh nó), không đụng `TRANG-THAI.md`, không đụng skill không do kit cài.

**Phiên đang mở không nhận bản mới.** Sau khi cập nhật, mở chat mới ở từng bot lệnh liệt kê (Orca Bot: bấm New chat).

## Bot tự nhắc khi có bản mới

Lệnh cài ghi dấu đã cài ở `~/.claude/tony-agents/<du_an>/da-cai.json` và thêm một hook `SessionStart` vào `~/.claude/settings.json` (sao lưu một lần ở `settings.json.truoc-tony-agents`, giữ nguyên mọi cài đặt khác).

Mỗi lần mở phiên Claude Code trong thư mục một bot đã cài, hook so bản đã cài với `VERSION` trong repo. Lệch thì bot nhắc anh ngay câu đầu, kèm lệnh cần chạy (luật chung 14). Repo đã fetch mà `origin/main` có commit mới chưa kéo thì bot cũng nhắc. Phiên ngoài thư mục bot thì hook im lặng. Hook không gọi mạng.

- Friday chạy Antigravity không có hook này: nhắc qua lệnh `cap_nhat.py` là đủ.
- Không muốn hook: ghi `nhac_ban_moi: false` trong hồ sơ, rồi xoá khối có `phien_ban.py nhac` trong `~/.claude/settings.json`.

## Lần đầu chuyển sang cách này (bản 1.0)

Trên máy đã cài trước bản 1.0 (máy cá nhân, Lab OneID):

1. `git -C <repo lõi> switch main && git -C <repo lõi> pull --ff-only` (lần cuối kéo tay).
2. `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that`. Hồ sơ được nâng lên bản 1 (thêm dòng `phien_ban_ho_so: 1`, bản cũ ở `_cu/`).
3. Mở chat mới cho các bot.

Từ lần sau chỉ còn bước 2 và 3.

## Máy không vào được GitHub cá nhân

Nếu máy công ty không được phép kéo repo GitHub cá nhân: chép repo lõi sang bằng cách được phép (ví dụ file zip của nhánh `main`), giải nén đè lên thư mục repo lõi cũ, rồi chạy:

```powershell
python kit\cap_nhat.py --ho-so <hồ sơ> --khong-keo --that
```

`--khong-keo` bỏ qua fetch và merge, chỉ migrate, kiểm, cài lại theo repo đang có.

## Tuỳ chọn khác

| Tuỳ chọn | Dùng khi |
|---|---|
| `--den <tag hoặc commit>` | Muốn cập nhật tới một bản cụ thể thay vì `origin/main` |
| `--cai-lai` | Bản đã cài trùng repo nhưng anh muốn chạy lại lệnh cài |
| `python3 kit/phien_ban.py` | Xem phiên bản kit và commit trên máy |
| `python3 kit/migrate_ho_so.py --ho-so <hồ sơ>` | Chỉ nâng hồ sơ, không cài |
