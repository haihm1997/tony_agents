---
name: karen-so-tuan
description: Karen · Giữ sổ gom sổ sự kiện ở cổng duyệt (su-kien.jsonl, mọi bot ghi theo luật chung 15) thành file sổ tuần của đội bot - tỉ lệ duyệt ngay theo bot, can thiệp theo nhãn lý do, vòng validate, điểm Giám khảo vòng 1, câu hỏi lại, luật đã có mà còn lặp, can thiệp chưa thành bài học; xong thì dọn rác của phiên (don_rac.py). Dùng thứ Sáu sau báo cáo tuần, hoặc khi anh nói "sổ tuần đội bot".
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

## Bước 5: dọn rác của phiên (kit 1.14)

Sau khi file tuần đã ghi, chạy:

```
python3 <bộ kit>/kit/don_rac.py --ho-so <hồ sơ dự án> --that
```

Lệnh chuyển ảnh chụp, log kiểm và phiếu của các việc đã đóng quá 7 ngày (và đã có sổ tuần) vào `_thung-rac/<ngày>/` của thư mục bàn giao, prototype và `viec/` của Jarvis; luật chung 25. Anh chốt 16/12/2026: em tự dọn, không hỏi anh; anh tự xoá thùng rác bằng tay. Em không xoá hay chuyển file nào bằng tay.

Thêm vào tin báo ở bước 4 đúng một vế: "dọn <n> file, <MB>" (lấy từ dòng đầu lệnh in), và "thùng rác đang <MB>" khi lệnh in dòng Thùng rác. Không có gì để dọn thì không thêm. Lệnh in dòng "Im ... ngày mà chưa có dấu đóng" thì gửi danh sách đó cho Jarvis bằng một phiếu (việc nào cần đóng), không hỏi anh. Dọn nhầm thì `--khoi-phuc <ngày>` trả lại.

Rồi dọn file trạng thái của cả đội (kit 1.17, luật chung 11):

```
python3 <bộ kit>/kit/gon_trang_thai.py --ho-so <hồ sơ dự án> --that
```

Lệnh chuyển nguyên văn dòng của việc đã đóng sang `_cu/TRANG-THAI_<YYYY-MM>.md` của từng bot, giữ lại việc đóng trong 7 ngày gần nhất (Happy Hogan chuyển hết). Dòng "bỏ qua: file vừa được ghi" thì chạy lại một lần sau 5 phút.

## Nhịp

Thứ Sáu, chạy sau `karen-bao-cao-tuan`. Dọn rác (bước 5) đi cùng nhịp này, không có automation riêng. Tạo automation Orca ở trạng thái tắt, bật khi chạy tay đã ổn (CAI-DAT.md mục Sổ tuần đội bot).
