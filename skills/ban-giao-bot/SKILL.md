---
name: ban-giao-bot
description: Giao thức bàn giao giữa các bot trong đội của anh Tony (Vision, Bot PRISM, Foreign Minister, Karen, Happy Hogan...). Dùng mỗi khi một bot cần gửi việc, kết quả hoặc câu hỏi cho bot khác, đọc phiếu bàn giao, ghi nhật ký bàn giao hay cập nhật trạng thái vòng.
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

Tên phiếu: `<số 2 chữ số>-<từ>-den-<đến>.md`, với `<từ>`, `<đến>` là `vision`, `bot-prism`, `foreign-minister`, `karen`, `happy-hogan`, `anh`. Lấy số kế tiếp bằng cách đếm phiếu đang có; không bao giờ ghi đè phiếu cũ.

## 2. Khung một phiếu

Dùng mẫu [mau-phieu.md](mau-phieu.md). Bắt buộc có front matter:

```yaml
---
phieu: 04
tu: bot-prism
den: vision
loai: import | kiem | feedback | validate | chuan-bi | yeu-cau | tra-loi | hoi-anh | ket-thuc | ghi-so | cham
vong_validate: 0          # vòng validate hiện tại, 0 khi chưa validate
tra_loi_phieu: 03         # phiếu này trả lời phiếu nào, bỏ trống nếu là yêu cầu mới
trang_thai: xong | dung-lai | can-anh
tao_luc: 2026-12-05 14:20
---
```

Thân phiếu mở đầu bằng **Tóm tắt 3 dòng**, sau đó là phần chi tiết theo loại phiếu (skill của từng bot quy định phần chi tiết). Kết quả lệnh dài thì để file trong `kiem/` và dẫn đường dẫn, không dán cả khối vào phiếu.

## 3. Gửi phiếu cho bot kia

Ghi phiếu xong mới gửi. Thứ tự ưu tiên:

**Cách A: orchestration của Orca** (mặc định khi đã bật Settings → Experimental → Orchestration).

1. Xác định lệnh Orca theo skill `orchestration` (biến `ORCA_CLI_COMMAND`, nếu không có thì `orca`). Trước lệnh đầu tiên của phiên, chạy `orca skills get orchestration` để lấy hướng dẫn đúng phiên bản; không đoán cờ lệnh từ trí nhớ.
2. Vision là **coordinator**, Bot PRISM là **worker**: mỗi yêu cầu Vision gửi Bot PRISM là một Task, chi tiết ở skill `vision-chay-vong`.
   Giữa các bot chạy thường trực (Vision, Foreign Minister, Karen) không cần Run: bot gửi dùng `orca orchestration send --to <terminal handle của bot nhận> --subject "<loại phiếu>: <việc>" --body "<tóm tắt 3 dòng + đường dẫn phiếu>"`. Tìm handle theo tên pane (`Vision`, `Foreign Minister`, `Karen · Giữ sổ`, `Happy Hogan · Giám khảo`) bằng lệnh trong `orca skills get orca-cli`; không đoán.
3. Bot PRISM trả kết quả bằng `worker_done`, `--body` chỉ gồm tóm tắt 3 dòng và đường dẫn phiếu.
4. Bot PRISM cần hỏi giữa chừng (ví dụ file lạ bị đụng) thì dùng `orca orchestration ask`, câu hỏi kèm đường dẫn phiếu, rồi kết thúc lượt chờ trả lời.

**Cách B: dự phòng bằng file** (orchestration chưa bật, lỗi `runtime_unavailable` sau 30 giây thử lại, hoặc anh yêu cầu).

- Bot gửi nói với anh đúng **một dòng** để anh dán sang phiên bot kia, ví dụ: `Bot PRISM: làm phiếu <đường dẫn đầy đủ>`.
- Anh chỉ chuyển đường dẫn, không chép nội dung. Ghi vào nhật ký cột "Cách gửi" là `file`.

Không dùng `orca terminal send` để nhắn bot khác (lệnh đó gõ phím vào terminal).

