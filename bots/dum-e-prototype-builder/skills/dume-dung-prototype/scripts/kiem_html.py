#!/usr/bin/env python3
"""Kiểm tĩnh file prototype HTML trước khi Dum-E tự nghiệm thu.

    python kiem_html.py <file.html> [<file.html> ...]

LỖI:
  - tên file không theo YYYY-MM-DD_<ten>_vN.html;
  - nạp tài nguyên ngoài: script/link/img/iframe/source có src hay href http(s) hoặc //;
    @import hay url() tới http(s); font từ mạng;
  - gọi mạng trong JS: fetch(, XMLHttpRequest, WebSocket, sendBeacon tới http(s);
  - id trùng trong một file; chữ "Ngoài phạm vi" trên giao diện (dùng "Chưa làm ở lát này");
  - dữ liệu trông như thật: email không thuộc example.com/.org/.net hay đuôi .example/.test/.invalid/.localhost, số điện thoại không phải 0900 000 xxx,
    chuỗi 12 chữ số liền (giống số căn cước), chuỗi 16 chữ số (giống số thẻ).
CẢNH BÁO: còn [CHƯA CÓ CÂU CHỮ]; không thấy thẻ meta viewport; file lớn hơn 2 MB.

Mã thoát 0 khi không có LỖI, 1 khi có LỖI. Script chỉ đọc file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_TEN = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9-]+_v\d+\.html$")
RE_TAI_NGOAI = re.compile(r"<(?:script|link|img|iframe|source|video|audio)\b[^>]*\b(?:src|href)\s*=\s*[\"']?(?:https?:)?//",
                          re.I)
RE_CSS_NGOAI = re.compile(r"(?:@import\s+(?:url\()?|url\()\s*[\"']?(?:https?:)?//", re.I)
RE_GOI_MANG = re.compile(r"(?:\bfetch\s*\(\s*[\"'`](?:https?:)?//|\bXMLHttpRequest\b|\bnew\s+WebSocket\b|sendBeacon\s*\()",
                         re.I)
RE_EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
# RFC 2606 và RFC 6761: miền dành riêng, không bao giờ là địa chỉ thật
MIEN_GIA = ("example.com", "example.org", "example.net", ".example", ".test", ".invalid", ".localhost")
RE_ID = re.compile(r"""\bid\s*=\s*["']([^"']+)["']""", re.I)
CAM = ("Ngoài phạm vi",)
RE_SDT = re.compile(r"(?<![\d-])(?:\+?84|0)(?:[\s.]?\d){9,10}(?![\d-])")
RE_SDT_GIA = re.compile(r"^(?:\+?84|0)\s?9\s?0\s?0[\s.]?0[\s.]?0[\s.]?0")
RE_CCCD = re.compile(r"(?<![\d-])\d{12}(?![\d-])")
RE_THE = re.compile(r"(?<![\d-])(?:\d{4}[\s-]?){3}\d{4}(?![\d-])")


def kiem_file(p: Path) -> tuple[list[str], list[str]]:
    loi, canh_bao = [], []
    if not RE_TEN.match(p.name):
        loi.append("tên file phải dạng YYYY-MM-DD_<ten>_vN.html")
    van_ban = p.read_text(encoding="utf-8", errors="replace")
    # bỏ chú thích HTML để không bắt nhầm ghi chú
    sach = re.sub(r"<!--.*?-->", "", van_ban, flags=re.S)
    for ten, re_ in (("nạp tài nguyên ngoài", RE_TAI_NGOAI), ("CSS nạp từ mạng", RE_CSS_NGOAI),
                     ("gọi mạng trong JS", RE_GOI_MANG)):
        tim = re_.findall(sach)
        if tim:
            loi.append(f"{ten}: {len(tim)} chỗ, ví dụ '{tim[0][:60]}'")
    email_that = sorted({m.group(0) for m in RE_EMAIL.finditer(sach)
                         if not m.group(1).lower().endswith(MIEN_GIA)})
    if email_that:
        loi.append("email không thuộc miền dành riêng (example.com, .example, .test): " + ", ".join(email_that[:3]))
    sdt = sorted({m.group(0).strip() for m in RE_SDT.finditer(sach) if not RE_SDT_GIA.match(m.group(0).strip())})
    if sdt:
        loi.append("số điện thoại trông như thật: " + ", ".join(sdt[:3]))
    if RE_CCCD.search(sach):
        loi.append("chuỗi 12 chữ số giống số căn cước: dùng mã có tiền tố GIA-")
    if RE_THE.search(sach):
        loi.append("chuỗi 16 chữ số giống số thẻ")
    dem: dict[str, int] = {}
    for i in RE_ID.findall(sach):
        dem[i] = dem.get(i, 0) + 1
    trung = sorted(i for i, n in dem.items() if n > 1)
    if trung:
        loi.append("id trùng (nút hay preset bấm nhầm chỗ): " + ", ".join(trung[:5]))
    for c in CAM:
        if c in sach:
            loi.append(f"có chữ \"{c}\" trên giao diện: dùng nhãn \"Chưa làm ở lát này\"")
    if "[CHƯA CÓ CÂU CHỮ]" in sach:
        canh_bao.append(f"còn {sach.count('[CHƯA CÓ CÂU CHỮ]')} chỗ [CHƯA CÓ CÂU CHỮ]")
    if not re.search(r"<meta[^>]+name=[\"']viewport", sach, re.I):
        canh_bao.append("không có meta viewport: màn mobile có thể vỡ")
    if p.stat().st_size > 2 * 1024 * 1024:
        canh_bao.append("file lớn hơn 2 MB")
    return loi, canh_bao


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", type=Path, nargs="+")
    a = ap.parse_args(argv)
    tong_loi = 0
    for f in a.files:
        loi, canh_bao = kiem_file(f)
        tong_loi += len(loi)
        print(f"{f.name}: {'ĐẠT' if not loi else 'LỖI'}")
        for x in loi:
            print("  LỖI      " + x)
        for x in canh_bao:
            print("  CẢNH BÁO " + x)
    print(f"\n{tong_loi} lỗi trên {len(a.files)} file.")
    return 1 if tong_loi else 0


if __name__ == "__main__":
    sys.exit(main())
