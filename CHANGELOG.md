# Nhật ký thay đổi của kit

Mỗi lần đổi hành vi bot (CLAUDE.md, SOUL.md, skill, script, luật, lệnh cài) thì tăng `VERSION` và thêm một mục ở đầu file này, trong cùng PR. Đổi tài liệu thuần (README, CAI-DAT) không cần tăng.

Quy ước số `X.Y`:

- **Tăng Y** khi thay đổi không đụng hồ sơ dự án, hoặc chỉ thêm trường mới có mặc định. Máy chạy `cap-nhat` là xong.
- **Tăng X** khi hồ sơ phải đổi theo: đổi tên, bỏ, đổi nghĩa một trường. Phải kèm một bước migrate trong `kit/migrate_ho_so.py` (tăng `PHIEN_BAN_HO_SO`) và test.

Mỗi mục có ba dòng cố định để lệnh `cap-nhat` in cho anh:

- **Hồ sơ:** không đổi / thêm trường ... / migrate lên bản N.
- **Mở chat mới:** những bot cần mở chat mới để nạp bản mới (mặc định: mọi bot có CLAUDE.md hay skill đổi).
- **Anh làm tay:** việc lệnh không tự làm được, hoặc "không".

## 1.17 — 24/12/2026

Bốn bot vượt ngân sách ngữ cảnh đầu phiên ở dự án thật. Anh chốt: độ chính xác của bot đứng trước số token nạp. Vì vậy bản này dọn lịch sử việc cũ, trả lại chữ luật đã rút và nâng ngân sách.

- **Dọn file trạng thái.** Lệnh mới `kit/gon_trang_thai.py` chuyển nguyên văn dòng của việc đã đóng khỏi `TRANG-THAI.md` sang `_cu/TRANG-THAI_<YYYY-MM>.md`, để lại một dòng trỏ tới đó. Việc đóng trong 7 ngày gần nhất được giữ để bot còn mạch việc; riêng Happy Hogan chuyển hết để chấm độc lập. Không đụng khối Nối phiên và các mục chờ anh; file bot vừa ghi trong 2 phút thì bỏ qua. Karen chạy mỗi thứ Sáu cùng dọn rác. `cai_dat.py kiem` cảnh báo khi file quá 12000 ký tự.
- **Trả lại chữ luật.** Khôi phục câu "không chép tóm tắt sang nhật ký chung của Jarvis" và các lý do, ví dụ đã rút ở 1.16 và 1.16.1 trong `luat-chung.md`, `ma-tran-doi-bot.md`, `ban-giao-bot`.
- **Ngân sách mới.** Cảnh báo ở dự án thật: 40000 token (trước 15000). Phần luật và vai của kit: tối đa 20000 token, bộ test giữ. Vượt thì dọn lịch sử, không rút luật cho vừa số; muốn bớt câu nào thì anh duyệt đúng câu đó.
- **Phép đo đúng hơn.** `do_ngu_canh.py` không đếm việc đã đóng (Jarvis từng bị báo 68 nghìn token vì mấy chục kế hoạch cũ bot không đọc), và đếm đủ luật chung, ma trận khi `CLAUDE.md` của dự án nạp vai Vision bằng `@import`.

- **Hồ sơ:** không phải sửa. `ngan_sach_nap: 15000` là mặc định cũ, lệnh đo tính như 40000.
- **Mở chat mới:** mọi bot, để nạp luật bản mới; làm khi bot xong việc đang dở.
- **Anh làm tay:** chạy một lần `python3 kit/gon_trang_thai.py --ho-so <hồ sơ> --that` sau khi cập nhật.

## 1.16.1 — 24/12/2026

Sửa ca `test_do_ngu_canh` đỏ trên máy Mac sau khi lên 1.16.

- **Số đo không theo đường dẫn máy.** `do_ngu_canh.py` tính mỗi đường dẫn thư mục của máy (repo lõi, thư mục nhà, thư mục dự án) cố định 30 ký tự. Trước đó máy có đường dẫn dài ra số lớn hơn vài trăm ký tự nên cùng một bản kit xanh ở máy này, đỏ ở máy kia. Thêm test đo ở hai nơi có đường dẫn ngắn và dài.
- **Lấy lại khoảng dư.** `ma-tran-doi-bot.md` bỏ chữ giải thích và chữ trùng, luật giữ nguyên. Vision và Jarvis còn dư hơn 500 ký tự so với ngân sách 15000 token; ngân sách không đổi.

- **Hồ sơ:** không đổi.
- **Mở chat mới:** không bắt buộc, luật không đổi.
- **Anh làm tay:** không.

## 1.16 — 24/12/2026

Retro kit 1.10 đến 1.15.1 trên hai máy: 12 vấn đề, anh chốt xử lý hết trong một bản và nâng số câu hỏi mỗi lượt từ 4 lên 8.

- **Kiểm treo đúng chỗ.** `kiem_treo.py` viết lại: nhận việc đã đóng ở một nơi (`kit/viec.py`), biết phiếu đã trả qua sổ giao nhận mà lệnh gửi tự ghi (`SO-GIAO-NHAN.jsonl`), đọc màn của pane để thấy bot dừng ở hộp quyền, đăng nhập, hết hạn mức. Chỉ đánh thức Jarvis khi có chỗ mới hay chỗ cũ quá 4 giờ. Lệnh `dong` đóng việc trong một bước.
- **Bài học tới được bot.** `luu_y.py` nhận thêm khuôn `- 22/12 (v45): ...`, hiểu "đề xuất, chờ anh duyệt" là chưa thành luật, chỉ đọc bảng có cột Bài học; `--soat` chỉ dòng sai khuôn, `--da-vao` đánh dấu bài đã thành luật.
- **Bớt bấm quyền trên Windows.** Hook trả lại lệnh ghép kèm cách viết đúng để bot tự sửa. Quyền và hook được ghi cả vào các worktree của repo PRISM. `loc_finding.py` thay lệnh ghép lọc finding.
- **Gửi đúng nơi, không gửi vào chỗ chết.** Lệnh gửi tự điền chat đã giao phiếu, từ chối khi pane mất, đang đăng nhập, hết hạn mức và in cách khôi phục. Cùng bot cùng việc trong 10 phút chỉ mở một phiên. `so-phieu` cấp số phiếu không trùng.
- **Prototype.** `kiem_chay.py` soát cú pháp trước, in file và md5 đang kiểm, dừng khi ca trỏ bản khác, `--tu-cu` tìm chữ cũ; `--day-du` cần `--file` và bộ `ca_bat_buoc.py` (bấm mọi dòng, dữ liệu bản cũ, canh hàng, đường kẻ, tương phản). Jarvis tự mở và bấm thử trước khi trình anh.
- **Brief và PRISM.** `kiem_brief.py` thêm K13–K16, thôi báo nhầm chữ JSON trên tên nút; `kiem_goi.py` thêm G8–G10 và chạy cho cả brief công ty. Lớp lỗi lặp hai vòng thì rà cả nhóm; hết vòng 5 bắt buộc dừng báo anh.
- **Quyền và phạm vi.** `KE-HOACH.md` có mục "Uỷ quyền cho việc này". Góp ý chỉ áp màn anh nêu. Câu mở trong brief, câu consent, câu nới chốt chặn luôn là của anh. Vision gộp nhánh vào `sprint/*` bằng `gop_nhanh.py` khi hồ sơ cho phép, mặc định tắt.
- **Số đo và lỗi nhỏ.** `orca_bot.py --tao-automation` tạo nhịp kiểm treo và sổ tuần; `cai_dat.py kiem` báo khi chúng tắt. Sổ sự kiện không ghi trùng một lần duyệt. `so_jira.py --the` so comment đã đăng với bản duyệt.