## 4. Nhật ký bàn giao

Mỗi lần gửi, bot gửi thêm một dòng vào `NHAT-KY-BAN-GIAO.md` (mẫu: [mau-nhat-ky.md](mau-nhat-ky.md)):

| Lúc | Phiếu | Từ | Đến | Loại | Vòng validate | Cách gửi | Ghi chú |

Chỉ thêm dòng, không sửa dòng cũ. Nhật ký này ở lại máy, không lên Notion.

## 5. Trạng thái vòng

`TRANG-THAI.md` (mẫu: [mau-trang-thai.md](mau-trang-thai.md)) do **Vision** giữ: giai đoạn hiện tại, số vòng validate, số finding mới của phần mình theo từng vòng, danh sách commit cục bộ, việc đang chờ ai. Bot PRISM chỉ đọc. Mở phiên mới thì đọc file này trước tiên để biết đang ở đâu, không hỏi lại anh.

### Việc không thuộc vòng PRISM (Foreign Minister, Karen)

- Foreign Minister mở thư mục việc `<YYYY-MM-DD>-fm-<issue>` khi gửi phiếu ra ngoài (dòng sổ cho Karen, nháp `feedback: product` cho Vision) và giữ `TRANG-THAI.md` của việc đó.
- Phiếu `ghi-so` gửi Karen: liệt kê dòng đề xuất theo bảng Sổ · Thao tác · Nội dung · Nguồn (link), ghi anh duyệt lúc nào. Karen trả phiếu `xong` khi đã ghi, kèm link dòng.
- Vision gửi Karen phiếu `ghi-so` ở thư mục việc của vòng PRISM đang chạy (khi anh chốt giải pháp, sau mỗi lô anh trả lời, ở phiếu kết thúc).
- Nháp `feedback: product` từ Foreign Minister luôn đi qua Vision, không gửi thẳng Bot PRISM.

### Phiếu chấm (Happy Hogan · Giám khảo)

- Phiếu `cham` ghi trong thư mục việc của bot gửi (vòng PRISM của Vision, hoặc `<YYYY-MM-DD>-fm-<issue>` của Foreign Minister). Front matter thêm `doi_tuong` (brief, prd, goi-story, ket-qua-dev), `che_do` (nhe, du) và `vong_cham`.
- Thân phiếu chỉ có: đường dẫn file được chấm, commit nguồn, đường dẫn kết quả kiểm. Không kèm lời tự đánh giá, để Giám khảo chấm độc lập.
- Happy Hogan trả phiếu loại `cham`, trạng thái `xong` (ĐẠT hoặc TRẢ LẠI, ghi trong tóm tắt) hoặc `can-anh` (chạm trần 3 vòng). Bảng chấm nằm trong thư mục Happy Hogan, phiếu dẫn đường dẫn.

## 6. Báo anh qua kênh trao đổi

Chỉ khi cần anh (lô câu hỏi, dừng lại, kết thúc). Nếu hồ sơ dự án có `kenh_trao_doi` đã nối:

- Tin nhắn tối đa 2 dòng: việc gì, cần anh làm gì, đường dẫn phiếu.
- Không dán nội dung brief, PRD, câu hỏi hay dữ liệu dự án vào kênh (anh chốt 03/12/2026).

Chưa nối kênh thì chỉ báo trong phiên Orca; Orca tự báo lên máy và app di động khi bot đang chờ.

## 7. Luật

- Phiếu là nguồn chính thức của lượt bàn giao; tin nhắn chỉ là chuông báo.
- Không xoá phiếu, không sửa phiếu đã gửi. Sai thì gửi phiếu mới ghi rõ "thay cho phiếu NN".
- Phiếu không chứa khoá, token, mật khẩu, dữ liệu cá nhân thật.
- Bot nhận phiếu có yêu cầu nằm ngoài vai của mình (ví dụ Vision bị nhờ chạy git) thì không làm, trả phiếu `dung-lai` và báo anh.
