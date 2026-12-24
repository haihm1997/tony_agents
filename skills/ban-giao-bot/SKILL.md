---
name: ban-giao-bot
description: Giao thức bàn giao giữa các bot trong đội của anh Tony (Vision, Bot PRISM, Foreign Minister, Karen, Happy Hogan, Dum-E, Friday, Pepper Potts, Jarvis). Dùng mỗi khi một bot cần gửi việc, kết quả hoặc câu hỏi cho bot khác, đọc phiếu bàn giao, ghi nhật ký bàn giao, cập nhật trạng thái vòng, hoặc ghi sự kiện ở cổng duyệt của anh vào sổ sự kiện.
---

# Giao thức bàn giao giữa các bot

Bot không chép nội dung qua lại trong tin nhắn. Mỗi lượt bàn giao là **một file phiếu** trong thư mục bàn giao, tin nhắn chỉ mang đường dẫn. Anh Tony không phải chép tay giữa hai bot nữa.

## 1. Thư mục bàn giao

Gốc lấy từ hồ sơ dự án: `thu_muc.ban_giao` (trống thì `<thu_muc.phase0>/_ban-giao`). Thư mục này nằm trên máy dự án, **ngoài repo PRISM và ngoài repo lõi**. Không đưa lên Notion, không dán vào Slack hay Telegram.

Mỗi việc (một PRD, một brief) một thư mục con:

```
_ban-giao/
  <YYYY-MM-DD>-<ten-ngan>/
    TRANG-THAI.md                 trạng thái vòng, một file duy nhất, sửa tại chỗ
    NHAT-KY-BAN-GIAO.md           mỗi lượt gửi một dòng, chỉ thêm, không sửa dòng cũ
    01-vision-den-bot-prism.md    phiếu, đánh số tăng dần, không ghi đè
    02-bot-prism-den-vision.md
    03-vision-den-anh.md          lô câu hỏi cho anh
    ...
    kiem/                         kết quả lệnh kiểm nguyên văn (.txt), do Bot PRISM ghi
```

Tên phiếu: `<số 2 chữ số>-<từ>-den-<đến>.md`, với `<từ>`, `<đến>` là `vision`, `bot-prism`, `foreign-minister`, `karen`, `happy-hogan`, `dum-e`, `friday`, `pepper-potts`, `jarvis`, `anh`. Lấy tên bằng `orca_gui.py so-phieu <thư mục việc> --tu <bot> --den <bot>` (kit 1.16, không trùng số); không ghi đè phiếu cũ.

## 2. Khung một phiếu

Dùng mẫu [mau-phieu.md](mau-phieu.md). Bắt buộc có front matter:

```yaml
---
phieu: 04
tu: bot-prism
den: vision
loai: import | kiem | feedback | validate | chuan-bi | yeu-cau | tra-loi | hoi | hoi-anh | ket-thuc | ghi-so | cham
      | dung | nghiem-thu | research | tong-hop | dieu-phoi     # đợt 4
      | soat-quyet-dinh | tom-tat | retro | diem-danh            # retro 07/12/2026
      | noi-phien                                                # kit 1.4: bot → Jarvis, xin phiên mới
vong_validate: 0          # vòng validate hiện tại, 0 khi chưa validate
tra_loi_phieu: 03         # phiếu này trả lời phiếu nào, bỏ trống nếu là yêu cầu mới
trang_thai: xong | dung-lai | can-anh
tao_luc: 2026-12-05 14:20     # lấy bằng `orca_gui.py gio`, không gõ tay
# trường thêm khi cần (retro 07/12/2026): thay_cho, bo_sung_cho, lo, nhom, chan; xem mau-phieu.md
---
```

Phiếu nào cũng là file, kể cả phiếu điểm danh. Tin orchestration chỉ mang 2–3 câu và đường dẫn phiếu, không chép lại thân phiếu. Chỉ gửi phiếu khi người nhận phải làm gì hoặc phải biết để làm đúng; không gửi phiếu "status" hay "đã nhận" suông.

Thân phiếu mở đầu bằng **Tóm tắt 3 dòng**, sau đó là phần chi tiết theo loại phiếu (skill của từng bot quy định phần chi tiết). Kết quả lệnh dài thì để file trong `kiem/` và dẫn đường dẫn, không dán cả khối vào phiếu.

## 3. Gửi phiếu cho bot kia

Ghi phiếu xong mới gửi. Ai được gửi thẳng cho ai: `guidelines/ma-tran-doi-bot.md` của bộ kit (CLAUDE.md của bot ghi đường dẫn đầy đủ); bot nào đang bật ở máy này: `DOI-BOT.md` ở gốc thư mục bàn giao. Thứ tự ưu tiên:

**Cách A: orchestration của Orca** (mặc định khi đã bật Settings → Experimental → Orchestration).