- **Hồ sơ:** thêm trường `quyen_vision.merge` (mặc định trống, không cần sửa hồ sơ cũ).
- **Mở chat mới:** mọi bot.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that`, rồi `python3 kit/orca_bot.py --ho-so <hồ sơ> --that` và `python3 kit/orca_bot.py --ho-so <hồ sơ> --tao-automation --that` (Windows: `py`). Automation nào lệnh báo đang TẮT thì bật lại trong Orca. Muốn Jarvis duyệt lô ghi sổ thay anh thì điền `quyen_jarvis.duyet_thay`. Muốn Vision gộp nhánh sprint thì điền `quyen_vision.merge`.

## 1.15.1 — 17/12/2026

Bộ test đỏ 4 ca trên máy Mac có Orca thật, từ 1.10.1 tới 1.15, làm luật "test đỏ thì không commit" mất tác dụng. Hai nguyên nhân, không ca nào do hành vi bot sai ở dự án.

- `kit/orca_bot.py`: `kiem_che_do_quyen` và `kiem_look_around` coi cấu hình `None` (đã đọc, không nguồn nào cho biết) như "chưa đọc" và tự đọc lại `profile-state.db` ở thư mục nhà thật. Máy có Orca thật thì câu "không xác định" không bao giờ hiện, và `--profile-db` trỏ file hỏng bị thay lặng lẽ bằng file tự tìm. Nay mặc định là `CHUA_DOC` (tự đọc), tách khỏi `None` (báo "không xác định"); thêm tham số `home` để người gọi chỉ nơi tìm.
- `tests/test_kit.py`: test Look around truyền `home` giả, không đụng Orca thật của máy chạy test; test mới chứng minh `None` không bị đọc lại; test dọn rác dùng thư mục tạm đã `resolve()` (macOS: `/tmp` và `/var` là liên kết, `don_rac.py` trả đường dẫn đã resolve); test phiên bản 1.13 và 1.15 so "từ bản đó trở lên", không ghim đúng số.

- **Hồ sơ:** không đổi.
- **Mở chat mới:** không.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` (Windows: `py`).

## 1.15 — 17/12/2026

Brief theo luồng cho PRISM ở máy khác (anh chốt 17/12/2026, đề xuất của Jarvis và hai bổ sung cùng ngày). Dự án có prototype HTML trong kho git bàn giao và PRISM chạy ở máy khác: mỗi luồng anh báo đã review ok thành một thư mục `solution-brief/<luồng>/` trong kho, anh pull về máy PRISM là đủ đầu vào. Lần chạy thật đầu tiên tốn một vòng dựng HTML riêng cho từng màn rồi bỏ, và ba lần commit, tag cho một thư mục.

- `vision-viet-brief`: mục **Brief theo luồng** (11 điểm) và khuôn `mau-man-trong-prototype.md`: brief có mục "Màn trong prototype", trường `design_handoff`, hai khối cuối mục 5 ("Chỗ brief khác prototype", "Có trong prototype nhưng không làm"); file `man-hinh.md` mô tả từng màn bằng đường đi, vai, trạng thái. Không ảnh chụp, không HTML riêng từng màn. Đường dẫn ghi hai cột (máy PRISM, trong kho), tên tài khoản máy viết `<user>`. Anh chốt thì Vision chép thư mục vào kho, một commit, một tag.
- `jarvis-dieu-phoi`: mục **Brief theo luồng** (5 bước) và khuôn `mau-prompt-prism.md`: Jarvis soạn `PROMPT-PRISM.md` (đường dẫn tính từ thư mục dự án của kho), Vision chép vào cùng commit với brief, Jarvis push và báo anh đường dẫn file prompt. `jarvis-nhan-viec` bước 1c: chỉ mở brief cho luồng anh đã báo review ok.
- `bang-dinh-tuyen.yaml`: loại `brief-prd` thêm từ khoá "solution-brief", "brief luồng", "review ok", "luồng đã review", "đã review xong" và chú thích luồng mới.
- CLAUDE.md của Jarvis (một dòng việc trỏ sang skill) và của Vision (bước 5, ngoại lệ ghi vào kho bàn giao sau khi anh chốt). Để hai bot không vượt ngân sách nạp sau luật chung 25, CLAUDE.md của Jarvis bỏ ba chú thích lịch sử trong ngoặc (ngày anh chốt, chuyện retro), luật không đổi.
- Hồ sơ mẫu: `thu_muc.kho_ban_giao`, `thu_muc.ban_giao_may_prism`. `cai_dat.py kiem` thêm một dòng khi `kho_ban_giao` có giá trị.

- **Hồ sơ:** thêm hai trường không bắt buộc `thu_muc.kho_ban_giao` (trống = dự án không dùng brief theo luồng) và `thu_muc.ban_giao_may_prism` (chỉ để tham khảo, tài khoản viết `<user>`).
- **Mở chat mới:** Vision và Jarvis (CLAUDE.md và skill đổi).
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` (Windows: `py`). Dự án dùng brief theo luồng: điền hai trường trên vào hồ sơ rồi cài lại; mẫu brief của dự án thêm mục "Màn trong prototype" theo khuôn của `vision-viet-brief` (chưa thêm thì Vision tự chèn theo khuôn).

## 1.14 — 16/12/2026

Dọn rác của phiên bot (anh chốt 16/12/2026, thread "Dọn rác phiên làm việc của bot"). Kit cấm xoá file (luật chung 7) nên ảnh chụp, log kiểm, phiếu truyền đạt giữa các bot và bản gốc của prototype cứ tích lại. Các file này chỉ dùng trong phiên: sau khi việc đóng không bot nào đọc lại (sổ tuần đọc sổ sự kiện, retro đọc sổ tuần và bài học).

- `kit/don_rac.py` (mới): mặc định chạy thử, chỉ liệt kê; `--that` chuyển rác vào `<gốc>/_thung-rac/<ngày>/` và ghi `_thung-rac/NHAT-KY-DON.md`; `--khoi-phuc <ngày>` trả lại. Không xoá hẳn: anh tự xoá thùng rác bằng tay.
- Quét thư mục bàn giao, thư mục prototype và `viec/` của Jarvis, mỗi thư mục con `<YYYY-MM-DD>-...` là một việc. Việc đóng khi `TRANG-THAI.md` ở giai đoạn `ket-thuc`, có phiếu `loai: ket-thuc`, `KE-HOACH.md` có dòng "đóng lúc", hay đã có bản mới hơn cùng trường `prototype:`. Dọn khi file mới nhất của việc cũ hơn 7 ngày (hồ sơ `don_rac.ngay`) và sổ tuần của tuần đó đã ra.
- Rác: `anh/`, `out/`, `kiem/` (trừ `tom-tat.md` và script), ảnh, `*.log`, `out_*`, `*_goc.html`, `*_truoc_*`, phiếu `NN-<từ>-den-<đến>.md` (trừ hợp đồng dựng). Giữ: `TRANG-THAI`, nhật ký bàn giao, `KE-HOACH`, hợp đồng, báo cáo dựng, biên bản nghiệm thu, prototype HTML, script, file git đang theo dõi. Không quét Phase 0, repo PRISM, repo kit, thư mục bài học. Việc im quá 30 ngày mà chưa đóng thì chỉ liệt kê.
- Luật chung 25 (mới) và ngoại lệ ở luật 7, `ban-giao-bot` mục 7: rác của phiên chỉ dọn qua `don_rac.py`, bot không tự xoá; điều cần giữ lâu ghi vào đầu ra, không chỉ nằm trong phiếu hay ảnh.
- `karen-so-tuan` bước 5: Karen tự dọn sau sổ tuần thứ Sáu, không hỏi anh, thêm "dọn n file, MB" vào tin báo; không thêm automation nào.
- Hồ sơ mẫu thêm `don_rac.ngay: 7`; bản cắt hồ sơ của Karen có khối `don_rac`.

- **Hồ sơ:** thêm trường `don_rac.ngay` (mặc định 7, không ghi cũng được).
- **Mở chat mới:** Karen (skill `karen-so-tuan` đổi) và mọi bot (luật chung 25), dùng `kit/mo_phien.py`.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` (Windows: `py`). Muốn xem trước lần dọn đầu: `python3 kit/don_rac.py --ho-so <hồ sơ>` (chỉ liệt kê). Automation "Karen sổ tuần đội bot" đã tạo thì không cần sửa: Karen đọc bước dọn trong skill.

## 1.13 — 16/12/2026

