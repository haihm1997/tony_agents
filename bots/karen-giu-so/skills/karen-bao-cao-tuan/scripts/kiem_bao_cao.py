#!/usr/bin/env python3
"""Kiểm bản nháp báo cáo tuần theo mẫu báo cáo tuần v0.1 của anh Tony trước khi trình anh.

    python kiem_bao_cao.py <bao-cao.md> [--toi-da-tu 600]

Kiểm: front matter (tuần, khoảng ngày, trạng thái, nguồn); tên trang đúng dạng
"Báo cáo tuần <n> – <dd/mm>–<dd/mm/yyyy>"; đủ 7 mục theo thứ tự; mỗi mục tối đa 4 dòng nội dung
(bảng tiến độ không tính); mục Rủi ro mỗi dòng có nhãn [Cần hỗ trợ] / [Đề xuất] / [Theo dõi];
bảng tiến độ có cột Nguồn không trống; còn chỗ giữ chỗ <...>; dài quá một trang; lộ email, số điện thoại.

Mã thoát 0 khi không có LỖI, 1 khi có LỖI. Script chỉ đọc file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

MUC = ["Tóm tắt 30 giây", "Tiến độ theo mục tiêu", "Kết quả chính trong tuần", "Rủi ro và việc cần hỗ trợ",
       "Kế hoạch tuần tới", "Xin leader", "Góp ý cải tiến mẫu"]
KHONG_GIOI_HAN_DONG = {"Tiến độ theo mục tiêu", "Góp ý cải tiến mẫu"}
NHAN = ("[Cần hỗ trợ]", "[Đề xuất]", "[Theo dõi]")
RE_TEN = re.compile(r"^# Báo cáo tuần \d+ – \d{2}/\d{2}–\d{2}/\d{2}/\d{4}\s*$", re.M)
RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
RE_SDT = re.compile(r"(?<!\d)(?:\+?84|0)\d{9,10}(?!\d)")
RE_GIU_CHO = re.compile(r"<[^<>\n]{2,80}>")


def doc(p: Path) -> tuple[dict, str]:
    van_ban = p.read_text(encoding="utf-8")
    meta: dict = {}
    if van_ban.startswith("---"):
        _, fm, van_ban = van_ban.split("---", 2)
        import yaml  # type: ignore
        meta = yaml.safe_load(fm) or {}
    return meta, van_ban


def kiem(meta: dict, than: str, toi_da_tu: int = 600) -> tuple[list[str], list[str]]:
    loi, canh_bao = [], []
    for k in ("tuan", "tu_ngay", "den_ngay", "trang_thai", "nguon"):
        if not meta.get(k):
            loi.append(f"front matter thiếu {k}")
    if meta.get("trang_thai") and meta["trang_thai"] not in ("Nháp", "Đã gửi"):
        loi.append("trang_thai chỉ là Nháp hoặc Đã gửi")
    if not RE_TEN.search(than):
        loi.append("tên trang phải là '# Báo cáo tuần <n> – <dd/mm>–<dd/mm/yyyy>'")

    khoi = {}
    for m in re.finditer(r"^## (.+?)\s*$\n(.*?)(?=^## |\Z)", than, re.M | re.S):
        khoi[m.group(1).strip()] = m.group(2)
    co = [t for t in khoi if t in MUC]
    thieu = [t for t in MUC if t not in khoi]
    if thieu:
        loi.append("thiếu mục: " + ", ".join(thieu))
    if co != [t for t in MUC if t in co]:
        loi.append("các mục không đúng thứ tự của mẫu")

    for ten, nd in khoi.items():
        dong = [d for d in nd.splitlines() if d.strip() and not d.strip().startswith("|")]
        if ten not in KHONG_GIOI_HAN_DONG and len(dong) > 4:
            loi.append(f"mục '{ten}' có {len(dong)} dòng, tối đa 4")
        if ten == "Rủi ro và việc cần hỗ trợ":
            for d in dong:
                if not d.lstrip("-* ").startswith(NHAN):
                    loi.append(f"dòng rủi ro thiếu nhãn {'/'.join(NHAN)}: {d.strip()[:60]}")
        if ten == "Tiến độ theo mục tiêu":
            hang = [d for d in nd.splitlines() if d.strip().startswith("|")][2:]
            if not hang:
                loi.append("bảng tiến độ trống")
            for h in hang:
                o = [x.strip() for x in h.strip().strip("|").split("|")]
                if len(o) < 4 or not o[-1]:
                    loi.append(f"dòng tiến độ thiếu Nguồn: {h.strip()[:60]}")

    giu_cho = RE_GIU_CHO.findall(than)
    if giu_cho:
        loi.append(f"còn {len(giu_cho)} chỗ giữ chỗ chưa điền, ví dụ {giu_cho[0]}")
    so_tu = len(re.findall(r"\w+", than))
    if so_tu > toi_da_tu:
        canh_bao.append(f"{so_tu} từ, dài hơn một trang (ngưỡng {toi_da_tu})")
    if RE_EMAIL.search(than) or RE_SDT.search(than):
        loi.append("có email hoặc số điện thoại: bỏ trước khi trình")
    return loi, canh_bao


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Kiểm bản nháp báo cáo tuần")
    p.add_argument("bao_cao", type=Path)
    p.add_argument("--toi-da-tu", type=int, default=600)
    a = p.parse_args(argv)
    meta, than = doc(a.bao_cao)
    loi, canh_bao = kiem(meta, than, a.toi_da_tu)
    for l in loi:
        print(f"LỖI      {l}")
    for c in canh_bao:
        print(f"CẢNH BÁO {c}")
    if not loi and not canh_bao:
        print("ĐẠT")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
