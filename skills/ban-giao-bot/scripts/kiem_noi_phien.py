#!/usr/bin/env python3
"""Kiểm khối "Nối phiên" trong TRANG-THAI.md (kit 1.4, luật chung 11 và 18).

    python kiem_noi_phien.py <TRANG-THAI.md>
    python kiem_noi_phien.py --gio <phiếu.md> [<file khác> ...]      # kit 1.10: giờ ghi trong file có khớp giờ ghi file

ĐẠT khi có tiêu đề "## Nối phiên" và đủ 7 dòng, không dòng nào trống hay còn chỗ `<...>` của mẫu.
`--gio` (kit 1.10, Vision 15/12/2026 gõ ước lượng giờ lệch 4–16 phút ở 4 phiếu): so `tao_luc:` của front matter, hay
"Cập nhật lúc:" của khối Nối phiên, với giờ file được ghi; lệch quá LECH_PHUT phút thì CHƯA ĐẠT. Chạy ngay sau khi ghi.
Mã thoát: 0 ĐẠT, 1 thiếu hay còn trống hay giờ lệch, 2 không đọc được file.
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


LECH_PHUT = 3
RE_GIO = re.compile(r"^(?:tao_luc\s*:|Cập nhật lúc\s*:)\s*['\"]?(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", re.M)


def kiem_gio(noi_dung: str, mtime: float) -> str:
    """Câu lỗi khi giờ ghi trong file lệch giờ ghi file quá LECH_PHUT phút; rỗng khi khớp hay không có giờ."""
    from datetime import datetime
    m = RE_GIO.search(noi_dung)
    if not m:
        return ""
    ghi = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M")
    that = datetime.fromtimestamp(mtime)
    lech = abs((that - ghi).total_seconds()) / 60
    if lech <= LECH_PHUT:
        return ""
    return (f"giờ ghi trong file {m.group(1)} lệch giờ ghi file {that:%Y-%m-%d %H:%M} khoảng {round(lech)} phút: "
            "lấy giờ bằng `orca_gui.py gio`, không gõ ước lượng")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--gio"] and len(argv) > 1:
        hong = 0
        for f in argv[1:]:
            try:
                loi = kiem_gio(Path(f).read_text(encoding="utf-8"), Path(f).stat().st_mtime)
            except OSError as e:
                print(f"Không đọc được {f}: {e}")
                return 2
            print(f"{'CHƯA ĐẠT' if loi else 'ĐẠT'}: {f}" + (f": {loi}" if loi else ""))
            hong += bool(loi)
        return 1 if hong else 0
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
