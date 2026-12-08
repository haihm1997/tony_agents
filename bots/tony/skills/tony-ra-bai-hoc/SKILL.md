---
name: tony-ra-bai-hoc
description: Tony (bot) gom bài học từ LESSONS.md của mọi bot, sổ tuần đội bot của Karen, các đề xuất luật cứng của Happy Hogan và dòng Cải tiến cách làm anh đưa, xếp theo số lần lặp, đề xuất sửa skill (lần 1) hoặc viết script kiểm (lần 2), sửa trên nhánh của repo lõi và commit cục bộ sau khi anh duyệt diff. Dùng khi anh nói "rà bài học", "học từ lần chạy này", hoặc sau mỗi đợt chạy thật.
---

# Biến bài học thành luật

Luật chung 12: lỗi lặp lại thành luật cứng. Lần 1 sửa skill, lần 2 viết script kiểm tự động.

## Bước 1: gom

```
python scripts/gom_bai_hoc.py --kit . [--bai-hoc <thư mục bài học của dự án>] [--so-tuan <file sổ tuần>] [--de-xuat <thư mục de-xuat-luat của Happy Hogan>] [--them <file .md anh đưa>]
```

Bot ở máy chạy dự án không sửa `LESSONS.md` trong repo (luật chung 13): chúng ghi đề xuất vào thư mục bài học của dự án (hồ sơ `thu_muc.bai_hoc`, mặc định `<cha của phase0>/<du_an>-bai-hoc/<thư mục bot>.md`). Cùng máy thì trỏ `--bai-hoc` thẳng vào đó; khác máy thì anh chép thư mục sang. Dòng nào anh duyệt thì chép (đã viết lại bằng ký hiệu) vào `bots/<bot>/LESSONS.md` trong nhánh sửa.

Script đọc bảng trong mọi `bots/*/LESSONS.md`, liệt kê dòng **chưa có** cột "Đã thành luật ở đâu", nhóm các dòng giống nhau (cùng bot hay khác bot), và báo dòng lộ dữ liệu (email, số điện thoại, mã Jira dạng thật). Đề xuất luật cứng của Happy Hogan (`de-xuat-luat/*.md` trên máy dự án) và dòng sổ "Cải tiến cách làm" anh dán vào được đọc như bài học mới.

Sổ tuần đội bot (`<thư mục bài học>/so-tuan/<YYYY>-W<ww>.md`, Karen tạo bằng `so_tuan.py`): mục 5 (anh can thiệp mà chưa quy về bài học nào) thành bài học mới, gom theo nhãn lý do; mục 4 (đã thành luật mà còn lặp) in riêng, là ứng viên nâng bậc: đã sửa skill thì viết script kiểm, đã có script thì xem script có lỗ không. Nhãn `loi-cong-cu` thường là việc của kit (lệnh cài, hướng dẫn), ghi vào `bots/tony/LESSONS.md`.

Dữ liệu từ máy dự án: chỉ đọc phần anh chép sang; viết lại bằng ký hiệu trước khi đưa vào repo.

Đề xuất "đúc skill" (luật chung 21) cũng nằm trong thư mục bài học: gom chung, xếp loại "Đúc skill" ở bước 2. Chép script từ `cong-cu/` của bot sang kit chỉ sau khi đã bỏ hết dữ liệu dự án.

## Bước 2: phân loại

| Lặp | Loại sửa | Ví dụ |
|---|---|---|
| Lần 1 | Sửa câu trong SKILL.md hay CLAUDE.md của bot đó (thêm bước, thêm dòng bẫy) | Vision quên kiểm vị trí nút hành động: thêm vào bước nghiệm thu |
| Lần 2 (cùng loại, cùng bot hoặc khác bot) | Thêm luật kiểm vào script có sẵn, hoặc script mới, kèm test trên dữ liệu giả | Thêm luật vào `kiem_brief.py`, `kiem_html.py` |
| Đụng nhiều bot | Sửa `skills/ban-giao-bot` hoặc đề xuất sửa `guidelines/` (anh duyệt riêng) | Phiếu thiếu trường |
| Không phải lỗi của bot | Ghi lại, đề xuất anh sửa hồ sơ dự án hoặc mẫu của dự án | Đường dẫn sai trong hồ sơ |
| Đúc skill (việc làm tốt, hoặc script viết lại lần 2) | Skill mới hay script trong skill có sẵn, kèm test trên dữ liệu giả (dùng `tony-dung-bot`) | Script so story Jira với file nguồn của Foreign Minister |

