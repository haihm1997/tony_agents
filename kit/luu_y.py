#!/usr/bin/env python3
"""Lưu ý chờ duyệt nạp đầu phiên, gọn (kit 1.10, V14; anh chốt 16/12/2026).

Vì sao: bài học bot tự ghi ở `<thư mục bài học>/<bot>.md` nằm "chờ anh duyệt" tới khi Tony gom, mà không bot nào đọc
lại, nên lỗi đã ghi vẫn lặp (Vision 12/12 lặp 15/12; Dum-E 16 dòng "Chưa"). Anh đồng ý cho mỗi bot đọc phần của mình
đầu phiên, với điều kiện ngắn gọn để không phình ngữ cảnh mỗi lần nạp.

Cách làm: hook SessionStart của kit (`hook_quyen.py --luu-y`) gọi `in_luu_y()`. Claude Code đưa phần in ra vào ngữ cảnh
lúc mở phiên và sau mỗi lần nén, không tốn lượt gọi công cụ nào. Chỉ lấy:
  - dòng chưa thành luật (cột "Đã thành luật ở đâu" trống, "—" hay "Chưa"; hoặc dòng gạch đầu `- [đề xuất <ngày>] ...`),
  - câu đầu của cột Bài học, tối đa KY_TU_DONG ký tự,
  - mới nhất trước, tối đa SO_DONG dòng, tổng không quá TRAN_KY_TU ký tự (khoảng 450 token).
Không có dòng nào thì không in gì.

    python3 kit/luu_y.py --bai-hoc <thư mục bài học> --bot vision          # xem đúng phần bot sẽ nạp
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SO_DONG = 6
KY_TU_DONG = 140
TRAN_KY_TU = 1000
# mã bot → tên file bài học (cùng tên thư mục bot trong repo lõi)
TEN_FILE = {"vision": "vision", "bot_prism": "bot-prism", "foreign_minister": "foreign-minister",
            "karen": "karen-giu-so", "happy_hogan": "happy-hogan-giam-khao", "dum_e": "dum-e-prototype-builder",
            "friday": "friday", "pepper_potts": "pepper-potts", "jarvis": "jarvis", "tony": "tony"}
RE_NGAY = re.compile(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?")
RE_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
# hai dạng gạch đầu dòng bot đang ghi: `- [đề xuất 06/12/2026] ...` và `- 2026-12-10 · v19: ...`
RE_GACH = re.compile(r"^\s*-\s*\[(?:đề xuất|de xuat|cho retro, ghi)\s+([^\]]+)\]\s*(.+)$", re.I)
RE_GACH_ISO = re.compile(r"^\s*-\s*(\d{4}-\d{2}-\d{2})\s*[·:-]\s*(.+)$")
CHUA = {"", "—", "-", "–", "chưa", "chua", "chờ", "chờ duyệt"}


def _khoa_ngay(chu: str) -> tuple[int, int, int]:
    i = RE_ISO.search(chu or "")
    if i:
        return (int(i.group(1)), int(i.group(2)), int(i.group(3)))
    m = RE_NGAY.search(chu or "")
    if not m:
        return (0, 0, 0)
    return (int(m.group(3) or 0), int(m.group(2)), int(m.group(1)))


def _ngay_ngan(chu: str) -> str:
    i = RE_ISO.search(chu or "")
    if i:
        return f"{i.group(3)}/{i.group(2)}"
    m = RE_NGAY.search(chu or "")
    return f"{int(m.group(1)):02d}/{int(m.group(2)):02d}" if m else "?"


def rut_gon(cau: str, toi_da: int = KY_TU_DONG) -> str:
    """Câu đầu của bài học, bỏ phần lý do và ghi chú trạng thái, cắt ở `toi_da` ký tự."""
    cau = " ".join(str(cau).replace("<br>", " ").split())
    cau = re.sub(r"\((?:đề xuất|chờ)[^)]*\)", "", cau, flags=re.I)
    m = re.search(r"(?:^|[.;]\s)Đề xuất:\s*(.+)$", cau)               # gạch đầu dòng: tình huống trước, cách làm sau
    if m:
        cau = m.group(1)
    cau = re.split(r"\s+Lý do:|\s+Gốc:|\s+Đề xuất cho retro", cau)[0]
    cau = re.sub(r"^(?:Ngắn hạn:\s*)", "", cau)
    cau = re.sub(r"^(?:LẶP LẦN \d+[^.]*\.\s*)", "", cau)
    cau = re.sub(r"^(?:v\d+[^:]{0,20}:\s*)", "", cau)               # "v30 vòng 2: ..." → bỏ nhãn bản
    cau = re.sub(r"\s*Đề xuất, chờ anh duyệt\.?", "", cau)
    m = re.search(r"(?<=[.;])\s", cau)
    if m and m.start() >= 40:
        cau = cau[:m.start()]
    cau = cau.strip(" .;")
    return cau if len(cau) <= toi_da else cau[:toi_da - 1].rstrip() + "…"


def doc_luu_y(noi_dung: str) -> list[tuple[str, str]]:
    """[(ngày, bài học rút gọn)] của các dòng chưa thành luật, theo thứ tự trong file."""
    ra: list[tuple[str, str]] = []
    cot4_la_de_xuat = False                              # cột 4 "Đề xuất thành luật ở đâu": chưa phải luật
    for dong in noi_dung.splitlines():
        s = dong.strip()
        g = RE_GACH.match(s) or RE_GACH_ISO.match(s)
        if g:
            ra.append((g.group(1), rut_gon(g.group(2))))
            continue
        if not s.startswith("|") or set(s) <= set("|-: "):
            continue
        o = [x.strip() for x in s.strip("|").split("|")]
        if len(o) >= 4 and not (RE_NGAY.search(o[0]) or RE_ISO.search(o[0])):
            cot4_la_de_xuat = o[3].lower().startswith("đề xuất")   # dòng tiêu đề của bảng
            continue
        if len(o) < 3 or not (RE_NGAY.search(o[0]) or RE_ISO.search(o[0])):
            continue
        da_luat = o[3].strip().lower() if len(o) > 3 else ""
        if not cot4_la_de_xuat and da_luat not in CHUA and not da_luat.startswith("chưa"):
            continue                                     # đã thành luật: skill đã có, không nạp lại
        ra.append((o[0], rut_gon(o[2])))
    return ra


def chon(ds: list[tuple[str, str]], so_dong: int = SO_DONG, tran: int = TRAN_KY_TU) -> list[str]:
    thay, ra, tong = set(), [], 0
    for i, (ngay, cau) in sorted(enumerate(ds), key=lambda x: (_khoa_ngay(x[1][0]), x[0]), reverse=True):
        khoa = cau[:40].lower()
        if not cau or khoa in thay:
            continue
        dong = f"- {_ngay_ngan(ngay)}: {cau}"
        if len(ra) >= so_dong or tong + len(dong) > tran:
            break
        thay.add(khoa)
        ra.append(dong)
        tong += len(dong)
    return ra


def in_luu_y(bai_hoc: str | Path, bot: str) -> str:
    f = Path(bai_hoc) / f"{TEN_FILE.get(bot, bot)}.md"
    try:
        noi = f.read_text(encoding="utf-8")
    except OSError:
        return ""
    dong = chon(doc_luu_y(noi))
    if not dong:
        return ""
    return (f"[tony_agents] Lưu ý chờ anh duyệt của em ({f.name}, mới nhất trước; chưa phải luật, làm theo khi gặp đúng "
            "tình huống):\n" + "\n".join(dong))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bai-hoc", required=True, type=Path)
    ap.add_argument("--bot", required=True)
    a = ap.parse_args(argv)
    ra = in_luu_y(a.bai_hoc, a.bot)
    print(ra or "(không có lưu ý chờ duyệt)")
    print(f"\n{len(ra)} ký tự, khoảng {round(len(ra) / 2.2)} token", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
