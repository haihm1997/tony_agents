# Nối phiên: ghi gì để phiên sau làm tiếp không mất thông tin

Kit 1.4 (anh chốt 08/12/2026). Lý do: phiên có thể đứt, bị nén, hoặc anh mở phiên mới cho PRD sau; mọi điều chưa nằm trong file là mất. `TRANG-THAI.md` cũ chỉ ghi trạng thái, chưa ghi những gì phiên sau cần để làm tiếp.

## Khối mẫu

Đặt ngay dưới tiêu đề của `TRANG-THAI.md` (của việc đang làm; bot không có thư mục việc thì là `TRANG-THAI.md` trong thư mục của bot). Ghi đè tại chỗ, không thêm khối thứ hai.

```
## Nối phiên

Cập nhật lúc: <giờ lấy bằng date> · ở cổng hoặc bước: <tên>

- Việc và bước: <PRD hay việc, bước mấy của skill, đang làm dở gì>
- Quyết định trong phiên: <câu anh nguyên văn kèm giờ> · đã ghi sổ: có / chưa
- Đang chờ anh: <câu hỏi, mô tả tối đa 2 dòng; không có thì "không">
- Phiếu đang mở: <đường dẫn phiếu chưa có trả lời; không có thì "không">
- File đang sửa: <đường dẫn, bản _NHAP hay _v0.x>
- Đã thử và loại: <phương án hay cách làm, vì sao loại; mỗi cái một ý; không có thì "không">
- Bước đầu tiên của phiên sau: <việc cụ thể, hoặc lệnh, đủ để làm ngay không cần hỏi>
```

## Khi nào ghi

- Mỗi khi qua một cổng của anh (anh duyệt, sửa, bác, trả lời lô), mỗi khi đổi bước của skill, và trước khi báo anh mở phiên mới.
- Không đợi cuối phiên (luật chung 11).
- Quyết định "đã ghi sổ: chưa" thì gửi Karen phiếu `ghi-so` trước khi đóng phiên, hoặc ghi rõ vì sao chưa.

## Kiểm

```
python <thư mục skill ban-giao-bot>/scripts/kiem_noi_phien.py <đường dẫn TRANG-THAI.md>
```

ĐẠT khi có đủ 7 dòng và không dòng nào còn chỗ trống `<...>`. Báo anh "mở phiên mới" chỉ khi ĐẠT.

## Xin phiên mới

Hồ sơ bật Jarvis: khi gặp một tiêu chí của luật chung 18 (ngữ cảnh quá ngưỡng, đã bị nén, có dấu hiệu quên), ghi khối Nối phiên, chạy kiểm phải ĐẠT, rồi gửi Jarvis phiếu `noi-phien` (thân phiếu: tiêu chí gặp, đường dẫn `TRANG-THAI.md`); Jarvis mở phiên mới (skill `jarvis-mo-phien`). Dum-E gửi Vision, Vision chuyển Jarvis. Sau khi gửi, không nhận việc mới ở phiên này. Không có Jarvis thì báo anh như luật chung 18.

## Phiên mới đọc thế nào

1. Đọc khối Nối phiên trước mọi phần khác của `TRANG-THAI.md`.
2. Mở các file ở dòng "Phiếu đang mở" và "File đang sửa"; chi tiết lấy từ file, không từ trí nhớ của phiên trước.
3. Câu chào đầu phiên nêu "Bước đầu tiên của phiên sau" để anh thấy bot nối đúng chỗ.
