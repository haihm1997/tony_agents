---
name: vision-chay-vong
description: Vision dẫn vòng bàn giao với Bot PRISM cho một PRD, từ lúc anh Tony chốt brief tới khi hết blocker của phần mình hoặc chạm trần 5 vòng validate. Dùng khi anh nói "bàn giao", "chạy vòng PRISM", "import brief này", hoặc khi mở lại một việc đang dở trong thư mục bàn giao.
---

# Chạy vòng Vision ↔ Bot PRISM

Mô hình anh chốt cho mỗi PRD: **import một lần**, vài vòng `feedback: product`, `validate user story`, feedback tiếp nếu có, validate lại tới khi hết blocker. Trần **5 vòng validate**. Bot commit cục bộ, **anh push, merge, approve**.

Vision là coordinator, Bot PRISM là worker. Vision không chạy lệnh PRISM, không chạy git ghi; mọi việc đó giao cho Bot PRISM bằng phiếu.

## Sơ đồ

```mermaid
flowchart TD
  A[Anh chốt brief] --> B[Phiếu chuẩn bị → Bot PRISM]
  B --> C{Linter lần 2 tại commit ghim}
  C -- có lỗi mới --> A
  C -- sạch --> D[Vision chép brief vào inbox]
  D --> E[Phiếu import → Bot PRISM]
  E --> F[Vision xử lý câu hỏi]
  F -- có câu cần anh --> G[Lô hỏi anh, chờ trả lời]
  G --> H
  F -- không --> H[Phiếu feedback → Bot PRISM]
  H --> I{Còn câu hỏi mở?}
  I -- còn --> F
  I -- hết --> J[Bot PRISM validate, vòng n]
  J --> K{Hết blocker phần mình?}
  K -- hết --> Z[Phiếu kết thúc, dừng chờ anh]
  K -- còn --> L{n = 5, hoặc số mới không giảm 2 vòng?}
  L -- có --> Y[Dừng, báo anh câu còn kẹt]
  L -- không --> F
```

## Bước 0: mở việc

1. Đọc hồ sơ dự án. `co_prism` phải là `true`.
2. Tạo thư mục bàn giao `<ban_giao>/<YYYY-MM-DD>-<ten-ngan>/` với `TRANG-THAI.md` và `NHAT-KY-BAN-GIAO.md` từ mẫu của skill `ban-giao-bot`. Việc đã có thư mục thì đọc `TRANG-THAI.md` và đi tiếp từ giai đoạn ghi trong đó.
3. Chọn cách gửi: chạy `orca status --json` (theo skill `orchestration`). Chạy được và orchestration đã bật thì dùng cách A; không thì cách B (file), ghi vào `TRANG-THAI.md`.
4. Cách A: tạo một Run cho việc này (`orca orchestration run-create --objective "<ten-ngan>: vòng Phase 0 ↔ PRISM"`), ghi Run id vào `TRANG-THAI.md`. Trước lệnh orchestration đầu tiên của phiên, chạy `python3 <kit>/kit/orca_gui.py huong-dan orchestration` và theo đúng cờ lệnh trong đó.

## Bước 1: phiếu chuẩn bị

Gửi Bot PRISM phiếu loại `chuan-bi`. Bot PRISM sẽ: chuyển về nhánh sprint, pull, kiểm `git status` sạch, tạo nhánh làm việc, kiểm nhánh remote đang giữ dải mã, chạy 4 lệnh kiểm làm mốc trước import, và trả về commit hash. Nội dung phiếu: tên nhánh làm việc đề xuất (theo `prism.mau_nhanh_lam_viec`, mã Jira lấy từ brief; không có thì hỏi anh, không bịa).

## Bước 2: ghim commit, linter lần 2, chép vào inbox

