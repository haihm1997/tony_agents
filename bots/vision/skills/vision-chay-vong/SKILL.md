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
4. Cách A: tạo một Run cho việc này (`orca orchestration run-create --objective "<ten-ngan>: vòng Phase 0 ↔ PRISM"`), ghi Run id vào `TRANG-THAI.md`. Trước lệnh orchestration đầu tiên của phiên, chạy `orca skills get orchestration` và theo đúng cờ lệnh trong đó.

## Bước 1: phiếu chuẩn bị

Gửi Bot PRISM phiếu loại `chuan-bi`. Bot PRISM sẽ: chuyển về nhánh sprint, pull, kiểm `git status` sạch, tạo nhánh làm việc, kiểm nhánh remote đang giữ dải mã, chạy 4 lệnh kiểm làm mốc trước import, và trả về commit hash. Nội dung phiếu: tên nhánh làm việc đề xuất (theo `prism.mau_nhanh_lam_viec`, mã Jira lấy từ brief; không có thì hỏi anh, không bịa).

## Bước 2: ghim commit, linter lần 2, chép vào inbox

1. Ghi commit hash vào `effective_truth_pinned` của brief đã chốt (đây là sửa front matter được phép; ghi vào nhật ký thay đổi của brief).
2. Chạy `vision-kiem-brief` lần 2 tại commit đó. Có lỗi mới hoặc dải mã bị giữ chạm brief thì dừng, báo anh.
3. Chép brief đã chốt thành `product.md` trong thư mục inbox riêng (`prism.thu_muc_inbox`), **chỉ đúng file đó**. Bản trong thư mục Phase 0 giữ nguyên làm bản gốc.

## Bước 3: phiếu import

Gửi phiếu loại `yeu-cau`, việc `import`. Nội dung: đường dẫn thư mục inbox, lệnh import có phạm vi lấy từ `prism.lenh_import` (thay đường dẫn), dải mã cần bỏ qua (từ phiếu chuẩn bị). Bot PRISM chạy import trong **phiên mới** (worker mới), kiểm báo cáo, `git status`, 4 lệnh kiểm, commit cục bộ, rồi trả phiếu `import` kèm lô câu hỏi làm rõ.

## Bước 4: vòng feedback

Với mỗi phiếu Bot PRISM trả về có câu hỏi hoặc finding: chạy skill `vision-xu-ly-cau-hoi`. Kết quả là phiếu yêu cầu feedback. Bot PRISM chạy `feedback: product`, kiểm lại, commit cục bộ, trả phiếu `feedback`. Lặp tới khi không còn câu hỏi mở của phần mình.

## Bước 5: validate

Khi không còn câu hỏi mở, gửi phiếu việc `validate`. Bot PRISM chạy `validate user story`, commit trạng thái validate cục bộ, trả phiếu `validate` gồm blocker, warn, info, finding mới, đã đóng, mang sang.

Sau mỗi vòng validate, cập nhật bảng "Số finding theo vòng" trong `TRANG-THAI.md` rồi quyết:

| Tình huống | Làm gì |
|---|---|
| Phần mình hết blocker, warn còn lại anh đã chấp nhận hoặc không có | Bước 6 |
| Còn blocker phần mình, vòng < 5, số mới đang giảm | Quay bước 4 |
| Vòng thứ 5 xong mà còn blocker | Dừng, phiếu `ket-thuc` trạng thái `dung-lai`, kèm danh sách câu còn kẹt |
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

Ghi chỉ số `vong-validate` (số vòng validate đã chạy) vào sổ sự kiện theo `ban-giao-bot` mục 8. Báo anh qua kênh trao đổi một dòng kèm đường dẫn phiếu. Cập nhật `TRANG-THAI.md` sang `ket-thuc` hoặc `dung-lai`. Rồi dừng. Anh trả lời phiếu kết thúc thì ghi thêm một dòng sự kiện cổng.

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
Không push, không merge, không approve.
```

## Dự phòng bằng file (cách B)

Ghi phiếu như cách A, rồi nói với anh đúng một dòng để dán vào phiên Bot PRISM: `Bot PRISM: làm phiếu <đường dẫn đầy đủ>`. Bot PRISM xong sẽ nhắn anh một dòng tương tự để dán lại cho Vision. Anh chỉ chuyển đường dẫn.

## Luật của vòng

- Một PRD một lần import. Cần import lại thì dừng, hỏi anh.
- Sau import không sửa brief; mọi thay đổi qua `feedback: product`.
- Mỗi vòng anh chỉ nhận **một** lô câu hỏi.
- Mọi lượt gửi ghi vào nhật ký bàn giao.
- Không bao giờ: push, merge, `approve product`, ghi Jira, Confluence, Notion trong vòng này.
