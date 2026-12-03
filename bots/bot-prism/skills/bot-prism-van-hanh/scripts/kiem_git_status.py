#!/usr/bin/env python3
"""Kiểm `git status` chỉ có file nằm trong danh sách cho phép.

    python kiem_git_status.py --repo <repo> --cho-phep "docs/inbox/processed/" "docs/sprint-v*/product/" "prism-config.md"

Mẫu kết thúc bằng "/" là thư mục (mọi file bên trong); có thể dùng * và ?.
Mã thoát: 0 khi mọi file đều được phép, 1 khi có file ngoài danh sách, 2 khi lỗi git.
Chỉ đọc, không đổi gì trong repo.
"""

from __future__ import annotations

import argparse
import fnmatch
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def duoc_phep(duong_dan: str, mau: list[str]) -> bool:
    for m in mau:
        if m.endswith("/"):
            if fnmatch.fnmatch(duong_dan, m + "*") or duong_dan.startswith(m):
                return True
        elif fnmatch.fnmatch(duong_dan, m):
            return True
    return False


def doc_status(repo: str) -> list[tuple[str, str]]:
    ra = subprocess.run(
        ["git", "-C", repo, "status", "--porcelain=v1", "-uall", "-z"],
        check=True, capture_output=True, text=True, encoding="utf-8", errors="replace",
    ).stdout
    muc, phan = [], ra.split("\0")
    i = 0
    while i < len(phan):
        dong = phan[i]
        if not dong:
            i += 1
            continue
        ma, duong_dan = dong[:2], dong[3:]
        muc.append((ma, duong_dan))
        if ma[0] in "RC":  # đổi tên: phần tử sau là tên cũ
            muc.append((ma, phan[i + 1]))
            i += 1
        i += 1
    return muc


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--repo", required=True)
    p.add_argument("--cho-phep", nargs="+", required=True)
    a = p.parse_args(argv)
    try:
        ds = doc_status(a.repo)
    except subprocess.CalledProcessError as e:
        print(f"Lỗi git: {e.stderr}", file=sys.stderr)
        return 2
    ngoai = [(m, d) for m, d in ds if not duoc_phep(d, a.cho_phep)]
    print(f"git status: {len(ds)} file thay đổi, {len(ngoai)} file ngoài danh sách cho phép.")
    for m, d in ds:
        nhan = "NGOÀI" if (m, d) in ngoai else "được phép"
        print(f"  [{m}] {d}  ({nhan})")
    if ngoai:
        print("DỪNG: có file ngoài phạm vi. Báo anh kèm danh sách trên, không tự restore.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
