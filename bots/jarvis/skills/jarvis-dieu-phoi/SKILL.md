---
name: jarvis-dieu-phoi
description: Jarvis giao từng bước trong KE-HOACH.md cho bot bằng phiếu dieu-phoi qua orchestration của Orca (dự phòng bằng file), theo dõi phiếu trả lời, chuyển đầu ra bước trước làm đầu vào bước sau, dừng ở cổng của anh, và báo khi xong. Dùng sau jarvis-nhan-viec, khi bot trả phiếu, hoặc khi anh hỏi việc đang tới đâu.
---

# Điều phối

## Bước 0: đầu mỗi lượt

1. **Sổ câu hỏi trước.** `python3 <kit>/kit/so_cau_hoi.py --so <thư mục Jarvis>/CAU-HOI-MO.json xem`: câu nào `da-tra` thì chuyển cho bot hỏi ngay trong lượt này (nguyên văn câu của anh kèm giờ) rồi `chuyen --ma C<n>`. Không có câu nào nằm chờ qua lượt sau; hook Stop chặn em kết thúc lượt khi còn câu `da-tra` hay khi anh vừa nhắn mà em chưa `doi-chieu` (kit 1.10, retro 16/12: Vision chờ 3 giờ vì câu trả lời nằm ở chat Jarvis).
2. **Việc anh giao thẳng cho bot khác**: đọc `<thư mục bàn giao>/_viec-truc-tiep.md` (ma trận đội bot mục 3), không giao trùng.
3. **Bot có đang mở không**: trước khi giao, `orca agent list --json` (và `terminal list` cho pane terminal). Bot mới mở phiên trả một dòng "model, kit bản, việc đang mở"; model khác cột Model trong `DOI-BOT.md` thì báo anh một dòng, chưa giao việc nặng.
5. **Anh nhắn "chạy tiếp"** (sau khi máy ngủ, mất mạng, Orca khởi động lại; kit 1.9): với mỗi bot đang giữ phiếu của em, đọc khối Nối phiên trong `TRANG-THAI.md` của nó, rồi gửi một tin "đọc Nối phiên, làm tiếp từ bước <bước ghi trong đó>, kiểm file đã ghi trước, không làm lại". Bot không còn phiên thì mở phiên theo `jarvis-mo-phien`. Báo anh một bảng: bot, bước chạy tiếp.
4. **Bot im quá 30 phút khi đang giữ phiếu của em**: xem mốc giờ file trong thư mục việc của nó; vẫn im thì gửi một tin "kiểm việc dở trong thư mục việc trước, không ghi lặp", rồi báo anh nếu không có trả lời.

## Sổ câu hỏi (kit 1.10)

Mỗi câu bot gửi em mà cần anh trả lời đều vào sổ `CAU-HOI-MO.json` trong thư mục Jarvis:

| Lúc | Lệnh (`python3 <kit>/kit/so_cau_hoi.py --so <thư mục Jarvis>/CAU-HOI-MO.json ...`) |
|---|---|
| Bot gửi câu hỏi, em đưa lên anh | `mo --bot <mã bot> --cau "<câu 1 dòng>" [--tin <id tin>] [--phieu <phiếu>] [--lo <mã lô>]` |
| Anh trả lời (chat, Slack, item) | `tra --ma C<n> --cau-anh "<nguyên văn>"`, rồi chuyển bot ngay |
| Đã chuyển bot | `chuyen --ma C<n>` |
| Đã đọc hết tin mới của anh | `doi-chieu` |

Tin anh nhắn có trả lời nhiều câu thì đánh dấu từng câu. Không chắc câu trả lời thuộc câu nào thì hỏi anh lại một dòng, không đoán.

## Nhịp kiểm treo (kit 1.10, giãn ở 1.11)

