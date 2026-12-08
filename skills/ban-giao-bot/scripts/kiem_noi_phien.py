#!/usr/bin/env python3
"""Kiểm khối "Nối phiên" trong TRANG-THAI.md (kit 1.4, luật chung 11 và 18).

    python kiem_noi_phien.py <TRANG-THAI.md>

ĐẠT khi có tiêu đề "## Nối phiên" và đủ 7 dòng, không dòng nào trống hay còn chỗ `<...>` của mẫu.
Mã thoát: 0 ĐẠT, 1 thiếu hay còn trống, 2 không đọc được file.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TRUONG = ["Việc và bước", "Quyết định trong phiên", "Đang chờ anh", "Phiếu đang mở", "File đang sửa",
          "Đã thử và loại", "Bước đầu tiên của phiên sau"]
RE_KHOI = re.compile(r"^##\s+Nối phiên\s*$(.*?)(?=^##\s|\Z)", re.M | re.S)


def kiem(noi_dung: str) -> list[str]:
    """Danh sách lỗi; rỗng là ĐẠT."""
    m = RE_KHOI.search(noi_dung)
    if not m:
        return ["không có khối '## Nối phiên'"]
    khoi, loi = m.group(1), []
    for t in TRUONG:
        dm = re.search(rf"^\s*-\s*{re.escape(t)}\s*:\s*(.*)$", khoi, re.M)
        if not dm:
            loi.append(f"thiếu dòng '{t}'")
        elif not dm.group(1).strip() or re.search(r"<[^>]+>", dm.group(1)):
            loi.append(f"dòng '{t}' còn trống hoặc còn chỗ <...> của mẫu")
    return loi


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__.strip())
        return 2
    try:
        noi_dung = Path(argv[0]).read_text(encoding="utf-8")
    except OSError as e:
        print(f"Không đọc được {argv[0]}: {e}")
        return 2
    loi = kiem(noi_dung)
    if loi:
        print("CHƯA ĐẠT: " + "; ".join(loi))
        return 1
    print("ĐẠT: khối Nối phiên đủ 7 dòng.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
