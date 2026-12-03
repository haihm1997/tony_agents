#!/usr/bin/env python3
"""Gom bài học của cả đội bot cho Tony (bot).

    python gom_bai_hoc.py --kit <repo lõi> [--bai-hoc <thư mục> ...] [--de-xuat <thư mục .md>] [--them <file.md> ...]

Đọc bảng | Ngày | Tình huống | Bài học | Đã thành luật ở đâu | trong mọi bots/*/LESSONS.md.
In:
  - dòng chưa thành luật (cột cuối trống), theo bot;
  - nhóm dòng giống nhau (chung từ ≥ 50% theo cột Bài học): ứng viên "lần 2 → script kiểm";
  - dòng lộ dữ liệu: email, số điện thoại, mã Jira dạng thật (chữ hoa + số, trừ JIRA-xx và ký hiệu <...>).
--bai-hoc: thư mục bài học của một dự án (hồ sơ thu_muc.bai_hoc, ngoài repo lõi). Mỗi file <thư mục bot>.md
có bảng cùng cột với LESSONS.md; mỗi dòng là một bài học, bot lấy theo tên file. Lặp lại cho nhiều dự án.
--de-xuat và --them: mỗi file .md coi như một bài học mới chưa thành luật (đề xuất luật của Happy Hogan,
dòng Cải tiến cách làm anh dán).
Mã thoát 1 khi có dòng lộ dữ liệu, 0 trong các trường hợp còn lại. Script chỉ đọc file.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
RE_SDT = re.compile(r"(?<![\d-])(?:\+?84|0)\d{9,10}(?![\d-])")
RE_JIRA = re.compile(r"\b(?!JIRA-)[A-Z][A-Z0-9]{1,9}-\d{1,6}\b")
MA_KIT = re.compile(r"^(?:BR|FR|US|AC|NFR|OI|GLOSS|PERSONA|NT|TC|LINK|PROD|DOC|SEM|XS|A\d)$")
TU_BO = {"và", "là", "của", "cho", "khi", "thì", "không", "có", "được", "một", "các", "những", "để", "với", "trong",
         "đã", "bot", "em", "anh", "phải", "theo", "từ", "ra", "vào", "này", "đó", "nếu"}


@dataclass
class BaiHoc:
    bot: str
    ngay: str
    tinh_huong: str
    bai_hoc: str
    da_thanh_luat: str
    nguon: str

    def tu(self) -> set[str]:
        return {t for t in re.findall(r"\w+", self.bai_hoc.lower()) if len(t) > 1 and t not in TU_BO}


def doc_lessons(p: Path, bot: str | None = None) -> list[BaiHoc]:
    ds = []
    bot = bot or p.parent.name
    for d in p.read_text(encoding="utf-8").splitlines():
        d = d.strip()
        if not d.startswith("|") or re.match(r"^\|[\s:|-]+\|$", d):
            continue
        o = [x.strip() for x in d.strip("|").split("|")]
        if len(o) < 4 or o[0] == "Ngày":
            continue
        ds.append(BaiHoc(bot, o[0], o[1], o[2], o[3], str(p)))
    return ds


def doc_file_moi(p: Path, bot: str) -> BaiHoc:
    noi = p.read_text(encoding="utf-8").strip()
    dau = noi.splitlines()[0].lstrip("# ").strip() if noi else p.stem
    return BaiHoc(bot, "", dau, noi, "", str(p))


def lo_du_lieu(b: BaiHoc) -> list[str]:
    chu = " ".join((b.tinh_huong, b.bai_hoc))
    lo = [m.group(0) for m in RE_EMAIL.finditer(chu) if not m.group(1).lower().startswith("example.")]
    lo += RE_SDT.findall(chu)
    lo += [m for m in RE_JIRA.findall(chu) if not MA_KIT.match(m.split("-")[0])]
    return lo


def nhom_giong(ds: list[BaiHoc], nguong: float = 0.5) -> list[list[BaiHoc]]:
    nhom: list[list[BaiHoc]] = []
    da = set()
    for i, a in enumerate(ds):
        if i in da or not a.tu():
            continue
        g = [a]
        for j in range(i + 1, len(ds)):
            b = ds[j]
            if j in da or not b.tu():
                continue
            chung = len(a.tu() & b.tu()) / min(len(a.tu()), len(b.tu()))
            if chung >= nguong:
                g.append(b)
                da.add(j)
        if len(g) > 1:
            nhom.append(g)
    return nhom


def gom(kit: Path, de_xuat: Path | None = None, them: list[Path] | None = None,
        bai_hoc: list[Path] | None = None) -> list[BaiHoc]:
    ds = []
    for p in sorted(kit.glob("bots/*/LESSONS.md")):
        ds += doc_lessons(p)
    for thu_muc in bai_hoc or []:
        for p in sorted(thu_muc.glob("*.md")) if thu_muc.is_dir() else []:
            ds += doc_lessons(p, p.stem)
    if de_xuat and de_xuat.is_dir():
        ds += [doc_file_moi(p, "happy-hogan-giam-khao") for p in sorted(de_xuat.glob("*.md"))]
    ds += [doc_file_moi(p, "anh") for p in (them or [])]
    return ds


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kit", type=Path, default=Path("."))
    ap.add_argument("--de-xuat", type=Path)
    ap.add_argument("--them", type=Path, nargs="*", default=[])
    ap.add_argument("--bai-hoc", type=Path, action="append", default=[])
    a = ap.parse_args(argv)
    ds = gom(a.kit, a.de_xuat, a.them, a.bai_hoc)
    chua = [b for b in ds if not b.da_thanh_luat]
    print(f"{len(ds)} bài học, {len(chua)} chưa thành luật.\n")
    for b in chua:
        print(f"- [{b.bot}] {b.ngay} {b.bai_hoc[:100]}")
    nhom = nhom_giong(ds)
    if nhom:
        print("\nLặp lại (ứng viên viết script kiểm):")
        for g in nhom:
            print("  * " + " | ".join(f"[{b.bot}] {b.bai_hoc[:60]}" for b in g))
    lo = [(b, lo_du_lieu(b)) for b in ds if lo_du_lieu(b)]
    for b, x in lo:
        print(f"\nLỘ DỮ LIỆU trong {b.nguon}: {', '.join(x)}")
    return 1 if lo else 0


if __name__ == "__main__":
    sys.exit(main())
