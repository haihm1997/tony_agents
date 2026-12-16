#!/usr/bin/env python3
"""Dọn rác do phiên bot tạo ra (kit 1.14, anh chốt 16/12/2026).

Vì sao: kit cấm bot xoá file (luật chung 7), nên ảnh chụp, log kiểm, phiếu truyền đạt giữa các bot, bản gốc và bản
sao lưu của script dựng cứ tích lại. Chúng chỉ có giá trị trong phiên làm việc; sau khi việc đóng thì không bot nào
đọc lại (sổ tuần đọc sổ sự kiện, retro đọc sổ tuần và bài học).

    python3 <kit>/kit/don_rac.py --ho-so <hồ sơ>                    # chạy thử: chỉ liệt kê, không chuyển gì
    python3 <kit>/kit/don_rac.py --ho-so <hồ sơ> --that             # chuyển rác vào thùng rác
    python3 <kit>/kit/don_rac.py --ho-so <hồ sơ> --khoi-phuc 2026-12-19   # trả lại file đã chuyển ngày đó

Luật anh chốt:
  1. Rác = file chỉ dùng trong phiên: ảnh chụp, log kiểm, phiếu. Thành rác 7 ngày sau khi việc đóng
     (hồ sơ `don_rac.ngay`, mặc định 7).
  2. Phiếu không nén, dọn như ảnh và log.
  3. Lệnh chỉ chuyển vào thùng rác `<gốc>/_thung-rac/<ngày dọn>/`; anh tự xoá thùng rác bằng tay.
  4. Karen tự dọn sau sổ tuần thứ Sáu, không hỏi anh.

Quét đâu (mỗi thư mục con là một việc): thư mục bàn giao, thư mục prototype, `viec/` của Jarvis.
Không bao giờ đụng: thư mục Phase 0, repo PRISM, repo kit, thư mục bài học (sổ sự kiện, sổ tuần), file git đang theo
dõi, `TRANG-THAI*.md`, `NHAT-KY-BAN-GIAO.md`, `KE-HOACH.md`, hợp đồng dựng, báo cáo dựng, biên bản nghiệm thu,
prototype HTML, script dựng và bộ kiểm.

Việc đóng khi có một trong các dấu: `TRANG-THAI.md` ở giai đoạn `ket-thuc`; có phiếu `loai: ket-thuc`;
`KE-HOACH.md` của Jarvis có dòng "đóng lúc"; hay (prototype) đã có việc mới hơn cùng trường `prototype:` trong hợp
đồng dựng. Việc đủ tuổi khi file mới nhất trong việc đã cũ hơn `ngay` ngày, và sổ tuần của tuần đó đã ra (để Karen
bù sổ sự kiện từ phiếu trước khi phiếu bị dọn). Việc im lâu mà chưa có dấu đóng thì chỉ liệt kê, không dọn.

Mã thoát: 0 xong (kể cả không có gì để dọn); 2 tham số sai hay không đọc được hồ sơ.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

_spec = importlib.util.spec_from_file_location("cai_dat", Path(__file__).resolve().parent / "cai_dat.py")
cai_dat = sys.modules.get("cai_dat")
if cai_dat is None:
    cai_dat = importlib.util.module_from_spec(_spec)
    sys.modules["cai_dat"] = cai_dat
    _spec.loader.exec_module(cai_dat)

NGAY_MAC_DINH = 7
THUNG = "_thung-rac"
NHAT_KY_DON = "NHAT-KY-DON.md"
NGAY_IM_LAU = 30                    # việc im quá số ngày này mà chưa đóng: liệt kê để Jarvis hay anh đóng
RE_VIEC = re.compile(r"^\d{4}-\d{2}-\d{2}-")
RE_PHIEU = re.compile(r"^\d{2,3}-[a-z0-9-]+-den-[a-z0-9-]+\.md$")
DUOI_ANH = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
THU_MUC_RAC = {"anh", "out", "kiem"}          # cả thư mục: ảnh chụp, log kiem_chay, kết quả lệnh kiểm (.txt)
RE_FILE_RAC = [re.compile(p) for p in (
    r"^out_",                                 # log cũ của bộ kiểm (trước kit 1.12)
    r"\.log$",
    r"_goc\.html$",                           # bản HTML gốc trước khi vá (vNN_goc.html)
    r"_truoc_[^/]*$",                         # bản sao lưu trước khi script dựng ghi (kit 1.10)
)]
# giữ dù nằm trong thư mục rác: tom-tat.md nhỏ, Vision dẫn trong biên bản; bộ kiểm (.py) là nguồn
GIU_TRONG_THU_MUC_RAC = re.compile(r"(^tom-tat\.md$|\.py$|\.sh$|\.js$)")
RE_FM = re.compile(r"\A---\s*\n(.*?)\n---", re.S)
RE_DONG = re.compile(r"^([a-z_]+)\s*:\s*(.*?)\s*$", re.M)
RE_GIAI_DOAN = re.compile(r"^\|\s*Giai đoạn\s*\|\s*([a-z-]+)\s*\|", re.M)


def front_matter(p: Path) -> dict:
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            dau = f.read(4000)
    except OSError:
        return {}
    m = RE_FM.match(dau)
    if not m:
        return {}
    return {k: v.strip().strip("'\"").split("#")[0].strip() for k, v in RE_DONG.findall(m.group(1))}


# ---------------------------------------------------------------- tìm việc và dấu đóng

@dataclass
class Viec:
    goc: Path                      # thư mục gốc được quét (bàn giao, prototype, viec/ của Jarvis)
    thu_muc: Path
    dong: str = ""                 # lý do coi là đã đóng; rỗng = đang mở
    moi_nhat: float = 0.0          # mtime file mới nhất trong việc
    rac: list[Path] = field(default_factory=list)

    @property
    def ten(self) -> str:
        return self.thu_muc.name


def cac_file(tm: Path):
    for p in tm.rglob("*"):
        if THUNG in p.parts or not p.is_file():
            continue
        yield p


def dau_dong(tm: Path) -> str:
    tt = tm / "TRANG-THAI.md"
    if tt.is_file():
        m = RE_GIAI_DOAN.search(tt.read_text(encoding="utf-8", errors="replace"))
        if m and m.group(1) == "ket-thuc":
            return "TRANG-THAI ở giai đoạn ket-thuc"
    kh = tm / "KE-HOACH.md"
    if kh.is_file() and re.search(r"đóng lúc", kh.read_text(encoding="utf-8", errors="replace"), re.I):
        return "KE-HOACH có dòng đóng lúc"
    for p in sorted(tm.glob("[0-9]*-*.md")):
        if RE_PHIEU.match(p.name) and front_matter(p).get("loai") == "ket-thuc":
            return f"phiếu ket-thuc {p.name}"
    return ""


def nguyen_mau_moi_nhat(ban_giao: Path) -> dict[str, str]:
    """prototype -> tên việc mới nhất có hợp đồng dựng mang trường đó (kit 1.12: cùng `prototype:` = cùng nguyên mẫu)."""
    ra: dict[str, str] = {}
    if not ban_giao.is_dir():
        return ra
    for tm in sorted(x for x in ban_giao.iterdir() if x.is_dir() and RE_VIEC.match(x.name)):
        for p in tm.glob("*.md"):
            fm = front_matter(p)
            if fm.get("prototype") and fm.get("den") == "dum-e" and fm.get("viec"):
                ten = fm["prototype"]
                if fm["viec"] > ra.get(ten, ""):
                    ra[ten] = fm["viec"]
    return ra


def nguyen_mau_cua(tm: Path) -> str:
    for p in tm.glob("*.md"):
        fm = front_matter(p)
        if fm.get("prototype") and fm.get("den") == "dum-e":
            return fm["prototype"]
    return ""


def la_rac(p: Path, tm: Path) -> bool:
    rel = p.relative_to(tm)
    ten = p.name
    if ten in ("TRANG-THAI.md", "NHAT-KY-BAN-GIAO.md", "KE-HOACH.md") or ten.startswith("TRANG-THAI"):
        return False
    if any(part in THU_MUC_RAC for part in rel.parts[:-1]):
        return not GIU_TRONG_THU_MUC_RAC.search(ten)
    if RE_PHIEU.match(ten) and len(rel.parts) == 1:
        return not front_matter(p).get("prototype")       # hợp đồng dựng mang trường prototype: giữ

    if p.suffix.lower() in DUOI_ANH:
        return True
    return any(r.search(ten) for r in RE_FILE_RAC)


def file_git(tm: Path) -> set[Path]:
    """File git đang theo dõi trong thư mục (không phải kho git thì rỗng)."""
    try:
        r = subprocess.run(["git", "-C", str(tm), "ls-files", "-z", "--full-name", "."], capture_output=True, timeout=30)
        goc = subprocess.run(["git", "-C", str(tm), "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                             timeout=30)
    except (OSError, subprocess.SubprocessError):
        return set()
    if r.returncode != 0 or goc.returncode != 0:
        return set()
    top = Path(goc.stdout.strip())
    return {(top / x.decode("utf-8", "replace")).resolve() for x in r.stdout.split(b"\0") if x}


def tuan_iso(t: float) -> str:
    y, w, _ = date.fromtimestamp(t).isocalendar()
    return f"{y}-W{w:02d}"


def so_tuan_moi_nhat(bai_hoc: Path) -> str:
    ds = sorted(p.stem for p in (bai_hoc / "so-tuan").glob("*-W*.md")) if (bai_hoc / "so-tuan").is_dir() else []
    return ds[-1] if ds else ""


def goc_quet(hs: dict) -> list[Path]:
    ds = [cai_dat.thu_muc_ban_giao(hs)]
    proto = str(cai_dat.lay(hs, "prototype.thu_muc")).strip()
    if proto:
        ds.append(Path(proto))
    elif cai_dat.bot_bat(hs, "dum_e"):
        ds.append(cai_dat.thu_muc_bot(hs, "dum_e") / "prototype")
    if cai_dat.bot_bat(hs, "jarvis"):
        ds.append(cai_dat.thu_muc_bot(hs, "jarvis") / "viec")
    ra, thay = [], set()
    for p in ds:
        k = p.expanduser().resolve()
        if k not in thay and k.is_dir():
            thay.add(k)
            ra.append(k)
    return ra


def vung_cam(hs: dict) -> list[Path]:
    ds = [Path(str(cai_dat.lay(hs, "thu_muc.phase0"))), cai_dat.thu_muc_bai_hoc(hs), cai_dat.KIT]
    if str(cai_dat.lay(hs, "thu_muc.repo_prism")).strip():
        ds.append(Path(str(cai_dat.lay(hs, "thu_muc.repo_prism"))))
    return [p.expanduser().resolve() for p in ds if str(p).strip() not in ("", ".")]


def nam_duoi(con: Path, cha: Path) -> bool:
    try:
        con.relative_to(cha)
        return True
    except ValueError:
        return False


def quet(hs: dict, ngay: int, bay_gio: float | None = None, cho_so_tuan: bool = True
         ) -> tuple[list[Viec], list[Viec], list[str]]:
    """Trả (việc đủ điều kiện dọn, việc im lâu chưa đóng, ghi chú)."""
    bay_gio = bay_gio or time.time()
    ban_giao = cai_dat.thu_muc_ban_giao(hs).expanduser().resolve()
    moi_nhat = nguyen_mau_moi_nhat(ban_giao)
    so_tuan = so_tuan_moi_nhat(cai_dat.thu_muc_bai_hoc(hs))
    cam = vung_cam(hs)
    du, im_lau, ghi_chu = [], [], []
    for goc in goc_quet(hs):
        # thư mục bàn giao mặc định nằm trong Phase 0 thì vẫn quét; gốc nào chứa (hay chính là) vùng cấm thì bỏ
        if any(nam_duoi(c, goc) for c in cam):
            ghi_chu.append(f"bỏ qua {goc}: chứa thư mục không được dọn (Phase 0, bài học, repo PRISM, kit)")
            continue
        for tm in sorted(x for x in goc.iterdir() if x.is_dir() and RE_VIEC.match(x.name)):
            v = Viec(goc, tm)
            files = list(cac_file(tm))
            if not files:
                continue
            v.moi_nhat = max(p.stat().st_mtime for p in files)
            v.dong = dau_dong(tm) or (dau_dong(ban_giao / tm.name) if (ban_giao / tm.name).is_dir() else "")
            if not v.dong:
                nm = nguyen_mau_cua(tm) or nguyen_mau_cua(ban_giao / tm.name)
                if nm and moi_nhat.get(nm, tm.name) > tm.name:
                    v.dong = f"đã có bản mới hơn của nguyên mẫu {nm} ({moi_nhat[nm]})"
            tuoi = (bay_gio - v.moi_nhat) / 86400
            if not v.dong:
                if tuoi >= NGAY_IM_LAU:
                    im_lau.append(v)
                continue
            if tuoi < ngay:
                continue
            if cho_so_tuan and (not so_tuan or tuan_iso(v.moi_nhat) > so_tuan):
                ghi_chu.append(f"chờ sổ tuần {tuan_iso(v.moi_nhat)} rồi mới dọn {tm}")
                continue
            git = file_git(tm)
            v.rac = sorted(p for p in files if la_rac(p, tm) and p.resolve() not in git)
            if v.rac:
                du.append(v)
    return du, im_lau, ghi_chu


# ---------------------------------------------------------------- chuyển, khôi phục

def mb(n: int) -> str:
    return f"{n / 1048576:.1f} MB"


def chuyen(v: Viec, hom_nay: str) -> int:
    dich_goc = v.goc / THUNG / hom_nay / v.ten
    tong = 0
    for p in v.rac:
        dich = dich_goc / p.relative_to(v.thu_muc)
        dich.parent.mkdir(parents=True, exist_ok=True)
        if dich.exists():
            dich = dich.with_name(f"{dich.stem}_{int(time.time())}{dich.suffix}")
        tong += p.stat().st_size
        shutil.move(str(p), str(dich))
    # gỡ thư mục rỗng còn lại (anh/, out/, kiem/), không gỡ thư mục việc
    for d in sorted((x for x in v.thu_muc.rglob("*") if x.is_dir()), key=lambda x: -len(x.parts)):
        try:
            d.rmdir()
        except OSError:
            pass
    nk = v.goc / THUNG / NHAT_KY_DON
    moi = not nk.exists()
    with open(nk, "a", encoding="utf-8") as f:
        if moi:
            f.write("# Nhật ký dọn rác\n\nKit `don_rac.py` ghi, mỗi việc một dòng. Anh tự xoá thùng rác bằng tay.\n\n"
                    "| Ngày dọn | Việc | Số file | Dung lượng | Vì sao đóng |\n|---|---|---|---|---|\n")
        f.write(f"| {hom_nay} | {v.ten} | {len(v.rac)} | {mb(tong)} | {v.dong} |\n")
    return tong


def khoi_phuc(hs: dict, ngay_don: str) -> int:
    so = 0
    for goc in goc_quet(hs):
        nguon = goc / THUNG / ngay_don
        if not nguon.is_dir():
            continue
        for p in sorted(x for x in nguon.rglob("*") if x.is_file()):
            dich = goc / p.relative_to(nguon)
            if dich.exists():
                print(f"bỏ qua (đã có file cùng tên): {dich}")
                continue
            dich.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(dich))
            so += 1
        print(f"đã trả {nguon} về {goc}")
    print(f"Khôi phục {so} file của ngày {ngay_don}.")
    return 0


def thung_hien_co(hs: dict) -> list[str]:
    ra = []
    for goc in goc_quet(hs):
        t = goc / THUNG
        if t.is_dir():
            n = sum(p.stat().st_size for p in t.rglob("*") if p.is_file() and p.name != NHAT_KY_DON)
            if n:
                ra.append(f"{t} ({mb(n)})")
    return ra


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ho-so", required=True, type=Path)
    ap.add_argument("--that", action="store_true", help="chuyển rác vào thùng rác (không có: chỉ liệt kê)")
    ap.add_argument("--khoi-phuc", metavar="YYYY-MM-DD", help="trả lại file đã chuyển vào thùng rác ngày đó")
    ap.add_argument("--khong-cho-so-tuan", action="store_true",
                    help="dự án không làm sổ tuần: dọn không cần chờ file so-tuan của tuần đó")
    ap.add_argument("--ngay", type=int, help="số ngày sau khi việc đóng (mặc định: hồ sơ don_rac.ngay hay 7)")
    a = ap.parse_args(argv)
    try:
        hs = cai_dat.doc_ho_so(a.ho_so)
    except Exception as e:  # noqa: BLE001 - báo lỗi hồ sơ cho bot, không in vết
        print(f"LỖI không đọc được hồ sơ {a.ho_so}: {e}")
        return 2
    if a.khoi_phuc:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.khoi_phuc):
            print("LỖI --khoi-phuc cần ngày dạng YYYY-MM-DD (tên thư mục trong _thung-rac)")
            return 2
        return khoi_phuc(hs, a.khoi_phuc)
    ngay = a.ngay if a.ngay is not None else int(cai_dat.lay(hs, "don_rac.ngay", NGAY_MAC_DINH) or NGAY_MAC_DINH)

    du, im_lau, ghi_chu = quet(hs, ngay, cho_so_tuan=not a.khong_cho_so_tuan)
    hom_nay = datetime.now().strftime("%Y-%m-%d")
    tong_file = sum(len(v.rac) for v in du)
    tong = sum(p.stat().st_size for v in du for p in v.rac)
    che_do = "ĐÃ CHUYỂN vào thùng rác" if a.that else "CHẠY THỬ, chưa chuyển gì"
    print(f"Dọn rác ({che_do}): {len(du)} việc, {tong_file} file, {mb(tong)} · việc đóng quá {ngay} ngày")
    for v in du:
        loai: dict[str, int] = {}
        for p in v.rac:
            k = ("phiếu" if RE_PHIEU.match(p.name) else "ảnh" if p.suffix.lower() in DUOI_ANH else
                 "log, kết quả kiểm" if any(x in THU_MUC_RAC for x in p.relative_to(v.thu_muc).parts[:-1])
                 or p.suffix == ".log" or p.name.startswith("out_") else "bản gốc, sao lưu")
            loai[k] = loai.get(k, 0) + 1
        print(f"- {v.thu_muc} ({v.dong}): " + ", ".join(f"{n} {k}" for k, n in loai.items()))
        if a.that:
            chuyen(v, hom_nay)
    for v in im_lau:
        print(f"Im {int((time.time() - v.moi_nhat) / 86400)} ngày mà chưa có dấu đóng (không dọn): {v.thu_muc}")
    for g in ghi_chu:
        print(f"Ghi chú: {g}")
    thung = thung_hien_co(hs)
    if thung:
        print("Thùng rác anh xoá tay khi muốn: " + "; ".join(thung))
    return 0


if __name__ == "__main__":
    sys.exit(main())