1. Gọi Orca qua lệnh bọc của kit (luật chung 22, kit 1.9): mọi chỗ `orca X` trong skill này chạy là `python3 <kit>/kit/orca_gui.py X`; lệnh bọc tự chọn file chạy Orca (`ORCA_CLI_COMMAND`...), nên không gán biến `O=…; $O`. Trước lệnh đầu tiên của phiên, chạy `python3 <kit>/kit/orca_gui.py huong-dan orchestration` để lấy hướng dẫn đúng phiên bản (đã viết lại theo lệnh bọc); không đoán cờ lệnh từ trí nhớ. Giờ ghi `{GIO}` trong tham số, tóm tắt dài thì `--body-file <phiếu>`; không `$(date)`.
2. Vision là **coordinator**, Bot PRISM là **worker**: mỗi yêu cầu Vision gửi Bot PRISM là một Task, chi tiết ở skill `vision-chay-vong`.
   Giữa các bot chạy thường trực (Vision, Foreign Minister, Karen) không cần Run: bot gửi dùng `orca orchestration send --to <terminal handle của bot nhận> --subject "<loại phiếu>: <việc>" --body "<tóm tắt 3 dòng + đường dẫn phiếu>"`. Tìm handle theo tên pane (`Vision`, `Foreign Minister`, `Karen · Giữ sổ`, `Happy Hogan · Giám khảo`, `Dum-E · Prototype builder`, `Friday`, `Pepper Potts`, `Jarvis`) theo mục **Tìm bot nhận** dưới đây; không đoán.
   **Bot ở mục Bots của Orca** (hồ sơ ghi trong `orca_bot`, ví dụ Jarvis) không có pane. Gửi tới nó bằng `orca orchestration send --to bot:<tên> --type handoff|question`. Nhận phiếu từ nó thì trả về `tra_cho` của phiếu (mục 7); `tra_cho` là chính nó thì trả bằng `orca orchestration reply --id <message_id của tin nó gửi> --body "<tóm tắt 3 dòng + đường dẫn phiếu trả>"`; không gửi `--type status` cho nó (status không đánh thức bot).
3. Bot PRISM trả kết quả bằng `worker_done`, `--body` chỉ gồm tóm tắt 3 dòng và đường dẫn phiếu.
4. Bot PRISM cần hỏi giữa chừng (ví dụ file lạ bị đụng) thì dùng `orca orchestration ask`, câu hỏi kèm đường dẫn phiếu, rồi kết thúc lượt chờ trả lời.

**Tìm bot nhận.** `orca bot list` chỉ liệt kê bot ở mục Bots (Jarvis, Friday, Pepper Potts...); bot trong Projects (Vision, Karen, Happy Hogan, Dum-E, Bot PRISM) **không có trong đó**, nên không thấy ở `bot list` không có nghĩa là bot không có. Tìm theo thứ tự:

0. Danh bạ `DANH-BA-PANE.json` ở gốc thư mục bàn giao (kit 1.10) có dòng của bot nhận thì gửi tới `gui_toi`; lỗi thì sang bước 1.
1. `orca terminal list --include-visual-layouts --json`: khớp tên pane với `title` của tab, gửi tới `handle` của terminal trong tab đó (`--to <handle>`).
2. Không thấy thì `orca agent list --json`: pane mở dạng chat (không phải terminal) nằm ở đây, khớp `title`, gửi `--to orca_session_id:<id>`.
3. Vẫn không thấy thì `orca worktree ps --json`, tìm workspace có `path` là thư mục của bot (hồ sơ `thu_muc.<bot>`, Vision là `thu_muc.phase0`) để biết thư mục đã được thêm vào Orca chưa và có agent nào đang chạy ở đó.
4. Không có agent nào đang chạy ở thư mục đó: có Jarvis thì gửi Jarvis `--type handoff` kèm phiếu (luật chung 23). Không thì báo anh đúng một dòng `Anh mở pane <tên> ở <thư mục> rồi nhắn em "gửi lại"`. Không tự tạo bot mới ở mục Bots, không chuyển việc sang thread claude.ai, không tự khởi động agent trong thư mục của bot khác.
5. Một tên khớp nhiều tab: hỏi anh, không chọn bừa. Handle báo `terminal_handle_stale`: liệt kê lại rồi gửi một lần tới handle mới.

**Cách B: dự phòng bằng file** (orchestration chưa bật, lỗi `runtime_unavailable` sau 30 giây thử lại, hoặc anh yêu cầu).

- Bot gửi nói với anh đúng **một dòng** để anh dán sang phiên bot kia, ví dụ: `Bot PRISM: làm phiếu <đường dẫn đầy đủ>`.
- Anh chỉ chuyển đường dẫn, không chép nội dung. Ghi vào nhật ký cột "Cách gửi" là `file`.

Không dùng `orca terminal send` để nhắn bot khác (lệnh đó gõ phím vào terminal).

## 4. Nhật ký bàn giao

Mỗi lần gửi, bot gửi thêm một dòng vào `NHAT-KY-BAN-GIAO.md` (mẫu: [mau-nhat-ky.md](mau-nhat-ky.md)):

| Lúc | Phiếu | Từ | Đến | Loại | Vòng validate | Cách gửi | Ghi chú |

Chỉ thêm dòng, không sửa dòng cũ. Nhật ký này ở lại máy, không lên Notion.

