---
phieu: NN
tu: vision
den: bot-prism
tra_cho:             # người giao việc gốc nhận phiếu trả (tên pane, hay bot:<tên> --chat <id>); trả bằng send --type handoff tới đây
loai: yeu-cau
vong_validate: 0
tra_loi_phieu:
thay_cho:            # số phiếu cũ mà phiếu này thay (sửa phiếu đã gửi), bỏ trống nếu không
bo_sung_cho:         # số phiếu đã gửi mà phiếu này bổ sung (câu trả lời tới muộn), bỏ trống nếu không
lo:                  # mã lô hỏi khi phiếu là hoi, can-anh hay tra-loi, ví dụ prd-g-Q1
nhom:                # "k/N" khi lô chia nhóm
chan:                # bước mà nhóm câu này chặn, ví dụ "bước 3: viết gói"
trang_thai: xong
tao_luc: YYYY-MM-DD HH:MM   # lấy bằng `python3 <kit>/kit/orca_gui.py gio`, không gõ tay
---

# Phiếu NN: <việc gì, một dòng>

## Tóm tắt

1. <kết quả hoặc yêu cầu chính>
2. <điều bot nhận cần làm tiếp>
3. <có cần anh không; nếu có thì vì sao>

## Chi tiết

<phần chi tiết theo loại phiếu, xem skill của bot gửi>

## Câu hỏi (chỉ khi phiếu có câu cần trả lời)

| # | Mô tả (tối đa 2 dòng, đọc là hiểu, mã để trong ngoặc) | Loại (A/B/C/D) | Đề xuất | Chặn bước |
|---|---|---|---|---|

## Nguồn

- <đường dẫn file, commit, mã PRISM đã đọc>; khẳng định lấy từ bot khác ghi "theo <bot>, chưa kiểm"
