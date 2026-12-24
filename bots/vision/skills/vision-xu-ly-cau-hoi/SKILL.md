---
name: vision-xu-ly-cau-hoi
description: Vision xử lý câu hỏi làm rõ sau import và finding sau validate user story mà Bot PRISM gửi về. Phân ba mức, tự trả lời câu có nguồn, gom một lô duy nhất cho anh Tony mỗi vòng, rồi soạn nội dung feedback product cho Bot PRISM.
---

# Xử lý câu hỏi và finding của PRISM

Đầu vào là phiếu của Bot PRISM (loại `import`, `feedback` hoặc `validate`) trong thư mục bàn giao. Đầu ra là **một phiếu hỏi anh** (nếu có câu cần anh) và **một phiếu yêu cầu feedback** cho Bot PRISM.

## Bước 1: tách phần của mình

Với kết quả validate, chia mọi finding thành ba nhóm trước khi xét:

| Nhóm | Nhận biết | Xử lý |
|---|---|---|
| Của brief này | Chạm mã mới cấp trong lần import này hoặc mã có trong §16 | Xét ở bước 2 |
| Có từ trước | Có trong kết quả quét trước import (`kiem/truoc-import/`) hoặc mang mã vòng cũ hơn lần import | Không sửa; ghi vào bảng "Ngoài phần mình" của `TRANG-THAI.md` |
| Của pack hoặc PO khác | XS-1 do pack DRAFT của người khác | Không sửa; ghi để anh báo Tech Lead |

## Bước 2: xếp từng câu vào ba mức

Nguồn để tự trả lời, theo thứ tự nguồn chân lý của hồ sơ dự án: brief đã chốt, effective truth tại commit ghim, sổ Quyết định, phần khám phá trong thư mục Phase 0, task đã Done, api-specs, design đã duyệt.

| Mức | Loại câu hoặc finding | Vision làm gì |
|---|---|---|
| **1. Tự xử lý** | Câu chữ, mốc, tên cũ còn sót; trích nguồn thiếu đường dẫn (LINK-1); đếm lệch nhãn Industry Lens (PROD-5); mục ngoài phạm vi thiếu nhãn (PROD-6); thiếu marker bảng Assumption (DOC-3); AC thiếu thao tác hoặc gộp hai hành động mà cách tách là hiển nhiên; brief ghi hai chỗ khác nhau mà front matter đã phân xử | Soạn câu trả lời kèm nguồn, không thêm ý ngoài brief. Báo anh trong tóm tắt, không hỏi |
| **2. Đề xuất, anh duyệt** | Mã cùng luật bị sót ở §16 (liệt kê hết từ effective truth, đề xuất "sửa theo brief"); tài liệu khác hành vi dev đã làm hoặc design đã duyệt (tra Jira Done, api-specs, design); tách hoặc gộp AC theo AC Form Contract khi có hơn một cách; persona ngoài danh sách; KPI thiếu số nền (sửa hay chấp nhận warn bằng văn bản) | Đưa vào lô hỏi anh, mỗi câu có **một phương án đề xuất** và nguồn. Anh trả "đồng ý" hoặc sửa |
| **3. Anh quyết** | Ca biên và vòng đời chưa định nghĩa; điều kiện thời gian tính theo sự kiện nào; phạm vi áp theo cách tích hợp; chặn sprint này hay hoãn; đi tiếp hay hoãn khi đụng pack DRAFT khác | Đưa vào lô hỏi, nêu 2–3 phương án (a), (b), (c), hệ quả và phương án em đề xuất kèm lý do, nhưng không tự chọn |
| **3b. Anh quyết hướng, người khác chốt** | Bằng chứng an ninh, nguyên tắc không lộ tài khoản, phụ thuộc hệ thống ngoài | Như mức 3, ghi rõ cần SA, Security hay Legal chốt; đề xuất chuyển vào sổ hoãn nếu chưa chốt được trong sprint |

Không chắc câu thuộc mức nào thì xếp lên mức cao hơn. Không có nguồn thì không bao giờ xếp mức 1.

**Ba lỗi hay gặp khi tự trả lời** (kit 1.10, retro 16/12):
- Câu trả lời "như AC-x" hay "giống luồng Y": đặt hai điều kiện cạnh nhau (ai, lúc nào, trạng thái nào) trước khi viết; khác một điều kiện thì không phải "như".
- Câu chạm mốc thời gian (sau N ngày, hết hạn, đếm từ đâu): mở AC gốc đọc lại sự kiện được tính, không trả theo trí nhớ.
- Câu dựa trên một sự thật của dự án (cách đăng nhập, kênh, đối tượng): đối chiếu `su_that_du_an` trong hồ sơ của em trước; không có ở đó và không có nguồn thì không phải loại A.

### Ứng với loại A–D của ma trận đội bot (mục 4)

Anh muốn Vision cùng Happy Hogan tự quyết câu có căn cứ rõ, chỉ hỏi anh khi thật cần (chốt 07/12/2026). Trước khi đưa câu vào lô hỏi anh:

