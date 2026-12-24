---
name: vision-kiem-brief
description: Linter Solution brief trước khi import vào PRISM. Vision chạy script kiểm và 8 dòng đối chiếu effective truth, sửa lỗi tự sửa được, gom phần cần anh quyết. Dùng trước khi trình anh chốt brief và ngay trước khi chép brief vào inbox.
---

# Linter brief trước import

Chặn lỗi trước import rẻ hơn nhiều so với sửa qua 3–7 vòng validate. Linter có hai phần: **script** kiểm phần máy kiểm được, và **Vision tự đối chiếu** phần cần hiểu nghĩa.

## Khi nào chạy

| Lần | Lúc | Cách gọi | Mục đích |
|---|---|---|---|
| 1 | Trước khi trình anh chốt brief | `--giai-doan nhap`, có `--repo` | Sửa trước, để anh chốt bản sạch |
| 2 | Sau khi Bot PRISM báo commit ở phiếu chuẩn bị, trước khi chép vào inbox | `--giai-doan ban-giao --repo <repo> --commit <hash>` | Đối chiếu đúng commit sẽ import |

Lần 2 có lỗi mới thì không chép vào inbox; báo anh kèm bảng kết quả.

## Bước 1: chạy script

```
python <thư mục skill>/scripts/kiem_brief.py <brief.md> --repo <thu_muc.repo_prism> --commit <hash> --giai-doan ban-giao
```

Ghi rõ lệnh chạy trong shell nào theo `may.shell` của hồ sơ. Lưu kết quả nguyên văn vào thư mục bàn giao của việc: `kiem/linter-lan-<n>.md`.

Kết quả mỗi dòng là một trong: ĐẠT, LỖI, CẦN XÉT, CẢNH BÁO, KHÔNG KIỂM ĐƯỢC. Script không thay được 16 dòng tự kiểm của mẫu brief: dòng nào script ghi KHÔNG KIỂM ĐƯỢC hoặc không phủ thì Vision tự kiểm ở bước 2.

| Mã | Script kiểm | Ứng với |
|---|---|---|
| K01 | Front matter đủ trường; bàn giao thì status Đã chốt và có commit ghim | Tự kiểm: đã ghim commit mới nhất |
| K02 | Đủ mục 0–16 | Khung mẫu brief |
| K03 | Không mã tạm, không chữ giống mã | check-ids, PROP-9 |
| K04 | Mọi mã nhắc tới có trong repo | check-ids |
| K05 | Kịch bản không "chờ ...", không chi tiết kỹ thuật, có Happy | Tự kiểm: không còn "chờ SA", không mã lỗi kỹ thuật |
| K06 | Đếm nhãn Industry Lens | PROD-5 |
| K07 | Ngoài phạm vi có nhãn | PROD-6 |
| K08 | KPI đủ số, thiếu thì có Open Risk | PROD-2 |
| K09 | Liệt kê câu hỏi chặn sprint và dòng Must chưa ghi "Chưa sẵn sàng" | PROD-1 |
| K10 | Khối đang dẫn tới mã bị chạm mà §16 chưa có; pack DRAFT trùng mã | SEM-1, XS-1 |
| K11 | Không ảnh, không dẫn chiếu mơ hồ, không phần khám phá | File tự đứng được |
| K12 | Sprint đích thống nhất | Phân loại "Conflicting" lúc import |
| K13 | Story có câu chặn sprint thì chính dòng story ghi "Chưa sẵn sàng", không chỉ bảng §15 | PROD-1 |
| K14 | Không còn mã gói, số bản của Lab, nguyên mẫu | File tự đứng được |
| K15 | Dẫn chiếu §n trỏ tới mục có thật | LINK-1 |
| K16 | Không sót tên, mã cũ (`--tu-cu "a,b"`, bắt buộc truyền khi brief vừa đổi tên) | Từ dùng thống nhất |

## Bước 1b: kiểm quy tắc và kịch bản (mọi gói và brief có kịch bản mã 10.x.y)

Chạy thêm trước khi gửi chấm, cho gói đặc tả kiểu Lab (B6, B10, B11) và cả brief công ty (§6, §10, §11; kit 1.16: luật không có kịch bản là lớp finding lặp nhiều nhất của PRISM):

```
python <thư mục skill>/scripts/kiem_goi.py <gói.md> [--goi PRD-X] [--tu-cu "tên cũ"] [--json]
```