Bản đồ ảnh hưởng trong hợp đồng dựng (anh chốt 16/12/2026, thread "Tăng tốc Dum-E dựng prototype"): Vision báo trước màn nào bị ảnh hưởng và ảnh hưởng kiểu gì, để Dum-E không mất công sửa bộ kiểm sau khi dựng xong. Ví dụ v31: panel mở sẵn làm thanh giỏ thu thành nút, bộ kiểm v28 lệch, Dum-E chạy xong mới biết rồi gỡ.

- Mẫu hợp đồng: mục "Luồng bị ảnh hưởng" thay bằng **"Bản đồ ảnh hưởng"**: mỗi dòng một màn hay thành phần dùng chung (nhãn viết thường gạch nối, trùng nhãn ca kiểm), Loại `đổi kỳ vọng` (ghi đổi gì nhìn thấy được) hoặc `giữ nguyên` (lệch là lỗi).
- `kiem_hop_dong.py`: LỖI khi bảng trống mà không ghi "không có", Loại khác hai giá trị trên, dòng `đổi kỳ vọng` thiếu "đổi gì"; CẢNH BÁO khi nhãn không viết thường gạch nối, hay hợp đồng còn mục cũ (vẫn nhận, coi mọi dòng là giữ nguyên).
- `vision-giao-prototype`: cách tra bản đồ (chung trường hay quy tắc, cùng thành phần dùng chung, màn dẫn tới hay mở từ màn trong Phạm vi); `FEATURE-MAP.md` thêm cột **Thành phần dùng chung**, cột Các màn ghi nhãn; nghiệm thu đối chiếu bảng bản đồ trong báo cáo dựng và bổ sung FEATURE-MAP từ mục "Ảnh hưởng em thấy thêm".
- `dume-hop-dong-dung` bước 1b (trước khi dựng): khớp nhãn với ca kiểm (`kiem_chay.py --liet-ke`), cập nhật kỳ vọng ca của dòng `đổi kỳ vọng`, viết ca ngắn cho nhãn chưa có ca, màn bị đụng mà bản đồ thiếu thì hỏi Vision hoặc ghi vào báo cáo.
- `dume-tu-nghiem-thu`: vòng dựng chạy `--nhan` gồm màn trong Phạm vi và mọi nhãn của bản đồ; báo cáo dựng thêm bảng "Bản đồ ảnh hưởng" và mục "Ảnh hưởng em thấy thêm". Ca smoke và lượt `--day-du` vòng cuối giữ làm lưới an toàn cho chỗ Vision đọc tài liệu không thấy (ví dụ hàm JS dùng chung).

- **Hồ sơ:** không đổi.
- **Mở chat mới:** Vision và Dum-E (skill đổi), dùng `kit/mo_phien.py`.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` (Windows: `py`). FEATURE-MAP.md hiện có không cần sửa ngay: Vision bổ sung cột Thành phần dùng chung dần khi viết hợp đồng mới.

## 1.12 — 16/12/2026

Tăng tốc Dum-E dựng prototype (anh chốt "làm đủ gói" 16/12/2026, thread "Tăng tốc Dum-E dựng prototype"). Số đo đợt v29–v31 trên máy cá nhân: mỗi vòng dựng 45–60 phút, khoảng 10 phút nối phiên, 15 phút dựng, 35–40 phút kiểm. Bản phân tích: `retro/2026-12-16_dum-e-cham-va-tang-toc_v0.1.md`.

- Dum-E lên **Opus** (`MODEL_MAC_DINH`, hồ sơ mẫu); ngưỡng phiên theo mức Opus của kit: 600k khi nhận việc mới, chậm nhất 800k. Sonnet chạm 300k ở gần như mọi việc vì file nguyên mẫu 1,2 MB và log kiểm dài.
- **Giữ phiên theo nguyên mẫu**: hợp đồng dựng thêm trường `prototype:` (tên nguyên mẫu không ngày, không `_vN`). Cùng tên là cùng việc, Dum-E giữ phiên dù Vision mở thư mục việc mới (v29 → v30 → v31 từng phải nối phiên 3 lần). Luật chung 18, CLAUDE.md Dum-E, `vision-giao-prototype`.
- `kit/kiem_chay.py` (mới, T2): chạy bộ kiểm Playwright của việc song song (mặc định 4 script cùng lúc), có hết giờ mỗi script, log từng ca ra `out/`, chỉ in tóm tắt và ghi `out/tom-tat.md`. Chạy ngoài sandbox bằng một rule như `chup_man.py` (lệnh cài và hook quyền), tự từ chối thư mục ngoài folder dự án của hồ sơ.
- **Kiểm hai tầng** (T1): mỗi script có dòng nhãn `# kiem: tang=smoke|vung|day-du; nhan=...; co=...`. Vòng dựng chạy ca `smoke` + ca `vung` có nhãn trùng vùng chạm, ở một cỡ; vòng cuối trước khi trả Vision chạy `--day-du` mọi cỡ. Ca lệch thì chạy lại đúng ca đó (`--chi`). Bộ cũ lệch vì bố cục mới thì sửa helper hay hạ xuống `day-du`, không viết bộ mới cho từng bản. `dume-tu-nghiem-thu`, `dume-dung-prototype`.
- **Ngữ cảnh gọn** (T4): Dum-E chỉ đọc tóm tắt kiểm, mở log ca Lệch bằng `grep`/`tail`, không đọc cả file HTML; bảng "Hợp đồng đang dựng" trong `TRANG-THAI.md` chỉ giữ dòng còn mở, dòng xong chuyển `TRANG-THAI-LUU.md`.
- **Vision nghiệm thu dựa vào bộ kiểm của Dum-E** (T5): đọc `out/tom-tat.md` của lượt `--day-du` (thiếu ca, có Lệch hay chạy trước lần sửa cuối thì Trả lại), soát bằng mắt luồng chính, vị trí và nhãn hành động chính, câu chữ; chỉ chạy lại ca của dòng NT nghi ngờ bằng `kiem_chay.py --chi`. Không viết bộ kiểm riêng của Vision.
- Để sau (T3): thư mục nguồn bền cho mỗi nguyên mẫu và bộ kiểm dùng chung giữa các bản.

- **Hồ sơ:** không đổi trường. Hồ sơ đang ghi `model.dum_e: sonnet` thì sửa thành `opus`.
- **Mở chat mới:** Dum-E (đổi model, CLAUDE.md, skill) và Vision (skill `vision-giao-prototype`, luật chung 18), dùng `kit/mo_phien.py`.
- **Anh làm tay:** sửa `model.dum_e: opus` trong hồ sơ dự án; sửa `"model": "opus"` trong `<thư mục Dum-E>/.claude/settings.json` (lệnh cài không ghi đè file đã có, `cai_dat.py --kiem` sẽ nhắc); chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` (Windows: `py`). Việc đang dở (bộ kiểm v31) không cần sửa ngay: Dum-E gắn nhãn cho các script còn dùng ở việc kế tiếp.

## 1.11 — 16/12/2026

Giãn nhịp kiểm treo của Jarvis (anh chốt 16/12/2026): không chạy định kỳ dày khi không còn việc.

- Lưới an toàn đổi từ 15 phút sang mỗi giờ, 8h–22h: `orca_bot.py` in lệnh tạo automation `Kiểm treo mỗi giờ` (`0 8-22 * * *`), vẫn có `--precheck kit/kiem_treo.py`, nên giờ không có việc chỉ chạy một script, không đánh thức Jarvis, không tốn token.
- Kiểm nhanh theo phiếu: sau mỗi lần giao phiếu hay mở phiên, Jarvis chạy lệnh trong CLAUDE.md (`{{LENH_KIEM_PHIEU}}`) hẹn một lần kiểm 25 phút sau (`--once --by {ISO+25}`) kèm cùng precheck: phiếu đã trả thì lượt bỏ qua. Tối đa 2 lần hẹn cho một phiếu rồi báo anh; hết việc thì không còn lần kiểm nào. Thay lời nhắc 10 phút không có precheck của 1.10 (lần nào cũng đánh thức Jarvis).
- Vì sao không để Jarvis tự tắt hẳn nhịp kiểm: Orca chưa có lệnh tạm dừng hay bật lại automation, và nhịp này để gỡ đúng lúc Jarvis kẹt, không thể dựa vào Jarvis bật lại.

- **Hồ sơ:** không đổi.
- **Mở chat mới:** Jarvis (CLAUDE.md và skill `jarvis-dieu-phoi` đổi); Orca Bot bấm New chat.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` (Windows: `py`), rồi `kit/orca_bot.py --ho-so <hồ sơ>` và chạy một lần dòng `orca automations create ... "Kiểm treo mỗi giờ"` nó in. Đã tạo `Kiểm treo 15 phút` của 1.10 thì xoá trong Orca.