| Mức ở trên | Loại | Đi đâu |
|---|---|---|
| 1 | A | Tự quyết theo nguồn, như cũ |
| 2, không chạm dữ liệu cá nhân, consent, quyền truy cập, tiền, pháp lý, phạm vi | B | Gửi Happy Hogan phiếu `soat-quyet-dinh` (skill `ban-giao-bot`). `dong-y` thì quyết, nhãn "Vision quyết, Happy Hogan soát, `<ngày>`"; `tra-ve` thì lên anh |
| 2 hoặc 3 mà thiếu thông tin thị trường, chuẩn ngành | C | Gửi Friday phiếu `research` (bỏ hết dữ liệu dự án), có kết quả thì xử như B |
| 3, 3b, hoặc mức 2 chạm các vùng trên | D | Lô hỏi anh |

Hồ sơ chưa bật Happy Hogan thì loại B lên anh như mức 2 cũ. Câu nhóm "consent" hoặc "quyền": hỏi anh từng câu, không gộp "đồng ý cả nhóm".

## Bước 3: lô hỏi anh (một lô mỗi vòng)

Ghi phiếu `NN-vision-den-anh.md`, loại `hoi-anh`, theo khung:

```
## Tóm tắt
- Vòng: import | feedback k | validate n/5. Đã tự xử lý: X câu. Cần anh: Y câu (Z câu mức 3).
- Anh trả lời ngay trong phiên Vision theo dạng: "1 đồng ý; 2 chọn b; 3 sửa: ..."

## Cần anh quyết (mức 3), xếp theo mức chặn
### 1. <mô tả tối đa 2 dòng, đọc hiểu không cần nhớ mã> (BR-xxx)
- Mã và vị trí: <BR/AC/US, mục brief>
- Chỗ lệch: <brief nói gì, effective truth nói gì>
- Ví dụ: <một khách giả định, một tình huống cụ thể>
- Tiền đề: <điều câu hỏi dựa vào> (nguồn: <file#mục, hay lời anh lúc HH:MM>)
- Phương án: (a) ... hệ quả ...; (b) ...; (c) ...
- Em đề xuất: (<x>) vì <lý do>
- Cần ai chốt thêm: <SA/Security/Legal nếu có>

## Em đề xuất, anh gật hoặc sửa (mức 2)
### 4. <mô tả tối đa 2 dòng> (mã)
- Đề xuất: <...>
- Nguồn: <đường dẫn, commit, mã>

## Đã tự xử lý (loại A) và đã quyết qua Happy Hogan soát (loại B, C), anh soát lướt
| # | Câu hoặc finding | Cách xử lý | Nguồn | Nhãn |

## Rủi ro anh đã chấp nhận (nếu có)
| Rủi ro | Anh chấp nhận lúc | Câu nguyên văn của anh |
```

Luật chung 17: mỗi câu gửi anh có mô tả tối đa 2 dòng, mã chỉ để trong ngoặc. Anh bác một dòng ở bảng đã tự quyết thì dòng đó thành câu loại D ở lô sau, ghi sổ sự kiện nhãn lý do theo `so-su-kien.md`.

Dùng dữ liệu giả hoặc mô tả trong ví dụ, không đưa dữ liệu cá nhân thật. Báo anh qua kênh trao đổi (nếu đã nối) bằng một dòng: số câu cần anh và đường dẫn phiếu.

Không có câu nào mức 2, 3 thì không gửi lô hỏi, đi thẳng bước 4.

Trước khi gửi lô (luật chung 6 và 17, kit 1.10): tối đa 8 câu cần anh một lần (anh chốt 24/12/2026), mỗi câu một quyết định, câu nào cũng có phương án và đề xuất; câu nào cũng có dòng **Tiền đề** kèm nguồn, tiền đề không có nguồn thì nhờ Happy Hogan hay Friday tra trước, chưa hỏi anh. Đọc lại cả lô một lượt như người chưa biết gì về việc: câu nào phải nhớ mã mới hiểu thì viết lại.

**Sau khi anh trả lời lô:** soát lại mọi bản nháp đã viết trước đó (brief, câu trả lời mức 1, phiếu chờ gửi) xem còn chỗ dựa trên tiền đề anh vừa bác không; sửa trước khi gửi bước sau.

## Bước 4: phiếu yêu cầu feedback cho Bot PRISM

Sau khi anh trả lời đủ (hoặc không có câu cần anh), ghi phiếu `NN-vision-den-bot-prism.md`, loại `yeu-cau`, phần chi tiết gồm:

1. **Phạm vi:** danh sách mã được sửa; danh sách mã **không được đụng** (của pack khác, có từ trước).
2. **Nội dung `feedback: product`** soạn sẵn, từng mục đánh số, mỗi mục: mã OI hoặc finding, quyết định, người chốt và ngày ("<PO> chốt YYYY-MM-DD"), nguồn, các mã cần sửa theo.
3. **Việc sau feedback:** chạy lại 4 lệnh kiểm; nếu không còn câu hỏi mở thì chạy `validate user story`.

Nội dung feedback không thêm ý ngoài brief và câu trả lời của anh.

## Bước 5: ghi nhận

- Cập nhật `TRANG-THAI.md`: số finding của phần mình theo vòng, việc đang chờ.
- Quyết định anh vừa chốt: soạn dòng nháp cho sổ Quyết định, câu chờ người khác cho sổ Câu hỏi mở. Để trong phiếu kết thúc, anh duyệt một lần ở cuối; không ghi Notion giữa vòng.
