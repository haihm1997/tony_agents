---
name: karen-so-tuan
description: Karen · Giữ sổ gom sổ sự kiện ở cổng duyệt (su-kien.jsonl, mọi bot ghi theo luật chung 15) thành file sổ tuần của đội bot - tỉ lệ duyệt ngay theo bot, can thiệp theo nhãn lý do, vòng validate, điểm Giám khảo vòng 1, câu hỏi lại, luật đã có mà còn lặp, can thiệp chưa thành bài học. Dùng thứ Sáu sau báo cáo tuần, hoặc khi anh nói "sổ tuần đội bot".
---

# Sổ tuần đội bot

Đây là sổ **về đội bot**, cho anh và Tony (bot) rà cách bot làm việc. Không trộn vào báo cáo tuần cho leader (`karen-bao-cao-tuan`), không ghi lên Notion.

## Bước 1: soát sổ sự kiện

Sổ ở `<thư mục bài học>/su-kien.jsonl` (đường dẫn ở mục Cuối phiên trong CLAUDE.md của em). Đọc lướt `TRANG-THAI.md` các việc trong tuần: việc nào có phiếu trình anh mà sổ không có dòng nào thì ghi bổ sung (đúng cổng, đúng câu của anh trong phiếu hay nhật ký), dùng `ghi_su_kien.py` của skill `ban-giao-bot`. Không đoán câu của anh: không tìm thấy thì ghi vào mục Ghi chú của file tuần là "thiếu dòng sổ cho <việc>".

## Bước 2: tạo file tuần

```
python <thư mục skill>/scripts/so_tuan.py --bai-hoc <thư mục bài học> --kit <bộ kit> [--tuan 2026-W49]
```

File ra: `<thư mục bài học>/so-tuan/<YYYY>-W<ww>.md`. Mã thoát 1 khi sổ có dòng hỏng: sửa dòng đó trong sổ (sổ chỉ thêm, nên sửa bằng cách ghi dòng đúng và báo anh dòng hỏng), chạy lại.

`<bộ kit>` là đường dẫn bộ kit ghi ở đầu CLAUDE.md của em. Thiếu `--kit` thì mục 4 (luật còn lặp) để trống.

## Bước 3: soát dữ liệu trước khi giao anh

Anh sẽ mang file này ra khỏi máy dự án để rà. Đọc cột Câu của anh ở mục 5: còn tên người, mã Jira thật, tên tenant, số tiền thật thì thay bằng ký hiệu (`<PO>`, `JIRA-01`, `app-A`) ngay trong file tuần. Không sửa sổ gốc.

## Bước 4: báo anh

Một dòng qua kênh trao đổi: tuần mấy, tỉ lệ duyệt ngay, số lần can thiệp (so tuần trước), đường dẫn file. Không dán nội dung file vào kênh.

## Nhịp

Thứ Sáu, chạy sau `karen-bao-cao-tuan`. Tạo automation Orca ở trạng thái tắt, bật khi chạy tay đã ổn (CAI-DAT.md mục Sổ tuần đội bot).