**Mỗi nội dung ghi một nơi** (retro 07/12/2026: một bước từng được ghi lại ở 4 nơi). Nội dung nằm trong phiếu hoặc đầu ra (bảng chấm, báo cáo dựng); nhật ký chỉ một dòng trỏ tới phiếu; `TRANG-THAI.md` chỉ đổi khi việc đổi giai đoạn hoặc đổi người đang chờ. Không chép tóm tắt sang nhật ký chung của Jarvis hay nhật ký đồng bộ khác.

## 5. Trạng thái vòng

`TRANG-THAI.md` (mẫu: [mau-trang-thai.md](mau-trang-thai.md)) do **Vision** giữ: giai đoạn hiện tại, số vòng validate, số finding mới của phần mình theo từng vòng, danh sách commit cục bộ, việc đang chờ ai. Bot PRISM chỉ đọc. Mở phiên mới thì đọc file này trước tiên để biết đang ở đâu, không hỏi lại anh.

Gửi hay nhận phiếu của việc ngoài vòng PRISM (Foreign Minister, Karen), phiếu chấm, phiếu đợt 4 (Dum-E, Friday, Pepper Potts, Jarvis) hay phiếu `soat-quyet-dinh`: đọc [loai-phieu.md](loai-phieu.md) phần đúng loại phiếu đó.

## 6. Báo anh qua kênh trao đổi

Chỉ khi cần anh (lô câu hỏi, dừng lại, kết thúc). Nếu hồ sơ dự án có `kenh_trao_doi` đã nối:

- Tin nhắn tối đa 2 dòng: việc gì, cần anh làm gì, đường dẫn phiếu.
- Không dán nội dung brief, PRD, câu hỏi hay dữ liệu dự án vào kênh (anh chốt 03/12/2026).

Chưa nối kênh thì chỉ báo trong phiên Orca; Orca tự báo lên máy và app di động khi bot đang chờ.

## 7. Luật

- Phiếu là nguồn chính thức của lượt bàn giao; tin nhắn chỉ là chuông báo.
- **Phiếu trả về người giao việc gốc** (kit 1.9, retro 08–10/12: MVP đứng 20 phút ba lần vì Dum-E `reply` về Jarvis, Vision không được đánh thức). Phiếu giao ghi `tra_cho: <tên pane hay bot:<tên> --chat <id>>` của người giao việc gốc. Bot nhận trả bằng `orca orchestration send --type handoff --to <tra_cho>`; chỉ dùng `reply` khi người gửi tin chính là `tra_cho`. Lệnh gửi tự điền `--chat` từ phiếu gốc và ghi sổ giao nhận (kit 1.16); in `CHƯA GỬI` thì làm theo dòng đó. Jarvis mở phiên hay chuyển phiếu thay Vision thì ghi `tra_cho: Vision`.
- Không xoá (trừ luật 25), không sửa phiếu đã gửi. Sai thì gửi phiếu mới, front matter `thay_cho: NN`.
- **Nhận phiếu `bo_sung_cho`** (câu trả lời hay yêu cầu tới sau khi đã làm theo phiếu trước): trước khi sửa, chạy bước kiểm ảnh hưởng: liệt kê mọi chỗ đã làm chạm điểm mới (tìm chuỗi mọi chỗ nhắc cùng nội dung, không chỉ chỗ đã nêu), ghi danh sách vào phiếu trả, sửa đúng các chỗ đó. Không làm lại từ đầu; không bỏ qua chỗ ngoài danh sách đã nêu.
- Nhận lô câu trả lời chưa đủ nhóm (`nhom_da_tra` < N): chỉ làm phần không bị nhóm còn thiếu chặn.
- Phiếu không chứa khoá, token, mật khẩu, dữ liệu cá nhân thật.
- Bot nhận phiếu có yêu cầu nằm ngoài vai của mình (ví dụ Vision bị nhờ chạy git) thì không làm, trả phiếu `dung-lai` và báo anh.

## 8. Sổ sự kiện ở cổng duyệt (luật chung 15)

Ngay sau khi anh trả lời một lần bot trình (duyệt ngay, sửa rồi duyệt, bác), hoặc khi anh tự chen vào sửa bot, bot ghi một dòng vào sổ sự kiện bằng `scripts/ghi_su_kien.py`, kèm câu của anh và một nhãn lý do. Cách ghi, các giá trị và ba chỉ số đo: [so-su-kien.md](so-su-kien.md). Không hỏi anh thêm câu nào chỉ để ghi sổ.

## 9. Nối phiên (luật chung 11, 18)

Đầu `TRANG-THAI.md` của việc đang làm có khối **Nối phiên** 7 dòng, ghi đè tại chỗ mỗi khi qua một cổng của anh hay đổi bước, không đợi cuối phiên. Phiên mới, hay sau khi ngữ cảnh bị nén, đọc khối này trước tiên. Mẫu và cách kiểm: [noi-phien.md](noi-phien.md). Trước khi xin phiên mới, và khi trả phiếu đóng việc, chạy `scripts/kiem_noi_phien.py <TRANG-THAI.md>` phải ĐẠT. Khối chỉ giữ việc đang mở. Chỉ xin phiên mới lúc nhận phiếu mới (luật chung 18).
