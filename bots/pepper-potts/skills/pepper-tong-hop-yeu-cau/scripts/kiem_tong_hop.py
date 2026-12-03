#!/usr/bin/env python3
"""Kiểm file tổng hợp yêu cầu của Pepper Potts trước khi trình anh hoặc gửi Vision.

    python kiem_tong_hop.py <01-tong-hop-yeu-cau.md>

LỖI:
  - thiếu front matter (chu_de, du_an, cap_nhat) hoặc thiếu mục 1–11;
  - dòng trích lời BO (bắt đầu bằng ">") không có nguồn kèm ngày dạng (... YYYY-MM-DD) ở cuối;
  - dòng trích có chữ "đề xuất" (đề xuất của bot trộn vào lời BO);
  - mục 10 có dòng gạch đầu dòng không gắn "(đề xuất, chờ xác nhận)";
  - dòng bảng mục 2 hoặc 3 có cột Nguồn trống;
  - có tiêu đề kiểu nối buổi ("## Buổi ...", "## Họp ngày ...") — phải gộp, không cộng dồn;
  - lộ email hoặc số điện thoại.
CẢNH BÁO: có mã tài liệu (BR-12, US-3...): soát là mã có sẵn, bot không cấp mã; checklist nhóm 1 chưa đủ (chưa nên gửi Vision); còn chỗ giữ chỗ <...>; mục 1 chưa có lời BO.

Mã thoát 0 khi không có LỖI, 1 khi có LỖI. Script chỉ đọc file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_MUC = re.compile(r"^## (\d+)\. (.+?)\s*$\n(.*?)(?=^## |\Z)", re.M | re.S)
RE_NGUON_TRICH = re.compile(r"\([^()]*\d{4}-\d{2}-\d{2}[^()]*\)\s*$")
RE_NOI_BUOI = re.compile(r"^## (?:Buổi|Họp ngày|Phiên)\b", re.M | re.I)
RE_MA_PRISM = re.compile(r"\b(?:BR|FR|US|AC|NFR|OI|GLOSS|PERSONA)-\d+\b")
RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
RE_SDT = re.compile(r"(?<![\d-])(?:\+?84|0)\d{9,10}(?![\d-])")
RE_GIU_CHO = re.compile(r"<[^<>\n]{2,80}>")
NHAN_DE_XUAT = "(đề xuất, chờ xác nhận)"


def doc(p: Path) -> tuple[dict, str]:
    van_ban = p.read_text(encoding="utf-8")
    meta: dict = {}
    if van_ban.startswith("---"):
        _, fm, van_ban = van_ban.split("---", 2)
        import yaml  # type: ignore
        meta = yaml.safe_load(fm) or {}
    return meta, van_ban


def dong_bang(nd: str) -> list[list[str]]:
    dong = [d.strip() for d in nd.splitlines() if d.strip().startswith("|")]
    dong = [d for d in dong if not re.match(r"^\|[\s:|-]+\|$", d)]
    return [[o.strip() for o in d.strip("|").split("|")] for d in dong[1:]]


def kiem(meta: dict, than: str) -> tuple[list[str], list[str]]:
    loi, canh_bao = [], []
    for k in ("chu_de", "du_an", "cap_nhat"):
        if not meta.get(k):
            loi.append(f"front matter thiếu {k}")
    muc = {int(m.group(1)): m.group(3) for m in RE_MUC.finditer(than)}
    thieu = [str(i) for i in range(1, 12) if i not in muc]
    if thieu:
        loi.append("thiếu mục: " + ", ".join(thieu))
    for d in than.splitlines():
        if d.startswith(">"):
            noi = d.lstrip("> ").strip()
            if not noi:
                continue
            if not RE_NGUON_TRICH.search(noi):
                loi.append(f"lời BO thiếu nguồn kèm ngày: {noi[:60]}")
            if "đề xuất" in noi.lower():
                loi.append(f"dòng trích lời BO có chữ 'đề xuất' (trộn ý của bot): {noi[:60]}")
    for d in muc.get(10, "").splitlines():
        d = d.strip()
        if d.startswith("- ") and NHAN_DE_XUAT not in d:
            loi.append(f"mục 10: đề xuất chưa gắn '{NHAN_DE_XUAT}': {d[:60]}")
    for so, cot in ((2, 3), (3, 4)):
        for i, d in enumerate(dong_bang(muc.get(so, "")), 1):
            if any(d) and (len(d) <= cot or not d[cot]):
                loi.append(f"mục {so} dòng {i}: cột Nguồn trống")
    if RE_NOI_BUOI.search(than):
        loi.append("có tiêu đề nối buổi họp: gộp vào đúng mục, không cộng dồn")
    ma = sorted(set(RE_MA_PRISM.findall(than)))
    if ma:
        canh_bao.append("có mã tài liệu (kiểm đây là mã có sẵn trong effective truth, bot không tự đặt mã): "
                        + ", ".join(ma[:5]))
    if RE_EMAIL.search(than):
        loi.append("lộ email")
    if RE_SDT.search(than):
        loi.append("lộ số điện thoại")
    nhom1 = [d for d in dong_bang(muc.get(11, "")) if d and d[0] == "1"]
    if nhom1 and not all("[x]" in " ".join(d).lower() for d in nhom1):
        canh_bao.append("checklist nhóm 1 chưa đủ: chưa nên gửi Vision")
    if 1 in muc and not re.search(r"^>", muc[1], re.M):
        canh_bao.append("mục 1 chưa có lời BO nguyên văn")
    giu = sorted(set(RE_GIU_CHO.findall(than)))
    if giu:
        canh_bao.append("còn chỗ giữ chỗ: " + ", ".join(giu[:5]))
    return loi, canh_bao


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", type=Path)
    a = ap.parse_args(argv)
    loi, canh_bao = kiem(*doc(a.file))
    for x in loi:
        print("LỖI      " + x)
    for x in canh_bao:
        print("CẢNH BÁO " + x)
    print(f"\n{len(loi)} lỗi, {len(canh_bao)} cảnh báo.")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