## 1.10.1 — 16/12/2026

Bản vá hai lỗi anh gặp khi cài 1.10 trên máy công ty (Windows), bot Tony báo 16/12/2026.

- `kit/cai_dat.py`: bước cài gọi hàm `ghi` vốn chỉ có ở bước kiểm, nên hồ sơ bật push cho Vision (`quyen_vision.push`) hay Jarvis (`quyen_jarvis.push`) dừng với `NameError`. Nay nhắc remote SSH qua kế hoạch cài (mục cảnh báo, kèm lệnh `git remote set-url`); remote HTTPS thì ghi một dòng kiểm.
- `kit/orca_bot.py`: Orca trên Windows lưu cấu hình bot (chế độ quyền, Look around) ở `%APPDATA%/orca/profiles/local-default/profile-state.db` (SQLite), không ở `~/.orca/bots/*/bot.json`, nên kit báo nhầm "Jarvis chưa Approve for me" và không thấy Look around đã tắt. Nay đọc `profile-state.db` trước (tự tìm ở AppData trên Windows, Application Support trên macOS, `~/.config` trên Linux; mở chỉ đọc, Orca đang khoá file thì đọc bản chép), rồi mới tới `bot.json`. Không đọc được thì báo "không xác định" và nhắc anh tự kiểm, không báo sai. Cờ mới `--profile-db <file>` để chỉ thẳng file.

- **Hồ sơ:** không đổi.
- **Mở chat mới:** không.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` (Windows: `py`), rồi `kit/orca_bot.py --ho-so <hồ sơ>` để kiểm lại: không còn nhắc Approve for me và Look around sai.

## 1.10 — 16/12/2026

Retro kit 1.9 trên hai máy (Mac 10–16/12, Windows 04–15/12), 14 vấn đề V1–V14, anh chốt 16/12/2026 (thread "Nâng kit lên 1.10 theo retro 1.9"). Bản tổng hợp: `retro/2026-12-16_retro-kit-1.9_van-de-va-de-xuat_v0.1.md`.

Nhóm 1, workflow treo (V1–V3):
- `kit/so_cau_hoi.py` (mới): sổ `CAU-HOI-MO.json` của Jarvis; mỗi câu trình anh có mã `C<n>`, trạng thái mở → đã trả → đã chuyển. Hook Stop của Jarvis (`hook_quyen.py --dung-jarvis`) chặn kết thúc lượt khi còn câu anh đã trả chưa chuyển bot, hay anh vừa nhắn mà Jarvis chưa đối chiếu sổ.
- `kit/kiem_treo.py` (mới): tìm phiếu Jarvis gửi quá 20 phút chưa trả, phiếu gửi Jarvis chưa xử lý, câu đã trả chưa chuyển; dùng làm `--precheck` cho automation "Kiểm treo 15 phút" (`orca_bot.py` in lệnh tạo). `kiem_treo.py xong <KE-HOACH.md>`: đóng việc chỉ khi mục `## Xong khi` đủ `[x]` và bằng chứng.
- `kit/mo_phien.py`: `--viec-dau <phiếu>` để phiên mới chào một dòng rồi làm phiếu ngay; `--dong-cu` đóng pane cũ sau khi mở được pane mới; danh bạ `DANH-BA-PANE.json` ở thư mục bàn giao giữ địa chỉ gửi và session id (đổi tên chat cũ được). Luật chung 23: không đứng im trong pane, bị chặn thì gửi Jarvis.
- `kit/orca_gui.py`: chữ bắt đầu bằng `-` (ví dụ `---`) truyền dạng `--body=...` để Orca không hiểu nhầm là cờ; `{ISO+N}` thay bằng giờ ISO sau N phút cho `automations create --once --by`.

Nhóm 2, anh vào pane bấm quyền (V5–V7):
- Lượt Look around của Orca Bot là nguồn chính của hỏi quyền trên Mac: lệnh `"${ORCA_CLI_COMMAND:-orca}" ...` chạy ngoài sandbox, sổ ghi riêng `hoi-quyen-nen`; `quyen.tat_look_around` (mặc định Pepper Potts) và `orca_bot.py` nhắc tắt Look around.
- Hook hỏi quyền của bot ở Projects ghi `cho-anh-vao-pane` và báo Jarvis (tối đa một tin 10 phút mỗi bot), để anh biết pane nào đang chờ.
- Máy Windows (chế độ danh sách): thêm lệnh đọc chung (git, ls, cat...) và lệnh git của Bot PRISM vào allow.

Nhóm 3, lệnh qua nhiều tầng (V8–V9, anh chọn phương án A):
- Vision được push kho trong `quyen_vision.push`, nhánh trong `quyen_vision.nhanh` (mặc định `docs/*`, `sprint/*`), dạng `git -C <kho> push origin <nhánh>`, không hỏi quyền; force, xoá nhánh, mirror bị chặn ở deny cho mọi bot. Anh nói Jarvis thì Jarvis chuyển Vision nguyên văn (tối đa 2 phiếu), hoặc anh nói thẳng Vision.
- `cai_dat.py --kiem` nhắc remote SSH và in lệnh `git remote set-url origin <https>`. Push lỗi thì Jarvis hẹn thử lại sau 15 phút bằng automation một lần.

Nhóm 4, chất lượng câu hỏi (V10–V11):
- Luật chung 6: tối đa 4 câu một lần hỏi anh, mỗi câu một quyết định, mỗi câu một `--ask`; item hỏi tách item việc. Luật chung 17: câu D có dòng **Tiền đề** kèm nguồn. Hồ sơ thêm `su_that_du_an` (mọi bot đọc trước khi hỏi).
- `vision-xu-ly-cau-hoi`: ba lỗi tự trả lời hay gặp ("như AC-x", mốc thời gian, sự thật dự án), soát lại nháp sau khi anh trả lời lô.

Nhóm 5, vòng dựng và chấm phình (V12–V13):
- `vision-kiem-brief` bước 2b: tự soát 9 lỗi lặp (5 lỗi của Vision, 4 luật của Happy Hogan). `hh-cham-dac-ta`: đổi hướng theo lời anh thì phần đổi đếm lại vòng; ghi Nối phiên trước mỗi lượt chấm.
- Luật chung 18 (anh chốt): chỉ kiểm ngưỡng phiên lúc nhận phiếu mới; việc mới dùng ngưỡng thường, phiếu tiếp của cùng việc dùng ngưỡng chậm nhất; đang làm dở thì làm tiếp, để Claude tự nén.

Nhóm 6, bài học thành hành vi (V14):
- `kit/luu_y.py` (mới) và hook SessionStart: mỗi bot đầu phiên nạp tối đa 6 lưu ý mới nhất chưa thành luật của chính nó, mỗi lưu ý một dòng ≤140 ký tự (tổng ≤1.000 ký tự, khoảng 450 token; `do_ngu_canh.py` tính vào). Luật chung 24: bài học viết ngắn, câu đầu ≤120 ký tự.
- Đưa vào skill các đề xuất đã lặp 2 lần: Dum-E persona probe, quét thuật ngữ trước khi dựng, bấm mọi đường vào, script dựng không ghi đè, không chạy `python3 -I`, gỡ kịch bản đã bỏ khỏi lệnh chạy trọn bộ; Karen gửi Jarvis bằng lệnh bọc ngay từ đầu.

Nhóm 7, lỗi công cụ nhỏ (em quyết): `kiem_noi_phien.py --gio` kiểm giờ ghi trong file lệch giờ file quá 3 phút; bảng định tuyến thêm `de-xuat-ux` (tooltip, onboarding, hướng dẫn sử dụng → Vision, Friday tra mẫu); Jarvis hỏi một câu có phương án khi góp ý UX chưa rõ tương tác, góp ý sau final check thành bản MVP mới.

