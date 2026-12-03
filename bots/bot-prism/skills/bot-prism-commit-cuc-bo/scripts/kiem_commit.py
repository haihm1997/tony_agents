#!/usr/bin/env python3
"""Kiểm message commit theo quy ước của dự án trước khi commit cục bộ.

    python kiem_commit.py <file message> [--toi-da 100] [--regex '<mẫu subject>'] [--cam "Co-Authored-By" ...]
    python kiem_commit.py <file message> --ho-so <hồ sơ dự án .yaml>

File message: dòng đầu là subject, một dòng trống, rồi body. Ghi file bằng UTF-8 không BOM.
Kiểm: subject khớp mẫu; số ký tự subject (đếm bằng máy, in ra); có body; không có dòng bị cấm.
Mã thoát: 0 khi đạt, 1 khi không đạt, 2 khi lỗi đầu vào. Không chạy git.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def doc_ho_so(p: str) -> dict:
    import yaml  # type: ignore
    return (yaml.safe_load(Path(p).read_text(encoding="utf-8")) or {}).get("commit", {}) or {}


def kiem(message: str, toi_da: int, regex: str | None, cam: list[str]) -> list[str]:
    loi = []
    if message.startswith("﻿"):
        loi.append("File có BOM; ghi lại bằng UTF-8 không BOM")
        message = message.lstrip("﻿")
    dong = message.splitlines()
    if not dong or not dong[0].strip():
        return ["Thiếu subject"]
    subject = dong[0]
    so = len(subject)
    print(f"Subject: {subject}")
    print(f"Số ký tự: {so} / {toi_da}")
    if so > toi_da:
        loi.append(f"Subject {so} ký tự, vượt {toi_da}")
    if regex and not re.match(regex, subject):
        loi.append(f"Subject không khớp mẫu {regex}")
    if subject.lower().startswith("merge branch"):
        loi.append("Đang giữ message merge mặc định")
    if len(dong) < 3 or dong[1].strip() != "" or not "".join(dong[2:]).strip():
        loi.append("Thiếu body (dòng 2 để trống, từ dòng 3 là body: dải mã, kết quả lệnh kiểm)")
    for c in cam:
        if c and c.lower() in message.lower():
            loi.append(f"Có dòng bị cấm: '{c}'")
    return loi


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Kiểm message commit")
    p.add_argument("file")
    p.add_argument("--ho-so")
    p.add_argument("--toi-da", type=int)
    p.add_argument("--regex")
    p.add_argument("--cam", nargs="*", default=None)
    a = p.parse_args(argv)
    cau_hinh = doc_ho_so(a.ho_so) if a.ho_so else {}
    toi_da = a.toi_da or int(cau_hinh.get("toi_da_ky_tu", 100))
    regex = a.regex or cau_hinh.get("regex_subject")
    cam = a.cam if a.cam is not None else list(cau_hinh.get("dong_cam", []) or [])
    try:
        message = Path(a.file).read_text(encoding="utf-8")
    except OSError as e:
        print(f"Không đọc được file message: {e}", file=sys.stderr)
        return 2
    loi = kiem(message, toi_da, regex, cam)
    if loi:
        print("KHÔNG ĐẠT:")
        for l in loi:
            print(f"- {l}")
        return 1
    print("ĐẠT")
    return 0


if __name__ == "__main__":
    sys.exit(main())
