---
epic: EP-001
brief_version: v0.1
date: 2026-12-05
owner: "<PO>"
status: Nháp
effective_truth_pinned: "sprint/2 @ COMMIT"
sprint_target: sprint-v2
product_state_at_target: DRAFT
prism_command: "import product"
import_scope: "Chỉ phần nhắc hồ sơ"
---

# Solution brief (giả): nhắc khách cập nhật hồ sơ

## 0. Tóm tắt
Đổi cách nhắc hồ sơ: form không tự hiện lại, chỉ hiện gợi ý.

## 1. Executive Summary
Giảm làm phiền khách.

## 2. Problem Statement
Khách bỏ qua form nhiều lần.

## 3. Goals & Success Metrics
| KPI | Số nền | Mục tiêu | Mốc | Người đo |
|---|---|---|---|---|
| Tỷ lệ bỏ qua form | 60% | 30% | 3 tháng | <PO> |

## 4. Business & Process Flows
```mermaid
flowchart LR
  A[Khách đăng nhập] --> B[Gợi ý cập nhật hồ sơ]
```

## 5. Product Scope
- Must: gợi ý cập nhật hồ sơ sau đăng nhập.

Ngoài phạm vi:
- Nhắc qua email

## 6. Assumptions & Constraints
### 6.3 Quy tắc nghiệp vụ
Quy tắc 1: gợi ý hiện lại khi đủ 7 × 24 giờ kể từ lúc khách bỏ qua.

## 7. Phụ thuộc giữa Epic
Không có.

## 8. Dependencies & Integrations
Không có.

## 9. NFR
Theo NFR đã duyệt.

## 10. Kịch bản nghiệm thu nghiệp vụ
### 10.1 Happy: khách mở gợi ý
- Khi khách chạm gợi ý thì mở form hồ sơ.
### 10.2 Edge: khách bỏ qua gợi ý
- Khi khách bỏ qua thì gợi ý ẩn, chờ SA xác nhận HTTP 429.

## 11. Câu chữ hiển thị
"Cập nhật hồ sơ để dùng nhanh hơn"

## 12. Từ dùng trong tài liệu
Gợi ý: thẻ nhỏ trên trang chủ.

## 13. Persona và dữ liệu mẫu
PERSONA-009 và US-NEW-1.

## 14. Industry Lens
- Gợi ý không chặn [industry-standard]
- Hiện lại theo chu kỳ [common]

Tổng: 2 [industry-standard], 1 [common], 0 [niche]

## 15. Rủi ro / Open Risks / Câu hỏi mở
### 15.3 Câu hỏi mở
| # | Câu hỏi | Đích |
|---|---|---|
| 1 | Có đo theo app không | chặn sprint này |

## 16. Mã hiện có bị chạm
- BR-002: sửa theo brief.
- Nguyên tắc BRD-BR-005 giữ nguyên.

## Nguồn
- docs/product/prd.md