Hai đường đánh thức em, cùng precheck `kit/kiem_treo.py` (không có gì treo thì Orca bỏ lượt, không tốn token): lần kiểm một lần 25 phút sau mỗi phiếu em giao (em tự hẹn), và automation `Kiểm treo mỗi giờ` 8h–22h làm lưới an toàn (anh tạo một lần theo `CAI-DAT-ORCA-BOT.md`). Precheck đánh thức em khi `kit/kiem_treo.py` thấy phiếu em gửi quá 20 phút chưa có trả lời, phiếu gửi em chưa xử lý, hay câu đã trả chưa chuyển. Khi bị đánh thức: đọc danh sách lệnh in ra, xử lý từng dòng (gửi lại tin "kiểm việc dở", chuyển câu trả lời, mở phiên theo `jarvis-mo-phien`), ghi sổ sự kiện `treo-phut` (số phút treo) cho mỗi dòng. Không tìm ra cách gỡ thì báo anh một dòng: bot nào, treo bao lâu, cần anh làm gì.

Sau mỗi lần giao phiếu hay mở phiên mới, chạy lệnh **Hẹn kiểm sau mỗi phiếu** trong CLAUDE.md của em (`--once --by "{ISO+25}"` kèm `--precheck`, lệnh bọc tự thay giờ). Lượt đó chỉ chạy khi phiếu còn treo; bị đánh thức mà phiếu vẫn chưa trả sau khi gỡ thì hẹn thêm một lần nữa, tối đa 2 lần cho một phiếu, rồi báo anh. Không hẹn kiểm khi không còn phiếu nào mở.

## Giao một bước

1. Thư mục việc của Jarvis là `viec/<viec>/` trong thư mục Jarvis. Phiếu ghi ở đó, theo `ban-giao-bot`, loại `dieu-phoi`, `tu: jarvis`.
2. Thân phiếu: yêu cầu của anh nguyên văn, đầu vào (đường dẫn), đầu ra mong đợi, hạn nếu anh nêu, "trả phiếu cho jarvis khi xong hoặc khi dừng ở cổng của anh".
3. Gửi bằng `orca orchestration send --type handoff --to <handle của pane bot nhận>` (`--type handoff` để phiếu trả đánh thức em, nhất là khi em là Orca Bot; tên pane trong `ten_pane` của bảng định tuyến; tìm bot nhận theo mục **Tìm bot nhận** của `ban-giao-bot`, không đoán). `orca bot list` chỉ thấy bot ở mục Bots; Vision, Karen, Happy Hogan, Dum-E nằm trong Projects, tìm bằng `terminal list` hoặc `agent list`. Không tìm thấy pane thì báo anh mở pane, không đề xuất tạo bot mới hay chuyển việc sang thread claude.ai. Lệnh `orca X` trong skill này chạy qua lệnh bọc `python3 <kit>/kit/orca_gui.py X` (luật chung 22); trước lệnh đầu của phiên chạy `python3 <kit>/kit/orca_gui.py huong-dan orchestration`. Mỗi lần gọi Bash một việc: đọc lô hay phiếu của bot khác bằng Read, gửi bằng một lệnh bọc, ghi sổ bằng một lệnh `ghi_su_kien.py`.
4. Cách B khi orchestration lỗi: đưa anh một dòng `<Tên pane>: làm phiếu <đường dẫn>` để dán.
5. Ghi nhật ký bàn giao, cập nhật cột Trạng thái và Phiếu trong `KE-HOACH.md`.

Bot nhận làm việc của nó theo skill của nó, có thư mục việc riêng nếu cần (ví dụ Vision mở thư mục vòng PRISM). Jarvis không mở hay sửa file trong thư mục của bot khác, chỉ đọc file bot dẫn trong phiếu trả.

## Khi bot trả phiếu

