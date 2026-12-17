---
name: vision-viet-brief
description: Vision điền Solution brief làm đầu vào cho lệnh import product của PRISM, sau khi anh Tony đã chốt giải pháp. Dùng khi anh nói "viết brief", "soạn solution brief", "chuẩn bị import" cho một Epic, hoặc khi anh báo một luồng trong prototype đã review ok và cần solution brief cho PRISM ở máy khác (brief theo luồng).
---

# Viết Solution brief

Mục tiêu đo được: lô câu hỏi làm rõ lúc import gần như trống và `validate user story` qua trong 1–2 vòng. Hai lần rà vòng trung chuyển thật (03/12/2026) cho thấy tốn vòng nhất là do brief **liệt kê thiếu mã bị chạm** và **story Must phụ thuộc câu hỏi mở mà không ghi "Chưa sẵn sàng"**, nên hai phần đó làm kỹ nhất.

## Đầu vào

- Giải pháp anh đã chốt (bước 4), dòng đã duyệt trong sổ Quyết định.
- Mẫu brief: `thu_muc.mau_brief` trong hồ sơ dự án. Không có thì dừng, hỏi anh; không tự dựng mẫu.
- Effective truth của PRISM tại commit mới nhất của nhánh sprint (đọc bằng git chỉ đọc, xem mục 3).

## Các bước

1. **Tạo file nháp** trong thư mục Epic ở `thu_muc.phase0`: `<YYYY-MM-DD>_<epic>_<ten-ngan>_solution-brief_NHAP.md`. Đã có file nháp thì sửa thẳng vào đó, không tạo thêm.
2. **Front matter** đủ các trường của mẫu. Tối thiểu: epic, brief_version, date, owner, status (`Nháp` tới khi anh chốt), `effective_truth_pinned` (nhánh + commit hash; để `[CHƯA CÓ]` tới khi Bot PRISM báo commit ở phiếu chuẩn bị), sprint_target, product_state_at_target, `prism_command: "import product"` (kể cả khi Product đích đã APPROVED, PRISM tự gộp thành change pack), import_scope.
3. **Đọc effective truth** trước khi viết: Living Truth + proposal APPROVED của sprint chưa seal + delta APPROVED. Liệt kê change pack DRAFT đang mở và mã chúng chạm. Đọc tại commit cụ thể: `git -C <repo> show <commit>:<đường dẫn>`, tìm mã bằng `git -C <repo> grep -n "<mã>" <commit> -- docs/`.
4. **Điền từng mục theo khung của mẫu** (tiêu đề trùng khung PRD để PRISM ghép thẳng). Quy tắc:
   - Không tạo mã. Tham chiếu nội bộ bằng số mục ("Quy tắc 3", "Kịch bản 10.2").
   - Nguyên tắc của BRD ghi bằng chữ kèm nguồn ("nguyên tắc số 5 của BRD [src: ...]"), không viết dạng giống mã như `BRD-BR-005`.
   - Persona chỉ dùng PERSONA có trong effective truth. Người dùng ngoài danh sách thì ghi rõ; story đó để Should nếu không có persona phù hợp, không gắn persona sai vai.
   - Câu chữ dẫn chiếu AC có sẵn ("như AC-xxx") thì đối chiếu nguyên văn AC đó ở bản đang hiệu lực; lệch thì bỏ cụm dẫn chiếu, ghi nguyên văn.
   - Kịch bản: mỗi kịch bản một hành động, nhãn Happy / Alt / Edge / Error đúng; không mã lỗi kỹ thuật; chỗ chờ đội khác chuyển sang câu hỏi mở, không để "chờ SA" trong kịch bản.
   - Mỗi quy tắc có ít nhất một kịch bản và câu chữ hiển thị.
   - Chuẩn bị sẵn cho `approve product`: tác động có số; KPI có số nền, mục tiêu, mốc, người đo (chưa có thì ghi dòng Open Risk); NFR có số hoặc trích NFR đã duyệt; vòng đời có chuyển bị cấm, timeout và trạng thái sau sự kiện lỗi hoặc bị từ chối; quyền vai trò × hành động; Industry Lens đủ trường, đếm nhãn khớp; mục ngoài phạm vi gắn `[scheduled vN]` hoặc `[rejected]`; câu hỏi mở ghi đích (chặn sprint này, hoặc hoãn tới phase/sprint nào).
5. **Mục "Mã hiện có bị chạm"** (thường là §16): với mỗi hành vi bị đổi, tra effective truth tìm **mọi** BR, AC, US đang mô tả hành vi đó, không chỉ khối chính; mọi dòng khác của cùng một BR; ghi đúng file đang hiệu lực (proposal APPROVED của sprint chưa seal đứng trước Living Truth) và đúng US cha theo dòng `<!-- US: ... -->`. Mã nào đang nằm trong pack DRAFT của người khác thì ghi rõ để anh quyết đi tiếp hay hoãn.
6. **Câu hỏi mở** (thường là §15.3): câu nào chặn sprint thì mọi story Must phụ thuộc nó ghi "Chưa sẵn sàng" ở phần phạm vi. Câu đã được anh trả lời trong lúc làm thì cập nhật hết các mục liên quan, xoá nhánh hành vi cũ.
7. **File tự đứng được:** Markdown thuần, sơ đồ bằng khối mermaid, không nhúng ảnh, không "như đã bàn ở trên", nguồn ghi đường dẫn đầy đủ.
8. **Chạy `vision-kiem-brief`**, sửa hết lỗi tự sửa được, rồi trình anh: tóm tắt 1 phút, kết quả linter, các điểm cần anh chốt.
9. **Anh chốt:** tạo bản `_v0.x` (bỏ `_NHAP`), đổi status thành `Đã chốt`, bản cũ vào `_cu/`. Báo anh đường dẫn và đề nghị anh xoá file nháp.

