#!/usr/bin/env python3
"""So story trên Jira với file nguồn đã duyệt, sau khi ghi (hoặc trước khi ghi lô mới).

    python so_jira.py --the <thư mục thẻ> --jira <thư mục comment đọc lại từ Jira>        # kit 1.16: comment
    python so_jira.py --nguon <thư mục hay file .story.md đã duyệt> --jira <thư mục .story.md đọc lại từ Jira> [--json]

Cả hai phía theo khung story của fm-soat-dor (front matter issue, title, priority; ## Description; ## Acceptance
criteria với #### AC-xxx). Phía Jira là bản đọc lại bằng Orca hay MCP Jira (chỉ đọc), chép theo đúng khung đó.
Ghép theo trường issue. Mỗi story một kết luận:
  KHỚP                 title, priority, từng mục Description, từng AC giống nhau (bỏ khác biệt khoảng trắng);
  LỆCH <trường>        nêu trường lệch và câu đầu tiên khác nhau;
  CHƯA CÓ TRÊN JIRA    file nguồn có mà bản Jira không có;
  CHỈ CÓ TRÊN JIRA     bản Jira có mà nguồn không có (không phải lỗi, để anh biết).

Với `--the`: mỗi thẻ `trang_thai: da-dang` so khối "Nháp trả lời" với `<tên file thẻ>` cùng tên ở thư mục --jira
(nguyên văn comment đọc lại). Lệch từ hay thiếu file thì báo; chỉ khác khoảng trắng, dấu định dạng (*, _, `) thì KHỚP.

Mã thoát 0 khi mọi story KHỚP; 1 khi có LỆCH hay CHƯA CÓ TRÊN JIRA; 2 khi không đọc được file. Chỉ đọc file.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TRUONG_DAU = ("title", "priority")


def doc_story(p: Path) -> dict:
    van_ban = p.read_text(encoding="utf-8")
    meta: dict = {}
    if van_ban.startswith("---"):
        _, fm, van_ban = van_ban.split("---", 2)
        for dong in fm.splitlines():
            m = re.match(r"^(\w+):\s*(.*?)\s*(?:#.*)?$", dong)
            if m:
                meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    phan: dict[str, str] = {}
    for m in re.finditer(r"^## (.+?)\s*$\n(.*?)(?=^## |\Z)", van_ban, re.M | re.S):
        phan[m.group(1).strip()] = m.group(2)
    muc: dict[str, str] = {}
    for m in re.finditer(r"^### (.+?)\s*$\n(.*?)(?=^### |\Z)", phan.get("Description", ""), re.M | re.S):
        muc["Description / " + m.group(1).strip()] = m.group(2)
    for m in re.finditer(r"^#### (AC-[\w-]+)\s*$\n(.*?)(?=^####? |\Z)", phan.get("Acceptance criteria", ""), re.M | re.S):
        muc[m.group(1)] = m.group(2)
    return {"issue": meta.get("issue", ""), "dau": {k: meta.get(k, "") for k in TRUONG_DAU}, "muc": muc, "file": str(p)}


def chuan(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def cau_khac(a: str, b: str) -> str:
    ca, cb = a.splitlines(), b.splitlines()
    for x, y in zip(ca, cb):
        if chuan(x) != chuan(y):
            return f"nguồn: '{chuan(x)[:80]}' · Jira: '{chuan(y)[:80]}'"
    dai, ngan, ben = (ca, cb, "nguồn") if len(ca) > len(cb) else (cb, ca, "Jira")
    thua = [d for d in dai[len(ngan):] if d.strip()]
    return f"{ben} có thêm: '{chuan(thua[0])[:80]}'" if thua else "khác khoảng trắng"


def so(nguon: dict, jira: dict) -> list[str]:
    lech = []
    for k in TRUONG_DAU:
        if chuan(nguon["dau"][k]) != chuan(jira["dau"][k]):
            lech.append(f"{k}: nguồn '{nguon['dau'][k]}' · Jira '{jira['dau'][k]}'")
    for k in sorted(set(nguon["muc"]) | set(jira["muc"])):
        a, b = nguon["muc"].get(k), jira["muc"].get(k)
        if a is None:
            lech.append(f"{k}: chỉ có trên Jira")
        elif b is None:
            lech.append(f"{k}: thiếu trên Jira")
        elif chuan(a) != chuan(b):
            lech.append(f"{k}: {cau_khac(a, b)}")
    return lech


def chuan_comment(s: str) -> str:
    return chuan(re.sub(r"[*_`]", "", s))


def so_the(the: Path, jira: list[Path]) -> list[dict]:
    """Thẻ đã đăng so với comment đọc lại (kit 1.16)."""
    ra = []
    for f in sorted(the.glob("*.md")) if the.is_dir() else [the]:
        chu = f.read_text(encoding="utf-8")
        if not re.search(r"^trang_thai:\s*da-dang\b", chu, re.M):
            continue
        m = re.search(r"^## Nháp trả lời\s*$(.*?)(?=^## |\Z)", chu, re.M | re.S)
        khoi = re.search(r"```[^\n]*\n(.*?)```", m.group(1), re.S) if m else None
        nhap = khoi.group(1) if khoi else (m.group(1) if m else "")
        doc = next((g for p in jira for g in ([p / f.name, p / f"{f.stem}.txt"] if p.is_dir() else [p]) if g.is_file()), None)
        if doc is None:
            ra.append({"issue": f.stem, "ket_luan": "CHƯA CÓ TRÊN JIRA", "lech": ["chưa có bản đọc lại của comment này"]})
            continue
        that = doc.read_text(encoding="utf-8")
        lech = [] if chuan_comment(nhap) == chuan_comment(that) else [cau_khac(nhap.strip(), that.strip())]
        ra.append({"issue": f.stem, "ket_luan": "LỆCH" if lech else "KHỚP", "lech": lech})
    return ra


def gom(duong: list[Path]) -> dict[str, dict]:
    ra = {}
    for p in duong:
        files = sorted(p.glob("*.story.md")) if p.is_dir() else [p]
        for f in files:
            st = doc_story(f)
            ra[st["issue"] or f.stem] = st
    return ra


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--nguon", type=Path, nargs="+")
    ap.add_argument("--the", type=Path, help="thư mục thẻ câu hỏi: so comment đã đăng thay vì story")
    ap.add_argument("--jira", type=Path, nargs="+", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if bool(a.nguon) == bool(a.the):
        print("Cần đúng một trong --nguon (story) và --the (comment)")
        return 2
    try:
        ket_qua = so_the(a.the, a.jira) if a.the else []
        nguon, jira = ({}, {}) if a.the else (gom(a.nguon), gom(a.jira))
    except OSError as e:
        print(f"Không đọc được: {e}")
        return 2
    for k in sorted(set(nguon) | set(jira)):
        if k not in jira:
            ket_qua.append({"issue": k, "ket_luan": "CHƯA CÓ TRÊN JIRA", "lech": []})
        elif k not in nguon:
            ket_qua.append({"issue": k, "ket_luan": "CHỈ CÓ TRÊN JIRA", "lech": []})
        else:
            lech = so(nguon[k], jira[k])
            ket_qua.append({"issue": k, "ket_luan": "LỆCH" if lech else "KHỚP", "lech": lech})
    if a.json:
        print(json.dumps(ket_qua, ensure_ascii=False, indent=2))
    else:
        for kq in ket_qua:
            print(f"{kq['issue']}: {kq['ket_luan']}")
            for x in kq["lech"]:
                print("  - " + x)
        khop = sum(1 for kq in ket_qua if kq["ket_luan"] == "KHỚP")
        print(f"\n{khop}/{len(ket_qua)} {'comment' if a.the else 'story'} khớp.")
    return 1 if any(kq["ket_luan"] in ("LỆCH", "CHƯA CÓ TRÊN JIRA") for kq in ket_qua) else 0


if __name__ == "__main__":
    sys.exit(main())