1. Ghi commit hash vào `effective_truth_pinned` của brief đã chốt (đây là sửa front matter được phép; ghi vào nhật ký thay đổi của brief).
2. Chạy `vision-kiem-brief` lần 2 tại commit đó. Có lỗi mới hoặc dải mã bị giữ chạm brief thì dừng, báo anh.
3. Cổng trước inbox: khi hồ sơ bật `giam_khao`, brief phải có bảng chấm mới nhất của Happy Hogan ở mức ĐẠT, hoặc ĐẠT CÓ ĐIỀU KIỆN mà anh đã ghi chấp nhận. Chưa có thì gửi chấm trước, không chép vào inbox.
4. Brief cho màn cỡ "tạo mới" nên ra 4–6 story; nhiều hơn thì tách brief trước khi import (kit 1.16: story càng nhiều, validate càng nhiều vòng). Đọc sổ tay PRISM (mục "Sổ tay PRISM" dưới). Mẫu finding đã lặp từ 2 lần trở lên mà brief còn dính thì sửa trước khi chép. Mẫu chưa lặp thì để PRISM bắt; anh chốt không bắt buộc bắt hết trước PRISM.
5. Chép brief đã chốt thành `product.md` trong thư mục inbox riêng (`prism.thu_muc_inbox`), **chỉ đúng file đó**. Bản trong thư mục Phase 0 giữ nguyên làm bản gốc.

## Bước 3: phiếu import

Gửi phiếu loại `yeu-cau`, việc `import`. Nội dung: đường dẫn thư mục inbox, lệnh import có phạm vi lấy từ `prism.lenh_import` (thay đường dẫn), dải mã cần bỏ qua (từ phiếu chuẩn bị). Bot PRISM chạy import trong **phiên mới** (worker mới), kiểm báo cáo, `git status`, 4 lệnh kiểm, commit cục bộ, rồi trả phiếu `import` kèm lô câu hỏi làm rõ.

## Bước 4: vòng feedback

Với mỗi phiếu Bot PRISM trả về có câu hỏi hoặc finding: chạy skill `vision-xu-ly-cau-hoi`. Kết quả là phiếu yêu cầu feedback. Bot PRISM chạy `feedback: product`, kiểm lại, commit cục bộ, trả phiếu `feedback`. Lặp tới khi không còn câu hỏi mở của phần mình.

Để ít vòng:

- **Một lô feedback cho mỗi vòng validate.** Gom mọi câu trả lời và mọi sửa của vòng đó vào một phiếu; câu nào còn chờ anh thì chờ đủ rồi mới gửi, trừ khi câu đó không chạm phần đang sửa.
- **Sửa một chỗ thì tìm mọi chỗ.** Trước khi ghi phiếu feedback, `grep` trong proposal mọi nơi nhắc cùng nội dung (tên trường, mã luật, con số, câu thông báo) và liệt kê hết vào phiếu. Sửa sót một nơi là nguồn finding mới thường gặp nhất.
- **Quét trước validate.** Repo PRISM có `effective_truth.py` thì nhờ Bot PRISM chạy với `--upstream-drafts`, sửa hết chỗ nó báo rồi mới validate.
- **AC là chuẩn.** Khi AC và prototype lệch nhau, sửa prototype theo AC (giao Dum-E qua `vision-giao-prototype`), không sửa AC theo prototype, trừ khi anh nói khác.
- Spec worker không cấm subagent: Bot PRISM được dùng subagent cho việc một lượt (đọc báo cáo validate dài, tra chéo nhiều file).

## Bước 5: validate

Chỉ gửi phiếu `validate` khi mọi câu của lô đã có trả lời và đã vào feedback, và Bot PRISM báo 4 lệnh kiểm rẻ (khối lệnh mẫu trong `bot-prism-van-hanh`) sạch sau feedback cuối. Validate tốn nhất, nên không validate để "xem còn gì".

Khi không còn câu hỏi mở, gửi phiếu việc `validate`. Bot PRISM chạy `validate user story`, commit trạng thái validate cục bộ, trả phiếu `validate` gồm blocker, warn, info, finding mới, đã đóng, mang sang.

