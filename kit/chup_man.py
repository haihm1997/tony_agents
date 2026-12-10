#!/usr/bin/env python3
"""Lệnh chụp màn và in PDF chung cho đội bot (kit 1.9, retro 08–10/12/2026).

Vì sao cần: trên macOS, Chromium/Playwright chạy trong sandbox của Claude Code lỗi Mach port, nên mỗi vòng dựng,
nghiệm thu, mỗi báo cáo PDF bot phải chạy lại ngoài sandbox và Claude Code hỏi anh. Bot tự viết script Playwright
nên không có mẫu lệnh cố định để cho phép. Lệnh này có đường dẫn cố định: lệnh cài cho nó chạy ngoài sandbox bằng
một rule, như lệnh bọc Orca.

    python3 <kit>/kit/chup_man.py <file hay URL> --ra <ảnh.png> [--rong 1440] [--cao 900] [--ca-trang]
    python3 <kit>/kit/chup_man.py <file hay URL> --ra <ảnh.png> --rong 1440 --rong 375     # nhiều cỡ: ảnh-1440.png...
    python3 <kit>/kit/chup_man.py <file.html> --ra <báo-cáo.pdf>                           # in PDF (A4)
    python3 <kit>/kit/chup_man.py <URL> --ra <ảnh.png> --cho "#nut-luu" --bam "#nut-luu"    # chờ, bấm rồi chụp

Chỉ mở file trong máy hoặc localhost (prototype, báo cáo); URL ngoài máy thì từ chối, vì lệnh chạy ngoài sandbox.
In đường dẫn từng file đã ghi. Mã thoát: 0 xong; 1 lỗi trang hay thiếu Playwright; 2 tham số sai.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from urllib.parse import urlparse

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

MAY_NHA = {"localhost", "127.0.0.1", "::1", "0.0.0.0"}


def chuan_url(dich: str) -> str | None:
    """file:// cho đường dẫn trong máy, giữ URL localhost; URL ngoài máy trả None."""
    u = urlparse(dich)
    if u.scheme in ("http", "https"):
        return dich if (u.hostname or "") in MAY_NHA or (u.hostname or "").endswith(".localhost") else None
    if u.scheme == "file":
        return dich
    p = Path(dich).expanduser().resolve()
    return p.as_uri() if p.exists() else None


def ten_ra(ra: Path, rong: int, nhieu: bool) -> Path:
    return ra.with_name(f"{ra.stem}-{rong}{ra.suffix}") if nhieu else ra


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dich", help="file HTML trong máy hay URL localhost")
    ap.add_argument("--ra", required=True, type=Path, help=".png để chụp, .pdf để in")
    ap.add_argument("--rong", type=int, action="append", help="bề rộng khung nhìn, lặp lại để chụp nhiều cỡ")
    ap.add_argument("--cao", type=int, default=900)
    ap.add_argument("--ca-trang", action="store_true", help="chụp cả trang, không chỉ khung nhìn")
    ap.add_argument("--cho", help="bộ chọn CSS phải hiện trước khi chụp")
    ap.add_argument("--bam", action="append", default=[], help="bộ chọn CSS để bấm trước khi chụp, theo thứ tự")
    ap.add_argument("--trinh-duyet", help="đường dẫn Chrome/Chromium có sẵn, khi Playwright chưa tải trình duyệt")
    a = ap.parse_args(argv)

    url = chuan_url(a.dich)
    if url is None:
        print(f"LỖI: '{a.dich}' không phải file có thật hay URL localhost; lệnh này chỉ mở trang trong máy.")
        return 2
    la_pdf = a.ra.suffix.lower() == ".pdf"
    if a.ra.suffix.lower() not in (".png", ".jpg", ".jpeg", ".pdf"):
        print("LỖI: --ra phải là .png, .jpg hay .pdf")
        return 2
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("LỖI: máy chưa có Playwright cho Python. Báo anh chạy: pip install playwright && playwright install chromium")
        return 1

    rong = a.rong or [1440]
    a.ra.parent.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as pw:
            trinh = pw.chromium.launch(executable_path=a.trinh_duyet) if a.trinh_duyet else pw.chromium.launch()
            for r in ([rong[0]] if la_pdf else rong):
                trang = trinh.new_page(viewport={"width": r, "height": a.cao})
                trang.goto(url, wait_until="networkidle")
                if a.cho:
                    trang.wait_for_selector(a.cho, timeout=15000)
                for chon in a.bam:
                    trang.click(chon, timeout=15000)
                    trang.wait_for_load_state("networkidle")
                if la_pdf:
                    trang.pdf(path=str(a.ra), format="A4", print_background=True)
                    print(f"Đã ghi {a.ra}")
                else:
                    dich = ten_ra(a.ra, r, len(rong) > 1)
                    trang.screenshot(path=str(dich), full_page=a.ca_trang)
                    print(f"Đã ghi {dich}")
                trang.close()
            trinh.close()
    except Exception as e:  # noqa: BLE001 — báo lỗi trang một dòng cho bot đọc
        print(f"LỖI khi mở hay chụp trang: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
