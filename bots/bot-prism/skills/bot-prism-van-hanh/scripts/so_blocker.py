#!/usr/bin/env python3
"""So hai bản kết quả lệnh kiểm để tách blocker cũ và blocker mới.

    python so_blocker.py <kết quả trước> <kết quả sau>

Lấy các dòng có chữ "blocker" hoặc mã luật dạng XS-1, SEM-1, PROD-3, VP-17..., bỏ số
thứ tự và khoảng trắng thừa rồi so tập dòng. In ba nhóm: mới, đã hết, còn nguyên.
Đây là trợ giúp đọc nhanh; bản nguyên văn vẫn là nguồn chính.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_DONG = re.compile(r"blocker|\b(?:XS|SEM|PROD|VP|DOC|LINK|PROP)(?:-[A-Z]+)?-\d+\b", re.IGNORECASE)


def chuan_hoa(dong: str) -> str:
    dong = re.sub(r"^\s*[-*\d.)\]]+\s*", "", dong)
    dong = re.sub(r"\b(?:R\d+-\d+|run[-_ ]?\w+)\b", "", dong)  # mã vòng và mã run thay đổi mỗi lần
    return re.sub(r"\s+", " ", dong).strip()


def doc(p: str) -> set[str]:
    van_ban = Path(p).read_text(encoding="utf-8", errors="replace")
    return {chuan_hoa(d) for d in van_ban.splitlines() if RE_DONG.search(d)}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    truoc, sau = doc(argv[0]), doc(argv[1])
    moi, het, con = sorted(sau - truoc), sorted(truoc - sau), sorted(sau & truoc)
    print(f"Mới: {len(moi)} · Đã hết: {len(het)} · Còn nguyên: {len(con)}")
    for ten, ds in (("MỚI", moi), ("ĐÃ HẾT", het), ("CÒN NGUYÊN (có từ trước)", con)):
        print(f"\n## {ten}")
        for d in ds:
            print(f"- {d}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