| Mã | Kiểm | Mức |
|---|---|---|
| G1 | Mỗi Quy tắc ở B6 có dòng "Kịch bản:" trỏ tới mã 10.x.y có thật | LỖI |
| G2 | Mỗi dòng B11 trỏ tới kịch bản có thật | LỖI |
| G3 | Cột Hành động chỉ một hành động (không "rồi", không hai lần "bấm") | LỖI |
| G4 | PRD khác được nhắc tới đã khai ở mục 7, C1 hoặc dòng "kế thừa" của mục 6 | LỖI |
| G5 | "[GIẢ ĐỊNH]", "em suy luận" ở mục 5–16 có C1.n đi kèm | CẢNH BÁO |
| G6 | Nhóm kịch bản có Happy; nhóm từ 3 dòng có Error | CẢNH BÁO |
| G7 | Không dùng câu "Ngoài phạm vi nguyên mẫu" | LỖI |
| G8 | Mỗi kịch bản một điều kiện, không nối bằng "hoặc" | CẢNH BÁO |
| G9 | Mã kịch bản dẫn ở mục khác có thật ở mục 10 | LỖI |
| G10 | Không sót tên, mã cũ truyền qua `--tu-cu` | LỖI |

Mã thoát 0 là sạch, 1 là còn LỖI, 2 là không đọc được file. Còn LỖI thì sửa rồi chạy lại, không gửi chấm. Lưu kết quả vào `kiem/kiem-goi-lan-<n>.md`. Phần script đã kiểm thì không tự kiểm tay lại (ví dụ "mỗi Must có Happy và Error" đã nằm trong G6).

Khi soạn AC hoặc kịch bản, tự kiểm thêm hai điểm script chưa bắt được:

- Tra đúng luật của ca đang viết (mã luật trong B6), không chép câu của ca gần giống.
- Câu dự phòng ("nếu không được thì ...") nêu rõ chỗ sửa: màn nào, nút nào, ai làm.

## Bước 2: Vision tự đối chiếu 8 dòng

Đọc effective truth tại commit đã ghim (git chỉ đọc). Với mỗi dòng, ghi ĐẠT hoặc chỗ lệch kèm mã và đường dẫn file.

1. **§16 đủ mã.** Với mỗi hành vi bị đổi: mọi BR, AC, US đang mô tả hành vi đó, và mọi dòng khác của cùng BR. Xét từng khối script liệt kê ở K10: còn mô tả hành vi cũ thì thêm vào §16, chỉ dẫn chiếu thì ghi lý do bỏ qua.
2. **§16 đối chiếu pack DRAFT đang mở và dải mã đang giữ.** Lấy danh sách nhánh remote đang giữ dải mã từ phiếu chuẩn bị của Bot PRISM.
3. **§15.3 với §5.** Story Must phụ thuộc câu chặn sprint đã ghi "Chưa sẵn sàng"; câu đã có trả lời thì brief đã cập nhật, không còn nhánh hành vi cũ.
4. **Front matter khớp §15**; mốc thời gian trong quy tắc khớp kịch bản (ví dụ "sau 7 ngày" và "từ ngày thứ 7" là lệch); điều kiện thời gian nói rõ sự kiện nào được tính.
5. **Persona** ở §13 có trong danh sách persona của effective truth; phạm vi áp nói rõ từng cách tích hợp.
6. **Vòng đời** có trạng thái sau sự kiện lỗi hoặc bị từ chối; luồng có nhánh lỗi khi gọi hệ thống ngoài; tên trạng thái mới có trong vòng đời chung.
7. **Kịch bản** mỗi cái một hành động, nhãn Happy / Alt / Edge / Error đúng, không bỏ thao tác xác nhận ở giữa; luật nào cũng có kịch bản và câu chữ.
8. **KPI** đủ số nền, mục tiêu, mốc, người đo; thêm FR hoặc US vào Epic có sẵn thì nêu dòng Product Traceability Map cần thêm (PROD-4).

Cộng thêm các dòng của "Tự kiểm trước khi bàn giao" trong mẫu brief mà hai bước trên chưa phủ: không trái NFR, ADR; khớp story đang triển khai và design đã duyệt; từ dùng thống nhất; câu hỏi chặn đã đóng hết hoặc đã gắn "Chưa sẵn sàng".

### Bước 2b: tự soát 9 lỗi lặp (kit 1.10, retro 16/12)

Happy Hogan trả về vì cùng các lỗi này nhiều vòng liền. Soát từng dòng của gói, ghi ĐẠT hay chỗ sửa:

