#!/usr/bin/env python3
"""Sinh test case nháp từ AC của một story (khung story v0.2, cùng khung skill fm-soat-dor dùng).

    python sinh_tc.py <story.md> [--ra <file .md>]

Mỗi AC sinh một test case: Tiền điều kiện = Tình huống, Bước = Khi, Kết quả mong đợi = Kết quả
(chép nguyên văn, không thêm ý), kèm bằng chứng cần nộp. Câu chữ hiển thị nằm trong Description mà không
AC nào nhắc tới thì sinh dòng [CẦN QC XÉT]: spec có câu chữ nhưng chưa có AC kiểm nó.

Test case đánh số #1, #2... trong file, không đặt mã TC-xx (mã TC do QC đặt trên Jira).
Script chỉ đọc story; ghi ra file khi có --ra, không thì in ra màn hình.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Dùng chung bộ đọc story của fm-soat-dor (cùng nằm trong thư mục skills, ở repo lõi lẫn ~/.claude/skills).
_KS = Path(__file__).resolve().parents[2] / "fm-soat-dor" / "scripts" / "kiem_story.py"
_spec = importlib.util.spec_from_file_location("kiem_story", _KS)
kiem_story = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("kiem_story", kiem_story)
_spec.loader.exec_module(kiem_story)

RE_TRICH = re.compile(r"[\"“]([^\"”]+)[\"”]")


def bang_chung(ket_qua: str) -> str:
    ds = ["ảnh hoặc video màn hình", "dữ liệu thử đã dùng"]
    if RE_TRICH.search(ket_qua):
        ds.append("đối chiếu nguyên văn câu chữ")
    if re.search(r"\b(lưu|ghi|trạng thái|khoá|mở khoá|huỷ|hủy|trừ|cộng)\b", ket_qua, re.I):
        ds.append("trạng thái dữ liệu hoặc log, response")
    return "; ".join(ds)


def sinh(st) -> tuple[list[dict], list[str]]:
    tc = []
    for ma, t in st.ac.items():
        kq = t.get("Kết quả", "")
        tc.append({"ac": ma, "tien_dieu_kien": t.get("Tình huống", ""), "buoc": t.get("Khi", ""),
                   "ket_qua": kq, "bang_chung": bang_chung(kq)})
    tat_ca_ac = " ".join(" ".join(t.values()) for t in st.ac.values())
    thieu = []
    for cau in RE_TRICH.findall(st.description.get("Câu chữ hiển thị", "")):
        if cau not in tat_ca_ac:
            thieu.append(cau)
    return tc, thieu


def thanh_md(st, tc: list[dict], thieu: list[str]) -> str:
    don = lambda s: (s or "[CHƯA CÓ]").replace("|", "\\|")  # noqa: E731
    dong = [
        f"# Test case nháp: {st.meta.get('issue', '')} {st.meta.get('title', '')}".rstrip(),
        "",
        "Nháp do Foreign Minister sinh từ AC nguyên văn, để Happy Hogan chấm và để QC tham khảo khi viết TC. "
        "Không phải test case chính thức.",
        "",
        "| # | AC | Tiền điều kiện | Bước | Kết quả mong đợi | Bằng chứng cần nộp |",
        "|---|---|---|---|---|---|",
    ]
    for i, x in enumerate(tc, 1):
        dong.append(f"| {i} | {x['ac']} | {don(x['tien_dieu_kien'])} | {don(x['buoc'])} | {don(x['ket_qua'])} | {x['bang_chung']} |")
    for cau in thieu:
        dong.append(f"| [CẦN QC XÉT] | không có AC | | | hiện \"{don(cau)}\" | spec có câu chữ này nhưng chưa AC nào kiểm |")
    return "\n".join(dong) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Sinh test case nháp từ AC của story")
    p.add_argument("story", type=Path)
    p.add_argument("--ra", type=Path)
    a = p.parse_args(argv)
    st = kiem_story.doc_story(a.story)
    if not st.ac:
        print("Story không có AC theo khung (#### AC-xxx với Tình huống / Khi / Kết quả).")
        return 1
    tc, thieu = sinh(st)
    md = thanh_md(st, tc, thieu)
    if a.ra:
        a.ra.write_text(md, encoding="utf-8")
        print(f"Đã ghi {a.ra}: {len(tc)} test case, {len(thieu)} câu chữ chưa có AC.")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
