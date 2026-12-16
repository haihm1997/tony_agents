# Sổ sự kiện ở cổng duyệt (luật chung 15)

Mục đích: đo bot có khá lên theo thời gian thật không, bằng phản hồi thật của anh chứ không bằng lời bot tự chấm. Karen gom sổ thành file tuần (skill `karen-so-tuan`), anh mang file đó đi rà, Tony biến chỗ hở thành sửa skill hay luật.

**Khi nào ghi:** ngay sau khi anh trả lời một lần bot trình (chốt brief, trả lời lô câu hỏi, duyệt ghi ra ngoài, duyệt gói, nghiệm thu, duyệt diff, giao việc qua Jarvis), và mỗi khi anh tự chen vào sửa bot khi bot chưa hỏi. Bot đang làm việc đó ghi, một sự kiện một dòng.

```
python <thư mục skill ban-giao-bot>/scripts/ghi_su_kien.py --bai-hoc <thư mục bài học> --bot <bot> --viec <thư mục việc> \
  cong --cong <cổng> --ket-qua <kết quả> [--nhan <nhãn> --nhan-tu anh|bot --cau-anh "<câu của anh>"] [--bai-hoc-ma BH-xxx]
```

`<thư mục bài học>` là thư mục ghi ở mục Cuối phiên trong CLAUDE.md của bot (cùng chỗ ghi đề xuất bài học). `<bot>`: `vision`, `bot-prism`, `foreign-minister`, `karen`, `happy-hogan`, `dum-e`, `friday`, `pepper-potts`, `jarvis`, `tony`.

| Trường | Giá trị |
|---|---|
| `--cong` | `chot-brief`, `tra-loi-lo`, `duyet-ghi-ngoai` (Jira, Notion), `duyet-goi` (gói bàn giao, báo cáo tuần, question pack), `nghiem-thu`, `duyet-diff`, `dieu-phoi`, `tran-vong` (đầu ra chạm trần vòng chấm hay validate), `khac` |
| `--ket-qua` | `duyet-ngay` (anh đồng ý, không sửa gì), `sua-roi-duyet`, `bac`, `chen-vao` (anh sửa khi bot chưa trình), `chap-nhan-duoi-nguong` (anh cho đi tiếp dù dưới ngưỡng, dùng ở cổng `tran-vong`) |
| `--nhan` | Bắt buộc khi không phải `duyet-ngay`: `sai-nguon` (dùng sai hoặc thiếu nguồn), `thieu-buoc` (bỏ bước của skill), `sai-pham-vi` (làm quá hoặc thiếu việc), `sai-giong` (dài, rườm, sai cách trình bày), `giao-nham` (sai bot), `loi-cong-cu` (lệnh, kit, Orca lỗi), `khac` |
| `--nhan-tu` | `anh` khi anh tự gõ nhãn; `bot` khi bot đề xuất. Bot đề xuất nhãn ở cuối câu trả lời kế tiếp, một dòng, anh sửa nếu sai |
| `--cau-anh` | Câu của anh nguyên văn, tối đa 200 ký tự, thay tên người, mã Jira thật bằng ký hiệu |
| `--bai-hoc-ma` | Khi lỗi này đúng là một dòng đã có trong `LESSONS.md` của bot (cột Mã). Nhờ vậy sổ tuần đếm được luật nào đã có mà vẫn lặp |

Chỉ số đo ghi bằng `... do --chi-so <chỉ số> --gia-tri <số>`: Vision ghi `vong-validate` ở phiếu kết thúc mỗi PRD; Happy Hogan ghi `diem-vong-1` (`tinh_diem.py --ghi-so` tự ghi) và `vong-cham` (số vòng tới ĐẠT); Foreign Minister ghi `hoi-lai` cho mỗi story; Jarvis (hoặc bot nhận việc trực tiếp) ghi ở phiếu kết thúc mỗi việc `cau-hoi-anh` (số câu loại D đã hỏi anh) và `tu-quyet` (số câu bot tự quyết loại A, B, C). Các chỉ số này vào thẻ điểm retro của Tony.

Kit 1.10 (đo cho retro sau, mục tiêu: lệnh git tối đa 2 phiếu, anh vào pane 0 lần, không ca treo quá 20 phút):

| Chỉ số | Ai ghi | Giá trị |
|---|---|---|
| `so-tang` | Jarvis, khi một lệnh của anh xong (push, merge, "gửi đi"...) | Số phiếu lệnh đó sinh ra, tính cả phiếu trả |
| `cho-anh-vao-pane` | Hook của kit tự ghi khi bot ở Projects hỏi quyền; bot ghi thêm khi anh phải vào pane vì lý do khác (trả lời câu bot hỏi trong pane, nhắc bot đang đứng) | 1 mỗi lần |
| `treo-phut` | Jarvis, khi gỡ một chỗ treo (lần kiểm sau phiếu, nhịp mỗi giờ, hay anh báo) | Số phút từ lúc dừng tới lúc gỡ |
| `hoi-quyen-nen` | Hook của kit, lượt look-around của Orca (Orca tự từ chối, anh không phải bấm) | 1 mỗi lần |

Giờ: bỏ `--luc`, script tự ghi giờ hiện tại (kit 1.9: không chạy `date` riêng, không `$(date)` trong lệnh). Ghi bù sự kiện cũ mà chỉ biết ngày thì `--luc YYYY-MM-DD`, không ước lượng giờ. Chỉ số `hoi-quyen` do hook của kit tự ghi mỗi lần Claude Code hỏi quyền anh; bot không tự ghi.

Luật:

- Không hỏi anh thêm câu nào chỉ để ghi sổ. Không chắc nhãn thì ghi nhãn đề xuất với `--nhan-tu bot`.
- Không bỏ qua lần `duyet-ngay`: thiếu chúng thì tỉ lệ duyệt ngay sai.
- Sổ ở thư mục bài học của dự án, ngoài repo lõi. Không đưa lên Notion, không dán vào kênh chat.

