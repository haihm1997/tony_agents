#!/usr/bin/env python3
"""Vision gộp một nhánh vào nhánh sprint theo lời anh (kit 1.16). Mặc định tắt: hồ sơ phải có `quyen_vision.merge`.

    python3 <kit>/kit/gop_nhanh.py --ho-so <hồ sơ> --kho <kho> --tu docs/<nhánh> --vao sprint/<n> \
        --loi-anh "<câu của anh nguyên văn, giờ>" [--that]

Vì sao: một lệnh "merge" của anh từng đi qua 4 phiếu. Lệnh này để Vision làm một bước mà vẫn có rào bằng máy:
  - chỉ kho trong `quyen_vision.merge`, chỉ nhánh đích `sprint/*`; `main`, `master` luôn là của anh;
  - cần câu của anh nguyên văn, ghi vào commit gộp để tra lại;
  - cây làm việc phải sạch, nhánh đích ở máy phải trùng hay đi trước bản trên remote;
  - gộp bằng `--no-ff`. Xung đột thì huỷ, trả kho về nhánh đang đứng, báo file xung đột; không tự giải.
Lệnh không push. Không có `--that` thì chỉ in các commit sẽ gộp.
Mã thoát: 0 xong; 1 không gộp được; 2 ngoài quyền hay sai tham số.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cai_dat  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_DICH = re.compile(r"^sprint/[\w.-]+$")
RE_NHANH = re.compile(r"^(?!-)[\w./-]+$")


def git(kho: Path, *ts: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", kho.as_posix(), *ts], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ho-so", type=Path, required=True)
    ap.add_argument("--kho", type=Path, required=True)
    ap.add_argument("--tu", required=True, help="nhánh cần gộp")
    ap.add_argument("--vao", required=True, help="nhánh đích, chỉ sprint/*")
    ap.add_argument("--loi-anh", required=True, help="câu của anh, nguyên văn kèm giờ")
    ap.add_argument("--that", action="store_true", help="gộp thật; không có thì chỉ xem trước")
    a = ap.parse_args(argv)

    kho = a.kho.expanduser().resolve()
    if kho not in cai_dat.kho_vision_merge(cai_dat.doc_ho_so(a.ho_so)):
        print(f"KHÔNG GỘP: {kho} không có trong quyen_vision.merge của hồ sơ. Báo anh lệnh để anh tự chạy.")
        return 2
    if not RE_DICH.match(a.vao) or not RE_NHANH.match(a.tu) or a.tu == a.vao:
        print(f"KHÔNG GỘP: chỉ gộp vào sprint/<tên>, không vào '{a.vao}'. main là của anh.")
        return 2
    if len(a.loi_anh.strip()) < 5:
        print("KHÔNG GỘP: thiếu câu của anh nguyên văn.")
        return 2
    ma, ra = git(kho, "status", "--porcelain")
    if ma or ra:
        print(f"KHÔNG GỘP: cây làm việc chưa sạch:\n{ra[:600]}")
        return 1
    for nh in (a.tu, a.vao):
        if git(kho, "rev-parse", "--verify", "--quiet", f"refs/heads/{nh}")[0]:
            print(f"KHÔNG GỘP: không có nhánh '{nh}' ở máy.")
            return 1
    if git(kho, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{a.vao}")[0] == 0:
        ma, ra = git(kho, "fetch", "origin", a.vao)
        if ma:
            print(f"KHÔNG GỘP: chưa lấy được bản mới của {a.vao}: {ra[:300]}")
            return 1
        if git(kho, "merge-base", "--is-ancestor", f"origin/{a.vao}", a.vao)[0]:
            print(f"KHÔNG GỘP: {a.vao} ở máy thiếu commit so với origin. Nhờ Bot PRISM `git pull --ff-only` trước.")
            return 1
    _, ds = git(kho, "log", "--oneline", f"{a.vao}..{a.tu}")
    if not ds:
        print(f"{a.tu} đã nằm trong {a.vao}, không có gì để gộp.")
        return 0
    print(f"{len(ds.splitlines())} commit của {a.tu} sẽ vào {a.vao}:\n{ds}")
    if not a.that:
        print("\nXem trước. Thêm --that để gộp.")
        return 0
    _, dang = git(kho, "rev-parse", "--abbrev-ref", "HEAD")
    ma, ra = git(kho, "switch", a.vao)
    if ma:
        print(f"KHÔNG GỘP: không chuyển được sang {a.vao}: {ra[:300]}")
        return 1
    ma, ra = git(kho, "merge", "--no-ff", "-m", f"merge: {a.tu} vào {a.vao}", "-m", f"Lời anh: {a.loi_anh.strip()}", a.tu)
    if ma:
        _, xd = git(kho, "diff", "--name-only", "--diff-filter=U")
        git(kho, "merge", "--abort")
        if dang != "HEAD":
            git(kho, "switch", dang)
        print(f"KHÔNG GỘP được, đã huỷ và trả về {dang}. " + (f"File xung đột:\n{xd}" if xd else ra[:600]))
        return 1
    print(f"ĐÃ GỘP vào {a.vao}, commit {git(kho, 'rev-parse', '--short', 'HEAD')[1]}. Chưa push.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