## Bước 3: trình anh

Một bảng cho cả lô: bài học · bot · lần · file sẽ sửa · loại sửa. Kèm diff (hoặc đoạn mới) của từng file. Anh gạch dòng nào thì bỏ dòng đó.

## Bước 4: sửa và commit

1. Nhánh: `git switch -c bai-hoc/<YYYY-MM-DD>` từ `main` mới nhất (hoặc nhánh anh chỉ).
2. Sửa đúng các dòng anh duyệt. Script mới có test trong `tests/` và dữ liệu giả trong `tests/du-lieu-gia/<bot>/`.
3. Chạy `python -m unittest discover -s tests` và `python bots/tony/skills/tony-soat-doi/scripts/soat_kit.py --kit .`. Đỏ thì sửa, không commit.
4. Điền cột "Đã thành luật ở đâu" của từng dòng LESSONS đã xử lý, và cấp cột Mã: `BH-` cộng số kế tiếp trên cả đội (tìm số lớn nhất bằng `grep -ho "BH-[0-9]*" bots/*/LESSONS.md`). Không đổi mã đã cấp.
5. Tăng `VERSION` và thêm mục đầu `CHANGELOG.md` theo quy ước ở đầu file đó (số nhỏ khi hồ sơ không đổi; số lớn khi hồ sơ phải đổi, kèm bước migrate trong `kit/migrate_ho_so.py` và test). Ghi đủ ba dòng Hồ sơ, Mở chat mới, Anh làm tay.
6. **Giữ phần nạp đầu phiên gọn** (kit 1.4): `LESSONS.md` mọi bot đọc đầu phiên, nên mỗi file giữ tối đa 15 dòng bài học. Quá 15 thì chuyển dòng đã có cột "Đã thành luật ở đâu" và không lặp lại qua 2 kỳ retro sang `LESSONS-luu.md` cùng thư mục, giữ nguyên mã (sổ tuần vẫn tra được). Chạy `python kit/do_ngu_canh.py --ho-so <hồ sơ>` trên máy dự án khi anh gửi kết quả, bot nào vượt ngân sách thì đề xuất cắt trong cùng lô.
7. Commit cục bộ, message tiếng Việt: `Bài học <ngày>: <tóm tắt>`. Không push.
8. Báo anh: nhánh, số commit, phiên bản mới, việc của anh (push, mở PR, merge). Sau khi merge, mỗi máy chạy `kit/cap_nhat.py --ho-so <hồ sơ> --that` (CAP-NHAT.md).

## Retro (anh chốt 07/12/2026)

Mỗi lần retro là một vòng học, đo được khá lên hay không:

1. **Thẻ điểm trước.** Chạy

   ```
   python scripts/the_diem.py --so <thư mục bài học>/su-kien.jsonl --moc <ngày retro trước> [--moc <ngày retro này>] --nguong <giam_khao.nguong>
   ```

   Mở đầu báo cáo retro bằng bảng này: chỉ số nào tốt lên, chỉ số nào xấu đi so với kỳ trước. Chỉ số xấu đi của đúng chỗ vừa sửa ở retro trước thì nêu trước tiên: bản sửa đó chưa ăn.
2. **Gom và lập danh sách topic** như bước 1, 2; mỗi topic có tóm tắt, đề xuất, ưu tiên.
3. **Anh chốt một lô.** Một lần duyệt cho cả danh sách: mỗi topic anh ghi đồng ý, sửa hướng, hoặc chưa làm. Topic chưa làm giữ trong danh sách cho retro sau, không hỏi lại giữa chừng.
4. **Một nhánh, một phiên bản** cho cả lô (bước 4). Ghi ngày retro vào CHANGELOG để lần sau làm mốc thẻ điểm.

## Rà sổ tuần cùng anh

Khi anh đưa file sổ tuần, mở đầu 1–3 câu: tuần này đội khá lên hay đi xuống (tỉ lệ duyệt ngay, số can thiệp, so tuần trước), nhãn nào nhiều nhất, có luật nào đã có mà còn lặp. Rồi bảng lô sửa đề xuất như bước 3. Hai tuần liền một bot không khá lên ở cùng một nhãn thì đề xuất xem lại vai hoặc model của bot đó (anh sửa hồ sơ).

