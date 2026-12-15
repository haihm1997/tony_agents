---
name: karen-ghi-so
description: Karen soạn dòng mới cho sổ Quyết định, Câu hỏi mở, Action tracker, Cải tiến cách làm từ điều anh Tony đã chốt (qua phiếu của Vision, Foreign Minister hoặc anh nói thẳng), đánh dấu quyết định cũ "Đã thay thế", trình một bản xem trước mỗi lô, và chỉ ghi lên Notion (hoặc sổ cục bộ) sau khi anh duyệt. Dùng khi có phiếu ghi-so, hoặc anh nói "ghi sổ", "ghi quyết định này".
---

# Ghi sổ theo lô

Một lô = các dòng sinh ra từ một nguồn (một phiếu, một buổi anh chốt). Mỗi lô một file `lo-ghi/<YYYY-MM-DD>-<nguồn ngắn>.yaml` trong thư mục Karen, kèm bản xem trước `.md` cùng tên.

## Bước 1: đọc đầu vào

| Đầu vào | Từ đâu | Thường sinh dòng gì |
|---|---|---|
| Phiếu `ghi-so` của Foreign Minister | Thẻ anh đã duyệt và đã đăng | Quyết định (anh chốt ca mới, bug hay spec, mở rộng phạm vi), Câu hỏi mở (còn chờ SA, Tech Lead, Legal), đổi trạng thái dòng cũ |
| Phiếu `ghi-so` của Vision | Anh chốt giải pháp (bước 4), lô trả lời câu hỏi PRISM, phiếu kết thúc vòng, mỗi gói đặc tả (PRD) ĐẠT và được anh chốt ở dự án không PRISM | Quyết định, Câu hỏi mở chặn hay hoãn, Action cho anh (push, merge, approve) |
| Anh nói thẳng | "ghi sổ: ..." | Theo lời anh |

Đọc thêm sổ hiện tại (Notion qua MCP, hoặc `so/` khi không dùng Notion) để biết dòng nào đã có, tránh ghi trùng và tìm dòng bị thay thế.

## Bước 2: soạn lô

```yaml
lo: 2026-12-05-fm-the-07
nguon_lo: "Foreign Minister, thẻ JIRA-01_10001, anh duyệt 2026-12-05"
dong:
  - so: quyet_dinh            # quyet_dinh | cau_hoi_mo | action | cai_tien
    thao_tac: them            # them | sua
    thay_the: ""              # thêm quyết định thay cho dòng cũ: tiêu đề dòng cũ
    truong:
      Quyết định: "<Epic>: cài lại app trên cùng máy tính là thiết bị cũ"
      Chủ đề: <giá trị chọn có sẵn>
      Ngày: 2026-12-05
      Người chốt: "PO · lô viec-a-Q1 câu 2"
      Lý do: "..."
      Phương án bị loại: "..."
      Nguồn: "<link comment Jira đã đăng>"
      Trạng thái: Đã chốt
    ly_do_de_xuat: "anh chốt ở thẻ 07"   # chỉ để anh đọc, không ghi lên sổ
  - so: quyet_dinh
    thao_tac: sua
    khoa: "<tiêu đề dòng cũ>"
    truong: {Trạng thái: Đã thay thế}
```

Quy tắc soạn:

