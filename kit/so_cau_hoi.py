#!/usr/bin/env python3
"""Sổ câu hỏi đang mở của Jarvis: câu anh đã trả lời luôn tới bot hỏi (kit 1.10, V3; anh chốt 16/12/2026).

Vì sao: từ 07/12 luật chữ "anh trả lời thì reply ngay" (J1) đã có mà vẫn lặp (phiếu 73, 15/12): câu trả lời của anh
nằm trong chat của Jarvis, không có gì buộc Jarvis đối chiếu "bot nào đang hỏi câu gì ↔ anh vừa trả lời câu nào".
Cơ chế thay luật chữ: một sổ JSON trong thư mục Jarvis, và hook Stop (`hook_quyen.py --dung-jarvis`) chặn Jarvis kết
thúc lượt khi sổ còn câu anh đã trả lời mà chưa chuyển, hoặc có lời mới tới sau lần đối chiếu cuối mà sổ còn câu mở.

    python3 <kit>/kit/so_cau_hoi.py --so <thư mục Jarvis>/CAU-HOI-MO.json mo --bot vision --tin <message_id> \
        --cau "<mô tả 1 dòng>" [--phieu <đường dẫn>] [--lo <viec>-Q<n>]
    python3 <kit>/kit/so_cau_hoi.py --so <sổ> tra --ma C3 --cau-anh "<câu anh nguyên văn>"
    python3 <kit>/kit/so_cau_hoi.py --so <sổ> chuyen --ma C3          # sau khi đã reply nguyên văn tới bot
    python3 <kit>/kit/so_cau_hoi.py --so <sổ> doi-chieu               # đã đọc lời mới, không câu nào được trả lời
    python3 <kit>/kit/so_cau_hoi.py --so <sổ> huy --ma C3 --ly-do "<vì sao không cần hỏi nữa>"     # kit 1.16
    python3 <kit>/kit/so_cau_hoi.py --so <sổ> xem

"Đã chuyển" chưa phải là bot đã nhận: kiem_treo.py báo khi bot không có tin nào sau 20 phút (kit 1.16).

`--ma` nhận nhiều mã cách nhau dấu phẩy. Mã thoát: 0 xong, 1 sai mã hay thiếu tham số, 2 sổ hỏng.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TEN_SO = "CAU-HOI-MO.json"
MO, DA_TRA, DA_CHUYEN, HUY = "mo", "da-tra", "da-chuyen", "huy"


def bay_gio() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def gio_dia_phuong(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso).astimezone().strftime("%d/%m %H:%M")
    except ValueError:
        return iso


def doc(p: Path) -> dict:
    if not p.is_file():
        return {"cau": [], "doi_chieu_luc": ""}
    d = json.loads(p.read_text(encoding="utf-8") or "{}")
    if not isinstance(d, dict) or not isinstance(d.get("cau", []), list):
        raise ValueError("sổ không đúng dạng {cau: [...]}")
    d.setdefault("cau", [])
    d.setdefault("doi_chieu_luc", "")
    return d


def ghi(p: Path, d: dict) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    # câu đã chuyển quá 30 dòng thì bỏ bớt cho sổ gọn (lịch sử đầy đủ ở nhật ký bàn giao và lo-<ma>.md)
    xong = [c for c in d["cau"] if c.get("trang_thai") in (DA_CHUYEN, HUY)]
    if len(xong) > 30:
        bo = {id(c) for c in xong[:-30]}
        d["cau"] = [c for c in d["cau"] if id(c) not in bo]
    tam = p.with_name(p.name + ".tam")
    tam.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tam.replace(p)


def dang_mo(d: dict) -> list[dict]:
    return [c for c in d.get("cau", []) if c.get("trang_thai") in (MO, DA_TRA)]


def cua_viec(c: dict, viec: str) -> bool:
    """Câu thuộc việc `viec`: mã lô `<viec>-Q<n>`, phiếu nằm trong thư mục việc, hay câu nhắc tên việc."""
    lo = str(c.get("lo", ""))
    return bool(viec) and (lo == viec or lo.startswith(viec + "-Q") or viec in Path(str(c.get("phieu", ""))).parts
                           or viec in str(c.get("cau", "")))


def ly_do_chan(d: dict, loi_moi_luc: str = "") -> str:
    """Câu cho hook Stop; rỗng khi Jarvis được kết thúc lượt.
    `loi_moi_luc`: giờ (ISO) của tin mới nhất trong lượt, đọc từ transcript; rỗng khi không biết."""
    chua_chuyen = [c for c in d.get("cau", []) if c.get("trang_thai") == DA_TRA]
    if chua_chuyen:
        ds = "; ".join(f"{c['ma']} ({c.get('bot', '?')}): {c.get('cau', '')[:60]}" for c in chua_chuyen)
        return (f"Sổ câu hỏi còn {len(chua_chuyen)} câu anh đã trả lời mà chưa chuyển: {ds}. Gửi nguyên văn câu của anh "
                "tới bot hỏi (`orca_gui.py orchestration reply --id <tin>` hay send --type handoff tới tra_cho), rồi chạy "
                "`so_cau_hoi.py --so <sổ> chuyen --ma <mã>`.")
    mo = [c for c in d.get("cau", []) if c.get("trang_thai") == MO]
    if mo and loi_moi_luc and loi_moi_luc > (d.get("doi_chieu_luc") or ""):
        ds = "; ".join(f"{c['ma']} ({c.get('bot', '?')}): {c.get('cau', '')[:60]}" for c in mo[:6])
        return (f"Sổ còn {len(mo)} câu đang chờ anh: {ds}. Lời mới trong lượt này có trả lời câu nào không? Có: chạy "
                "`so_cau_hoi.py tra --ma <mã> --cau-anh \"<nguyên văn>\"`, reply tới bot, rồi `chuyen`. Không: chạy "
                "`so_cau_hoi.py --so <sổ> doi-chieu`. Một lệnh, rồi kết thúc lượt.")
    return ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--so", type=Path, required=True)
    sub = ap.add_subparsers(dest="lenh", required=True)
    m = sub.add_parser("mo")
    m.add_argument("--bot", required=True)
    m.add_argument("--tin", default="", help="message_id của tin bot hỏi (để reply)")
    m.add_argument("--cau", required=True)
    m.add_argument("--phieu", default="")
    m.add_argument("--lo", default="")
    t = sub.add_parser("tra")
    t.add_argument("--ma", required=True)
    t.add_argument("--cau-anh", required=True)
    c = sub.add_parser("chuyen")
    c.add_argument("--ma", required=True)
    h = sub.add_parser("huy")
    h.add_argument("--ma", required=True)
    h.add_argument("--ly-do", required=True)
    sub.add_parser("doi-chieu")
    sub.add_parser("xem")
    a = ap.parse_args(argv)
    try:
        d = doc(a.so)
    except (OSError, ValueError) as e:
        print(f"LỖI: sổ {a.so} hỏng: {e}")
        return 2
    if a.lenh == "xem":
        ds = dang_mo(d)
        print(f"{len(ds)} câu đang mở" + (":" if ds else "."))
        for x in ds:
            print(f"  {x['ma']} [{x['trang_thai']}] {x.get('bot')}: {x.get('cau')} (mở {gio_dia_phuong(x['mo_luc'])})")
        return 0
    if a.lenh == "mo":
        so = max([int(str(x.get("ma", "C0"))[1:] or 0) for x in d["cau"]] + [0]) + 1
        x = {"ma": f"C{so}", "bot": a.bot, "tin": a.tin, "cau": " ".join(a.cau.split())[:200], "phieu": a.phieu,
             "lo": a.lo, "trang_thai": MO, "mo_luc": bay_gio()}
        d["cau"].append(x)
        ghi(a.so, d)
        print(f"Đã mở {x['ma']} ({a.bot}). Khi anh trả lời: tra --ma {x['ma']}, reply, rồi chuyen --ma {x['ma']}.")
        return 0
    if a.lenh == "doi-chieu":
        d["doi_chieu_luc"] = bay_gio()
        ghi(a.so, d)
        print(f"Đã đối chiếu; còn {len(dang_mo(d))} câu đang mở.")
        return 0
    ma = {x.strip() for x in a.ma.split(",") if x.strip()}
    theo_ma = {x["ma"]: x for x in d["cau"]}
    la = sorted(ma - set(theo_ma))
    if la:
        print(f"LỖI: không có mã {', '.join(la)}. Xem bằng lệnh xem.")
        return 1
    for k in sorted(ma):
        x = theo_ma[k]
        if a.lenh == "tra":
            x.update(trang_thai=DA_TRA, cau_anh=a.cau_anh.strip()[:500], tra_luc=bay_gio())
        elif a.lenh == "huy":
            x.update(trang_thai=HUY, ly_do=a.ly_do.strip()[:200], huy_luc=bay_gio())
        else:
            x.update(trang_thai=DA_CHUYEN, chuyen_luc=bay_gio())
    d["doi_chieu_luc"] = bay_gio()
    ghi(a.so, d)
    print(f"Đã ghi {a.lenh} cho {', '.join(sorted(ma))}; còn {len(dang_mo(d))} câu đang mở.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
