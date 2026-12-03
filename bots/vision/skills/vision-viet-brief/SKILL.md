---
name: vision-viet-brief
description: Vision điền Solution brief làm đầu vào cho lệnh import product của PRISM, sau khi anh Tony đã chốt giải pháp. Dùng khi anh nói "viết brief", "soạn solution brief", "chuẩn bị import" cho một Epic.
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

## Không làm

- Không đưa phương án đã loại, phản biện, checklist vào brief; phần đó ở Discovery summary.
- Không sửa brief sau khi đã import.
- Không chép brief vào inbox ở skill này; việc đó thuộc `vision-chay-vong`, sau khi brief qua linter lần hai tại commit đã ghim.
