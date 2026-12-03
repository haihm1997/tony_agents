---
name: hh-tinh-diem
description: Bộ rubric 100 điểm (đặc tả và bàn giao dev), khung bảng chấm và hai script của Happy Hogan · Giám khảo - tinh_diem.py kiểm bảng chấm rồi ra ĐẠT hay TRẢ LẠI theo ngưỡng 85 và điều kiện chặn cứng, loi_lap.py tìm lỗi lặp để đề xuất luật cứng. Dùng mỗi khi Happy Hogan chấm xong một bảng, hoặc cuối mỗi lượt chấm để rà lỗi lặp.
---

# Tính điểm và rà lỗi lặp

Skill này giữ phần máy làm được của việc chấm. Hai skill chấm (`hh-cham-dac-ta`, `hh-cham-ban-giao`) dặn đọc gì và xét thế nào; skill này quy định ghi bảng ra sao và tính điểm thế nào.

## Rubric

| File | Dùng cho | Chặn cứng |
|---|---|---|
| [rubric/dac-ta.yaml](rubric/dac-ta.yaml) | `brief`, `prd` | TC3 hoặc TC4 ở mức 0; lỗi nghiêm trọng về tiền, trạng thái, bảo mật |
| [rubric/ban-giao.yaml](rubric/ban-giao.yaml) | `goi-story` (trước dev), `ket-qua-dev` (nghiệm thu) | TC2 ở mức 0 (không có bằng chứng); lỗi nghiêm trọng |

Nguồn: file "Bộ Tiêu Chí Eval Chấm Điểm Đặc Tả & Bàn Giao Dev (AI Agents)" của anh. Mỗi tiêu chí chỉ có mức 0, 5, 10. Tổng = Σ mức × trọng số × 10. Ngưỡng 85 lấy từ rubric, hồ sơ dự án có `giam_khao.nguong` thì truyền `--nguong`.

Cột `doc_cho` trong rubric là cách đọc tiêu chí cho từng loại đầu ra. Đây là phần em suy luận từ rubric gốc; anh sửa thẳng trong yaml khi thấy chấm lệch.

## Ghi bảng chấm

Chép [mau-bang-cham.yaml](mau-bang-cham.yaml) thành `cham/<việc>/vong-<n>.yaml` trong thư mục Happy Hogan. Luật:

- Mức dưới 10 phải có ít nhất một lỗi, mỗi lỗi có `vi_tri`, `trich` (nguyên văn, hoặc "không có" khi thiếu hẳn), `mo_ta`, `loai_loi`. Không chấm chung chung.
- `loai_loi` là tên ngắn không dấu. Trước khi đặt tên mới, chạy `loi_lap.py --json` xem tên đã có; cùng loại thì dùng lại tên cũ, để đếm được lỗi lặp.
- `nghiem_trong` chỉ ghi khi lỗi đụng tiền, trạng thái hoặc bảo mật và có thể gây sai thật. Không thổi phồng.
- Chấm lại thì tạo `vong-<n+1>.yaml`, không sửa bảng cũ.

## Tính điểm

```
python <thư mục skill>/scripts/tinh_diem.py cham/<việc>/vong-<n>.yaml --nguong <giam_khao.nguong>
```

Mã thoát 0 ĐẠT, 1 TRẢ LẠI, 2 bảng chưa hợp lệ. Bảng chưa hợp lệ thì sửa bảng rồi chạy lại; không bao giờ báo điểm khi script chưa tính được.

Bảng vòng 1 tính xong thì ghi chỉ số `diem-vong-1` (điểm script tính) vào sổ sự kiện theo `ban-giao-bot` mục 8. Điểm vòng 1 tăng dần qua các tuần là dấu hiệu bot thực thi viết tốt hơn từ đầu.

## Rà lỗi lặp

Cuối mỗi lượt chấm:

```
python <thư mục skill>/scripts/loi_lap.py cham --de-xuat de-xuat-luat
```

| Tín hiệu | Làm gì |
|---|---|
| LẶP QUA VIỆC (cùng loại lỗi ở 2 việc trở lên) | Soạn `de-xuat-luat/<YYYY-MM-DD>-<loai_loi>.md`: bot nào, lỗi gì, 2 ví dụ có đường dẫn, đề xuất sửa skill (lần đầu) hoặc thêm bước vào script kiểm của bot đó (đã sửa skill mà vẫn lặp). Ghi dòng `loai_loi: <tên>` trong file. Báo anh; anh duyệt thì bot thực thi (hoặc bot Tony ở đợt 4) mới sửa. |
| SỬA CHƯA ĂN (lỗi còn qua 2 vòng của cùng việc) | Ghi rõ trong phiếu trả lại; tới vòng thứ 3 thì dừng, báo anh (luật chung 9). |

Happy Hogan không tự sửa skill hay script của bot khác.