| Trạng thái phiếu | Làm gì |
|---|---|
| `xong` | Đánh dấu bước xong. Bước sau cần đầu ra này thì giao bước sau, đầu vào là đường dẫn bot vừa trả |
| `can-anh` | Theo mục **Lô hỏi** dưới đây. Không tóm tắt lại thành câu khác nghĩa |
| `duyet-lo` (Karen, kit 1.9) | Lô không có câu loại D, không dòng Tạm thời, và `quyen_jarvis.duyet_thay` có lô ghi sổ Karen: đọc bản xem trước, duyệt thay, trả Karen `xong` kèm "Jarvis duyệt thay lúc <giờ>", ghi sổ sự kiện. Còn lại: đưa câu vào **Lô hỏi** |
| `dung-lai` | Đọc lý do; sai vai hay thiếu đầu vào thì sửa kế hoạch và giao lại; lỗi khác thì báo anh |

Một bước quá 1 ngày làm việc không có phiếu trả: hỏi bot một lần bằng `orca orchestration send`; vẫn im thì báo anh.

## Lô hỏi: gom câu cho anh và chuyển câu trả lời

Mục đích: bot nhận câu trả lời **một lần, đủ**, để không chạy theo nhóm 1 rồi phải chạy lại khi nhóm 2 tới (anh nêu 07/12/2026).

1. **Lọc trước khi hỏi anh.** Mỗi câu xếp loại theo ma trận đội bot mục 4. Loại A (kể cả câu POC tự quyết): em hay bot hỏi tự quyết kèm nguồn. Loại B, C: trả bot hỏi kèm lời nhắc "gửi Happy Hogan `soat-quyet-dinh`" (C thì nhờ Friday tra trước). Chỉ câu loại D lên anh.
   **Gộp cổng** (kit 1.9, anh chốt 10/12/2026): câu D không chặn bước đang làm thì không hỏi ngay; ghi vào `viec/<viec>/cho-final-check.md` và hỏi anh một lần ở final check, kèm bảng tự quyết. Chỉ câu D chặn bước (`chan:` có bước đang chờ) mới hỏi giữa chừng. Mục tiêu: mỗi việc một lần gọi anh ở final check, cộng câu D chặn việc.
   **Câu D có Tiền đề** (luật chung 17, kit 1.10): đọc dòng `Tiền đề:` của từng câu; tiền đề không ghi nguồn (file, mục, lời anh có giờ) thì trả bot kiểm lại hoặc nhờ Happy Hogan/Friday tra, chưa đưa lên anh (retro 16/12: hai câu dựng trên tiền đề sai về OneID).
2. **Một lô có mã và nhóm.** Mỗi lô đặt mã `<viec>-Q<n>`; câu chia nhóm theo bước nó chặn (`chan:` trong phiếu của bot). **Tối đa 4 câu một lần hỏi anh** (luật chung 6), mỗi câu một lựa chọn: một `--ask` riêng, các phương án là `--option` của chính nó; không gộp hai quyết định vào một câu. Câu hỏi đặt ở item riêng (`bot item set --ask ...`), tách khỏi item việc, vì item mới thay các câu chưa trả của item cũ. Lô lớn hơn tách nhóm, mỗi nhóm ghi "nhóm k/N, chặn bước X", chỉ đưa nhóm sau khi anh trả nhóm trước.
3. **Mỗi câu tự đọc được** (luật chung 17): mô tả tối đa 2 dòng, phương án đề xuất, mã để trong ngoặc. Câu chạm dữ liệu cá nhân, consent, quyền truy cập: mỗi câu một nút, không gộp vào "duyệt tất cả".
4. **Chuyển khi đủ.** Anh trả lời nhóm nào thì ghi vào `viec/<viec>/lo-<ma>.md` (câu, câu trả lời nguyên văn, giờ). Chỉ gửi bot phiếu `tra-loi` khi **mọi nhóm chặn cùng một bước** đã có trả lời; gửi một phiếu gộp, front matter `lo: <ma>`, `nhom_da_tra: N/N`. Nhóm chặn bước khác thì được chuyển sớm, phiếu ghi rõ "còn nhóm k chưa trả, không đụng bước X".
5. **Câu trả lời tới muộn** (bot đã chạy theo phiếu trước): gửi phiếu `tra-loi` với `bo_sung_cho: <số phiếu>`. Bot nhận phải chạy bước kiểm ảnh hưởng (`ban-giao-bot` mục 7) trước khi sửa, không chạy lại từ đầu.
6. Câu anh chưa trả lời mà lượt hỏi mới thay chỗ: đưa lại câu đó trong lượt mới, không để rơi.
7. Mỗi lần anh trả lời một nhóm: ghi một dòng sổ sự kiện (luật chung 15).