Nhóm 8, số đo cho retro sau: sổ sự kiện thêm `so-tang` (số phiếu cho một lệnh của anh), `cho-anh-vao-pane`, `treo-phut`, `hoi-quyen-nen`; sổ tuần Karen thêm mục 7 "Treo và tầng phiếu".

- **Hồ sơ:** thêm trường có mặc định: `quyen_vision` (push, nhanh), `su_that_du_an`, `quyen.tat_look_around`.
- **Mở chat mới:** mọi bot (luật chung, CLAUDE.md, skill đổi); Orca Bot bấm New chat.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that`, rồi `python3 kit/orca_bot.py --ho-so <hồ sơ> --that` và chạy một lần dòng `orca automations create ... "Kiểm treo 15 phút"` nó in ra. Tắt Look around của Pepper Potts trong Orca. Muốn Vision push: ghi `quyen_vision.push: [repo_prism]` vào hồ sơ, remote SSH thì chạy lệnh `set-url` mà `cai_dat.py --kiem` in. Ghi `su_that_du_an` các điều anh đã chốt (ví dụ "OneID chỉ đăng nhập bằng SĐT hoặc VNeID"). Nhờ bot Tony đánh dấu "Đã thành luật" cho các bài học đã đưa vào bản này để hook không nạp lại.

## 1.9 — 10/12/2026

Jarvis vẫn hỏi quyền liên tục, đứt automation (anh gửi ảnh 10/12/2026 22:25, máy đang ở 1.6). Gốc rễ (thread "Tìm gốc rễ Jarvis hỏi quyền liên tục"): kit 1.0–1.6 không cấp quyền nào; kit 1.3 cho Jarvis duyệt thay, tự quyết, lấy giờ bằng `date`, kit 1.4 cho Jarvis tự mở phiên, nên Jarvis tự chạy nhiều lệnh hơn hẳn. Lệnh đó viết theo skill của Orca (`O="${ORCA_CLI_COMMAND:-orca}"; T=$(date ...); $O orchestration send ...`), `cd` sang thư mục bot khác rồi ghép lệnh: không rule nào khớp, bấm Allow không nhớ được. Kiểm thêm: hook 1.8 bỏ qua lệnh có `$(...)` (đúng lệnh trong ảnh), và `defaultMode: auto` 1.8 ghi ở `settings.local.json` không có tác dụng (Claude Code chỉ nhận auto từ settings người dùng hay cờ khởi chạy; chat Orca tự truyền chế độ quyền).

- `kit/orca_gui.py` (mới): lệnh bọc một dòng cho mọi lần gọi Orca, `python3 <kit>/kit/orca_gui.py <tham số như orca>`. Tự chọn file chạy Orca theo thứ tự của Orca, thay `{GIO}`/`{NGAY}`, đọc `--body-file` thành `--body` (chặn file bí mật), `huong-dan <skill>` chạy `skills get` rồi viết lại `$O`/`ORCA` thành lệnh bọc, `gio` in giờ. Lệnh cài thêm `Bash(python3|python|py <kit>/kit/orca_gui.py *)` vào allow và lệnh chạy ngoài sandbox: một rule khớp mọi lần, cả máy công ty Windows.
- Skill và luật: luật chung 22, `ban-giao-bot`, `so-su-kien`, `jarvis-dieu-phoi`, `jarvis-mo-phien`, CLAUDE.md và SOUL.md của Jarvis, skill Foreign Minister, Vision, Tony, Friday đổi sang lệnh bọc; không chạy `orca skills get` trực tiếp nữa; một lệnh Bash một việc, không gán biến, không `$(...)`, đọc file bot khác bằng Read, không `cd` rồi ghép. Sổ sự kiện bỏ `--luc` (script tự lấy giờ).
- `kit/hook_quyen.py`: tự duyệt thêm lệnh bọc của chính kit, `$(date ...)`, gán biến bằng chữ thường, `cd` vào thư mục đang làm việc hay `additionalDirectories`. Test hồi quy bằng đúng lệnh trong ảnh anh gửi.
- Auto mode của Jarvis: kit không ghi `defaultMode: auto` nữa (bản 1.8 ghi rồi thì lệnh cài trả về `acceptEdits`). Anh chọn **Approve for me** cho Jarvis trong Orca; `orca_bot.py` đọc `bot.json` và nhắc nếu chưa đúng. CAI-DAT-ORCA-BOT.md thêm dòng Permission.
- Đo: hook PermissionRequest của kit ghi `do hoi-quyen` vào sổ sự kiện mỗi lần Claude Code hỏi anh (không quyết thay anh). Sổ tuần của Karen thêm mục 6 "Hỏi quyền anh" theo bot, so tuần trước, kèm lệnh hay bị hỏi.

Gộp retro 08–10/12/2026 (báo cáo Jarvis, anh chọn gộp hết vào bản này):

- Còn sót ba chỗ hỏi quyền: hook nhận `cd <repo kit> && python3 kit/mo_phien.py` (đường dẫn tương đối) và mọi script kit cần chạy ngoài sandbox; Jarvis push kho trong `quyen_jarvis.push` (dạng `git -C <kho> push`) ngoài sandbox vì sandbox chặn `~/.ssh`, `git push` dạng khác vẫn hỏi; `kit/chup_man.py` (mới) chụp màn PNG nhiều cỡ, bấm, in PDF, chỉ mở trang trong máy, chạy ngoài sandbox bằng một rule (Chromium lỗi Mach port trong sandbox macOS). Dum-E, Jarvis (báo cáo QC) dùng lệnh này thay script Playwright tự viết.
- Chẩn đoán lại: Orca không sinh cấu hình sandbox riêng cho chat; chính hệ thống prompt của Orca dạy bot viết `"${ORCA_CLI_COMMAND:-orca}"`, nên luật theo chữ `orca *` không khớp. Không mở socket Orca trong sandbox (`allowUnixSockets` cần đường dẫn có số tiến trình, đổi mỗi lần mở Orca).
- Ngưỡng nối phiên (anh chốt): Opus, Fable 600k, chậm nhất 800k; Sonnet 300k, chậm nhất 600k (anh chốt 10/12, tiếp tục đo qua nhãn "quên ở khoảng …" để chỉnh); Gemini giữ 100k/128k. Claude Code trên máy anh tự nén ở khoảng 967k.
- B1 Karen gửi phiếu `duyet-lo` đánh thức Jarvis thay vì đứng chờ; Jarvis duyệt thay lô không có câu D theo `quyen_jarvis.duyet_thay`. B2 Dum-E gửi `noi-phien` thẳng Vision, Vision tự mở phiên Dum-E. B3 Dum-E một phiên cho cả chuỗi bản của cùng việc. B4 phiếu có `tra_cho`, trả bằng `send --type handoff` về người giao việc gốc, `reply` chỉ khi người gửi chính là `tra_cho`. B5 mỗi việc đúng một chat Jarvis điều phối, ghi id trong `TRANG-THAI.md`. B6 POC: câu dữ liệu giả, câu chữ nháp, nối dữ liệu mẫu Jarvis hay Vision tự quyết. B7 câu D không chặn bước thì gom về final check.
- L1 Jarvis có lệnh "chạy tiếp" sau khi máy ngủ. L3 mẫu báo cáo QC (đã sửa / không sửa theo luồng, đủ mọi dòng feedback). L5 Dum-E luôn chạy ca hồi quy giữ người đăng nhập, vai, tenant khi đổi màn; luật nhiều đường vào kiểm mọi đường.

- **Hồ sơ:** không đổi.
- **Mở chat mới:** mọi bot (luật chung, skill đổi); Orca Bot bấm New chat.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` (máy đang 1.6 lên thẳng 1.9), rồi `python3 kit/orca_bot.py --ho-so <hồ sơ> --that`. Trong Orca chọn quyền **Approve for me** cho Jarvis (mục Bots), chat đang chạy thì đổi ở ô chọn quyền cạnh khung gõ. Máy chưa có Playwright cho Python thì `pip install playwright && playwright install chromium` (hoặc truyền `--trinh-duyet <Chrome>`). `quyen_jarvis.push` ghi tên kho nằm trong hoặc cạnh thư mục Phase 0, hay đường dẫn tuyệt đối.

