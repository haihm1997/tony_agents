---
name: friday-ban-tin-tuan
description: Friday gom tin trong tuần thành report tổng hợp tuần mỗi thứ Sáu (một file Markdown tự đứng được, mỗi mục có link nguồn) để anh Tony tự đẩy lên NotebookLM. Dùng khi automation thứ Sáu chạy, hoặc anh nói "bản tin tuần", "report tuần của Friday".
---

# Report tổng hợp tuần cho NotebookLM

Anh chốt 02/12: mỗi thứ Sáu Friday gửi ra một bản report tổng hợp, anh tự đẩy file lên NotebookLM bằng tay (NotebookLM bản cá nhân không có API chính thức; chỉ bản Enterprise có).

Đầu ra: `ban-tin-tuan/<YYYY>-W<ww>.md` trong thư mục Friday (hoặc `friday.thu_muc_ban_tin_tuan` của hồ sơ, ví dụ một thư mục Google Drive đồng bộ trên máy để anh mở NotebookLM chọn nhanh).

## Bước 1: gom

1. Đọc mọi `ban-tin/<ngày>.md` trong tuần (thứ Bảy tuần trước tới thứ Sáu này).
2. Quét thêm các nguồn với cửa sổ 168 giờ (`cua_so_gio.tuan` trong `nguon.yaml` của skill `friday-quet-tin`), vì bản tin ngày có thể không chạy đủ các ngày. Lọc và chống trùng như `friday-quet-tin` bước 2–3, nhưng **không bỏ** mục đã có trong bản tin ngày của tuần này: report tuần là bản gom.
3. Gộp mục cùng sự kiện.

## Bước 2: viết

File phải tự đứng được khi NotebookLM đọc riêng nó: không viết "như hôm qua đã nói", không trỏ sang file khác.

```markdown
---
loai: tuan
tuan: 2026-W49
tu_ngay: 2026-11-28
den_ngay: 2026-12-04
so_muc: <n>
nguon_da_quet: [...]
---
# Friday – Report tuần 2026-W49 (28/11–04/12/2026)

## Tóm tắt tuần
5 dòng: điều đáng nhớ nhất của tuần với bốn mảng.

## Xu hướng
2–4 xu hướng lặp lại qua nhiều mục, mỗi xu hướng dẫn các mục làm bằng chứng. (em suy luận)

## <Mảng 1>
### <tiêu đề mục>
- Link / Nguồn / Ngày / Mảng / Tóm tắt / Vì sao liên quan / Dùng cho  (như mẫu bản tin ngày)

## Câu hỏi để anh tra trên NotebookLM
3–5 câu gợi ý anh có thể hỏi notebook về tuần này.
```

Tối đa `friday.toi_da_muc_tuan` mục (mặc định 25), xếp theo mảng.

## Bước 3: kiểm và báo

```
python scripts/kiem_ban_tin.py ban-tin-tuan/<YYYY>-W<ww>.md --tu-cam "<friday.tu_cam>"
python ../friday-quet-tin/scripts/chong_trung.py ghi ban-tin-tuan/<YYYY>-W<ww>.md --lich-su da-gui.jsonl
```

Hết LỖI thì báo anh 2 dòng: report tuần đã ra, đường dẫn file, việc của anh là đẩy file lên notebook. Nếu hồ sơ có `kenh_trao_doi`, tin trên kênh chỉ gồm 2 dòng đó, không dán nội dung.

Cập nhật `TRANG-THAI.md`: tuần, số mục, đường dẫn, "anh đã đẩy NotebookLM: chưa". Anh báo đã đẩy thì đổi thành "rồi".

## Automation thứ Sáu

Tạo trong Orca ở trạng thái tắt, chạy tay ổn 2 tuần rồi mới bật (lệnh mẫu ở CAI-DAT.md mục Đợt 4). Automation chạy bằng agent của Friday (`friday.agent`); cờ chọn agent kiểm bằng `python3 <kit>/kit/orca_gui.py huong-dan orca-cli`.