## Brief theo luồng khi prototype đã ở kho bàn giao (kit 1.15, anh chốt 17/12/2026)

Áp dụng khi hồ sơ có `thu_muc.kho_ban_giao` (thư mục dự án trong kho git bàn giao, nơi có prototype HTML) và PRISM chạy ở máy khác: anh pull kho về máy đó, PRISM và dev đọc prototype ngay trong kho. Hồ sơ để trống trường này thì bỏ qua mục này.

Đầu ra là **một thư mục cho mỗi luồng**, không phải một file: brief, `man-hinh.md`, PRD bản chốt của màn, `PROMPT-PRISM.md`. Khuôn cả ba phần ở [mau-man-trong-prototype.md](mau-man-trong-prototype.md). Các bước 1–9 ở trên vẫn chạy; phần khác như sau.

1. **Chỉ viết khi anh báo luồng đó đã review ok.** Chưa có lời anh thì không tự mở brief cho luồng đang dựng dở. Mốc prototype là bản anh vừa duyệt: ghi tag (hay commit) của kho và đường dẫn file prototype, lấy bằng `git -C <kho> log` và `git -C <kho> tag`, không ghi theo trí nhớ.
2. **Nháp trong thư mục Epic ở Phase 0**, thư mục con `solution-brief/<luong>/`: file brief `_NHAP` và `man-hinh_NHAP.md`. Chưa ghi gì vào kho.
3. **Brief có mục "Màn trong prototype"** ngay sau mục 0, cùng trường `design_handoff`, và hai khối cuối mục 5: "Chỗ brief khác prototype" (dev làm theo brief, mỗi dòng có nguồn) và "Có trong prototype nhưng không làm" (công cụ xem của nguyên mẫu như chỗ đổi vai, bảng giả lập; màn của luồng khác nằm chung file). Mẫu brief của dự án chưa có các chỗ này thì chèn theo khuôn.
4. **Chỉ màn bằng chữ, không ảnh, không HTML riêng.** Mỗi màn ghi: đường đi tới màn, vai cần chọn, trạng thái chính và cách xem. Không xuất file HTML cho từng màn, không giao Dum-E dựng bản bàn giao riêng.
5. **`man-hinh.md` tra từ chính file prototype**, không chép từ gói đặc tả: mở file ở mốc đã ghi, lấy đúng tên menu, nút, vai, mã tình huống. Từng dòng của bảng "Chỗ brief khác prototype" cũng tra lại trong file prototype trước khi ghi.
6. **Đường dẫn ghi hai cột**: trên máy PRISM (theo `thu_muc.ban_giao_may_prism`) và trong kho. Tên tài khoản máy luôn viết `<user>`, kể cả khi hồ sơ ghi tên thật.
7. **Máy này không có repo PRISM** (`co_prism: false`): `effective_truth_pinned`, `sprint_target`, `product_state_at_target` ghi `[CHƯA CÓ]` kèm "ghim ở máy PRISM trước khi import"; mã cũ nhắc tới gắn `[ĐỐI CHIẾU]`. Không bịa commit, không bỏ mục 16.
8. **Gửi Happy Hogan chấm cả thư mục** (phiếu `cham`, kèm đường dẫn brief, `man-hinh`, file prototype và mốc): nhờ đối chiếu tag, commit, đường đi và mã tình huống với prototype.
9. **Trình anh final check** qua phiếu có bảng "file nháp → tên khi chốt trong kho". Mục Đã kiểm / Chưa kiểm ghi rõ đã mở prototype đi từng đường trong `man-hinh` hay chưa.
10. **Anh chốt** (lời anh nguyên văn, trực tiếp hay qua phiếu Jarvis): tạo `<thu_muc.kho_ban_giao>/solution-brief/<luong>/`, chép brief `_v0.x` (status `Đã chốt`), `man-hinh.md`, bản PRD chốt của màn (chép nguyên), và `PROMPT-PRISM.md` theo đường dẫn Jarvis gửi trong phiếu. Kho có file mục lục (ví dụ `MANIFEST.md`) thì thêm dòng. **Một commit, một tag** theo quy ước của kho, cục bộ; trả Jarvis commit và tag để push (kho trong `quyen_jarvis.push`). Hồ sơ không bật Jarvis thì báo anh lệnh push.
11. Việc tách Epic, viết US, tạo ticket là của PRISM ở máy kia; em không làm, không soạn thay.

## Không làm

- Không đưa phương án đã loại, phản biện, checklist vào brief; phần đó ở Discovery summary.
- Không sửa brief sau khi đã import.
- Brief theo luồng: không ảnh chụp, không file HTML riêng từng màn, không ghi tên tài khoản máy thật.
- Không chép brief vào inbox ở skill này; việc đó thuộc `vision-chay-vong`, sau khi brief qua linter lần hai tại commit đã ghim.
