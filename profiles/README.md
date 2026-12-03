# profiles

Hồ sơ dự án cho bot biết một dự án cụ thể làm việc thế nào: nguồn chân lý, quy ước, tracker, đường design, ngoại lệ so với luật chung.

Repo chỉ giữ **mẫu trống** ở [`profiles/_mau/ho-so-du-an.yaml`](_mau/ho-so-du-an.yaml). Hồ sơ đã điền của dự án thật nằm ngoài repo, trên máy chạy dự án đó, và `.gitignore` đã chặn các thư mục con khác của `profiles/`.

Mỗi hồ sơ dự án có trường `kenh_trao_doi`, nhận `slack` hoặc `telegram`: kênh anh chọn để trao đổi với các bot của dự án đó. Token và webhook của kênh là secret, để ngoài repo. Checklist cài đặt đầy đủ ở [docs/thiet-ke-doi-bot.md](../docs/thiet-ke-doi-bot.md).