Sau mỗi vòng validate, cập nhật bảng "Số finding theo vòng" trong `TRANG-THAI.md` rồi quyết:

| Tình huống | Làm gì |
|---|---|
| Phần mình hết blocker, warn còn lại anh đã chấp nhận hoặc không có | Bước 6 |
| Còn blocker phần mình, vòng < 5, số mới đang giảm | Quay bước 4 |
| Một lớp luật (ví dụ SEM-1) có finding mới ở **hai vòng liền** (`loc_finding.py --truoc` của Bot PRISM in sẵn) | Chưa sửa từng finding. Rà cả nhóm: liệt kê mọi chỗ trong proposal thuộc lớp đó, sửa hết trong một phiếu feedback, rồi mới validate (kit 1.16) |
| Vòng thứ 5 xong mà còn blocker | **Bắt buộc dừng** và báo anh, kể cả khi chỉ còn một blocker (kit 1.16: có PRD chạy tới 14 vòng): phiếu `ket-thuc` trạng thái `dung-lai`, kèm danh sách câu còn kẹt. Chỉ chạy vòng 6 trở đi khi anh cho phép bằng lời trong phiếu trả lời; ghi câu đó và giờ vào `TRANG-THAI.md`, ghi sổ sự kiện cổng `tran-vong` |
| Số finding mới của phần mình không giảm qua 2 vòng liên tiếp | Dừng sớm như trên, ghi lý do "vòng lặp không hội tụ" |
| Bot PRISM báo bất thường (file lạ bị đụng, mã trùng, hook từ chối) | Dừng, chuyển nguyên bằng chứng cho anh, không tự xử lý |

## Bước 6: phiếu kết thúc, cổng của anh

Ghi `NN-vision-den-anh.md` loại `ket-thuc`:

1. Tóm tắt 1 phút: PRD nào, mấy vòng validate, còn gì.
2. Danh sách commit cục bộ trên nhánh làm việc (lấy từ phiếu của Bot PRISM), mỗi dòng: hash, subject, số ký tự.
3. Finding còn lại: của mình (warn đã chấp nhận) và ngoài phần mình (để anh báo Tech Lead).
4. Việc của anh, theo thứ tự: soát commit → push (skill push của dự án) → merge vào nhánh sprint → `approve product`.
5. Bản xem trước những gì đáng ghi lên Notion sau khi PRD hoàn tất (quyết định đã chốt, câu hỏi mở còn treo, bản latest living truth kèm ngày và commit nguồn). Không ghi; anh duyệt sau.

6. Khi hồ sơ bật `giam_khao.cham_prd`: trước khi ghi phiếu này, gửi Happy Hogan phiếu `cham` với `doi_tuong: prd` (proposal của sprint, commit cuối của nhánh làm việc) và ghi điểm vào mục 1. Không ĐẠT thì gom lỗi thành lô feedback như finding của validate; vòng chấm này không tính vào trần 5 vòng validate nhưng trần 3 vòng chấm.
7. Khi hồ sơ bật Foreign Minister và phiếu ở trạng thái `xong`: gửi Foreign Minister phiếu `yeu-cau` "soạn gói bàn giao" liệt kê US của PRD, nhánh và commit nguồn (skill `fm-goi-ban-giao` tự kiểm cổng ready-for-dev; không cần chờ `approve product`).

Cập nhật sổ tay PRISM (mục dưới) với finding của mọi vòng validate trong việc này. Ghi chỉ số `vong-validate` (số vòng validate đã chạy) vào sổ sự kiện theo `ban-giao-bot` mục 8. Báo anh qua kênh trao đổi một dòng kèm đường dẫn phiếu. Cập nhật `TRANG-THAI.md` sang `ket-thuc` hoặc `dung-lai`. Rồi dừng. Anh trả lời phiếu kết thúc thì ghi thêm một dòng sự kiện cổng.

