#!/usr/bin/env python3
"""Kiểm bản tin ngày hoặc report tuần của Friday trước khi báo anh.

    python kiem_ban_tin.py <ban-tin.md> [--tu-cam "từ 1,từ 2"]

LỖI: thiếu front matter (loai, tu_ngay, den_ngay); loai không phải ngay hay tuan; không có mục nào;
mục thiếu dòng Link (http/https), Nguồn, Mảng, Tóm tắt, Vì sao liên quan; Vì sao liên quan không ghi "(em suy luận)";
có từ cấm của dự án (--tu-cam, không phân biệt hoa thường); lộ email hay số điện thoại;
report tuần thiếu mục "Tóm tắt tuần" hoặc "Xu hướng".
CẢNH BÁO: so_muc lệch số mục thật; hai mục cùng link; còn chỗ giữ chỗ <...>.

Mã thoát 0 khi không có LỖI, 1 khi có LỖI. Script chỉ đọc file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_MUC = re.compile(r"^### (.+?)\s*$\n(.*?)(?=^### |^## |\Z)", re.M | re.S)
DONG_BAT_BUOC = ["Link", "Nguồn", "Mảng", "Tóm tắt", "Vì sao liên quan"]
RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
RE_SDT = re.compile(r"(?<![\d-])(?:\+?84|0)\d{9,10}(?![\d-])")
RE_GIU_CHO = re.compile(r"<[^<>\n]{2,80}>")
MUC_TUAN = ["Tóm tắt tuần", "Xu hướng"]


def doc(p: Path) -> tuple[dict, str]:
    van_ban = p.read_text(encoding="utf-8")
    meta: dict = {}
    if van_ban.startswith("---"):
        _, fm, van_ban = van_ban.split("---", 2)
        import yaml  # type: ignore
        meta = yaml.safe_load(fm) or {}
    return meta, van_ban


def kiem(meta: dict, than: str, tu_cam: list[str] | None = None) -> tuple[list[str], list[str]]:
    loi, canh_bao = [], []
    for k in ("loai", "tu_ngay", "den_ngay"):
        if not meta.get(k):
            loi.append(f"front matter thiếu {k}")
    loai = meta.get("loai")
    if loai and loai not in ("ngay", "tuan"):
        loi.append("loai chỉ là ngay hoặc tuan")
    muc = RE_MUC.findall(than)
    if not muc:
        loi.append("bản tin không có mục nào (### tiêu đề)")
    links: dict[str, str] = {}
    for tieu_de, nd in muc:
        tieu_de = tieu_de.strip()
        dong = {m.group(1).strip(): m.group(2).strip()
                for m in re.finditer(r"^- ([^:\n]+):\s*(.*)$", nd, re.M)}
        thieu = [k for k in DONG_BAT_BUOC if not dong.get(k)]
        if thieu:
            loi.append(f"mục '{tieu_de}' thiếu: {', '.join(thieu)}")
        link = dong.get("Link", "")
        if link and not re.match(r"^https?://\S+$", link):
            loi.append(f"mục '{tieu_de}' có Link không phải http(s): {link}")
        if link in links:
            canh_bao.append(f"mục '{tieu_de}' trùng link với '{links[link]}'")
        links.setdefault(link, tieu_de)
        if dong.get("Vì sao liên quan") and "(em suy luận)" not in dong["Vì sao liên quan"]:
            loi.append(f"mục '{tieu_de}': Vì sao liên quan phải mở bằng '(em suy luận)'")
    if loai == "tuan":
        co = re.findall(r"^## (.+?)\s*$", than, re.M)
        for m in MUC_TUAN:
            if m not in [c.strip() for c in co]:
                loi.append(f"report tuần thiếu mục '## {m}'")
    thap = than.lower()
    for tu in [t.strip() for t in (tu_cam or []) if t.strip()]:
        if tu.lower() in thap:
            loi.append(f"có từ cấm của dự án: '{tu}' (bản tin đi qua Gemini, không chứa dữ liệu dự án)")
    if RE_EMAIL.search(than):
        loi.append("lộ email")
    if RE_SDT.search(than):
        loi.append("lộ số điện thoại")
    so_muc = meta.get("so_muc")
    if isinstance(so_muc, int) and so_muc != len(muc):
        canh_bao.append(f"so_muc ghi {so_muc}, đếm được {len(muc)}")
    giu = sorted(set(RE_GIU_CHO.findall(than)))
    if giu:
        canh_bao.append("còn chỗ giữ chỗ: " + ", ".join(giu[:5]))
    return loi, canh_bao


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ban_tin", type=Path)
    ap.add_argument("--tu-cam", default="", help="từ cấm, ngăn bằng dấu phẩy")
    a = ap.parse_args(argv)
    meta, than = doc(a.ban_tin)
    loi, canh_bao = kiem(meta, than, a.tu_cam.split(","))
    for x in loi:
        print("LỖI      " + x)
    for x in canh_bao:
        print("CẢNH BÁO " + x)
    print(f"\n{len(loi)} lỗi, {len(canh_bao)} cảnh báo.")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
