#!/usr/bin/env python3
"""Kiểm hợp đồng dựng prototype trước khi Dum-E dựng (khuôn mau-hop-dong-dung.md).

    python kiem_hop_dong.py <hop-dong.md>

LỖI: thiếu front matter (viec, duong); duong không phải html hay figma; thiếu mục bắt buộc; bảng Phạm vi
không có dòng; Luồng trong phạm vi không có luồng; Luồng bị ảnh hưởng trống mà không ghi "không có"; tên file trong Phạm vi sai dạng YYYY-MM-DD_<ten>_vN.html (nhánh html); không có tiêu chí NT-n;
còn chỗ giữ chỗ <...>.
CẢNH BÁO: mục Câu chữ đã duyệt hay Dữ liệu mẫu dùng chung trống; màn không nêu trạng thái lỗi hoặc rỗng.

Mã thoát 0 khi không có LỖI, 1 khi có LỖI. Script chỉ đọc file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

MUC = ["Mục đích", "Phạm vi", "Luồng trong phạm vi", "Luồng bị ảnh hưởng", "Mỗi màn", "Câu chữ đã duyệt", "Dữ liệu mẫu dùng chung",
       "Quy tắc thấy được trên UI", "Ràng buộc design", "Ngoài phạm vi", "Tiêu chí nghiệm thu"]
RE_TEN_FILE = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9-]+_v\d+\.html$")
RE_GIU_CHO = re.compile(r"<[^<>\n]{2,80}>")


def doc(p: Path) -> tuple[dict, str]:
    van_ban = p.read_text(encoding="utf-8")
    meta: dict = {}
    if van_ban.startswith("---"):
        _, fm, van_ban = van_ban.split("---", 2)
        import yaml  # type: ignore
        meta = yaml.safe_load(fm) or {}
    return meta, van_ban


def khoi(than: str) -> dict[str, str]:
    return {m.group(1).strip(): m.group(2)
            for m in re.finditer(r"^## (.+?)\s*$\n(.*?)(?=^## |\Z)", than, re.M | re.S)}


def dong_bang(noi_dung: str) -> list[list[str]]:
    dong = []
    for d in noi_dung.splitlines():
        d = d.strip()
        if d.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", d):
            dong.append([o.strip() for o in d.strip("|").split("|")])
    return dong[1:]  # bỏ dòng tiêu đề


def kiem(meta: dict, than: str) -> tuple[list[str], list[str]]:
    loi, canh_bao = [], []
    for k in ("viec", "duong"):
        if not meta.get(k):
            loi.append(f"front matter thiếu {k}")
    duong = str(meta.get("duong", ""))
    if duong and duong not in ("html", "figma"):
        loi.append("duong chỉ là html hoặc figma")
    k = khoi(than)
    thieu = [m for m in MUC if m not in k]
    if thieu:
        loi.append("thiếu mục: " + ", ".join(thieu))
    pham_vi = [d for d in dong_bang(k.get("Phạm vi", "")) if any(d)]
    if "Phạm vi" in k and not pham_vi:
        loi.append("Phạm vi chưa có màn nào")
    if duong == "html":
        for d in pham_vi:
            if len(d) >= 3 and not RE_TEN_FILE.match(d[2]):
                loi.append(f"tên file sai dạng YYYY-MM-DD_<ten>_vN.html: {d[2]}")
    if "Luồng trong phạm vi" in k and not [d for d in dong_bang(k["Luồng trong phạm vi"]) if any(d)]:
        loi.append("Luồng trong phạm vi chưa có luồng nào: mỗi prototype phải đi hết được ít nhất một luồng")
    if "Luồng bị ảnh hưởng" in k and not [d for d in dong_bang(k["Luồng bị ảnh hưởng"]) if any(d)] \
            and "không có" not in k["Luồng bị ảnh hưởng"].lower():
        loi.append("Luồng bị ảnh hưởng trống: ghi các luồng từ FEATURE-MAP.md hoặc ghi \"không có\"")
    if "Tiêu chí nghiệm thu" in k and not re.search(r"\bNT-\d+\b", k["Tiêu chí nghiệm thu"]):
        loi.append("Tiêu chí nghiệm thu chưa có dòng NT-n")
    giu = sorted(set(RE_GIU_CHO.findall(than)))
    if giu:
        loi.append("còn chỗ giữ chỗ: " + ", ".join(giu[:5]))
    for m in ("Câu chữ đã duyệt", "Dữ liệu mẫu dùng chung"):
        if m in k and not [d for d in dong_bang(k[m]) if any(d)]:
            canh_bao.append(f"mục {m} trống: Dum-E sẽ hỏi Vision trước khi dựng")
    for ten, nd in re.findall(r"^### (.+?)\s*$\n(.*?)(?=^##|\Z)", k.get("Mỗi màn", ""), re.M | re.S):
        thap = nd.lower()
        if "lỗi" not in thap or "rỗng" not in thap:
            canh_bao.append(f"màn '{ten.strip()}' chưa nêu trạng thái lỗi hoặc rỗng")
    return loi, canh_bao


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("hop_dong", type=Path)
    a = p.parse_args(argv)
    loi, canh_bao = kiem(*doc(a.hop_dong))
    for x in loi:
        print("LỖI      " + x)
    for x in canh_bao:
        print("CẢNH BÁO " + x)
    print(f"\n{len(loi)} lỗi, {len(canh_bao)} cảnh báo.")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
