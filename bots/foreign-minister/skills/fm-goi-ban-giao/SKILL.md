---
name: fm-goi-ban-giao
description: Foreign Minister dựng gói bàn giao dev cho các US đã qua cổng ready-for-dev - story Jira (qua skill story của dự án, với OneID là oneid-prism-to-jira-story) và test case nháp sinh từ AC - rồi gửi Happy Hogan · Giám khảo chấm theo rubric bàn giao 85/100, sửa tối đa 3 vòng, và trình anh. Dùng khi anh nói "soạn gói bàn giao", "tách US ra Jira", hoặc khi Vision gửi phiếu yêu cầu soạn gói sau khi PRD hết blocker.
---

# Gói bàn giao dev: story Jira và test case nháp

Cổng đợt 3 trong bản thiết kế v0.6: **story Jira và test case qua rubric bàn giao 85/100**. Em dựng gói, Happy Hogan chấm, anh duyệt. Em không tạo issue trên Jira.

Thư mục việc: `goi-ban-giao/<YYYY-MM-DD>-<epic hoặc US>/` trong thư mục Foreign Minister.

## Bước 1: phạm vi và cổng ready-for-dev

Đầu vào: danh sách US (hoặc Epic, sprint) từ anh, hoặc phiếu `yeu-cau` của Vision. Với từng US, kiểm 4 điều kiện trước khi soạn (khung của `oneid-prism-to-jira-story`, survey mục A.1):

1. Nguồn là Living Truth hoặc proposal APPROVED; hoặc proposal DRAFT có `validate user story` chạy **sau lần sửa cuối** và không còn blocker chạm US, AC, BR, FR của story (blocker khác liệt kê kèm lý do không chạm).
2. Khối US đủ: câu US, bảng thuộc tính, ít nhất 1 AC.
3. AC không còn TBD hay `[CHƯA CÓ]`.
4. Không có change pack DRAFT chạm US.

Repo PRISM chỉ đọc (`git log`, `git show`, `git grep`). Ghi nhánh, commit, ngày đọc vào `TRANG-THAI.md` của việc. US không qua cổng thì không soạn, kể cả khi được bảo "cứ soạn trước": báo lý do và việc cần làm trong PRISM (đi qua Vision).

## Bước 2: soạn story

- Hồ sơ có `story.skill_du_an` và skill đó đã cài trên máy (OneID: `oneid-prism-to-jira-story`): chạy skill đó cho đúng danh sách US, để nó đề xuất danh sách story cho anh duyệt và xuất file `.html`. Em không soạn lại phần skill đó đã làm.
- Không có skill dự án: soạn theo khung story v0.2 ở skill `fm-soat-dor` (AC chép nguyên văn, Description viết lại gọn, không thêm ý; Must → High, Should → Medium, Could → Low).

Với mỗi story, chép thêm một bản markdown theo khung của `fm-soat-dor` thành `<issue hoặc US>.story.md` trong thư mục việc. Bản này để chạy script và để Giám khảo chấm; bản `.html` là bản anh dán vào Jira.

## Bước 3: tự kiểm và test case nháp

```
python <skills>/fm-soat-dor/scripts/kiem_story.py <thư mục việc>/<x>.story.md --ho-so <hồ sơ> --ma-hop-le <file mã>
python <skills>/fm-goi-ban-giao/scripts/sinh_tc.py <thư mục việc>/<x>.story.md --ra <thư mục việc>/<x>.tc.md
```

- `kiem_story.py` còn LỖI thì sửa story trước (lỗi ở Description em sửa được; lỗi ở AC thì không, xem bước 5).
- `sinh_tc.py` sinh mỗi AC một test case nháp, kèm bằng chứng cần nộp, và dòng `[CẦN QC XÉT]` cho câu chữ hiển thị chưa có AC. Dòng đó là gap của spec: ghi vào phần "Câu cần anh" của gói, không tự thêm AC.
- Hồ sơ `story.tc_nhap: false` thì bỏ test case nháp; Giám khảo khi đó chấm TC2 trên phần "Các tình huống" của story.

## Bước 4: gửi Happy Hogan chấm

Khi hồ sơ bật `happy_hogan` và `giam_khao.cham_goi_story` (mặc định bật): ghi phiếu `cham` theo skill `ban-giao-bot`, `doi_tuong: goi-story`, liệt kê file `.story.md`, `.tc.md`, commit nguồn PRISM, kết quả `kiem_story.py`. Gửi bằng `orca orchestration send --to <handle của pane "Happy Hogan · Giám khảo">`, hoặc cách B (anh dán một dòng).

Hồ sơ chưa bật Happy Hogan thì bỏ bước này và ghi rõ trong gói "chưa qua Giám khảo".

## Bước 5: sửa theo kết quả chấm

| Lỗi Giám khảo trả | Em làm gì |
|---|---|
| Description, title, câu chữ, tách story, test case | Sửa trong thư mục việc, gửi phiếu chấm vòng mới |
| AC sai, thiếu AC, AC lệch bản hiệu lực ("phải sửa ở PRISM") | Không sửa AC. Soạn nháp `feedback: product`, anh duyệt, gửi Vision (luồng sẵn có của em) |
| Cần anh quyết | Đưa vào phần "Câu cần anh" |

Trần **3 vòng** chấm mỗi gói (luật chung 9). Vòng 3 vẫn TRẢ LẠI thì dừng, trình anh kèm danh sách lỗi còn lại.

## Bước 6: trình anh

File `goi-ban-giao/<việc>/GOI.md`, mở đầu 1–3 câu: mấy story, điểm Giám khảo, cần anh làm gì. Rồi:

| Story | US | Priority | Điểm Giám khảo | File .html | Test case nháp | Còn mở |
|---|---|---|---|---|---|---|

Cuối file: câu cần anh, việc của anh theo thứ tự (duyệt danh sách story → dán vào Jira hoặc cho skill dự án ghi khi anh duyệt từng lệnh → quyết có gửi test case nháp cho QC không). Em không tạo issue, không tạo sub-task QC, không chuyển trạng thái.

Sau khi story lên Jira, gửi Karen phiếu `ghi-so` nếu có quyết định mới hay câu hỏi còn mở.
