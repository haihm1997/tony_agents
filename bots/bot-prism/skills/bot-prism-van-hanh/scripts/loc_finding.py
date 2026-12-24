#!/usr/bin/env python3
"""Lọc và đếm finding trong báo cáo validate, thay cho lệnh ghép grep | sort | uniq phải hỏi quyền (kit 1.16).

    python loc_finding.py <báo cáo> [--muc blocker,warn] [--luat SEM,XS-1] [--truoc <báo cáo vòng trước>]

In bảng số finding theo lớp luật (SEM-1, PROD-5...), rồi từng dòng. Có `--truoc` thì thêm cột vòng trước và nêu lớp có
ở **cả hai vòng**: đó là lớp cần rà cả nhóm thay vì sửa từng finding (skill vision-chay-vong). Nhận dòng nào có mã luật.
Mã thoát: 0 đọc được; 1 không thấy finding nào (xem lại file, không kết luận là sạch); 2 không đọc được file.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_LUAT = re.compile(r"\b((?:XS|SEM|PROD|VP|DOC|LINK|PROP)(?:-[A-Z]+)?-\d+)\b")
RE_MUC = re.compile(r"\b(blocker|warn(?:ing)?|info)\b", re.IGNORECASE)


def doc(p: Path) -> list[tuple[str, str, str]]:
    """(mức, lớp luật, dòng). Mức lấy ở dòng đó, không có thì ở tiêu đề mục gần nhất phía trên."""
    ra, muc_tieu_de = [], ""
    for d in p.read_text(encoding="utf-8", errors="replace").splitlines():
        m, l = RE_MUC.search(d), RE_LUAT.search(d)
        muc = (m.group(1).lower() if m else "").replace("warning", "warn")
        if d.lstrip().startswith("#") and not l:
            muc_tieu_de = muc
        elif l:
            ra.append((muc or muc_tieu_de or "?", l.group(1), re.sub(r"\s+", " ", d).strip()))
    return ra


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bao_cao", type=Path)
    ap.add_argument("--muc", default="", help="blocker,warn,info")
    ap.add_argument("--luat", default="", help="lớp hay nhóm luật, ví dụ SEM,XS-1")
    ap.add_argument("--truoc", type=Path, help="báo cáo vòng trước để so")
    a = ap.parse_args(argv)
    muc = {x.strip().lower() for x in a.muc.split(",") if x.strip()}
    luat = [x.strip().upper() for x in a.luat.split(",") if x.strip()]

    def loc(p: Path) -> list[tuple[str, str, str]]:
        return [f for f in doc(p) if (not muc or f[0] in muc)
                and (not luat or any(f[1] == x or f[1].startswith(x + "-") for x in luat))]

    try:
        nay, truoc = loc(a.bao_cao), loc(a.truoc) if a.truoc else []
    except OSError as e:
        print(f"Không đọc được: {e}")
        return 2
    dem, dem_t = Counter(f[1] for f in nay), Counter(f[1] for f in truoc)
    print("| Lớp luật | Vòng này |" + (" Vòng trước |" if a.truoc else ""))
    print("|---|---|" + ("---|" if a.truoc else ""))
    for l in sorted(set(dem) | set(dem_t), key=lambda x: (-dem[x], x)):
        print(f"| {l} | {dem[l]} |" + (f" {dem_t[l]} |" if a.truoc else ""))
    if a.truoc:
        lap = sorted(set(dem) & set(dem_t))
        print("\nLớp có ở cả hai vòng: " + (", ".join(lap) + ". Rà cả nhóm trước khi sửa tiếp." if lap else "không."))
    print()
    for m, l, d in nay:
        print(f"- [{m}] {d}")
    if not nay:
        print("Không thấy finding nào khớp. Mở báo cáo xem lại trước khi kết luận là sạch.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
