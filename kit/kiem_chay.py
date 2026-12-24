#!/usr/bin/env python3
"""Chạy bộ kiểm prototype song song, chọn ca theo vùng chạm, chỉ in tóm tắt (kit 1.12, anh chốt 16/12/2026).

Vì sao cần: đợt v29–v31, mỗi vòng dựng của Dum-E mất 45–60 phút, khoảng 60% là kiểm. Bộ hồi quy cũ (11 script,
354 ca) chạy lần lượt ở cả hai cỡ màn ở mọi vòng, kể cả vòng chỉ sửa vài chữ; mỗi script tự mở Chromium; log
dài đổ vào ngữ cảnh làm phiên chạm ngưỡng sớm. Lệnh này:

  1. Chọn ca theo nhãn ở đầu mỗi script (T1). Vòng dựng: ca `smoke` + ca `vung` có nhãn trùng `--nhan`, ở một cỡ.
     Vòng cuối trước khi trả Vision: `--day-du` chạy mọi ca ở mọi cỡ ghi trong nhãn.
  2. Chạy song song nhiều script một lúc (T2), mỗi script một tiến trình, có hết giờ.
  3. Ghi log từng ca ra `<thư mục kiểm>/out/`, chỉ in bảng tóm tắt và ghi `out/tom-tat.md` (T4).

Nhãn: một dòng chú thích trong 15 dòng đầu script, ví dụ

    # kiem: tang=smoke; nhan=chung; co=1366,1440
    # kiem: tang=vung; nhan=tao-tenant,huong-dan; co=1440
    # kiem: tang=day-du; nhan=hoi-quy-v28; co=1366,1440

`tang`: smoke (luôn chạy), vung (chạy khi nhãn trùng vùng chạm), day-du (chỉ chạy với `--day-du`). Script không có
dòng `# kiem:` (thư viện dùng chung, script gỡ lỗi) không chạy. Script nhận cỡ màn ở tham số đầu (`python3 a.py 1440`)
và biến môi trường `KIEM_CO`; in dòng bắt đầu bằng `LỆCH` hay `LỖI` cho ca hỏng; mã thoát khác 0 cũng tính là hỏng.

    python3 <kit>/kit/kiem_chay.py <thư mục kiểm> --ho-so <hồ sơ> --nhan tao-tenant,huong-dan     # vòng dựng
    python3 <kit>/kit/kiem_chay.py <thư mục kiểm> --ho-so <hồ sơ> --file <bản.html> --day-du       # vòng cuối
    python3 <kit>/kit/kiem_chay.py <thư mục kiểm> --ho-so <hồ sơ> --chi nt34.py --co 1366          # chạy lại một ca
    python3 <kit>/kit/kiem_chay.py <thư mục kiểm> --ho-so <hồ sơ> --liet-ke                        # xem ca và nhãn

Kit 1.16 (retro 24/12/2026: chạy đủ bộ rồi mới biết ca hỏng cú pháp, hay ca vẫn mở bản HTML cũ):
  - Trước khi chạy: soát cú pháp mọi ca sẽ chạy (.py) và script .js trong thư mục kiểm, cùng <script> trong file `--file`
    (cần Node trên máy; không có Node thì bỏ phần JS và nói rõ).
  - `--file <bản HTML đang kiểm>`: in đường dẫn, md5, đặt biến `KIEM_FILE` cho ca. Ca nào ghi cứng tên bản khác của cùng
    nguyên mẫu thì dừng, chưa chạy. `--file-cu <bản trước>` đặt `KIEM_FILE_CU` cho ca nâng cấp dữ liệu.
  - `--tu-cu "tên cũ,thuật ngữ cũ"`: quét chữ cũ còn sót trong `--file`, thấy thì dừng.
  - `--day-du` bắt buộc có `--file` và bộ ca bắt buộc (nhãn `bat-buoc`, khuôn `ca_bat_buoc.py` của dume-tu-nghiem-thu).

Lệnh chạy ngoài sandbox (Chromium lỗi Mach port trong sandbox macOS) bằng một rule cố định, nên chỉ nhận thư mục kiểm
nằm trong folder dự án của hồ sơ (anh chốt 10/12/2026: trong folder dự án thì tự làm).
Mã thoát: 0 mọi ca đạt (hoặc chỉ liệt kê); 1 có ca lệch, lỗi hay hết giờ; 2 tham số sai, thư mục ngoài folder dự án.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

_spec = importlib.util.spec_from_file_location("cai_dat", Path(__file__).resolve().parent / "cai_dat.py")
cai_dat = sys.modules.get("cai_dat")
if cai_dat is None:
    cai_dat = importlib.util.module_from_spec(_spec)
    sys.modules["cai_dat"] = cai_dat
    _spec.loader.exec_module(cai_dat)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TANG = ("smoke", "vung", "day-du")
RE_NHAN = re.compile(r"^\s*#\s*kiem\s*:\s*(.+)$", re.I)
RE_HONG = re.compile(r"^\s*(LỆCH|LỖI|LECH|LOI|FAIL)\b")
CO_MAC_DINH = 1440


@dataclass
class Ca:
    file: Path
    tang: str
    nhan: set[str] = field(default_factory=set)
    co: list[int] = field(default_factory=list)


@dataclass
class KetQua:
    ca: Ca
    co: int
    ma: int
    hong: int
    giay: float
    cuoi: str
    log: Path

    @property
    def dat(self) -> bool:
        return self.ma == 0 and self.hong == 0


def doc_nhan(f: Path) -> Ca | None:
    """Đọc dòng `# kiem: ...` trong 15 dòng đầu; không có thì None (không phải ca kiểm)."""
    try:
        dong = f.read_text(encoding="utf-8", errors="replace").splitlines()[:15]
    except OSError:
        return None
    for d in dong:
        m = RE_NHAN.match(d)
        if not m:
            continue
        kv = {}
        for phan in m.group(1).split(";"):
            if "=" in phan:
                k, v = phan.split("=", 1)
                kv[k.strip().lower()] = v.strip()
        tang = kv.get("tang", "vung").lower()
        if tang not in TANG:
            tang = "vung"
        nhan = {x.strip().lower() for x in kv.get("nhan", "").split(",") if x.strip()}
        co = [int(x) for x in re.findall(r"\d{3,4}", kv.get("co", ""))]
        return Ca(f, tang, nhan, co)
    return None


def tim_ca(thu_muc: Path) -> tuple[list[Ca], list[Path]]:
    """(ca có nhãn, script không nhãn) trong thư mục kiểm, không đi vào thư mục con."""
    ca, khong = [], []
    for f in sorted(thu_muc.glob("*.py")):
        c = doc_nhan(f)
        (ca.append(c) if c else khong.append(f))
    return ca, khong


def chon(ca: list[Ca], nhan: set[str], day_du: bool, chi: set[str]) -> list[Ca]:
    if chi:
        return [c for c in ca if c.file.name in chi or c.file.stem in chi]
    if day_du:
        return list(ca)
    return [c for c in ca if c.tang == "smoke" or (c.tang == "vung" and c.nhan & nhan)]


def co_chay(c: Ca, co_lenh: list[int], day_du: bool) -> list[int]:
    """Cỡ màn cho một ca: --co nếu có; vòng cuối mọi cỡ trong nhãn; vòng dựng một cỡ (cỡ đầu trong nhãn hay 1440)."""
    if co_lenh:
        return co_lenh
    if not c.co:
        return [CO_MAC_DINH]
    return c.co if day_du else [c.co[0]]


def trong_folder_du_an(hs: dict, p: Path) -> bool:
    p = p.expanduser().resolve()
    for g in cai_dat.thu_muc_du_an(hs):
        try:
            p.relative_to(g.expanduser().resolve())
            return True
        except ValueError:
            continue
    return False


RE_BAN = re.compile(r"([\w.-]*?)_v(\d+)([\w-]*)\.html")
RE_SCRIPT = re.compile(r"<script(?P<tt>[^>]*)>(?P<ma>.*?)</script>", re.S | re.I)


def goc_ten(ten: str) -> tuple[str, int] | None:
    """(tên nguyên mẫu bỏ ngày, số bản) của `2026-12-05_dang-nhap_v3.html`."""
    m = RE_BAN.search(ten)
    return (re.sub(r"^\d{4}-\d{2}-\d{2}_", "", m.group(1)), int(m.group(2))) if m else None


def soat_cu_phap(ca: list[Ca], thu_muc: Path, html: Path | None) -> tuple[list[str], str]:
    """(lỗi cú pháp, ghi chú) trước khi mở trình duyệt lần nào."""
    loi, ghi_chu = [], ""
    for c in ca:
        try:
            compile(c.file.read_text(encoding="utf-8"), c.file.name, "exec")
        except (SyntaxError, ValueError) as e:
            loi.append(f"{c.file.name}: {e}")
    js = [(f.name, f.read_text(encoding="utf-8", errors="replace"), f.suffix) for f in sorted(thu_muc.glob("*.js"))]
    if html is not None:
        for i, m in enumerate(RE_SCRIPT.finditer(html.read_text(encoding="utf-8", errors="replace")), 1):
            tt = m.group("tt").lower()
            kieu = re.search(r"type\s*=\s*[\"']?([\w/+-]+)", tt)
            if m.group("ma").strip() and (not kieu or kieu.group(1) in ("module", "text/javascript", "application/javascript")):
                js.append((f"{html.name} <script> thứ {i}", m.group("ma"),
                           ".mjs" if kieu and kieu.group(1) == "module" else ".js"))
    if js and not shutil.which("node"):
        return loi, "máy không có Node nên chưa soát cú pháp JS"
    with tempfile.TemporaryDirectory() as t:
        for ten, ma, duoi in js:
            f = Path(t) / f"x{duoi}"
            f.write_text(ma, encoding="utf-8")
            r = subprocess.run(["node", "--check", f.as_posix()], capture_output=True, text=True, encoding="utf-8",
                               errors="replace")
            if r.returncode != 0:
                dong = [d for d in r.stderr.splitlines() if d.strip()]
                so = re.search(r":(\d+)$", dong[0]) if dong else None
                loi.append(f"{ten}: {next((d for d in dong if 'Error' in d), 'lỗi cú pháp')}"
                           + (f" (dòng {so.group(1)})" if so else ""))
    return loi, ghi_chu


def tro_ban_khac(ca: list[Ca], html: Path) -> list[str]:
    """Ca ghi cứng tên một bản khác của cùng nguyên mẫu (đang kiểm v31 mà ca mở v30)."""
    dang = goc_ten(html.name)
    ra = []
    for c in ca:
        chu = c.file.read_text(encoding="utf-8", errors="replace")
        # dòng nhắc KIEM_FILE_CU cố ý mở bản trước (ca nâng cấp dữ liệu)
        for m in RE_BAN.finditer("\n".join(d for d in chu.splitlines() if "KIEM_FILE_CU" not in d)):
            g = goc_ten(m.group(0))
            if dang and g and g[0] == dang[0] and g[1] != dang[1]:
                ra.append(f"{c.file.name} trỏ {m.group(0)}")
    return sorted(set(ra))


def chay_mot(c: Ca, co: int, thu_ra: Path, het_gio: int, them: dict | None = None) -> KetQua:
    log = thu_ra / f"{c.file.stem}_{co}.txt"
    bat_dau = time.monotonic()
    env = dict(os.environ, KIEM_CO=str(co), PYTHONIOENCODING="utf-8", **(them or {}))
    try:
        with open(log, "w", encoding="utf-8") as out:
            ma = subprocess.run([sys.executable, c.file.name, str(co)], cwd=c.file.parent, stdout=out,
                                stderr=subprocess.STDOUT, env=env, timeout=het_gio).returncode
    except subprocess.TimeoutExpired:
        with open(log, "a", encoding="utf-8") as out:
            out.write(f"\nLỖI hết giờ sau {het_gio} giây\n")
        ma = 124
    except OSError as e:
        log.write_text(f"LỖI không chạy được: {e}\n", encoding="utf-8")
        ma = 127
    giay = time.monotonic() - bat_dau
    dong = log.read_text(encoding="utf-8", errors="replace").splitlines()
    hong = sum(bool(RE_HONG.match(d)) for d in dong)
    cuoi = next((d.strip() for d in reversed(dong) if d.strip()), "")
    return KetQua(c, co, ma, hong, giay, cuoi[:160], log)


def bang(kq: list[KetQua]) -> list[str]:
    ra = ["| Ca | Tầng | Cỡ | Kết quả | Giây | Dòng cuối |", "|---|---|---|---|---|---|"]
    for k in sorted(kq, key=lambda k: (k.dat, k.ca.file.name, k.co)):
        tt = "Đạt" if k.dat else ("Hết giờ" if k.ma == 124 else f"Lệch ({k.hong} dòng, mã {k.ma})")
        ra.append(f"| {k.ca.file.name} | {k.ca.tang} | {k.co} | {tt} | {k.giay:.0f} | {k.cuoi.replace('|', '/')} |")
    return ra


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chạy bộ kiểm prototype song song, chọn theo vùng chạm (kit 1.12).")
    ap.add_argument("thu_muc", help="thư mục kiểm của việc (chứa nt*.py ...)")
    ap.add_argument("--ho-so", required=True, help="hồ sơ dự án (để chặn thư mục ngoài folder dự án)")
    ap.add_argument("--nhan", default="", help="vùng chạm của vòng này, phân tách bằng dấu phẩy")
    ap.add_argument("--day-du", action="store_true", help="vòng cuối: mọi ca, mọi cỡ trong nhãn")
    ap.add_argument("--chi", default="", help="chỉ chạy các script này (tên file, phẩy)")
    ap.add_argument("--co", action="append", type=int, default=[], help="cỡ màn, lặp được; mặc định theo nhãn")
    ap.add_argument("--song-song", type=int, default=0, help="số script chạy cùng lúc (mặc định min(4, số nhân))")
    ap.add_argument("--het-gio", type=int, default=600, help="giây tối đa mỗi script (mặc định 600)")
    ap.add_argument("--liet-ke", action="store_true", help="chỉ in ca và nhãn, không chạy")
    ap.add_argument("--file", type=Path, help="bản HTML đang kiểm (kit 1.16); bắt buộc với --day-du")
    ap.add_argument("--file-cu", type=Path, help="bản HTML trước đó, cho ca nâng cấp dữ liệu")
    ap.add_argument("--tu-cu", default="", help="tên, thuật ngữ cũ không được còn trong --file, phân tách bằng dấu phẩy")
    a = ap.parse_args(argv)

    try:
        hs = cai_dat.doc_ho_so(Path(a.ho_so).expanduser())
    except (OSError, ValueError, SystemExit) as e:
        print(f"LỖI đọc hồ sơ {a.ho_so}: {e}")
        return 2
    tm = Path(a.thu_muc).expanduser().resolve()
    if not tm.is_dir():
        print(f"LỖI không thấy thư mục {tm}")
        return 2
    if not trong_folder_du_an(hs, tm):
        print(f"LỖI {tm} nằm ngoài folder dự án của hồ sơ: lệnh này chạy ngoài sandbox nên chỉ nhận thư mục trong dự án")
        return 2

    ca, khong = tim_ca(tm)
    if a.liet_ke:
        for c in ca:
            print(f"{c.file.name:28} {c.tang:7} nhan={','.join(sorted(c.nhan)) or '-'} co={','.join(map(str, c.co)) or CO_MAC_DINH}")
        if khong:
            print(f"Không nhãn (không chạy): {', '.join(f.name for f in khong)}")
        return 0
    nhan = {x.strip().lower() for x in a.nhan.split(",") if x.strip()}
    chi = {x.strip() for x in a.chi.split(",") if x.strip()}
    if not (nhan or a.day_du or chi):
        print("LỖI cần --nhan <vùng chạm>, --day-du hoặc --chi <script>")
        return 2
    chon_ca = chon(ca, nhan, a.day_du, chi)
    if not chon_ca:
        print("LỖI không có ca nào khớp. Xem nhãn bằng --liet-ke; script cần dòng `# kiem: tang=...; nhan=...`")
        return 2

    if a.day_du and a.file is None:
        print("LỖI --day-du cần --file <bản HTML đang kiểm>, để chắc bộ kiểm chạy trên đúng bản sẽ trình")
        return 2
    them, file_dong = {}, ""
    for co_ten, f in (("KIEM_FILE", a.file), ("KIEM_FILE_CU", a.file_cu)):
        if f is None:
            continue
        f = f.expanduser().resolve()
        if not f.is_file() or not trong_folder_du_an(hs, f):
            print(f"LỖI {f} không có thật hay nằm ngoài folder dự án")
            return 2
        them[co_ten] = f.as_posix()
        if co_ten == "KIEM_FILE":
            file_dong = f"Đang kiểm: {f} · md5 {hashlib.md5(f.read_bytes()).hexdigest()[:10]}"
            print(file_dong)
    html = Path(them["KIEM_FILE"]) if "KIEM_FILE" in them else None
    truoc, ghi_chu = soat_cu_phap(chon_ca, tm, html)
    if html is not None:
        truoc += [f"{x}, không phải bản đang kiểm: đọc biến KIEM_FILE thay cho tên ghi cứng" for x in tro_ban_khac(chon_ca, html)]
        noi = html.read_text(encoding="utf-8", errors="replace")
        for tu in (x.strip() for x in a.tu_cu.split(",")):
            if tu and tu.lower() in noi.lower():
                ds = [str(i) for i, d in enumerate(noi.splitlines(), 1) if tu.lower() in d.lower()]
                truoc.append(f"còn chữ cũ \"{tu}\" ở dòng {', '.join(ds[:8])}" + (f" và {len(ds) - 8} dòng nữa" if len(ds) > 8 else ""))
    if a.day_du and not any("bat-buoc" in c.nhan for c in chon_ca):
        truoc.append("chưa có bộ ca bắt buộc (nhãn `bat-buoc`): chép ca_bat_buoc.py của skill dume-tu-nghiem-thu vào thư mục kiểm")
    if ghi_chu:
        print(f"LƯU Ý: {ghi_chu}")
    if truoc:
        print("CHƯA CHẠY, sửa trước:")
        for x in truoc:
            print(f"  - {x}")
        return 2

    viec = [(c, co) for c in chon_ca for co in co_chay(c, a.co, a.day_du)]
    thu_ra = tm / "out"
    thu_ra.mkdir(exist_ok=True)
    n = a.song_song or min(4, os.cpu_count() or 2)
    bat_dau = time.monotonic()
    # ca dài chạy trước để tổng thời gian ngắn nhất: ước theo cỡ file
    viec.sort(key=lambda x: -x[0].file.stat().st_size)
    with ThreadPoolExecutor(max_workers=max(1, n)) as ex:
        kq = list(ex.map(lambda x: chay_mot(x[0], x[1], thu_ra, a.het_gio, them), viec))
    tong = time.monotonic() - bat_dau

    hong = [k for k in kq if not k.dat]
    che_do = "đầy đủ" if a.day_du else (f"chỉ {', '.join(sorted(chi))}" if chi else f"vùng {', '.join(sorted(nhan))} + smoke")
    dau = (f"{len(kq) - len(hong)}/{len(kq)} lượt đạt · {che_do} · {n} song song · {tong:.0f} giây · "
           f"{datetime.now():%d/%m/%Y %H:%M}")
    tt = ["# Tóm tắt kiểm", "", dau, ""] + ([file_dong, ""] if file_dong else []) + bang(kq)
    if khong:
        tt += ["", f"Không nhãn (không chạy): {', '.join(f.name for f in khong)}"]
    (thu_ra / "tom-tat.md").write_text("\n".join(tt) + "\n", encoding="utf-8")

    print(dau)
    for k in hong:
        print(f"LỆCH {k.ca.file.name} @{k.co}: {k.cuoi} → {k.log}")
    print(f"Chi tiết: {thu_ra / 'tom-tat.md'}")
    return 1 if hong else 0


if __name__ == "__main__":
    sys.exit(main())
