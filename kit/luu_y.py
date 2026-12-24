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

Kit 1.16 (retro 24/12/2026: bài mới của Dum-E, Foreign Minister bị bỏ qua, bảng sự cố lại bị nạp): nhận thêm dòng
`- 22/12 (v45): ...`; "đề xuất, chờ anh duyệt" ở cột cuối là chưa thành luật; chỉ đọc bảng có cột tiêu đề "Bài học";
bỏ dòng gạch đầu có chữ "ĐÃ THÀNH LUẬT".

    python3 kit/luu_y.py --bai-hoc <thư mục bài học> --bot vision          # xem đúng phần bot sẽ nạp
    python3 kit/luu_y.py --bai-hoc <thư mục> --bot vision --soat           # dòng có ngày mà sai khuôn, không nạp được
    python3 kit/luu_y.py --bai-hoc <thư mục> --bot vision --da-vao "luật chung 26" --dong "<đoạn chữ của dòng>"
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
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
# kit 1.16: `- 22/12 (v45): ...`, `- 22/12/2026: ...`
RE_GACH_NGAY = re.compile(r"^\s*[-*]\s*\**(\d{1,2}/\d{1,2}(?:/\d{4})?)\**\s*(?:\([^)]*\))?\s*[·:–-]\s*(.+)$")
RE_DA_LUAT = re.compile(r"đã thành luật|đã vào (?:luật|skill|script|kit)", re.I)
RE_CHUA_LUAT = re.compile(r"^(?:chưa|chờ|đề xuất)|chờ (?:anh )?duyệt|chưa (?:thành luật|vào)", re.I)
CHUA = {"", "—", "-", "–", "chưa", "chua", "chờ", "chờ duyệt"}


def _khoa_ngay(chu: str) -> tuple[int, int, int]:
    i = RE_ISO.search(chu or "")
    if i:
        return (int(i.group(1)), int(i.group(2)), int(i.group(3)))
    m = RE_NGAY.search(chu or "")
    if not m:
        return (0, 0, 0)
    thang, ngay = int(m.group(2)), int(m.group(1))
    if m.group(3):
        return (int(m.group(3)), thang, ngay)
    # kit 1.16: ngày không năm là lần gần nhất đã qua (tháng 1 đọc `22/12` là năm trước), không phải năm 0 (cũ nhất)
    nay = date.today()
    return (nay.year - ((thang, ngay) > (nay.month, nay.day)), thang, ngay)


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
    m = re.search(r"(?:^|\W)(?:Đề xuất|Cách làm|Phải làm):\s*(.+)$", cau)               # gạch đầu dòng: tình huống trước, cách làm sau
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
    cot: tuple[int, int, bool] | None = None             # (cột Bài học, cột luật, cột luật là "Đề xuất...") của bảng đang đọc
    trong_bang = False
    for dong in noi_dung.splitlines():
        s = dong.strip()
        g = RE_GACH.match(s) or RE_GACH_ISO.match(s) or RE_GACH_NGAY.match(s)
        if g:
            if not RE_DA_LUAT.search(g.group(2)):
                ra.append((g.group(1), rut_gon(g.group(2))))
            continue
        if not s.startswith("|"):
            trong_bang, cot = False, None
            continue
        if set(s) <= set("|-: "):
            continue
        o = [x.strip() for x in s.strip("|").split("|")]
        if not trong_bang:                               # dòng đầu của bảng là tiêu đề
            trong_bang, cot = True, _cot_bai_hoc(o)
            if not (len(o) >= 4 and re.match(r"\d", o[0])):
                continue
            cot = (2, 3, False)                          # bảng thiếu tiêu đề mà dòng đầu đã có ngày: theo khuôn luật 24
        if cot is None or not (RE_NGAY.search(o[0]) or RE_ISO.search(o[0])) or len(o) <= cot[0]:
            continue                                     # bảng sự cố, bảng số đo: có ngày nhưng không phải bài học
        da_luat = o[cot[1]].strip().lower() if 0 <= cot[1] < len(o) else ""
        if RE_DA_LUAT.search(da_luat) or not (cot[2] or da_luat in CHUA or RE_CHUA_LUAT.search(da_luat)):
            continue                                     # đã thành luật: skill đã có, không nạp lại
        ra.append((o[0], rut_gon(o[cot[0]])))
    return ra


