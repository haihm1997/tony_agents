#!/usr/bin/env python3
"""Chống trùng tin Friday đã gửi.

    python chong_trung.py kiem <ban-tin.md> --lich-su da-gui.jsonl
        In các mục có link đã gửi trước đó (mã thoát 1 nếu có), không ghi gì.
    python chong_trung.py ghi <ban-tin.md> --lich-su da-gui.jsonl
        Thêm link của mọi mục vào lịch sử (bỏ link đã có). Chạy sau khi bản tin qua kiểm.

Link được chuẩn hoá trước khi so: chữ thường phần host, bỏ "www.", bỏ tham số utm_* và ref, bỏ #..., bỏ "/" cuối.
Mỗi dòng lịch sử: {"link": <link chuẩn hoá>, "ngay": <ngày bản tin>, "tieu_de": <tiêu đề mục>}.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_MUC = re.compile(r"^### (.+?)\s*$\n(.*?)(?=^### |^## |\Z)", re.M | re.S)
RE_LINK = re.compile(r"^- Link:\s*(\S+)", re.M)
RE_NGAY = re.compile(r"^den_ngay:\s*(\S+)", re.M)


def chuan_hoa(link: str) -> str:
    p = urlsplit(link.strip())
    host = p.netloc.lower().removeprefix("www.")
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in ("ref", "ref_src", "source")]
    duong = p.path.rstrip("/") or ""
    return urlunsplit((p.scheme.lower() or "https", host, duong, urlencode(q), ""))


def muc_cua(ban_tin: str) -> list[tuple[str, str]]:
    """[(tiêu đề, link chuẩn hoá)] cho mọi mục có dòng Link."""
    ds = []
    for tieu_de, than in RE_MUC.findall(ban_tin):
        m = RE_LINK.search(than)
        if m:
            ds.append((tieu_de.strip(), chuan_hoa(m.group(1))))
    return ds


def doc_lich_su(p: Path) -> dict[str, dict]:
    if not p.exists():
        return {}
    kq = {}
    for dong in p.read_text(encoding="utf-8").splitlines():
        if dong.strip():
            d = json.loads(dong)
            kq[d["link"]] = d
    return kq


def kiem(ban_tin: str, lich_su: dict[str, dict]) -> list[tuple[str, str, dict]]:
    return [(t, l, lich_su[l]) for t, l in muc_cua(ban_tin) if l in lich_su]


def ghi(ban_tin: str, p: Path) -> int:
    lich_su = doc_lich_su(p)
    m = RE_NGAY.search(ban_tin)
    ngay = m.group(1) if m else ""
    moi = [{"link": l, "ngay": ngay, "tieu_de": t} for t, l in muc_cua(ban_tin) if l not in lich_su]
    if moi:
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            for d in moi:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
    return len(moi)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("lenh", choices=["kiem", "ghi"])
    ap.add_argument("ban_tin", type=Path)
    ap.add_argument("--lich-su", type=Path, required=True)
    a = ap.parse_args(argv)
    van_ban = a.ban_tin.read_text(encoding="utf-8")
    if a.lenh == "kiem":
        trung = kiem(van_ban, doc_lich_su(a.lich_su))
        for t, l, cu in trung:
            print(f"TRÙNG  {t}  ({l}) đã gửi ngày {cu.get('ngay', '?')}")
        print(f"\n{len(trung)} mục trùng.")
        return 1 if trung else 0
    print(f"Đã thêm {ghi(van_ban, a.lich_su)} link vào {a.lich_su}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