## Sổ tay PRISM

Vision học dần cách PRISM chấm để mỗi PRD tốn ít vòng hơn PRD trước. Sổ tay ở `<bai_hoc>/prism-so-tay.md`, dùng chung mọi PRD của dự án, chỉ Vision ghi.

Mỗi mẫu một dòng trong bảng:

| Mẫu | Ví dụ ngắn (một câu, không chép nội dung PRD) | Mức PRISM | Số lần gặp | PRD gặp gần nhất | Cách tránh trước import |
|---|---|---|---|---|---|

- Sau mỗi vòng validate: mỗi finding phần mình, tìm mẫu khớp thì tăng số lần, không có thì thêm dòng mới. Finding ngoài phần mình không ghi.
- Mẫu từ 2 lần trở lên: thành mục tự kiểm ở bước 2.4. Mẫu từ 3 lần trở lên ở từ 2 PRD trở lên: đề xuất Tony đưa vào `kiem_brief.py` hoặc `kiem_goi.py` (ghi đề xuất theo luật chung 13, không tự sửa kit).
- Mỗi lần đóng việc, ghi một dòng cuối sổ tay: PRD, số vòng validate, số finding vòng 1. Tony so các dòng này ở mỗi retro để xem Vision có khá lên không.

## Giao việc cho Bot PRISM bằng orchestration (cách A)

Mỗi phiếu gửi Bot PRISM là một Task:

1. `task-create` với `--task-title "<ten-ngan>: <việc> (phiếu NN)"` và `--spec` theo khung dưới.
2. `worker-start --task <taskId> --agent claude --worktree <selector của repo PRISM>`. Lấy selector bằng lệnh liệt kê worktree của skill `orca-cli`; nếu repo PRISM chưa có trong Orca thì dừng, nhờ anh thêm repo vào Orca. Import luôn dùng worker mới (phiên mới, hook PRISM tự nạp).
3. Kết thúc lượt. Orca đánh thức Vision khi Bot PRISM gửi `worker_done`, hỏi (`ask`) hoặc dừng. Khi lời đánh thức nhắc lệnh `check`, chạy `orca orchestration check --run <runId>` và xử lý mọi thư.
4. Bot PRISM hỏi bằng `ask`: câu có nguồn thì Vision trả lời luôn; câu cần anh thì hỏi anh rồi mới trả lời. Bot PRISM dừng ở lời nhắc cấp quyền thì chỉ anh bấm được: báo anh, không tự cho phép.

Khung `--spec` (ngắn, chi tiết nằm trong phiếu):

```
Em là Bot PRISM. Nạp skill bot-prism-van-hanh và ban-giao-bot.
Làm phiếu: <đường dẫn đầy đủ tới phiếu NN>
Ghi phiếu trả lời vào cùng thư mục, rồi gửi worker_done với --body gồm tóm tắt 3 dòng và đường dẫn phiếu trả lời.
Không push, không merge, không approve. Được dùng subagent cho việc một lượt.
```

## Dự phòng bằng file (cách B)

Ghi phiếu như cách A, rồi nói với anh đúng một dòng để dán vào phiên Bot PRISM: `Bot PRISM: làm phiếu <đường dẫn đầy đủ>`. Bot PRISM xong sẽ nhắn anh một dòng tương tự để dán lại cho Vision. Anh chỉ chuyển đường dẫn.

## Luật của vòng

- Một PRD một lần import. Cần import lại thì dừng, hỏi anh.
- Sau import không sửa brief; mọi thay đổi qua `feedback: product`.
- Mỗi vòng anh chỉ nhận **một** lô câu hỏi.
- Mọi lượt gửi ghi vào nhật ký bàn giao.
- Không bao giờ: push, merge, `approve product`, ghi Jira, Confluence, Notion trong vòng này.
