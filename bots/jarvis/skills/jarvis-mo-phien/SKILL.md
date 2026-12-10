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
| Bot gửi em phiếu `noi-phien` (ngữ cảnh quá ngưỡng, đã bị nén, có dấu hiệu quên) | Bot đó | Bot đó |
| Hook đầu phiên báo kit bản mới, hay anh vừa chạy `cap_nhat.py` | Em | Mọi bot, khi bot đó xong bước đang dở |
| Bot im quá 2 giờ khi đang có phiếu, gọi lại không trả lời | Em | Bot đó, sau khi báo anh một dòng |

Bot nhóm C (Karen, Friday, chính em) không mở theo PRD: chỉ theo phiếu `noi-phien` hay kit bản mới. Dum-E không gửi thẳng em: Vision chuyển. Bot PRISM không thuộc skill này (Vision mở worker theo phiếu).

## 2. Kiểm trước khi mở

1. Hồ sơ cho phép: `quyen_jarvis.mo_phien` không phải `false` (câu quyền trong CLAUDE.md của em). Không có quyền thì báo anh một dòng lệnh cần chạy, như cũ.
2. Bot không dở việc: không còn phiếu nào em gửi mà bot chưa trả, và khối Nối phiên của bot ĐẠT. Lệnh mở bên dưới tự kiểm khối này; chưa ĐẠT thì nhờ bot ghi Nối phiên (phiếu `hoi`, một câu), chờ bot trả rồi mới mở.
3. Đã mở phiên mới cho cùng bot trong 30 phút qua thì không mở thêm; báo anh, có thể lặp vòng.

## 3. Lệnh

Dum-E do Vision tự mở (skill `vision-giao-prototype`, kit 1.9); em chỉ mở Dum-E khi việc không qua Vision. Chạy lệnh bằng đường dẫn tuyệt đối, không `cd` trước.

Bot ở Projects (Vision, Happy Hogan, Dum-E, Karen, và Foreign Minister, Pepper Potts khi không ở mục Bots):

```
python3 <kit>/kit/mo_phien.py --ho-so <hồ sơ> --bot <mã bot> --viec "<PRD hay việc>" --chi-khi-noi-phien-dat [--trang-thai <TRANG-THAI.md của việc>] --that
```

`<kit>`, `<hồ sơ>` ở dòng đầu CLAUDE.md của em. Mã bot: `vision`, `happy_hogan`, `dum_e`, `karen`, `foreign_minister`, `pepper_potts`. Vision giữ `TRANG-THAI.md` theo việc trong thư mục bàn giao: đưa đường dẫn đó vào `--trang-thai`. Lệnh đổi tên pane cũ thành `<tên> (cũ)`, mở pane mới đúng thư mục và model, in `gửi phiếu tới: <handle hay session id>`.

Bot ở mục Bots (Foreign Minister, Pepper Potts, Friday): không chạy lệnh trên; gửi phiếu việc mới bằng `orca orchestration send --to bot:<tên> --chat new --subject "<việc>"`, kèm đường dẫn `TRANG-THAI.md` của bot để chat mới đọc khối Nối phiên.

## 4. Sau khi mở

1. Chờ lời chào một dòng của phiên mới (model, kit bản, bước đầu tiên theo Nối phiên). Model sai, hay bot nói "chưa có Nối phiên" khi đang dở việc: báo anh, không giao việc.
2. Gửi phiếu tới handle mới in ở bước 3; không gửi vào pane `(cũ)`.
3. Ghi một dòng vào `KE-HOACH.md` của việc: giờ (`python3 <kit>/kit/orca_gui.py gio`), bot, lý do mở (tín hiệu ở mục 1).
4. Báo anh một dòng gộp cho cả lượt: "Đã mở phiên mới cho <bot> (<lý do>). Anh đóng tab <tên> (cũ) khi tiện." Em không đóng phiên cũ.
5. Lệnh báo KHÔNG MỞ hay lỗi Orca: báo anh nguyên dòng lỗi và lệnh để anh chạy tay; không thử lại quá một lần.