def _cot_bai_hoc(tieu_de: list[str]) -> tuple[int, int, bool] | None:
    """(cột Bài học, cột "Đã thành luật ở đâu", cột đó là đề xuất); None khi bảng không có cột Bài học."""
    ten = [x.strip("* ").lower() for x in tieu_de]
    bh = next((i for i, t in enumerate(ten) if t.startswith("bài học")), -1)
    if bh < 0:
        return None
    luat = next((i for i, t in enumerate(ten) if i != bh and "luật" in t), -1)
    return bh, luat, luat >= 0 and ten[luat].startswith("đề xuất")


def soat(noi_dung: str) -> list[str]:
    """Dòng có ngày ở đầu mà không khuôn nào nhận: bot tưởng đã ghi bài học nhưng không ai nạp."""
    ra, trong_bang, co_cot = [], False, False
    for i, dong in enumerate(noi_dung.splitlines(), 1):
        s = dong.strip()
        if s.startswith("|"):
            if not trong_bang:
                trong_bang, co_cot = True, _cot_bai_hoc([x.strip() for x in s.strip("|").split("|")]) is not None
                if not co_cot and re.search(r"bài|học|lesson", s, re.I):
                    ra.append(f"dòng {i}: bảng không có cột \"Bài học\" nên không nạp: {s[:80]}")
            continue
        trong_bang = False
        if re.match(r"^[-*]?\s*[\[(*]*\d{1,4}[/-]\d{1,2}", s) and not (RE_GACH.match(s) or RE_GACH_ISO.match(s)
                                                                  or RE_GACH_NGAY.match(s)):
            ra.append(f"dòng {i}: có ngày nhưng sai khuôn `- 24/12 (nhãn): bài học`: {s[:80]}")
    return ra


def danh_dau(noi_dung: str, doan: str, noi: str) -> tuple[str, str]:
    """(nội dung mới, lỗi). Ghi "đã thành luật ở <noi>" vào đúng một dòng bài học chứa `doan`."""
    dong = noi_dung.splitlines()
    khop = [i for i, d in enumerate(dong) if doan in d]
    if len(khop) != 1:
        return noi_dung, f"{len(khop)} dòng chứa \"{doan[:60]}\"; cần đúng một dòng"
    i = khop[0]
    s = dong[i].rstrip()
    if s.lstrip().startswith("|"):
        dau = next((j for j in range(i, -1, -1) if j == 0 or not dong[j - 1].lstrip().startswith("|")), i)
        cot = _cot_bai_hoc([x.strip() for x in dong[dau].strip().strip("|").split("|")])
        o = [x.strip() for x in s.strip().strip("|").split("|")]
        if cot is None or not 0 <= cot[1] < len(o):
            return noi_dung, "bảng của dòng này không có cột \"Đã thành luật ở đâu\""
        o[cot[1]] = f"đã thành luật: {noi}"
        dong[i] = "| " + " | ".join(o) + " |"
    else:
        dong[i] = f"{s} (ĐÃ THÀNH LUẬT: {noi})"
    return "\n".join(dong) + "\n", ""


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
    ap.add_argument("--soat", action="store_true", help="liệt kê dòng sai khuôn, mã 1 khi có")
    ap.add_argument("--da-vao", default="", help="nơi bài học đã thành luật; dùng cùng --dong (Tony chạy sau khi gom)")
    ap.add_argument("--dong", default="", help="đoạn chữ có trong đúng một dòng bài học")
    a = ap.parse_args(argv)
    f = a.bai_hoc / f"{TEN_FILE.get(a.bot, a.bot)}.md"
    if a.soat or a.da_vao:
        try:
            noi = f.read_text(encoding="utf-8")
        except OSError as e:
            print(f"Không đọc được {f}: {e}")
            return 2
        if a.soat:
            sai = soat(noi)
            print("\n".join(sai) or "Mọi dòng bài học đúng khuôn.")
            return 1 if sai else 0
        moi, loi = danh_dau(noi, a.dong, a.da_vao) if a.dong else (noi, "thiếu --dong")
        if loi:
            print(f"LỖI: {loi}")
            return 1
        f.write_text(moi, encoding="utf-8")
        print(f"Đã đánh dấu trong {f.name}: dòng này thôi nạp.")
        return 0
    ra = in_luu_y(a.bai_hoc, a.bot)
    print(ra or "(không có lưu ý chờ duyệt)")
    print(f"\n{len(ra)} ký tự, khoảng {round(len(ra) / 2.2)} token", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