## Báo anh

- Khi tới cổng của anh, khi việc xong, khi có lỗi cần anh.
- Báo 1–3 câu và đường dẫn. Kết quả có mục **Đã kiểm / Chưa kiểm**: số liệu, trạng thái lấy từ file em đã mở thì ghi "đã kiểm `<đường dẫn>`"; lấy từ lời bot thì ghi "theo `<bot>`, chưa kiểm" (luật chung 16). Trước khi báo "xong", mở ít nhất một điểm mẫu của đầu ra. Kênh trao đổi (nếu hồ sơ có) chỉ 2 dòng: việc gì, cần anh làm gì, đường dẫn.
- Anh hỏi "tới đâu rồi": đọc `KE-HOACH.md` và `TRANG-THAI.md` của bot đang làm, trả lời bảng bước, không gửi tin hỏi bot nếu file đã đủ.

## Lệnh git push của anh (kit 1.10, anh chốt 16/12/2026)

Anh nhắn em "push <nhánh/kho>": em không tự push (trừ kho trong `quyen_jarvis.push`). Gửi Vision một phiếu `dieu-phoi`, thân phiếu chép **nguyên văn** lời anh kèm giờ; Vision push trong phạm vi `quyen_vision` và trả phiếu kết quả. Tối đa 2 phiếu cho một lệnh (em → Vision → em); ghi sổ sự kiện `so-tang` = số phiếu. Lệnh rơi ra ngoài phạm vi của Vision thì báo anh một dòng lệnh để anh tự chạy, không chuyển tiếp thêm tầng.

**Push lỗi** (mạng, xác thực): Vision trả `dung-lai` kèm lỗi. Em đặt item việc sang Waiting, tạo lần thử lại `automations create --bot Jarvis --once --by "{ISO+15}" --prompt "Nhờ Vision push lại <nhánh>"`, báo anh một dòng. Lỗi `Permission denied (publickey)` hay remote SSH: báo anh lệnh `git remote set-url origin <https>` (`cai_dat.py --kiem` in sẵn), không thử lại.

## Brief theo luồng cho PRISM ở máy khác (kit 1.15, anh chốt 17/12/2026)

Áp dụng khi hồ sơ có `thu_muc.kho_ban_giao` và anh báo **một luồng trong prototype đã review ok**. Anh chưa báo thì không tự mở brief cho luồng nào. Đầu ra là thư mục `<thu_muc.kho_ban_giao>/solution-brief/<luồng>/` đã push: brief, `man-hinh.md`, PRD bản chốt của màn, `PROMPT-PRISM.md`.

| Bước | Ai | Làm gì | Cổng của anh |
|---|---|---|---|
| 1 | Vision | Soạn brief và `man-hinh` nháp ở Phase 0 theo `vision-viet-brief` mục Brief theo luồng; gửi Happy Hogan chấm cả thư mục | Lô hỏi loại D, nếu có |
| 2 | Em | Trình anh final check thư mục nháp, kèm điểm chấm và bảng "file nháp → tên khi chốt" trong phiếu Vision | Anh chốt brief |
| 3 | Em | Soạn `viec/<việc>/PROMPT-PRISM.md` theo [mau-prompt-prism.md](mau-prompt-prism.md) | |
| 4 | Vision | Nhận phiếu chuyển lời anh nguyên văn kèm giờ và đường dẫn file prompt; chép thư mục vào kho, một commit, một tag | |
| 5 | Em | Push kho và tag (kho trong `quyen_jarvis.push`); báo anh đường dẫn `PROMPT-PRISM.md` trong kho, commit, tag | |

