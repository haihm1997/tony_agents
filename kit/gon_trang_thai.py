#!/usr/bin/env python3
"""Dọn TRANG-THAI.md của từng bot: chuyển dòng của việc đã đóng sang _cu/TRANG-THAI_<YYYY-MM>.md (kit 1.17, luật chung 11).

Luật 11 đã bảo chỉ giữ việc đang mở, nhưng bot chỉ thêm dòng mà không chuyển đi: Happy Hogan có file 71 nghìn ký tự, nạp lại
ở mỗi phiên mới (đo 24/12/2026).

    python3 <kit>/kit/gon_trang_thai.py --ho-so <hồ sơ>                 # chạy thử: chỉ báo, không ghi
    python3 <kit>/kit/gon_trang_thai.py --ho-so <hồ sơ> --that          # chuyển
    python3 <kit>/kit/gon_trang_thai.py --ho-so <hồ sơ> --bot karen --that

Chuyển (nguyên văn, không mất chữ nào):
  1. dòng bảng ở mục có tên "đã xong" / "đã đóng";
  2. dòng bảng có cột Trạng thái mở đầu bằng "đã ghi", "bỏ", "đã gửi";
  3. dòng bảng hay gạch đầu dòng nhắc tới việc `<YYYY-MM-DD>-<tên>` mà mọi việc nó nhắc đều đã đóng (kit/viec.py). Không tìm
     thấy thư mục việc thì chỉ chuyển khi dòng ghi "xong" và việc cũ hơn 7 ngày.
Giữ lại việc đóng trong 7 ngày gần nhất (theo ngày mới nhất ghi trong dòng, hay giờ đóng ở KE-HOACH.md) để bot còn mạch việc;
riêng Happy Hogan chuyển hết, vì chấm độc lập và script rà lỗi lặp đọc bảng chấm trong `cham/`. Đầu file có một dòng trỏ tới _cu.
Dòng còn lại dài quá 1200 ký tự thì giữ đoạn đầu, bản đủ nằm ở _cu.
Không đụng: khối Nối phiên, mục có "chờ anh" ở tên, chữ ngoài bảng và gạch đầu dòng. Câu còn chờ
anh nằm ở các mục đó và ở CAU-HOI-MO.json, nên chữ "chờ anh" kể lại trong dòng của việc đã đóng không giữ dòng lại.
File vừa được bot ghi trong 2 phút thì bỏ qua, chạy lại sau.
Mã thoát: 0 xong, 1 có file bỏ qua hay lỗi ghi, 2 hồ sơ lỗi.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import re
import sys
import time
from datetime import date, datetime
from pathlib import Path


def _nap(ten: str):
    if ten in sys.modules:
        return sys.modules[ten]
    spec = importlib.util.spec_from_file_location(ten, Path(__file__).resolve().parent / f"{ten}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[ten] = m
    spec.loader.exec_module(m)
    return m


cai_dat, viec = _nap("cai_dat"), _nap("viec")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

NGAY_CU = 7
DONG_DAI = 1200
GIU_DAU = 400
CHO_GHI_GIAY = 120
RE_MA_VIEC = re.compile(r"(?<![\w-])\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]*")
RE_MUC_DONG = re.compile(r"đã xong|đã đóng", re.I)
RE_CHO_ANH = re.compile(r"chờ anh", re.I)
RE_TT_DONG = re.compile(r"\W*(?:đã ghi|đã gửi|bỏ)(?!\w)", re.I)
RE_XONG = re.compile(r"\bxong\b", re.I)
RE_NGAY = re.compile(r"(?<!\d)(?:(\d{4})-(\d{2})-(\d{2})|(\d{1,2})/(\d{1,2})/(\d{4}))(?!\d)")
RE_DONG_LUC = re.compile(r"đóng lúc[^\n]{0,40}", re.I)
DAU_TRO = "Việc đã đóng trước đó nằm ở `_cu/"
CHUYEN_HET = {"happy_hogan"}   # các bot khác giữ việc đóng trong NGAY_CU ngày gần nhất
RE_VACH = re.compile(r"^\|[\s:|-]+\|\s*$")


def o_bang(dong: str) -> list[str]:
    return [x.strip() for x in re.split(r"(?<!\\)\|", dong.strip().strip("|"))]


def thu_muc_viec(ma: str, goc: list[Path]) -> list[Path]:
    """Thư mục của việc `ma`. `ma` có thể dài hơn tên thư mục (bảng chấm thêm đuôi `-prd-b`), nên lấy tên khớp dài nhất."""
    co = [d for g in goc if g.is_dir() for d in g.iterdir()
          if d.is_dir() and (ma == d.name or ma.startswith(d.name + "-"))]
    dai = max((len(d.name) for d in co), default=0)
    return [d for d in co if len(d.name) == dai]


def ngay_trong(chu: str, hom_nay: date) -> list[date]:
    """Các ngày viết đủ năm trong `chu`, bỏ ngày sai và ngày ở tương lai."""
    ra = []
    for n, t, d, d2, t2, n2 in RE_NGAY.findall(chu):
        try:
            x = date(int(n or n2), int(t or t2), int(d or d2))
        except ValueError:
            continue
        if x <= hom_nay:
            ra.append(x)
    return ra


def moi_dong(dong: str, ma: set[str], goc: list[Path], hom_nay: date) -> bool:
    """Việc trong dòng đóng (hay có tin mới nhất) trong NGAY_CU ngày gần nhất."""
    ngay = ngay_trong(dong, hom_nay)
    for m in ma:
        for d in thu_muc_viec(m, goc):
            for c in RE_DONG_LUC.findall(viec.doc(d / "KE-HOACH.md")):
                ngay += ngay_trong(c, hom_nay)
    return bool(ngay) and (hom_nay - max(ngay)).days <= NGAY_CU


def viec_dong(ma: str, goc: list[Path], hom_nay: date, dong: str) -> bool:
    """Việc `ma` đã đóng."""
    co = thu_muc_viec(ma, goc)
    if co:
        return any(viec.dau_dong(d) for d in co)
    try:
        tuoi = (hom_nay - date.fromisoformat(ma[:10])).days
    except ValueError:
        return False
    return tuoi > NGAY_CU and bool(RE_XONG.search(dong)) and not RE_CHO_ANH.search(dong)


def don(noi: str, goc: list[Path], hom_nay: date, chuyen_het: bool = False) -> tuple[str, str, int]:
    """(nội dung mới, phần chuyển đi, số dòng chuyển hay cắt)."""
    giu, chuyen, so = [], [], 0
    for muc in re.split(r"(?m)^(?=## )", noi):
        dong = muc.splitlines(keepends=True)
        ten = dong[0].strip() if dong and dong[0].startswith("## ") else ""
        if not ten or ten.startswith("## Nối phiên") or RE_CHO_ANH.search(ten):
            giu.append(muc)
            continue
        dau: list[str] = []
        bo, cot_tt = [], -1
        for i, d in enumerate(dong):
            trang = d.strip()
            la_bang, la_gach = trang.startswith("|"), trang.startswith("- ")
            if la_bang and i + 1 < len(dong) and RE_VACH.match(dong[i + 1].strip()):
                cot = o_bang(trang)
                cot_tt = next((k for k, c in enumerate(cot) if c.lower().startswith("trạng thái")), -1)
                dau = [d, dong[i + 1]]
                giu.append(d)
                continue
            if not (la_bang or la_gach) or RE_VACH.match(trang):
                giu.append(d)
                continue
            o = o_bang(trang) if la_bang else []
            ma = set(RE_MA_VIEC.findall(trang))
            dong_roi = (la_bang and bool(RE_MUC_DONG.search(ten))
                        or 0 <= cot_tt < len(o) and bool(RE_TT_DONG.match(o[cot_tt]))
                        or bool(ma) and all(viec_dong(m, goc, hom_nay, trang) for m in ma))
            if dong_roi and (chuyen_het or not moi_dong(trang, ma, goc, hom_nay)):
                bo.append((la_bang, d))
            elif len(trang) > DONG_DAI:
                bo.append((la_bang, d))
                giu.append(trang[:GIU_DAU].rsplit(" ", 1)[0] + f" … (đủ ở _cu/{ten_luu(hom_nay)})" + (" |" if la_bang else "") + "\n")
            else:
                giu.append(d)
        if bo:
            so += len(bo)
            bang, gach = [d for b, d in bo if b], [d for b, d in bo if not b]
            than = "".join([*(dau if bang else []), *bang, *(["\n"] if bang and gach else []), *gach])
            chuyen.append(f"{ten} (chuyển {hom_nay})\n\n{than.rstrip()}\n")
    moi = "".join(giu)
    return them_dong_tro(moi, hom_nay) if so else moi, "\n".join(chuyen), so


def them_dong_tro(noi: str, hom_nay: date) -> str:
    """Một dòng trỏ tới bản lưu mới nhất, đứng trước mục đầu tiên, để bot biết file ngắn không có nghĩa là chưa có việc."""
    xd = "\r\n" if "\r\n" in noi else "\n"
    noi = re.sub(rf"(?m)^{re.escape(DAU_TRO)}.*(?:\r?\n){{1,2}}", "", noi)
    cau = f"{DAU_TRO}{ten_luu(hom_nay)}` (tháng trước: file cùng thư mục); chỉ mở khi cần tra việc cũ.{xd}{xd}"
    m = re.search(r"(?m)^## ", noi)
    return noi[:m.start()] + cau + noi[m.start():] if m else cau + noi


def ten_luu(hom_nay: date) -> str:
    return f"TRANG-THAI_{hom_nay:%Y-%m}.md"


def goc_viec(hs: dict) -> list[Path]:
    ds = [cai_dat.thu_muc_ban_giao(hs)]
    if cai_dat.bot_bat(hs, "jarvis"):
        ds.insert(0, cai_dat.thu_muc_bot(hs, "jarvis") / "viec")
    return ds


def xu_ly(f: Path, goc: list[Path], that: bool, hom_nay: date | None = None, chuyen_het: bool = False) -> tuple[str, bool]:
    """(câu báo, có ổn không). Ghi phần lưu trước, file chính sau, để đứt giữa chừng thì thừa chứ không mất."""
    hom_nay = hom_nay or datetime.now().date()
    st = f.stat()
    # đọc, ghi dạng byte để giữ nguyên kiểu xuống dòng của file
    goc_chu = f.read_bytes().decode("utf-8")
    moi, chuyen, so = don(goc_chu, goc, hom_nay, chuyen_het)
    if not so:
        return f"không có gì để chuyển ({len(goc_chu)} ký tự)", True
    ket = f"{so} dòng, {len(goc_chu)} còn {len(moi)} ký tự"
    if not that:
        return f"sẽ chuyển {ket}", True
    if time.time() - st.st_mtime < CHO_GHI_GIAY:
        return "bỏ qua: file vừa được ghi trong 2 phút, bot có thể đang dùng; chạy lại sau", False
    luu = f.parent / "_cu" / ten_luu(hom_nay)
    luu.parent.mkdir(exist_ok=True)
    cu = luu.read_bytes().decode("utf-8") if luu.is_file() else ""
    dau = cu.rstrip() + "\n\n" if cu.strip() else f"# Lưu trạng thái {hom_nay:%Y-%m}\n\n"
    luu.write_bytes((dau + chuyen).encode("utf-8"))
    tam = f.with_name(f.name + ".tam")
    tam.write_bytes(moi.encode("utf-8"))
    if f.stat().st_mtime_ns != st.st_mtime_ns:
        tam.unlink()
        luu.write_bytes(cu.encode("utf-8")) if cu else luu.unlink()
        return "bỏ qua: bot vừa ghi file trong lúc dọn; chạy lại sau", False
    os.replace(tam, f)
    return f"đã chuyển {ket}; phần cũ ở {luu}", True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chuyển dòng của việc đã đóng khỏi TRANG-THAI.md của từng bot")
    ap.add_argument("--ho-so", type=Path, required=True)
    ap.add_argument("--bot", help="mã bot cách nhau dấu phẩy; trống = mọi bot có thư mục riêng")
    ap.add_argument("--that", action="store_true", help="ghi thật; không có cờ này thì chỉ báo")
    a = ap.parse_args(argv)
    try:
        hs = cai_dat.doc_ho_so(a.ho_so)
    except OSError as e:
        print(f"Không đọc được hồ sơ {a.ho_so}: {e}")
        return 2
    chi = {x.strip() for x in a.bot.split(",")} if a.bot else set(cai_dat.BOT_RIENG)
    goc, on = goc_viec(hs), True
    for bot in cai_dat.BOT_RIENG:
        if bot not in chi or not cai_dat.bot_bat(hs, bot):
            continue
        f = cai_dat.thu_muc_bot(hs, bot) / "TRANG-THAI.md"
        if not f.is_file():
            continue
        try:
            cau, ok = xu_ly(f, goc, a.that, chuyen_het=bot in CHUYEN_HET)
        except (OSError, UnicodeDecodeError) as e:
            cau, ok = f"lỗi: {e}", False
        on = on and ok
        print(f"{cai_dat.TEN_DAY_DU[bot]}: {cau}")
    if not a.that:
        print("Đây là chạy thử. Thêm --that để chuyển.")
    return 0 if on else 1


if __name__ == "__main__":
    sys.exit(main())
