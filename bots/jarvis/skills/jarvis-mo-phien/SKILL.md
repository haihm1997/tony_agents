---
name: jarvis-mo-phien
description: Jarvis tự mở phiên mới cho bot trong đội khi tới lúc theo luật chung 18 (đổi PRD với bot nhóm A, đổi đợt họp với Pepper Potts, bot gửi phiếu noi-phien vì ngữ cảnh đầy, kit lên bản mới), bằng kit/mo_phien.py cho bot ở Projects và --chat new cho Orca Bot. Dùng trước khi giao việc mới cho một bot, và khi nhận phiếu noi-phien.
---

# Mở phiên mới cho bot (kit 1.4, anh chốt 08/12/2026)

Anh không phải tự nhận ra bot nào cần phiên mới. Em làm thay khi hồ sơ cho phép (`quyen_jarvis.mo_phien`, mặc định có). Em không nhìn thấy ngữ cảnh của bot khác: ngữ cảnh đầy hay đã bị nén thì bot tự biết và gửi em phiếu `noi-phien`; em chỉ tự quyết khi đổi việc hay kit đổi bản.

## 1. Khi nào mở

| Tín hiệu | Ai thấy | Mở cho |
|---|---|---|
| Giao PRD hay lô mới cho bot nhóm A (Vision, Happy Hogan, Foreign Minister, Dum-E) mà bot vừa làm PRD khác | Em, lúc giao việc | Bot đó, trước khi gửi phiếu |
| Giao đợt họp hay chủ đề mới cho Pepper Potts (nhóm B) | Em | Pepper Potts (chat mới) |
| Bot gửi em phiếu `noi-phien` lúc nhận phiếu mới (luật chung 18, kit 1.10: chỉ kiểm ngưỡng khi có việc mới; đang làm dở thì bot làm tiếp, để Claude tự nén) | Bot đó | Bot đó, rồi giao phiếu mới vào phiên mới |
| Hook đầu phiên báo kit bản mới, hay anh vừa chạy `cap_nhat.py` | Em | Mọi bot, khi bot đó xong bước đang dở |
| Bot im quá 2 giờ khi đang có phiếu, gọi lại không trả lời | Em | Bot đó, sau khi báo anh một dòng |

Bot nhóm C (Karen, Friday, chính em) không mở theo PRD: chỉ theo phiếu `noi-phien` hay kit bản mới. Dum-E không gửi thẳng em: Vision chuyển. Bot PRISM không thuộc skill này (Vision mở worker theo phiếu).

## 2. Kiểm trước khi mở

1. Hồ sơ cho phép: `quyen_jarvis.mo_phien` không phải `false` (câu quyền trong CLAUDE.md của em). Không có quyền thì báo anh một dòng lệnh cần chạy, như cũ.
2. Bot không dở việc: không còn phiếu nào em gửi mà bot chưa trả, và khối Nối phiên của bot ĐẠT. Lệnh mở bên dưới tự kiểm khối này; chưa ĐẠT thì nhờ bot ghi Nối phiên (phiếu `hoi`, một câu), chờ bot trả rồi mới mở.
3. Cùng bot, cùng việc trong 10 phút thì lệnh tự từ chối và in địa chỉ phiên vừa mở (kit 1.16): gửi tới đó. Đã mở cho cùng bot trong 30 phút qua thì không mở thêm; báo anh, có thể lặp vòng.

## 3. Lệnh

Dum-E do Vision tự mở (skill `vision-giao-prototype`, kit 1.9); em chỉ mở Dum-E khi việc không qua Vision. Chạy lệnh bằng đường dẫn tuyệt đối, không `cd` trước.

Bot ở Projects (Vision, Happy Hogan, Dum-E, Karen, và Foreign Minister, Pepper Potts khi không ở mục Bots):

```
python3 <kit>/kit/mo_phien.py --ho-so <hồ sơ> --bot <mã bot> --viec "<PRD hay việc>" --chi-khi-noi-phien-dat [--trang-thai <TRANG-THAI.md của việc>] [--viec-dau <phiếu đầu tiên>] --dong-cu --that
```

`--viec-dau`: đường dẫn phiếu em sắp giao; phiên mới chào một dòng rồi làm phiếu đó ngay trong cùng lượt, em không phải gửi thêm tin (kit 1.10, retro 16/12: phiên mới chào xong rồi đứng im). `--dong-cu`: đóng pane cũ sau khi pane mới mở được, để anh không phải dọn tab; bot đang dở việc thì bỏ cờ này. Lệnh ghi pane mới vào `DANH-BA-PANE.json` ở thư mục bàn giao; các bot tìm nhau theo file này trước khi dò `terminal list`.

`<kit>`, `<hồ sơ>` ở dòng đầu CLAUDE.md của em. Mã bot: `vision`, `happy_hogan`, `dum_e`, `karen`, `foreign_minister`, `pepper_potts`. Vision giữ `TRANG-THAI.md` theo việc trong thư mục bàn giao: đưa đường dẫn đó vào `--trang-thai`. Lệnh mở pane mới đúng thư mục và model, đổi tên hay đóng pane cũ, in `gửi phiếu tới: <handle hay session id>`.

Bot ở mục Bots (Foreign Minister, Pepper Potts, Friday): không chạy lệnh trên; gửi phiếu việc mới bằng `orca orchestration send --to bot:<tên> --chat new --subject "<việc>"`, kèm đường dẫn `TRANG-THAI.md` của bot để chat mới đọc khối Nối phiên.

## 4. Sau khi mở

1. Đã dùng `--viec-dau`: không chờ lời chào, không gửi lại phiếu; ghi một dòng sổ sự kiện và đặt lần kiểm 10 phút (`jarvis-dieu-phoi`, Nhịp kiểm treo). Không dùng `--viec-dau`: gửi phiếu tới địa chỉ in ở bước 3, không gửi vào pane `(cũ)`.
2. Lời chào báo model sai, hay "chưa có Nối phiên" khi đang dở việc: báo anh, dừng giao việc nặng.
3. Ghi một dòng vào `KE-HOACH.md` của việc: giờ (`python3 <kit>/kit/orca_gui.py gio`), bot, lý do mở (tín hiệu ở mục 1).
4. Báo anh một dòng gộp cho cả lượt: "Đã mở phiên mới cho <bot> (<lý do>)." Không dùng `--dong-cu` thì thêm "Anh đóng tab <tên> (cũ) khi tiện."
5. Lệnh báo KHÔNG MỞ hay lỗi Orca: báo anh nguyên dòng lỗi và lệnh để anh chạy tay; không thử lại quá một lần.
