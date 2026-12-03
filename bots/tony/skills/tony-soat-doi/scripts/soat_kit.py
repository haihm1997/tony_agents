#!/usr/bin/env python3
"""Soát khung đội bot trong repo lõi tony_agents.

    python soat_kit.py --kit <repo lõi>

LỖI:
  - bots/<x>/ thiếu CLAUDE.md, LESSONS.md hoặc skills/;
  - dòng đầu CLAUDE.md không dạng "# <Tên> — <chức năng>", hoặc thiếu {{KIT}};
  - tên thư mục bot không có trong guidelines/quy-uoc-ten-va-thu-muc.md;
  - SKILL.md thiếu front matter, name khác tên thư mục, thiếu description;
  - CLAUDE.md nhắc một skill của kit (cùng tiền tố với skill có thật) mà repo không có;
  - lộ email (không thuộc example.*) hoặc số điện thoại trong file .md, .yaml, .py của repo
    (bỏ qua file dữ liệu giả cố ý sai: tests/du-lieu-gia/**/*loi*).
CẢNH BÁO: CLAUDE.md quá 90 dòng; SKILL.md quá 150 dòng; bot có quá 6 skill; description quá 1024 ký tự.

Mã thoát 0 khi không có LỖI, 1 khi có LỖI. Script chỉ đọc file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_DONG_DAU = re.compile(r"^# .+? — .+")
RE_EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
RE_SDT = re.compile(r"(?<![\d.-])(?:\+84|0)(?:3|5|7|8|9)\d{8}(?![\d-])")
BO_QUA = {".git", "__pycache__", "node_modules"}
TOI_DA_CLAUDE, TOI_DA_SKILL, TOI_DA_SO_SKILL = 90, 150, 6


def front_matter(p: Path) -> dict[str, str]:
    t = p.read_text(encoding="utf-8")
    if not t.startswith("---"):
        return {}
    fm = t.split("---", 2)[1]
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^(\w+):\s*(.*)$", fm, re.M)}


def soat(kit: Path) -> tuple[list[str], list[str]]:
    loi, cb = [], []
    quy_uoc = (kit / "guidelines/quy-uoc-ten-va-thu-muc.md").read_text(encoding="utf-8") \
        if (kit / "guidelines/quy-uoc-ten-va-thu-muc.md").is_file() else ""
    skill_co = {p.parent.name for p in kit.glob("**/skills/*/SKILL.md") if not BO_QUA & set(p.parts)}
    tien_to = {s.split("-")[0] + "-" for s in skill_co}

    for f in sorted(kit.glob("**/skills/*/SKILL.md")):
        if BO_QUA & set(f.parts):
            continue
        fm = front_matter(f)
        ten = f.parent.name
        if not fm:
            loi.append(f"{f.relative_to(kit)}: thiếu front matter")
            continue
        if fm.get("name", "").strip("\"'") != ten:
            loi.append(f"{f.relative_to(kit)}: name '{fm.get('name')}' khác tên thư mục '{ten}'")
        if not fm.get("description"):
            loi.append(f"{f.relative_to(kit)}: thiếu description")
        elif len(fm["description"]) > 1024:
            cb.append(f"{f.relative_to(kit)}: description quá 1024 ký tự")
        so_dong = len(f.read_text(encoding="utf-8").splitlines())
        if so_dong > TOI_DA_SKILL:
            cb.append(f"{f.relative_to(kit)}: {so_dong} dòng, cân nhắc tách skill")

    for bot in sorted(p for p in (kit / "bots").iterdir() if p.is_dir()):
        for can in ("CLAUDE.md", "LESSONS.md", "skills"):
            if not (bot / can).exists():
                loi.append(f"bots/{bot.name}: thiếu {can}")
        if f"`{bot.name}`" not in quy_uoc:
            loi.append(f"bots/{bot.name}: tên thư mục chưa có trong quy ước tên")
        c = bot / "CLAUDE.md"
        if c.is_file():
            t = c.read_text(encoding="utf-8")
            dong = t.splitlines()
            if not dong or not RE_DONG_DAU.match(dong[0]):
                loi.append(f"bots/{bot.name}/CLAUDE.md: dòng đầu phải dạng '# <Tên> — <chức năng>'")
            if "{{KIT}}" not in t:
                loi.append(f"bots/{bot.name}/CLAUDE.md: thiếu {{{{KIT}}}}")
            if len(dong) > TOI_DA_CLAUDE:
                cb.append(f"bots/{bot.name}/CLAUDE.md: {len(dong)} dòng, bot có ôm quá việc không")
            for ten in sorted(set(re.findall(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`", t))):
                if any(ten.startswith(tt) for tt in tien_to) and ten not in skill_co:
                    loi.append(f"bots/{bot.name}/CLAUDE.md: nhắc skill `{ten}` nhưng repo không có")
        so_skill = len(list((bot / "skills").glob("*/SKILL.md"))) if (bot / "skills").is_dir() else 0
        if so_skill > TOI_DA_SO_SKILL:
            cb.append(f"bots/{bot.name}: {so_skill} skill, cân nhắc tách bot")

    pb = (kit / "VERSION").read_text(encoding="utf-8").strip() if (kit / "VERSION").is_file() else ""
    log = (kit / "CHANGELOG.md").read_text(encoding="utf-8") if (kit / "CHANGELOG.md").is_file() else ""
    dau = re.search(r"^##\s+(\d+(?:\.\d+)*)\b", log, re.M)
    if not pb:
        loi.append("VERSION: thiếu file hoặc trống")
    elif not dau or dau.group(1) != pb:
        loi.append(f"CHANGELOG.md: mục đầu là '{dau.group(1) if dau else 'không có'}', VERSION là '{pb}'")

    for f in sorted(kit.rglob("*")):
        if not f.is_file() or f.suffix not in (".md", ".yaml", ".yml", ".py") or BO_QUA & set(f.parts):
            continue
        if "du-lieu-gia" in f.parts and "loi" in f.stem:   # dữ liệu giả cố ý sai để test bắt lỗi
            continue
        t = f.read_text(encoding="utf-8", errors="replace")
        email = [m.group(0) for m in RE_EMAIL.finditer(t)
                 if not m.group(1).lower().startswith("example.") and not m.group(1).lower().endswith(".example")
                 and m.group(1).lower() not in ("t", "anthropic.com")]
        if email:
            loi.append(f"{f.relative_to(kit)}: có email {email[0]}")
        sdt = RE_SDT.findall(t)
        if sdt:
            loi.append(f"{f.relative_to(kit)}: có số giống số điện thoại {sdt[0]}")
    return loi, cb


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kit", type=Path, default=Path("."))
    a = ap.parse_args(argv)
    loi, cb = soat(a.kit.resolve())
    for x in loi:
        print("LỖI      " + x)
    for x in cb:
        print("CẢNH BÁO " + x)
    print(f"\n{len(loi)} lỗi, {len(cb)} cảnh báo.")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