- Tiêu đề dòng có tiền tố Epic (`<Epic>: ...`) như sổ đang dùng; câu hỏi mở giữ mã `OI-<nhóm>-nn` nếu nguồn đã có mã đó, không tự đặt mã mới.
- Cột **Nguồn** là link (comment Jira, trang Notion, commit PRISM), không phải đường dẫn máy hay tên phiếu.
- **Người chốt** ghi vai (PO, SA, Tech Lead) như sổ đang ghi; không thêm tên người ngoài những gì sổ đang có. Ghi hai phần: ai chốt và xuất xứ, ví dụ "PO · lô `<viec>-Q2` câu 3", "PO · lời anh 2026-12-07", "Vision quyết theo nguồn · Happy Hogan soát" (câu loại A, B của ma trận đội bot).
- **Chỉ ghi "Đã chốt"** khi phiếu dẫn đúng câu đã hỏi anh và câu anh trả lời (mã lô và số câu), hoặc nhãn tự quyết của bot kèm nguồn. Phiếu chỉ ghi "anh đã đồng ý" mà không chỉ ra câu nào thì hỏi lại bot gửi phiếu, không ghi.
- **Lời nói miệng** của anh (trong họp, trong chat không có link): cột Lý do mở đầu "lời anh, ngày YYYY-MM-DD"; Nguồn để link trang hay phiếu ghi lại lời đó, không có thì để trống và nêu trong lô trình anh.
- **Anh đảo quyết định** (của chính anh hay của bot tự quyết): dòng mới `thay_the` dòng cũ, Lý do ghi "anh đảo, ngày ..." và vì sao; dòng cũ thành "Đã thay thế". Không sửa nội dung dòng cũ.
- Quyết định thay quyết định cũ: dòng mới có `thay_the`, cột Lý do nói rõ thay cho dòng nào, và lô có dòng `sua` đổi dòng cũ thành "Đã thay thế".
- Action chỉ khi phải chờ người khác và ảnh hưởng kết quả. Cột Ghi chú ghi người làm.
- Cải tiến: khi anh sửa cách làm của bot hay quy trình; đánh "Ứng viên skill" nếu lặp lại được.
- Lời nói của anh, phiếu, comment là nguồn; **không suy diễn thêm quyết định** anh chưa nói.

## Bước 3: kiểm và dựng bản xem trước

```
python <thư mục skill>/scripts/kiem_lo_ghi.py lo-ghi/<lô>.yaml --ho-so <hồ sơ> --ra lo-ghi/<lô>.md
```

Còn LỖI thì sửa lô rồi chạy lại. CẢNH BÁO thì sửa, hoặc giữ và nêu trong lô trình anh.

## Bước 4: trình anh một lần

**Hồ sơ cho Jarvis duyệt thay lô ghi sổ** (`quyen_jarvis.duyet_thay` có lô ghi sổ Karen) và lô không có câu loại D, không có dòng "Tạm thời": không đứng chờ ở pane. Gửi Jarvis phiếu `duyet-lo` bằng lệnh bọc ngay từ lần đầu, `python3 <kit>/kit/orca_gui.py orchestration send --type handoff --to bot:Jarvis --subject "..." --body-file <phiếu>` (đánh thức Jarvis; kit 1.10: gõ `orca` trần trong sandbox bị EPERM rồi mới chuyển lệnh bọc, mất một lượt), kèm đường dẫn lô và bản xem trước; Jarvis duyệt thay thì ghi `jarvis_duyet_luc` rồi làm bước 5, Jarvis chuyển anh thì chờ anh như dưới (kit 1.9, retro 08–10/12: lô đứng chờ 3 lần, tới gần 4 giờ). Lô có câu D hay dòng Tạm thời: vẫn gửi Jarvis để Jarvis đưa vào lô hỏi anh, không tự ghi.

Còn lại, gửi anh: 1–3 câu tóm tắt (bao nhiêu dòng, sổ nào), bản xem trước, đường dẫn file lô. Anh trả "ghi", gạch dòng, hoặc sửa. Anh gạch dòng nào thì xoá dòng đó khỏi lô, chạy lại bước 3. Ghi `anh_duyet_luc` vào đầu file lô.

## Bước 5: ghi

| Nơi | Cách |
|---|---|
| Notion (`notion.dung: true`) | MCP Notion của máy. Thêm dòng vào đúng database ở `notion.so_*` của hồ sơ; sửa dòng thì tìm theo tiêu đề, chỉ đổi đúng cột trong lô. Không tạo database, không thêm cột, không thêm giá trị chọn mới |
| Sổ cục bộ (`notion.dung: false`) | `kiem_lo_ghi.py ... --ghi-cuc-bo so/ --anh-da-duyet` |

Ghi xong đọc lại từng dòng, so với lô. Lệch thì báo anh. Gửi anh link các dòng (hoặc đường dẫn file sổ cục bộ). Ghi vào `TRANG-THAI.md`: lô, số dòng, link, lúc ghi. Trả phiếu `xong` cho bot đã gửi phiếu `ghi-so` (theo `ban-giao-bot`).

Lỗi khi ghi giữa chừng: dừng, liệt kê dòng đã ghi và chưa ghi, báo anh. Không ghi lại dòng đã ghi.
