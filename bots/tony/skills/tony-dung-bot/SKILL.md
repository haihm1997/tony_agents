---
name: tony-dung-bot
description: Tony (bot) dựng bot mới hoặc thêm skill cho bot có sẵn theo khung của repo lõi tony_agents - CLAUDE.md mẫu, skill có front matter, script kiểm có test, nối vào lệnh cài, hồ sơ mẫu, CAI-DAT.md - dùng skill-creator cho phần viết skill. Dùng khi anh nói "dựng bot", "thêm skill cho <bot>", "bot mới cho <việc>".
---

# Dựng bot mới, thêm skill

Khung lấy từ 4 đợt đã dựng. Viết skill thì nạp `skill-creator` (Anthropic) để soạn, rồi đưa về đúng quy ước dưới đây.

## Trước khi dựng

1. Hỏi anh (một lô, có đề xuất): việc gì, đầu vào và đầu ra là file gì, cổng của anh ở đâu, bot nào gửi việc cho nó và nó gửi việc cho bot nào.
2. Soát trùng: `python bots/jarvis/skills/jarvis-nhan-viec/scripts/dinh_tuyen.py "<mô tả việc>" --ho-so <hồ sơ mẫu>`. Đã có bot làm thì đề xuất thêm skill cho bot đó thay vì bot mới (bot ôm việc rõ ràng tốt hơn nhiều bot nhỏ).
3. Tên: anh đặt tên hiển thị; thư mục chữ thường không dấu theo `guidelines/quy-uoc-ten-va-thu-muc.md`, thêm vào bảng ở đó.

## Khung bot

```
bots/<thu-muc>/
  CLAUDE.md          dòng đầu "# <Tên hiển thị> — <một câu chức năng>"; khối ghi chú mẫu; {{TEN_DU_AN}}, {{HO_SO}}, {{KIT}};
                     dòng "Đầu mỗi phiên" đọc hồ sơ cắt {{HO_SO_BOT}} (thêm khối bot dùng vào KHOI_HO_SO_BOT của
                     kit/cai_dat.py); các mục: Em là ai · Việc của em (bảng việc, khi nào, skill) · Ranh giới riêng ·
                     Cổng của anh · Định dạng trả lời · Phiên của em (nhóm A, B hay C của luật chung 18) · Cuối phiên
  mau-trang-thai.md  bảng trạng thái ban đầu (bot thường trực), mở đầu bằng khối Nối phiên (ban-giao-bot mục 9)
  LESSONS.md         chép từ bot có sẵn, bảng rỗng
  skills/<tiền tố>-<việc>/SKILL.md   front matter name trùng tên thư mục; description nói rõ khi nào dùng
  skills/.../scripts/<tên>.py        script chỉ đọc, mã thoát 0/1, in LỖI và CẢNH BÁO
```

Quy tắc viết:

- Ranh giới riêng chỉ ghi phần khác luật chung; không chép lại luật chung.
- Skill dài quá 150 dòng thì tách. CLAUDE.md quá 90 dòng thì xem lại bot có ôm quá việc không.
- Mỗi lỗi máy kiểm được có script, và script có test trên dữ liệu giả trong `tests/du-lieu-gia/<bot>/` (ký hiệu, không dữ liệu thật; tên file không chứa `_NHAP`, vì `.gitignore` bỏ qua).

## Nối vào kit

| File | Thêm gì |
|---|---|
| `kit/cai_dat.py` | `BOT`, `BOT_RIENG`, `THU_MUC_CON`, `MODEL_MAC_DINH`; kiểm riêng trong `kiem` nếu bot cần cấu hình |
| `profiles/_mau/ho-so-du-an.yaml` | `thu_muc.<bot>`, khối cấu hình, `model.<bot>`, `bot_bat.<bot>: false` |
| `skills/ban-giao-bot/SKILL.md` | tên bot trong danh sách `<từ>`, `<đến>`, loại phiếu mới, tên pane |
| `bots/jarvis/skills/jarvis-nhan-viec/bang-dinh-tuyen.yaml` | loại việc, từ khoá, tên pane |
| `CAI-DAT.md` | mục đợt mới: bật, việc anh điền, kiểm và cài, Orca, chạy thử |
| `README.md`, `bots/README.md`, `docs/thiet-ke-doi-bot.md` | bảng đội bot, trạng thái, đường bàn giao |
| `tests/test_kit.py` | test script mới, test lệnh cài sinh đúng thư mục |

## Kiểm và commit

`python -m unittest discover -s tests` xanh, `soat_kit.py --kit .` không LỖI, tăng `VERSION` và ghi `CHANGELOG.md` (bot mới thêm trường hồ sơ có mặc định: số nhỏ), rồi commit cục bộ trên nhánh theo `tony-ra-bai-hoc` bước 4. Anh push, mở PR, merge.