## 1.8 — 10/12/2026

Sau 1.7 Jarvis vẫn hỏi quyền khi gọi Orca (ảnh anh gửi 10/12/2026). Nguyên nhân: skill orchestration của Orca dạy bot gọi CLI qua biến, `O="${ORCA_CLI_COMMAND:-orca}"; $O orchestration --help 2>&1 | head -40`. Lệnh bắt đầu bằng biến nên rule `Bash(orca *)` và `sandbox.excludedCommands` không khớp: lệnh chạy trong sandbox, không gọi được ứng dụng Orca, bot chạy lại ngoài sandbox và Claude Code hỏi anh.

- `kit/hook_quyen.py` (mới): hook PreToolUse cho Bash. Lệnh chỉ gồm gọi Orca (`orca`, `orca-ide`, `orca-dev`, đường dẫn tới chúng, `$ORCA_CLI_COMMAND`, hoặc biến gán bằng các giá trị đó) cộng lệnh xem chữ không đọc file (`head`, `grep`, `jq`, `echo`...) thì tự duyệt và chạy ngoài sandbox ngay. Có `$(...)`, dấu `` ` ``, ghi ra file, hay lệnh khác thì hook im lặng, Claude Code xử lý như thường. Rule chặn file bí mật và `git push` vẫn thắng hook.
- Lệnh cài và `orca_bot.py` thêm hook này vào `.claude/settings.local.json` của mỗi bot và nhà Orca Bot (thay bản cũ, giữ hook anh tự thêm). Thêm `orca-ide *`, `orca-dev *` vào lệnh chạy ngoài sandbox.
- Jarvis chạy auto mode (anh chốt 10/12/2026): `defaultMode: auto` trong settings của Jarvis (thư mục bot và nhà Orca Bot). Bộ phân loại của Claude Code tự duyệt việc thường, kể cả lệnh ngoài sandbox, chỉ hỏi việc rủi ro; rule chặn file bí mật và `git push` vẫn giữ. Hồ sơ: `quyen.auto_mode` (mặc định `[jarvis]`, `[]` để tắt). Bot khác giữ `acceptEdits` + sandbox như 1.7. CLAUDE.md của Jarvis: lệnh bị chặn thì dừng, báo anh một dòng, không lách (anh chốt 10/12/2026; ghi ra hệ thống ngoài vẫn giữ bằng luật chung 8 và phán đoán của auto mode). Máy hay tài khoản không có auto mode thì Claude Code mở phiên ở chế độ hỏi thường: khi đó ghi `auto_mode: []`.
- Luật chung 22: gọi Orca bằng tên lệnh viết thẳng, không gán biến shell, chỉ nối `| head`, `| grep`, `| jq`.

- **Hồ sơ:** thêm `quyen.auto_mode` (có mặc định `[jarvis]`).
- **Mở chat mới:** mọi bot (luật chung đổi); Orca Bot bấm New chat.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that`. Mở chat mới cho Jarvis, kiểm thanh trạng thái hiện "auto mode on".

## 1.7 — 10/12/2026

Bot tự duyệt việc trong folder dự án, chỉ hỏi anh khi ra ngoài (anh chốt 10/12/2026, phương án A: sandbox). Trước đây Jarvis giao Dum-E sửa prototype phải bấm Allow nhiều lần, vì settings kit sinh chỉ có model, Jarvis chạy trong nhà Orca Bot nên mọi folder việc đều "bên ngoài", và Allow theo phiên mất khi Jarvis mở phiên mới.

- `kit/quyen.py` (mới) và lệnh cài: ghi `.claude/settings.local.json` ở thư mục phiên của mỗi bot Claude (Vision ở Phase 0, bot riêng ở thư mục của bot, Tony ở repo kit; Friday chạy Gemini thì không). Nội dung: `defaultMode: acceptEdits`, `additionalDirectories` = folder dự án (Phase 0, bàn giao, bài học, repo PRISM, thư mục các bot đang bật, `prototype.thu_muc`, `quyen.thu_muc_them`), sandbox bật với `autoAllowBashIfSandboxed` (lệnh Bash chạy không hỏi, chỉ ghi được trong folder dự án), cho phép đọc repo kit, bản hồ sơ cắt và file hồ sơ, `orca` và `kit/mo_phien.py` chạy ngoài sandbox, chặn đọc file bí mật (`~/.ssh`, `~/.aws`, keychain, `.env`...), `git push` luôn hỏi, tên miền ngoài `quyen.mang_cho_phep` thì hỏi.
- Gộp vào file đang có: giữ model và rule anh tự thêm, giữ `defaultMode` anh đã chọn nếu thoáng hơn (auto, bypass), sao lưu một lần ở `*.truoc-tony-agents`. Repo git thì thêm exclude.
- `kit/orca_bot.py`: ghi cùng khối quyền vào `<nhà Orca Bot>/.claude/settings.local.json` (Jarvis, Pepper Potts, Foreign Minister).
- Windows (không có sandbox): `che_do: tu_dong` lùi về danh sách lệnh cho phép (python, node, npm, npx, git add, git commit, mkdir, orca).
- Luật chung 22: trong folder dự án thì tự làm, không xin phép bằng lời; bị sandbox chặn thì sửa để chạy trong folder trước; ra ngoài thì nói một dòng lệnh làm gì, vì sao.
- `kiem` báo chế độ quyền và số folder dự án.

- **Hồ sơ:** thêm khối `quyen` (có mặc định, không cần sửa): `che_do` (tu_dong | sandbox | danh_sach | tat), `thu_muc_them`, `mang_cho_phep`.
- **Mở chat mới:** mọi bot (settings và luật chung đổi); Orca Bot bấm New chat.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that`. Lần đầu mở mỗi bot, Claude Code có thể hỏi tin cậy thư mục (trust): anh đồng ý một lần. Thử một phiếu Dum-E sửa prototype: không còn hỏi Bash trong folder dự án; lệnh nào vẫn hỏi thì gửi em tên lệnh.

## 1.6 — 09/12/2026

Sửa lỗi lệnh cài không ghi đè bản hồ sơ cắt theo bot (gặp khi cập nhật máy cá nhân lên 1.5, 09/12/2026).

- `kit/cai_dat.py`: bản hồ sơ cắt (`~/.claude/tony-agents/<du_an>/ho-so/<bot>.yaml`, kit 1.4) mang dấu sinh dạng ghi chú yaml, nhưng lệnh cài chỉ nhận dấu dạng ghi chú HTML. Hồ sơ gốc đổi rồi cài lại thì bản mới bị ghi sang `<bot>.tony-agents-moi.yaml` và bot vẫn đọc bản cũ (quyền, model, thư mục cũ). Nay lệnh cài nhận cả dấu yaml (`DAU_SINH_HO_SO`) và ghi đè; file anh tự viết ở đó vẫn được giữ như trước.
- `tests/test_kit.py`: test của `cap_nhat.py` bỏ qua gitignore toàn máy khi dựng repo giả (máy ignore `CLAUDE.md`, `AGENTS.md` làm hai test đỏ dù kit không lỗi).

- **Hồ sơ:** không đổi.
- **Mở chat mới:** không bot nào (CLAUDE.md và skill không đổi); bot nào có bản hồ sơ cắt vừa được ghi lại thì mở chat mới.
- **Anh làm tay:** máy đã sửa hồ sơ gốc từ sau khi lên 1.4: chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that`, rồi xoá các file `*.tony-agents-moi.yaml` còn sót trong `~/.claude/tony-agents/<du_an>/ho-so/`.

## 1.5 — 08/12/2026

Ngưỡng ngữ cảnh mỗi phiên theo model (anh chốt 08/12/2026, theo bản research `2026-12-08_nguong-phien_v0.1.md`).

