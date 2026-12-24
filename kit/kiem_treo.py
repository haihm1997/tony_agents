#!/usr/bin/env python3
"""Nhịp kiểm workflow treo cho Jarvis (kit 1.10; viết lại ở 1.16 sau retro 24/12/2026).

Vì sao: Jarvis chỉ thức khi có tin tới. Bot dừng ở hộp quyền, ở lời chào phiên mới thì không gửi tin, nên không ai gỡ.
Bản 1.10 lại báo nhầm hàng chục chỗ (việc đã đóng mà không ghi đúng chữ "đóng lúc", phiếu trả bằng `reply`) và bỏ sót
ca treo thật. Bản 1.16 nhận việc đã đóng ở một chỗ (kit/viec.py), đọc sổ giao nhận (kit/so_giao_nhan.py) và nhìn màn
của pane (kit/man_hinh.py).

    python3 <kit>/kit/kiem_treo.py --ho-so <hồ sơ> [--phut 20]      # mã 0: có chỗ treo MỚI; 1: không có gì mới
    python3 <kit>/kit/kiem_treo.py xong <KE-HOACH.md>                 # mã 0: đủ mục Xong khi, 1: còn thiếu
    python3 <kit>/kit/kiem_treo.py dong <KE-HOACH.md> --ho-so <hồ sơ> [--huy "<lý do>"]     # đóng việc một lệnh

Lệnh đầu dùng làm `--precheck` cho lần kiểm 25 phút sau mỗi phiếu và automation mỗi giờ của Jarvis: mã 0 thì Orca đánh
thức Jarvis. Danh sách luôn in đủ, nhưng mã 0 chỉ khi có dòng chưa từng báo, hay dòng cũ đã qua NHAC_LAI_GIO giờ
mà vẫn treo. Kiểm:
  1. Phiếu Jarvis giao (`tu: jarvis`) trong việc đang mở quá `--phut` phút chưa có lời đáp: phiếu trả dạng file
     (`tra_loi_phieu`), hay một tin của bot nhận trong sổ giao nhận. Pane của bot không còn thì ghi rõ.
  2. Phiếu `noi-phien`, `can-anh`, `dung-lai` gửi Jarvis mà Jarvis chưa trả lời.
  3. Câu anh đã trả lời mà chưa chuyển; câu đã chuyển mà bot chưa có tin nào sau đó.
  4. Pane của bot đang ở hộp hỏi quyền, màn đăng nhập, hết hạn mức.
  5. Báo cáo dựng (`*_bao-cao.md`) đã có mà Dum-E chưa gửi phiếu trả.
  6. "Đang chờ anh" trong khối Nối phiên quá 24 giờ mà câu không có trong sổ câu hỏi.
Chỗ treo hết treo thì lệnh tự ghi `treo-phut` vào sổ sự kiện. Kết quả chỉ là gợi ý: Jarvis mở file kiểm trước khi gỡ.

`xong`: KE-HOACH.md có mục `## Xong khi`, mỗi điều kiện một dòng `- [x] ... · bằng chứng: <đường dẫn hay hash>`.
`dong`: kiểm như `xong`, kiểm sổ câu hỏi không còn câu mở của việc, rồi tự ghi "đóng lúc <giờ>" vào kế hoạch, chuyển dòng
của việc trong TRANG-THAI.md sang `_cu/`, ghi số đo `so-tang`. Việc bỏ dở thì `--huy "<lý do>"`: không đòi Xong khi,
câu còn mở được huỷ kèm lý do.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cai_dat  # noqa: E402
import man_hinh  # noqa: E402
import so_cau_hoi  # noqa: E402
import so_giao_nhan  # noqa: E402
import viec as viec_  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

LOAI_CAN_JARVIS = {"noi-phien", "can-anh", "dung-lai", "duyet-lo", "hoi"}
TEN_LUOT_TRUOC = "KIEM-TREO-LUOT-TRUOC.json"
NHAC_LAI_GIO = 4            # dòng đã báo mà vẫn treo: đánh thức Jarvis lại sau ngần này giờ
CHO_ANH_GIO = 24
NGAY_XET = 14               # việc không có file nào đổi quá số ngày này thì không xét báo cáo dựng, "đang chờ anh"
RE_CHO_ANH = re.compile(r"^\s*-\s*Đang chờ anh\s*:\s*(.+)$", re.M)
KHONG_CHO = re.compile(r"^(không|chưa có|0\b|—|-|–|trống|<)", re.I)


class Treo(str):
    """Một dòng báo, kèm khoá để so với lượt trước (không đổi theo số phút) và lúc bắt đầu treo."""

    def __new__(cls, chu: str, khoa: str, tu_luc: float, viec: str = "-"):
        o = super().__new__(cls, chu)
        o.khoa, o.tu_luc, o.viec = khoa, tu_luc, viec
        return o


def viec_dang_mo(thu_muc_jarvis: Path) -> list[Path]:
    return [kh.parent for kh in sorted((thu_muc_jarvis / "viec").glob("*/KE-HOACH.md"))
            if not viec_.ke_hoach_dong(viec_.doc(kh))]


def phieu_treo(thu_muc: list[Path], phut: int, bay_gio: float | None = None, so_gn: list[dict] | None = None,
               pane: dict | None = None) -> list[str]:
    """`so_gn`: sổ giao nhận; `pane`: tên pane đang có trong Orca (None: không biết)."""
    bay_gio = bay_gio or time.time()
    phieu = [x for tm in thu_muc for x in viec_.cac_phieu(tm)]
    da_tra = {(viec_.so(fm.get("tra_loi_phieu")), fm.get("den", "")) for _, fm in phieu if fm.get("tra_loi_phieu")}
    da_tra_so = {s for s, _ in da_tra}
    da_thay = {viec_.so(fm.get("thay_cho")) for _, fm in phieu if fm.get("thay_cho")}
    ra = []
    for p, fm in phieu:
        luc = p.stat().st_mtime
        tuoi = (bay_gio - luc) / 60
        s = viec_.so(fm.get("phieu") or p.name.split("-", 1)[0])
        if tuoi < phut or s in da_thay:
            continue
        tu, den = fm.get("tu", ""), fm.get("den", "")
        if tu == "jarvis" and den not in ("anh", "jarvis") and s not in da_tra_so:
            if so_giao_nhan.da_tra(so_gn or [], p, s, den, luc):
                continue
            ten = next((t for b, t in cai_dat.TEN_DAY_DU.items() if so_giao_nhan.ten_bot(b) == den), "")
            mat = " (không thấy pane của bot: mở lại bằng mo_phien.py --viec-dau phiếu này)" \
                if pane is not None and ten and ten not in pane else ""
            ra.append(Treo(f"phiếu {s} Jarvis giao {den or '?'} đã {int(tuoi)} phút chưa có phiếu trả: {p}{mat}",
                           f"phieu:{p}", luc, p.parent.name))
        elif den == "jarvis" and (fm.get("loai") in LOAI_CAN_JARVIS or fm.get("trang_thai") in
                                  ("can-anh", "dung-lai")) and (s, tu) not in da_tra:
            if so_giao_nhan.da_tra(so_gn or [], p, s, "jarvis", luc):
                continue
            ra.append(Treo(f"phiếu {s} ({fm.get('loai') or fm.get('trang_thai')}) {tu or '?'} gửi Jarvis "
                           f"{int(tuoi)} phút chưa có phiếu đáp: {p}", f"phieu:{p}", luc, p.parent.name))
    return ra


def _giay_iso(luc: str) -> float:
    try:
        return datetime.fromisoformat(luc).timestamp()
    except (ValueError, TypeError):
        return 0.0


def cau_chua_chuyen(so_cau: Path, so_gn: list[dict] | None = None, phut: int = 20,
                    bay_gio: float | None = None) -> list[str]:
    bay_gio = bay_gio or time.time()
    try:
        d = so_cau_hoi.doc(so_cau)
    except (OSError, ValueError):
        return []
    ra = []
    for c in d["cau"]:
        ma, bot, cau = c.get("ma"), str(c.get("bot", "")), str(c.get("cau", ""))[:80]
        if c.get("trang_thai") == so_cau_hoi.DA_TRA:
            ra.append(Treo(f"câu {ma} ({bot}) anh đã trả lời mà chưa chuyển: {cau}", f"cau:{ma}",
                           _giay_iso(c.get("tra_luc", "")) or bay_gio))
        elif c.get("trang_thai") == so_cau_hoi.DA_CHUYEN and so_gn:
            luc = _giay_iso(c.get("chuyen_luc", ""))
            # sổ giao nhận có từ trước lúc chuyển thì mới kết luận được là bot im
            if not (phut * 60 < bay_gio - luc < 86400) or so_giao_nhan.giay(so_gn[0]["luc"]) > luc:
                continue
            if not any(x.get("tu") == so_giao_nhan.ten_bot(bot) and so_giao_nhan.giay(x["luc"]) >= luc for x in so_gn):
                ra.append(Treo(f"câu {ma} đã chuyển {bot} {int((bay_gio - luc) / 60)} phút mà bot chưa có tin nào: {cau}",
                               f"cau-im:{ma}", luc))
    return ra


def pane_dung(pane: dict | None) -> list[str]:
    """Pane của bot đang ở hộp quyền, màn đăng nhập, hết hạn mức."""
    ra = []
    for ten, handle in sorted((pane or {}).items()):
        for h in handle:
            con, man = man_hinh.doc_man(h)
            tt = man_hinh.xep(man) if con else ""
            if not tt:
                continue
            mo = man_hinh.gio_mo_lai(man) if tt == "het-han-muc" else None
            ra.append(Treo(f"pane {ten} {man_hinh.TEN_TRANG_THAI[tt]}" + (f", mở lại lúc {mo:%H:%M %d/%m}" if mo else "")
                           + f" ({h})", f"pane:{ten}:{tt}", time.time()))
    return ra


def viec_gan_day(goc: list[Path], bay_gio: float) -> list[Path]:
    ra = []
    for g in goc:
        for tm in sorted(g.glob("[0-9][0-9][0-9][0-9]-*")) if g.is_dir() else []:
            if tm.is_dir() and any(bay_gio - f.stat().st_mtime < NGAY_XET * 86400 for f in tm.glob("*.md")):
                ra.append(tm)
    return ra


def bao_cao_chua_tra(viec: list[Path], ban_giao: Path, phut: int, bay_gio: float | None = None) -> list[str]:
    bay_gio = bay_gio or time.time()
    ra = []
    for tm in viec:
        bc = sorted(tm.glob("*_bao-cao.md"), key=lambda f: f.stat().st_mtime)
        if not bc:
            continue
        luc = bc[-1].stat().st_mtime
        tra = [p for g in {tm, ban_giao / tm.name} for p, fm in viec_.cac_phieu(g)
               if fm.get("tu") == "dum-e" and p.stat().st_mtime >= luc - 600]
        if not tra and bay_gio - luc > phut * 60:
            ra.append(Treo(f"báo cáo dựng có từ {int((bay_gio - luc) / 60)} phút trước mà Dum-E chưa gửi phiếu trả: {bc[-1]}",
                           f"bao-cao:{bc[-1]}", luc, tm.name))
    return ra


def cho_anh_qua_lau(viec: list[Path], so_cau: Path, bay_gio: float | None = None) -> list[str]:
    bay_gio = bay_gio or time.time()
    try:
        mo = so_cau_hoi.dang_mo(so_cau_hoi.doc(so_cau))
    except (OSError, ValueError):
        mo = []
    ra = []
    for tm in viec:
        f = tm / "TRANG-THAI.md"
        m = RE_CHO_ANH.search(viec_.doc(f))
        if not m or KHONG_CHO.search(m.group(1).strip()):
            continue
        luc = f.stat().st_mtime
        if bay_gio - luc < CHO_ANH_GIO * 3600 or any(so_cau_hoi.cua_viec(c, tm.name) for c in mo):
            continue
        ra.append(Treo(f"ghi \"đang chờ anh\" đã {int((bay_gio - luc) / 3600)} giờ mà không có trong sổ câu hỏi: "
                       f"{m.group(1).strip()[:100]} ({f})", f"cho-anh:{f}", luc, tm.name))
    return ra


def kiem_xong(ke_hoach: Path) -> list[str]:
    """Danh sách thiếu; rỗng là đủ mọi mục Xong khi."""
    try:
        noi = ke_hoach.read_text(encoding="utf-8")
    except OSError as e:
        return [f"không đọc được {ke_hoach}: {e}"]
    m = viec_.RE_XONG_KHI.search(noi)
    if not m:
        return ["chưa có mục '## Xong khi' dạng danh sách `- [ ] điều kiện · bằng chứng:` (mẫu ở skill jarvis-nhan-viec)"]
    muc = viec_.RE_MUC.findall(m.group(1))
    if not muc:
        return ["mục Xong khi chưa có dòng `- [ ] ...` nào"]
    thieu = []
    for dau, chu in muc:
        bc = re.search(r"bằng chứng\s*:\s*(.*)$", chu)
        if dau == " ":
            thieu.append(f"chưa xong: {chu.split('·')[0].strip()}")
        elif not bc or not bc.group(1).strip() or re.search(r"<[^>]+>", bc.group(1)):
            thieu.append(f"đánh dấu xong mà chưa có bằng chứng: {chu.split('·')[0].strip()}")
    return thieu


# ---------------------------------------------------------------- đóng việc

def ghi_do(hs: dict, viec: str, chi_so: str, gia_tri: int) -> None:
    bh = cai_dat.thu_muc_bai_hoc(hs)
    bh.mkdir(parents=True, exist_ok=True)
    sk = {"luc": datetime.now().strftime("%Y-%m-%d %H:%M"), "bot": "jarvis", "viec": viec, "loai": "do",
          "chi_so": chi_so, "gia_tri": gia_tri}
    with (bh / "su-kien.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(sk, ensure_ascii=False) + "\n")


def chuyen_dong_trang_thai(jarvis: Path, viec: str) -> int:
    """Chuyển các dòng bảng hay gạch đầu dòng nhắc việc này từ TRANG-THAI.md sang `_cu/TRANG-THAI_<YYYY-MM>.md`
    (luật chung 11). Khối Nối phiên giữ nguyên, Jarvis tự ghi lại."""
    f = jarvis / "TRANG-THAI.md"
    giu, bo, trong_np = [], [], False
    for d in viec_.doc(f).splitlines():
        if d.startswith("## "):
            trong_np = d.strip() == "## Nối phiên"
        if not trong_np and viec in d and re.match(r"^\s*(\||-|\*)", d):
            bo.append(d)
        else:
            giu.append(d)
    if bo:
        cu = jarvis / "_cu" / f"TRANG-THAI_{datetime.now():%Y-%m}.md"
        cu.parent.mkdir(exist_ok=True)
        with cu.open("a", encoding="utf-8") as h:
            h.write("\n".join(bo) + "\n")
        f.write_text("\n".join(giu) + "\n", encoding="utf-8")
    return len(bo)


def dong_viec(hs: dict, ke_hoach: Path, huy: str = "") -> tuple[int, list[str]]:
    viec, jarvis = ke_hoach.resolve().parent.name, cai_dat.thu_muc_bot(hs, "jarvis")
    noi = viec_.doc(ke_hoach)
    if not noi:
        return 2, [f"không đọc được {ke_hoach}"]
    if viec_.RE_DONG_LUC.search(noi):
        return 0, ["việc đã đóng từ trước, không ghi lại"]
    so = jarvis / so_cau_hoi.TEN_SO
    try:
        d = so_cau_hoi.doc(so)
    except (OSError, ValueError) as e:
        return 2, [f"sổ câu hỏi {so} hỏng: {e}"]
    con = [c for c in so_cau_hoi.dang_mo(d) if so_cau_hoi.cua_viec(c, viec)]
    if not huy:
        thieu = kiem_xong(ke_hoach) + [f"câu {c['ma']} còn mở trong sổ câu hỏi: {c.get('cau', '')[:80]}" for c in con]
        if thieu:
            return 1, thieu
    for c in con:
        c.update(trang_thai=so_cau_hoi.HUY, ly_do=huy[:200], huy_luc=so_cau_hoi.bay_gio())
    if con:
        so_cau_hoi.ghi(so, d)
    ke_hoach.write_text(noi.rstrip() + f"\n\nđóng lúc {datetime.now():%Y-%m-%d %H:%M}"
                        + (f" (huỷ: {huy})" if huy else "") + "\n", encoding="utf-8")
    ra = ["đã ghi \"đóng lúc\" vào KE-HOACH.md", f"đã chuyển {chuyen_dong_trang_thai(jarvis, viec)} dòng TRANG-THAI sang _cu/"]
    if con:
        ra.append(f"đã huỷ {len(con)} câu hỏi còn mở")
    n = len({x.get("phieu") or x["luc"] for x in so_giao_nhan.doc_so(cai_dat.thu_muc_ban_giao(hs)) if x.get("viec") == viec})
    if n:
        ghi_do(hs, viec, "so-tang", n)
        ra.append(f"đã ghi so-tang {n}")
    ra.append("còn lại cho em: đóng item của việc trong Orca, sửa khối Nối phiên nếu còn nhắc việc này, báo anh đầu ra")
    return 0, ra


# ---------------------------------------------------------------- lượt kiểm

def kiem_treo(hs: dict, phut: int) -> tuple[list[str], bool]:
    """(các dòng treo, có đọc được danh sách pane từ Orca không)."""
    jarvis, bg = cai_dat.thu_muc_bot(hs, "jarvis"), cai_dat.thu_muc_ban_giao(hs)
    so_cau, so_gn, bay_gio = jarvis / so_cau_hoi.TEN_SO, so_giao_nhan.doc_so(bg), time.time()
    trong_projects = {cai_dat.TEN_DAY_DU[b] for b in cai_dat.BOT
                      if cai_dat.bot_bat(hs, b) and b not in cai_dat.orca_bot_ds(hs) and b != "bot_prism"}
    pane = man_hinh.cac_pane(trong_projects)
    # chỉ kết luận "không thấy pane" với bot ở Projects; bot ở mục Bots vốn không có pane
    biet = None if pane is None else {**{t: [] for t in set(cai_dat.TEN_DAY_DU.values()) - trong_projects}, **pane}
    ra = []
    for viec in viec_dang_mo(jarvis):
        ra += phieu_treo([viec, bg / viec.name], phut, bay_gio, so_gn, biet)
    ra += cau_chua_chuyen(so_cau, so_gn, phut, bay_gio)
    ra += pane_dung(pane)
    proto = str(cai_dat.lay(hs, "prototype.thu_muc")).strip()
    goc = [bg] + ([Path(proto).expanduser()] if proto else [cai_dat.thu_muc_bot(hs, "dum_e") / "prototype"])
    mo = [tm for tm in viec_gan_day(goc, bay_gio) if not viec_.dau_dong(tm) and not viec_.dau_dong(bg / tm.name)
          and not viec_.dau_dong(jarvis / "viec" / tm.name)]
    ra += bao_cao_chua_tra(mo, bg, phut, bay_gio) + cho_anh_qua_lau(mo, so_cau, bay_gio)
    return ra, pane is not None


def so_luot_truoc(hs: dict, ds: list[str], bay_gio: float | None = None, biet_pane: bool = True) -> list[str]:
    """Dòng cần đánh thức Jarvis: chưa báo lần nào, hay báo lần cuối đã quá NHAC_LAI_GIO. Ghi lại lượt này, và ghi
    `treo-phut` cho dòng đã hết treo. `biet_pane` sai (Orca không trả lời): dòng về pane giữ như cũ, chưa coi là hết."""
    bay_gio = bay_gio or time.time()
    f = cai_dat.thu_muc_bot(hs, "jarvis") / TEN_LUOT_TRUOC
    try:
        cu = json.loads(f.read_text(encoding="utf-8"))
        cu = cu if isinstance(cu, dict) else {}
    except (OSError, ValueError):
        cu = {}
    moi, nay = [], {}
    for x in ds:
        c = cu.get(x.khoa)
        if c is None or bay_gio - c["bao"] >= NHAC_LAI_GIO * 3600:
            moi.append(x)
            c = {"tu": c["tu"] if c else x.tu_luc, "bao": bay_gio, "viec": x.viec}
        nay[x.khoa] = c
    for khoa, c in cu.items():
        if khoa not in nay and khoa.startswith("pane:") and not biet_pane:
            nay[khoa] = c
        elif khoa not in nay:
            ghi_do(hs, c.get("viec") or "-", "treo-phut", max(1, round((bay_gio - c["tu"]) / 60)))
    if nay != cu:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(nay, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return moi


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["xong"]:
        if len(argv) != 2:
            print("Dùng: kiem_treo.py xong <KE-HOACH.md>")
            return 2
        thieu = kiem_xong(Path(argv[1]))
        print("ĐỦ: mọi mục Xong khi đã có bằng chứng." if not thieu else "CHƯA ĐÓNG ĐƯỢC:\n" +
              "\n".join(f"  - {x}" for x in thieu))
        return 1 if thieu else 0
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    if argv[:1] == ["dong"]:
        argv = argv[1:]
        ap.add_argument("ke_hoach", type=Path)
        ap.add_argument("--huy", default="", help="lý do bỏ dở: đóng mà không đòi đủ Xong khi")
    ap.add_argument("--ho-so", type=Path, required=True)
    ap.add_argument("--phut", type=int, default=20)
    a = ap.parse_args(argv)
    try:
        hs = cai_dat.doc_ho_so(a.ho_so)
    except (Exception, SystemExit) as e:  # noqa: BLE001
        print(f"Không đọc được hồ sơ {a.ho_so}: {e}")
        return 2
    if hasattr(a, "ke_hoach"):
        ma, ra = dong_viec(hs, a.ke_hoach, a.huy.strip())
        print(("ĐÃ ĐÓNG:" if ma == 0 else "CHƯA ĐÓNG ĐƯỢC:") + "\n" + "\n".join(f"  - {x}" for x in ra))
        return ma
    ra, biet_pane = kiem_treo(hs, a.phut)
    moi = so_luot_truoc(hs, ra, biet_pane=biet_pane)
    if not ra:
        print("Không có gì treo.")
        return 1
    print(f"{len(ra)} chỗ có thể treo (quá {a.phut} phút), {len(moi)} chỗ mới từ lượt trước:")
    for x in ra:
        print(f"  - {'[mới] ' if x in moi else ''}{x}")
    return 0 if moi else 1


if __name__ == "__main__":
    sys.exit(main())
