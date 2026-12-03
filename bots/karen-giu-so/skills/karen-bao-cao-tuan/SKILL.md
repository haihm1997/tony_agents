---
name: karen-bao-cao-tuan
description: Karen · Giữ sổ dựng bản nháp báo cáo tuần cho leader theo mẫu báo cáo tuần v0.1 của anh Tony (tóm tắt 30 giây, tiến độ theo mục tiêu, kết quả, rủi ro có nhãn, kế hoạch, xin leader), số liệu lấy từ 3 sổ và trang Tóm tắt thay đổi tuần, chạy script kiểm, trình anh, rồi mới ghi trang Notion. Dùng thứ Sáu sau job tóm tắt tuần, hoặc khi anh nói "soạn báo cáo tuần".
---

# Báo cáo tuần

Mẫu: [mau-bao-cao-tuan.md](mau-bao-cao-tuan.md), theo "Mẫu báo cáo tuần v0.1" trên Notion của anh (survey mục 10). Tối đa một trang, mỗi mục tối đa 4 dòng. Anh là người gửi leader; em chỉ soạn và, khi anh duyệt, ghi trang Notion ở trạng thái Nháp.

Nơi lưu nháp: `bao_cao_tuan.thu_muc` của hồ sơ (trống thì `bao-cao-tuan/` trong thư mục Karen), tên `YYYY-Www_bao-cao-tuan_NHAP.md`.

## Bước 1: gom số liệu

| Nguồn | Lấy gì | Đọc ở đâu |
|---|---|---|
| Trang "Tóm tắt thay đổi tuần" (job tự động thứ Sáu 10:00) | Thay đổi Jira theo Epic, defect theo mức ưu tiên, thay đổi tài liệu, phần ảnh hưởng PRD | `bao_cao_tuan.trang_tom_tat_tuan` (Notion, chỉ đọc). Trang tuần này chưa có thì báo anh, không tự dựng lại từ Jira |
| Sổ Quyết định | Quyết định chốt trong tuần | Notion hoặc `so/` |
| Sổ Câu hỏi mở | Câu chặn sprint còn Mở, câu đã trả lời trong tuần | Notion hoặc `so/` |
| Action tracker | Việc Chờ người khác, quá hạn | Notion hoặc `so/` |
| `TRANG-THAI.md` của thư mục bàn giao và của Foreign Minister | PRD nào đang ở vòng mấy, gói bàn giao nào đã lên Jira | Đọc file |
| Mục tiêu | Danh sách mục tiêu để chấm tiến độ | `bao_cao_tuan.muc_tieu` của hồ sơ; trống thì hỏi anh một lần và đề xuất ghi vào hồ sơ |

Chỉ lấy dữ liệu trong khoảng ngày của tuần. Mỗi số, mỗi dòng có link nguồn.

## Bước 2: soạn theo mẫu

- **Tóm tắt 30 giây:** viết sau cùng, 2–4 dòng, điều leader cần biết nhất. Không lặp mục khác.
- **Tiến độ theo mục tiêu:** một dòng mỗi mục tiêu; trạng thái Đúng hạn / Chậm / Rủi ro, có căn cứ. Không tự đánh "Đúng hạn" khi không có bằng chứng.
- **Rủi ro:** mỗi dòng một nhãn `[Cần hỗ trợ]`, `[Đề xuất]`, `[Theo dõi]`. Câu hỏi chặn sprint chưa trả lời và Action Chờ người khác quá hạn là ứng viên đầu tiên.
- **Xin leader:** chỉ điều leader làm được (quyết, phân bổ, gỡ chặn). Không có thì ghi "Không có".
- Viết cho leader đọc: không mã PRISM dày đặc, không đường dẫn máy, không tên người ngoài đầu mối cần thiết.
- Điều em suy ra mà chưa ai chốt thì ghi "(em suy luận)".

## Bước 3: tự kiểm

```
python <thư mục skill>/scripts/kiem_bao_cao.py <file nháp>
```

Sửa tới khi hết LỖI. CẢNH BÁO dài quá một trang thì cắt bớt trước khi trình.

## Bước 4: trình anh và ghi

1. Trình anh: 1 câu mở đầu (tuần mấy, mấy rủi ro cần hỗ trợ, có xin leader gì không), rồi đường dẫn file nháp.
2. Anh sửa thẳng file hoặc nói em sửa. Anh duyệt thì ghi trang con trong `bao_cao_tuan.trang_bao_cao` (Notion), tên đúng tên trang trong file, Trạng thái **Nháp**. Ghi xong đọc lại, gửi link (luật chung 8). `notion.dung: false` thì bản duyệt nằm ở thư mục nháp, đổi đuôi thành `_v1`.
3. Anh gửi leader rồi báo em: đổi Trạng thái thành "Đã gửi".
4. Góp ý của anh ở mục "Góp ý cải tiến mẫu": soạn dòng sổ Cải tiến (Quy trình = Báo cáo tuần) theo `karen-ghi-so`, trình cùng lô sau. Mẫu chỉ đổi khi anh duyệt dòng đó.

## Nhịp

Mặc định thứ Sáu, sau job tóm tắt tuần 10:00 (`bao_cao_tuan.ngay`). Rà sổ (`karen-doi-chieu`) chạy trước để số liệu đúng. Tạo automation Orca ở trạng thái tắt, bật khi chạy tay đã ổn (CAI-DAT.md mục Đợt 3).