- Luật chung 18 điểm 2: nối phiên theo ngưỡng của model, Opus và Fable khoảng 200 nghìn token (chậm nhất 300 nghìn), Sonnet 150 nghìn (chậm nhất 250 nghìn), Friday chạy Gemini 100 nghìn; nối trước khi Claude Code tự nén (khoảng 367 nghìn trên model 1M).
- Lệnh cài điền ngưỡng đúng model vào mục "Phiên của em" trong CLAUDE.md từng bot (`{{NGUONG_PHIEN}}`); Bot PRISM: worker vượt ngưỡng thì gửi phiếu `dung-lai` để Vision mở worker mới. `DOI-BOT.md` thêm cột "Nối phiên ở".
- Ngân sách nạp đầu phiên giữ 15000 token.

- **Hồ sơ:** không đổi.
- **Mở chat mới:** mọi bot (dùng `kit/mo_phien.py`); Jarvis, Pepper Potts, Friday, Foreign Minister mở chat mới trong mục Bots.
- **Anh làm tay:** chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` trên mỗi máy.

## 1.4 — 08/12/2026

Tối ưu context window (đánh giá 08/12/2026; anh chốt P1, P2, P3, P5, P7, P8; P4 luật chung hai tầng và P6 Orca Bot hai chế độ để sau).

- Nối phiên (P7): khối **Nối phiên** 7 dòng đầu mọi `TRANG-THAI.md` (việc và bước, quyết định trong phiên, đang chờ anh, phiếu đang mở, file đang sửa, đã thử và loại, bước đầu tiên của phiên sau), ghi ở mỗi cổng; `ban-giao-bot` mục 9, `noi-phien.md`, script `kiem_noi_phien.py`. Luật chung 11 đổi thành "ghi trạng thái ở mỗi cổng"; luật 18 thêm ba nhóm phiên (A mỗi PRD hay lô, B mỗi đợt họp, C chạy tiếp) và năm tiêu chí mở phiên mới. Mỗi CLAUDE.md có mục "Phiên của em". Vision ghi bước 1 đến 3 vào `00-kham-pha_NHAP.md` (mẫu `bots/vision/mau-kham-pha.md`). `mo_phien.py` chào kèm bước đầu tiên; hook sau khi nén nhắc đọc Nối phiên và nối phiên trước lần nén thứ hai.
- Hồ sơ cắt theo bot (P1): lệnh cài sinh `~/.claude/tony-agents/<du_an>/ho-so/<bot>.yaml` chỉ các khối bot dùng; Friday chỉ nhận khối `friday` và thư mục nó cần. CLAUDE.md trỏ `{{HO_SO_BOT}}`; script vẫn nhận hồ sơ gốc. Hook đầu phiên nhắc cài lại khi hồ sơ gốc sửa sau lần cài cuối.
- Skill theo thư mục bot (P2): skill của mỗi bot chép vào `<thư mục làm việc>/.claude/skills/` (Vision mượn `dume-hop-dong-dung`, Happy Hogan mượn `fm-soat-dor`); chỉ `ban-giao-bot` và skill Bot PRISM ở `~/.claude/skills`. Lệnh cài gỡ skill kit cũ có dấu `.tony-agents` ở `~/.claude/skills`. `orca_bot.py` chép skill vào `<nhà Orca Bot>/.claude/skills/`. Thư mục làm việc là repo git thì thêm `.claude/skills/` vào `.git/info/exclude`.
- `ban-giao-bot` gọn hơn (P3): phần phiếu theo loại (ngoài vòng PRISM, chấm, đợt 4, soát quyết định) tách sang `loai-phieu.md`, chỉ đọc khi gửi đúng loại; SKILL.md từ 15k xuống khoảng 9,6k ký tự.
- Trần file tăng dần (P5): `TRANG-THAI.md` chỉ giữ việc đang mở (luật 11); Jarvis chỉ đọc 7 ngày gần nhất của `_viec-truc-tiep.md`; `tony-ra-bai-hoc` giữ `LESSONS.md` tối đa 15 dòng, dòng cũ đã thành luật chuyển `LESSONS-luu.md` (sổ tuần vẫn tra mã). Lệnh mới `kit/do_ngu_canh.py` đo phần nạp đầu phiên từng bot trên máy, cảnh báo khi vượt `ngan_sach_nap` (hồ sơ, mặc định 15000 token).
- Friday (P8): `GEMINI.md` chỉ một đoạn trỏ về `AGENTS.md`, không nạp đôi vai.
- Jarvis tự mở phiên (anh chốt 08/12/2026, Foreign Minister giữ ở mục Bots): skill mới `jarvis-mo-phien` mở phiên mới cho bot khi đổi PRD (nhóm A), đổi đợt họp (Pepper), bot gửi phiếu mới `noi-phien`, hay kit lên bản mới. `mo_phien.py` thêm `--chi-khi-noi-phien-dat` và `--trang-thai` (không mở khi Nối phiên chưa ĐẠT), đổi tên pane cũ cùng tên thành `<tên> (cũ)` để phiếu không gửi nhầm, in handle phiên mới. Hồ sơ thêm `quyen_jarvis.mo_phien` (mặc định có). Luật 18: bot gửi Jarvis phiếu `noi-phien` thay vì báo anh khi hồ sơ bật Jarvis.

Số đo trên hồ sơ mẫu bật đủ bot (`do_ngu_canh.py`, ước 2,2 ký tự/token): phần kit nạp đầu phiên mỗi bot từ khoảng 14–17 nghìn xuống 9–13 nghìn token; mô tả skill mỗi bot thấy từ 33 skill (khoảng 5 nghìn token) xuống 3–9 skill (dưới 1,5 nghìn).

- **Hồ sơ:** thêm trường `ngan_sach_nap` (mặc định 15000) và `quyen_jarvis.mo_phien` (mặc định có); không migrate.
- **Mở chat mới:** mọi bot (dùng `kit/mo_phien.py`); Jarvis, Pepper Potts, Friday, Foreign Minister mở chat mới trong mục Bots.
- **Anh làm tay:** chạy `cap_nhat.py` cho mọi hồ sơ dự án trên máy (skill kit cũ ở `~/.claude/skills` bị gỡ); sau đó chạy `kit/do_ngu_canh.py --ho-so <hồ sơ> --chi-tiet` một lần và gửi kết quả (nhất là Vision ở Lab). Các thay đổi ở `guidelines/` (luật 11, 18) cần anh duyệt khi xem PR.

## 1.3 — 07/12/2026

Retro lần 1 (07/12/2026): sửa theo các topic anh đã chốt (T1–T18; T19, T20 để lần sau). Mốc thẻ điểm retro: 2026-12-07.

- Đội bot biết nhau (T5): `guidelines/ma-tran-doi-bot.md` (ai làm gì, ai gửi được cho ai, việc làm thẳng với anh, bốn loại câu A–D) và danh bạ `DOI-BOT.md` lệnh cài sinh vào thư mục bàn giao; mọi bot đọc đầu phiên.
- Luật chung 16–21: kiểm rồi mới báo (Đã kiểm / Chưa kiểm), câu hỏi cho anh có mô tả tối đa 2 dòng, mỗi việc một phiên và subagent cho việc một lượt, giữ nguyên vẹn nguồn chung, ma trận đội bot, việc làm tốt thì đúc thành skill.
- Jarvis (T1, T8, T13): model mặc định Opus; lô hỏi gom theo nhóm và bước bị chặn, chuyển một phiếu khi đủ nhóm; tự quyết câu có căn cứ (loại A, B qua Happy Hogan soát, C nhờ Friday); quyền thật đọc từ khối `quyen_jarvis` của hồ sơ.
- Giao thức phiếu: loại `soat-quyet-dinh`, `tom-tat`, `retro`, `diem-danh`; trường `thay_cho`, `bo_sung_cho`, `lo`, `nhom`, `chan`; giờ lấy bằng `date`; sổ sự kiện thêm cổng `tran-vong`, kết quả `chap-nhan-duoi-nguong`, chỉ số `cau-hoi-anh`, `tu-quyet`, `vong-cham`.
- Happy Hogan (T11, T12): mức 7,5; tối đa 3 ghi chú mỗi tiêu chí; ĐẠT CÓ ĐIỀU KIỆN khi lỗi còn lại không do bot; `tinh_diem.py --loi --ghi-so`; soát quyết định loại B; được nhờ Friday quét một mảng kiến thức.
- Friday: skill mới `friday-goi-kien-thuc` (gói ca tham chiếu theo mảng, nguồn công khai, anh duyệt mới thành nguồn chấm).
- Vision và PRISM (T2, T15): `kiem_goi.py` kiểm gói đặc tả không PRISM (G1–G7); cổng bảng chấm ĐẠT trước inbox; một lô feedback mỗi vòng validate, validate chỉ khi đủ trả lời và 4 lệnh kiểm sạch; sổ tay PRISM `<bai_hoc>/prism-so-tay.md` để Vision học dần mẫu finding; trần 5 vòng chỉ vượt khi anh cho phép bằng lời; Bot PRISM kiểm khoá validate, cấp mã sau khi kiểm nhánh remote, giữ phần người khác khi gộp.
- Prototype (T9): hợp đồng dựng có "Luồng trong phạm vi" và "Luồng bị ảnh hưởng" (từ `FEATURE-MAP.md`); Dum-E và Vision đi hết từng luồng, mọi nút dẫn tới đâu đó, nhãn "Chưa làm ở lát này"; không chạy lại cả dự án; `kiem_html.py` bắt id trùng, chữ "Ngoài phạm vi", nhận email miền `.example`, `.test`.
- Foreign Minister (T14): ghi lô lên Jira từ file, đóng băng nguồn, quyền theo trường, file trạng thái lô, chế độ nhanh; `so_jira.py` so story trên Jira với file nguồn.
- Karen (T18): Người chốt ghi hai phần (ai chốt · xuất xứ), chỉ "Đã chốt" khi dẫn đúng câu anh trả lời, quy ước lời miệng và đảo quyết định; Vision gửi ghi sổ ngay khi mỗi PRD ĐẠT.
- Phiên (T6, T7): `kit/mo_phien.py` mở phiên cho cả đội đúng thư mục, model, tên pane; hook đầu phiên nhắc khi model lệch hồ sơ và nhắc đọc lại `TRANG-THAI.md` sau khi nén.
- Tony (T10, T16): `the_diem.py` so chỉ số giữa các kỳ retro; quy trình retro chốt một lô; gom đề xuất "đúc skill".

- **Hồ sơ:** thêm khối `quyen_jarvis` (mặc định không quyền nào); `model.jarvis` mặc định đổi sang `opus`; không migrate.
- **Mở chat mới:** mọi bot (dùng `kit/mo_phien.py`); Jarvis, Pepper Potts, Friday mở chat mới trong mục Bots.
- **Anh làm tay:** ghi `model.jarvis: opus` vào hồ sơ và đổi model Jarvis trong Orca Bot; điền `quyen_jarvis` nếu muốn trao quyền; hồ sơ máy công ty đặt `story.tc_nhap: false` nếu PO giữ test case cho QC; chạy `cap_nhat.py` rồi `mo_phien.py` (CAI-DAT.md mục 22–23). Các thay đổi ở `guidelines/` (luật 16–21, ma trận) cần anh duyệt khi xem PR.

## 1.2 — 04/12/2026

Foreign Minister chỉ đọc comment tag anh (đề xuất từ buổi cài máy công ty 04/12/2026).

- Hồ sơ thêm `jira.chi_doc_khi_tag` (mặc định `false`), `jira.ten_tag` (trống = `jira.ten_po`) và `jira.gom_bot_dor_khi_tag` (mặc định `true`).
- `loc_comment.py`: khi bật, chỉ giữ comment mention một tên trong `ten_tag` (chữ `@<tên>` hoặc trường `mention`), hoặc reply (trường `tra_loi_cho`, nhiều tầng) trong thread của comment tag anh hay của comment của anh. Comment bot DoR vẫn gom khi `gom_bot_dor_khi_tag: true`. Cờ `--chi-khi-tag` để chạy thử. `@<tên>` so khớp trọn tên (`@hai` không còn khớp `@hailey`).
- Thẻ trả lời có nhãn `trả lời được, có nguồn` / `cần anh chốt` / `chỉ báo tin`; script gợi ý, `fm-soan-tra-loi` chốt sau khi tra nguồn. Vẫn duyệt từng comment trước khi đăng (luật chung 8), nhãn không đăng lên Jira.
- `cai_dat.py kiem` cảnh báo khi bật chế độ tag mà `ten_tag` và `ten_po` đều trống.

- **Hồ sơ:** thêm trường `jira.chi_doc_khi_tag`, `jira.ten_tag`, `jira.gom_bot_dor_khi_tag`, đều có mặc định; không migrate.
- **Mở chat mới:** Foreign Minister.
- **Anh làm tay:** muốn bật thì thêm `chi_doc_khi_tag: true` (và `ten_tag` nếu cần) vào khối `jira` của hồ sơ dự án.

## 1.1 — 03/12/2026

Sổ tuần đội bot và vòng học khép kín (phương án C anh chọn 03/12/2026).

- Luật chung 15: mỗi lần anh duyệt, sửa hay chen vào, bot ghi một dòng sổ sự kiện kèm câu của anh và một nhãn lý do. Script `skills/ban-giao-bot/scripts/ghi_su_kien.py`, hướng dẫn `skills/ban-giao-bot/so-su-kien.md`.
- Ba chỉ số đo vào cùng sổ: Vision ghi số vòng validate mỗi PRD, Happy Hogan ghi điểm vòng 1, Foreign Minister ghi số câu hỏi lại mỗi story.
- Karen có skill mới `karen-so-tuan` (script `so_tuan.py`): file tuần gồm tỉ lệ duyệt ngay theo bot, can thiệp theo nhãn, chỉ số đo, luật đã có mà còn lặp, can thiệp chưa thành bài học.
- `LESSONS.md` thêm cột Mã (`BH-xxx`). Nạp sẵn 10 bài học: 5 vướng khi cài kit, 1 của Jarvis (tìm bot ở Projects), 4 lỗi lặp của brief rút từ vòng trung chuyển của 3 PRD cũ.
- Tony: `gom_bai_hoc.py --so-tuan` đọc file tuần; `tony-ra-bai-hoc` cấp mã bài học và có bước rà sổ tuần cùng anh.
- `vision-kiem-brief` ghi bài học vào thư mục bài học của dự án, không sửa `LESSONS.md` trong repo nữa (khớp luật chung 13).

- **Hồ sơ:** không đổi.
- **Mở chat mới:** mọi bot (luật chung đổi).
- **Anh làm tay:** tạo automation Karen sổ tuần đội bot ở trạng thái tắt nếu muốn (CAI-DAT.md mục 21).

## 1.0 — 03/12/2026

Mốc đầu tiên đánh số. Gồm toàn bộ bốn đợt bot đã merge tới PR #9.

- Thêm `VERSION`, `CHANGELOG.md`, lệnh `kit/cap_nhat.py` (kéo bản mới, migrate hồ sơ, kiểm, cài lại, ghi SOUL.md, báo bot cần mở chat mới).
- Hồ sơ có trường `phien_ban_ho_so`; `kit/migrate_ho_so.py` nâng hồ sơ cũ, có sao lưu.
- Lệnh cài ghi dấu đã cài `~/.claude/tony-agents/<du_an>/da-cai.json` và thêm một hook đầu phiên vào `~/.claude/settings.json`: bot tự nhắc khi bản đã cài cũ hơn repo.
- Bài học ở máy chạy dự án ghi vào `thu_muc.bai_hoc` (ngoài repo lõi). Repo lõi ở máy dự án chỉ kéo về, không sửa. Tony gom bằng `gom_bai_hoc.py --bai-hoc`.
- Lệnh cài thôi báo thừa về model khi `.claude/settings.json` đã ghi đúng model.

- **Hồ sơ:** migrate lên bản 1 (thêm dòng `phien_ban_ho_so: 1`). Trường mới không bắt buộc: `thu_muc.bai_hoc`, `nhac_ban_moi`.
- **Mở chat mới:** mọi bot.
- **Anh làm tay:** lần đầu chạy `python3 kit/cap_nhat.py --ho-so <hồ sơ> --that` thay cho `cai_dat.py cai` (xem CAP-NHAT.md).
