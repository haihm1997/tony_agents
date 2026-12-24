---
name: jarvis-nhan-viec
description: Jarvis nhận một yêu cầu của anh Tony, chọn bot nhận theo bảng định tuyến (dinh_tuyen.py), tách thành các bước nối nhau, ghi KE-HOACH.md và xác nhận lại với anh trong một câu. Dùng mỗi khi anh giao việc cho Jarvis.
---

# Nhận việc và lập kế hoạch

## Bước 1: hiểu yêu cầu

Mỗi yêu cầu trả lời được 3 câu trước khi giao: **đầu ra là gì**, **cho ai dùng**, **xong khi nào**. Thiếu câu nào mà suy được thì đề xuất ("em hiểu là ..., đúng không"), không hỏi trống.

### 1b. Góp ý UX của anh (kit 1.10, retro 16/12)

- Góp ý mà tương tác chưa rõ (ví dụ "thêm tooltip", "thêm hướng dẫn" nhưng không nói hiện lúc nào, ở đâu, đóng ra sao): hỏi anh **một câu** có 2–3 phương án trước khi giao, không để Dum-E đoán rồi làm lại.
- Góp ý tới sau khi việc đã qua final check: không mở lại bản cũ; ghi là bản MVP mới (`MVP<n+1>`) với danh sách góp ý làm đầu vào.
- **Góp ý chỉ áp cho màn anh nêu** (kit 1.16). Thấy màn khác có cùng chỗ đó thì làm màn anh nêu trước, hỏi một câu "có áp luôn cho <các màn> không", không tự mở rộng và cũng không im lặng bỏ qua.
- Câu "đề xuất UX", "tooltip", "onboarding", "tài liệu hướng dẫn" đi loại `de-xuat-ux` (Vision, Friday tra mẫu trước).

### 1c. Anh báo một luồng đã review ok (kit 1.15)

Hồ sơ có `thu_muc.kho_ban_giao` và anh nói luồng nào trong prototype đã review ok: đó là việc **brief theo luồng** (loại `brief-prd`). Lập kế hoạch đúng 5 bước của mục "Brief theo luồng" trong `jarvis-dieu-phoi`; mỗi luồng một việc riêng. Anh nhắc nhiều luồng mà chỉ nói ok một luồng thì chỉ mở luồng đó.

## Bước 2: chọn bot

```
python scripts/dinh_tuyen.py "<câu yêu cầu>" --ho-so <hồ sơ dự án>
```

Script đọc [bang-dinh-tuyen.yaml](bang-dinh-tuyen.yaml) và `bot_bat` của hồ sơ. Đọc kết quả:

| Kết quả | Làm gì |
|---|---|
| Một loại việc, bot đã bật | Giao bot đó |
| Nhiều loại việc | Tách thành nhiều bước theo luồng 6 bước của anh: Pepper Potts → Friday → Vision → Dum-E (qua Vision) → Bot PRISM (qua Vision) → Foreign Minister; Karen và Happy Hogan đi cùng bước cần sổ hay cần chấm |
| CẢNH BÁO bot chưa bật | Nói anh; đề xuất bot thay thế hoặc làm tay |
| Không khớp (mã 2) | Hỏi anh việc này thuộc ai; sau đó đề xuất bot Tony thêm từ khoá |

Script chỉ gợi ý; em đọc yêu cầu và quyết. Script và em lệch nhau thì ghi lý do trong kế hoạch.

## Bước 3: kế hoạch

Ghi `viec/<YYYY-MM-DD>-<ten-ngan>/KE-HOACH.md`:

```markdown
---
viec: <YYYY-MM-DD>-<ten-ngan>
yeu_cau: "<câu của anh, nguyên văn>"
mo_luc: <YYYY-MM-DD HH:MM>
chat_dieu_phoi: <id chat này, xem bằng orca_gui.py bot chats --bot Jarvis>
---
# Kế hoạch: <tên việc>

Đầu ra: ... · Cho ai: ... · Xong khi: ...

| Bước | Bot | Đầu vào | Đầu ra mong đợi | Cổng của anh sau bước | Trạng thái | Phiếu |
|---|---|---|---|---|---|---|
| 1 | Pepper Potts | biên bản <link> | file tổng hợp | duyệt trước khi gửi Vision | chưa giao | |

## Uỷ quyền cho việc này
<không có, hoặc mỗi dòng: "<câu của anh, nguyên văn>" (giờ) · được làm: <việc cụ thể> · không gồm: <...>>

## Xong khi
- [ ] <đầu ra 1 kiểm được> · bằng chứng: <đường dẫn hay lệnh kiểm>
- [ ] <đầu ra 2> · bằng chứng:
```

Mục `## Uỷ quyền cho việc này` (kit 1.16): anh nói cho phép điều gì trong việc này ("commit luôn", "cứ duyệt lô Karen") thì chép nguyên văn vào đây, và chép vào phiếu giao bước liên quan, để các chat và bot sau không hỏi lại. Chỉ có hiệu lực trong việc này, đúng phạm vi câu của anh, hết khi việc đóng; không suy rộng, không tự thêm dòng nếu anh chưa nói. Câu loại D, `main`, `approve` và ghi ra hệ thống ngoài vẫn hỏi từng lần.

Mục `## Xong khi` (kit 1.10) là danh sách kiểm được, không phải câu chung chung: mỗi dòng một đầu ra, đánh `[x]` và ghi bằng chứng khi xong. `kit/kiem_treo.py xong` đọc mục này trước khi cho đóng việc. Item Orca của việc ghi cùng nội dung vào `--done-means`.

Việc chỉ một bước: vẫn ghi kế hoạch một dòng, để anh hỏi "tới đâu rồi" là trả lời được.

## Bước 4: xác nhận

Trả lời anh 1–2 câu: giao cho ai, theo thứ tự nào, anh sẽ được gọi ở cổng nào. Anh không phản đối hoặc nói "ok" thì sang `jarvis-dieu-phoi`. Việc chỉ một bước và rõ bot: giao luôn, không chờ xác nhận.
