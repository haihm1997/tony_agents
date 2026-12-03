#!/usr/bin/env python3
"""Gợi ý bot nhận việc cho Jarvis từ câu yêu cầu của anh, theo bang-dinh-tuyen.yaml và bot đang bật trong hồ sơ.

    python dinh_tuyen.py "<câu yêu cầu>" --ho-so <hồ sơ.yaml> [--bang <bang-dinh-tuyen.yaml>]

In các loại việc khớp (xếp theo số từ khoá khớp), bot nhận, tên pane, và cảnh báo:
  - bot nhận chưa bật trong hồ sơ;
  - loại việc cần một bot phụ chưa bật (ví dụ prototype cần Dum-E);
  - bot không nhận việc thẳng từ Jarvis (Bot PRISM, Dum-E) thì đổi sang bot trung gian.
Không khớp gì: mã thoát 2, Jarvis hỏi anh. Có kết quả: mã thoát 0. Script chỉ đọc file.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BANG_MAC_DINH = Path(__file__).resolve().parent.parent / "bang-dinh-tuyen.yaml"
# mặc định bật khi hồ sơ không ghi (giống kit/cai_dat.py)
BAT_MAC_DINH = {"vision": True, "bot_prism": True}


@dataclass
class GoiY:
    ma: str
    bot: str
    pane: str
    khop: list[str]
    canh_bao: list[str] = field(default_factory=list)


def doc_yaml(p: Path) -> dict:
    import yaml  # type: ignore
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def bat(hs: dict, bot: str) -> bool:
    b = hs.get("bot_bat") or {}
    return bool(b.get(bot, BAT_MAC_DINH.get(bot, False)))


def khop_tu(cau: str, tu: str) -> bool:
    return re.search(r"(?<!\w)" + re.escape(tu) + r"(?!\w)", cau) is not None


def dinh_tuyen(cau: str, bang: dict, hs: dict) -> list[GoiY]:
    cau = cau.lower()
    pane = bang.get("ten_pane", {})
    khong_thang = bang.get("khong_giao_thang", {})
    kq = []
    for lv in bang.get("loai_viec", []):
        khop = [t for t in lv.get("tu_khoa", []) if khop_tu(cau, t.lower())]
        if not khop:
            continue
        bot = lv["bot"]
        g = GoiY(lv["ma"], bot, pane.get(bot, bot), khop)
        if bot in khong_thang:
            g.canh_bao.append(f"{bot} không nhận việc thẳng từ Jarvis: giao {khong_thang[bot]}")
            g.bot = khong_thang[bot]
            g.pane = pane.get(g.bot, g.bot)
        if not bat(hs, g.bot):
            g.canh_bao.append(f"{g.pane} chưa bật trong hồ sơ: báo anh, không giao")
        phu = lv.get("can_bot")
        if phu and not bat(hs, phu):
            g.canh_bao.append(f"việc {lv['ma']} cần {pane.get(phu, phu)} nhưng bot này chưa bật")
        kq.append(g)
    kq.sort(key=lambda g: -len(g.khop))
    return kq


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cau")
    ap.add_argument("--ho-so", type=Path, required=True)
    ap.add_argument("--bang", type=Path, default=BANG_MAC_DINH)
    a = ap.parse_args(argv)
    kq = dinh_tuyen(a.cau, doc_yaml(a.bang), doc_yaml(a.ho_so))
    if not kq:
        print("Không khớp loại việc nào: hỏi anh việc này giao ai.")
        return 2
    for g in kq:
        print(f"{g.ma:20} → {g.pane}  (khớp: {', '.join(g.khop)})")
        for c in g.canh_bao:
            print(f"{'':20}   CẢNH BÁO {c}")
    if len({g.bot for g in kq}) > 1:
        print("\nNhiều bot cùng khớp: tách thành nhiều bước trong KE-HOACH.md, hoặc hỏi anh nếu không rõ thứ tự.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