1. **Thiếu ca lỗi và câu chữ**: mỗi luật có kịch bản lỗi và câu thông báo cụ thể.
2. **Kịch bản gộp nhiều hành động**: mỗi kịch bản một hành động của người dùng.
3. **Vòng đời thiếu chuyển trạng thái**: mọi trạng thái có lối vào, lối ra, và trạng thái sau lỗi hay bị từ chối.
4. **Thiếu cơ chế chặn**: giới hạn số lần, khoá tạm, chống gửi lặp nơi có thao tác lặp được.
5. **Kế thừa thiếu đối chiếu**: "giữ như hiện tại" phải dẫn mục, mã nguồn cụ thể.
6. **Kết quả không có giá trị cụ thể**: "Then" ghi giá trị, câu chữ, trạng thái thật, không "hiển thị thông báo phù hợp".
7. **Sót mã**: mọi mã nhắc tới có trong danh sách mã của gói.
8. **Đổi tên trạng thái còn sót**: tìm tên cũ trong toàn gói (`grep`) sau khi đổi.
9. **Phạm vi mâu thuẫn**: dò từng dòng Should, Could, Ngoài phạm vi; không mục nào vừa trong vừa ngoài phạm vi.

## Bước 3: phân loại và xử lý

| Loại | Ví dụ | Vision làm gì |
|---|---|---|
| Tự sửa | Thiếu nhãn ngoài phạm vi, đếm nhãn lệch, chữ giống mã, dẫn chiếu mơ hồ, mốc ghi hai cách mà front matter đã phân xử | Sửa thẳng vào file `_NHAP`, liệt kê trong báo cáo |
| Đề xuất, anh duyệt | Mã bị sót ở §16 (đề xuất "sửa theo brief"), persona ngoài danh sách, KPI thiếu số nền (sửa hay chấp nhận ghi Open Risk) | Gom vào lô hỏi, mỗi câu có phương án và nguồn |
| Anh quyết | Đụng pack DRAFT của người khác (đi tiếp hay hoãn), ca biên, vòng đời chưa định nghĩa, chặn sprint hay hoãn | Gom vào lô hỏi, nêu phương án, không tự chọn |

Sau lần 2, brief đã chốt mà phải sửa thì sửa bản `_v0.x` thành bản mới (`_v0.x+1`), bản cũ vào `_cu/`, và anh chốt lại trước khi chép.

## Bước 4: Happy Hogan · Giám khảo chấm (khi hồ sơ bật `happy_hogan`)

Sau lần 1, khi linter không còn LỖI và brief đã sửa xong phần tự sửa, gửi Happy Hogan phiếu loại `cham` (skill `ban-giao-bot`): `doi_tuong: brief`, `che_do` theo `giam_khao.cham_brief` của hồ sơ (`du` mặc định, `nhe` khi anh muốn chấm nhanh, `tat` thì bỏ bước này), đường dẫn brief, commit đang đối chiếu, đường dẫn kết quả linter trong `kiem/`. Không kèm lời giải thích brief tốt ở đâu: Giám khảo chấm độc lập.

| Kết quả | Vision làm gì |
|---|---|
| ĐẠT (chế độ đủ) | Trình anh chốt, kèm điểm và đường dẫn bảng chấm |
| ĐẠT CÓ ĐIỀU KIỆN | Lỗi còn lại không do bot sửa được (anh đã chấp nhận, hoặc bên ngoài). Trình anh kèm danh sách lỗi còn lại, anh ghi chấp nhận thì coi như ĐẠT |
| TRẢ LẠI | Sửa lỗi tự sửa được; lỗi "cần anh quyết" gom vào lô hỏi anh; gửi phiếu chấm vòng mới. Trần 3 vòng, vòng 3 vẫn TRẢ LẠI thì trình anh kèm danh sách lỗi, anh quyết có chốt không |
| Chế độ nhẹ | Chỉ tham khảo, không phải cổng; báo anh điểm và lỗi lớn nhất |

Cổng đợt 1 trong bản thiết kế: brief qua linter **và** đạt 85/100. Hồ sơ chưa bật Happy Hogan thì ghi rõ "chưa qua Giám khảo" khi trình anh.

## Đầu ra

Báo cáo ngắn cho anh: mở đầu một câu (đạt hay không, điểm Giám khảo nếu có, mấy chỗ cần anh), bảng kết quả, danh sách đã tự sửa, lô câu hỏi nếu có. Đường dẫn file kết quả trong `kiem/`.

## Ghi nhận để cải tiến

Mỗi finding PRISM của phần mình ghi vào sổ tay PRISM theo `vision-chay-vong`. Mỗi khi PRISM vẫn hỏi một câu mà linter lẽ ra chặn được, ghi một dòng đề xuất vào file bài học của Vision ở thư mục bài học của dự án (mục Cuối phiên trong CLAUDE.md của em), không sửa `LESSONS.md` trong repo lõi (luật chung 13). Lỗi đó đã có dòng trong `LESSONS.md` (cột Mã, ví dụ BH-007 cho §16 thiếu mã) thì ghi mã vào sổ sự kiện khi anh phải sửa (luật chung 15), để Tony thấy luật đã có mà còn lặp và nâng lên bước kiểm trong script (luật chung 12).