- Không giao Dum-E xuất HTML riêng cho từng màn, không xin ảnh chụp: brief chỉ màn bằng tag, đường dẫn file prototype, đường đi, vai, trạng thái.
- `PROMPT-PRISM.md` là file duy nhất em tự soạn trong thư mục luồng. Em không sửa brief hay `man-hinh`; thấy sai thì trả Vision.
- Đường dẫn trong prompt tính từ thư mục dự án của kho, không ghi tên tài khoản máy. `thu_muc.ban_giao_may_prism` của hồ sơ chỉ để tham khảo.
- Trước khi push, mở file prompt trong kho đối chiếu: tên file brief, `man-hinh.md`, PRD, file prototype đều có thật ở đúng đường dẫn; tag ghi trong prompt là tag prototype mà brief dựa vào.
- Kho không nằm trong `quyen_jarvis.push`: báo anh một dòng lệnh push, không tự push.
- Tách Epic, viết US, tạo ticket là việc của PRISM ở máy kia; đội bot máy này không làm.

## Báo cáo cho QC

Anh cần báo cáo gửi QC sau một đợt sửa theo feedback (kit 1.9, anh nêu 10/12/2026): một file `viec/<viec>/bao-cao-qc.md`, chia theo luồng; mỗi luồng hai bảng **Đã sửa** (dòng số mấy trong file feedback, sửa gì, bản MVP nào, ảnh hay đường dẫn kiểm) và **Không sửa** (dòng số mấy, lý do, ai chốt). Dòng nào của file feedback cũng phải nằm ở một trong hai bảng; đếm lại trước khi báo. Cần PDF thì `python3 <kit>/kit/chup_man.py <file.html> --ra <file.pdf>`.

## Đóng việc

Trước khi đóng: `python3 <kit>/kit/kiem_treo.py xong <KE-HOACH.md>` phải in ĐỦ (mọi dòng `## Xong khi` có `[x]` và bằng chứng); thiếu thì làm nốt hay hỏi anh, không đóng (kit 1.10, retro 16/12: việc đóng khi còn bước chưa làm). Mọi bước xong: ghi "đóng lúc <giờ>" (giờ lấy bằng `python3 <kit>/kit/orca_gui.py gio`, không gõ tay) vào `KE-HOACH.md`, chuyển dòng trong `TRANG-THAI.md` sang đã xong, báo anh đầu ra cuối cùng kèm bảng "bot đã tự quyết" (loại A, B, C) để anh soát lướt. Việc sau cần phiên mới cho bot nào (luật chung 18) thì mở theo skill `jarvis-mo-phien` trước khi giao; với bot ở mục Bots, việc mới gửi bằng `orca orchestration send --to bot:<tên> --chat new --subject "<việc>"` để nó chạy trong chat mới.

## Không làm

- Không gửi việc cho Bot PRISM hay Dum-E trực tiếp; không đổi thứ tự cổng; không gộp hai cổng duyệt khác nhau của anh thành một (gom câu D không chặn về final check ở mục Lô hỏi thì được).
- Không chép nội dung đầu ra của bot này vào phiếu cho bot kia; chỉ đường dẫn.
- Không gửi tin "đã nhận", "cảm ơn" cho bot: chỉ gửi khi tin có quyết định, câu hỏi hay việc cần làm.
- Lời anh có thể hiểu hai nghĩa: nhắc lại phạm vi một câu, nêu cả hai nghĩa, trước khi giao việc lớn.
- Đổi đề xuất giữa chừng thì nói ngay "em đổi vì <dữ kiện mới>".
