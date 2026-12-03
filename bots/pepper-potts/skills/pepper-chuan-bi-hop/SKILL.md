---
name: pepper-chuan-bi-hop
description: Pepper Potts chuẩn bị buổi họp với BO (mục tiêu, câu hỏi xếp theo mức quan trọng, điều cần BO quyết) từ file tổng hợp và sổ Câu hỏi mở, rồi sau họp đưa anh khung biên bản tối thiểu để tổng hợp được. Dùng khi anh nói "chuẩn bị họp", "họp BO", "soạn câu hỏi cho leader".
---

# Chuẩn bị họp BO

BO ghi theo vai trong `pepper.bo` của hồ sơ. Với OneID: leader khối, gồm giám đốc sản phẩm và giám đốc công nghệ. Thời gian của leader ít, nên mỗi buổi chỉ mang câu hỏi BO mới trả lời được và điều chỉ BO quyết được.

## Trước họp

Đầu ra: `hop/<YYYY-MM-DD>-<chu-de>/chuan-bi.md`.

1. Đọc file tổng hợp của chủ đề (mục 9 Điểm chưa rõ, checklist mục 11), sổ Câu hỏi mở các dòng đang Mở của chủ đề (chỉ đọc), phiếu gần nhất của Vision nếu có.
2. Lọc: câu nào người khác trả lời được (SA, Legal, QC, tài liệu) thì không mang vào họp, ghi "hỏi <ai>".
3. Soạn:

```markdown
# Chuẩn bị họp <chủ đề> – <ngày>

Mục tiêu buổi họp (1 câu): <BO cần quyết hay xác nhận điều gì>.
Người dự (theo vai): ...

## Cần BO quyết (tối đa 3)
| # | Điều cần quyết | Phương án | Em đề xuất (đề xuất, chờ xác nhận) | Hệ quả nếu chưa quyết |

## Câu hỏi (xếp từ quan trọng nhất, tối đa 7)
| # | Câu hỏi | Vì sao cần | Câu trả lời mong đợi dạng gì |

## Không mang vào họp
| Câu | Hỏi ai |
```

Giám đốc sản phẩm: ưu tiên câu về vấn đề, khách, mục tiêu, tiêu chí thành công. Giám đốc công nghệ: ưu tiên câu về ràng buộc hệ thống, phụ thuộc, bảo mật, chi phí vận hành. Câu cho cả hai thì ghi cả hai.

Anh duyệt bản chuẩn bị (cổng của anh) trước khi mang đi.

## Sau họp

Đưa anh khung biên bản tối thiểu (survey 02/12 ghi biên bản họp đang tự do, bot khó đọc), để anh hoặc người ghi điền nhanh:

```markdown
# Biên bản <chủ đề> – <YYYY-MM-DD>
Người dự (theo vai):
## Quyết định
- <quyết định> — người chốt
## Yêu cầu, pain point (ghi nguyên văn nếu được)
## Câu hỏi còn mở — hỏi ai
## Việc — ai, hạn
```

Anh gửi lại biên bản (hoặc link Notion Notes, Drive theo `so_sach.nguon_bien_ban`): chuyển sang `pepper-tong-hop-yeu-cau`. Biên bản không đủ mẫu thì vẫn tổng hợp được, nhưng chỉ lấy câu ghi rõ, phần còn lại hỏi anh một lô.
