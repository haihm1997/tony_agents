#!/usr/bin/env python3
"""Linter Solution brief trước khi import vào PRISM.

Kiểm phần máy kiểm được của "tự kiểm 16 dòng" trong mẫu brief và 8 dòng đối chiếu
effective truth (bản thiết kế đội bot v0.6). Phần cần đọc hiểu nghĩa thì script chỉ
liệt kê để Vision xét, ghi rõ là "CẦN XÉT".

Cách chạy (PowerShell hoặc bash):
    python kiem_brief.py <brief.md>
    python kiem_brief.py <brief.md> --repo <repo PRISM> --commit <hash> --giai-doan ban-giao
    python kiem_brief.py <brief.md> --tu-cu "tên cũ,mã cũ"          # kit 1.16: chữ đã đổi tên, không được còn
    python kiem_brief.py <brief.md> --json

Mã thoát: 0 khi không có LỖI, 1 khi có LỖI, 2 khi không đọc được đầu vào.
Script không ghi file nào, không chạy lệnh git ghi.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DAT, LOI, CANH_BAO, CAN_XET, KHONG_KIEM = "ĐẠT", "LỖI", "CẢNH BÁO", "CẦN XÉT", "KHÔNG KIỂM ĐƯỢC"

LOAI_MA = r"(?:BR|FR|US|AC|EP|GLOSS|PERSONA|NFR|OI|BF|SCREEN|MR|RISK|D)"
RE_MA = re.compile(rf"(?<![\w-])({LOAI_MA})-(\d{{2,4}})\b")
RE_MA_TAM = re.compile(
    rf"\b{LOAI_MA}-(?:[A-Z]{{1,6}}-)?(?:X{{2,}}|NEW|MOI|TAM|TMP|\?{{1,}}|_{{2,}})\b"
    r"|\b[A-Z]{2,6}-(?:BR|FR|US|AC)-\d+\b"
)
RE_HASH = re.compile(r"\b[0-9a-f]{7,40}\b")
RE_TIEU_DE = re.compile(r"^(#{1,4})\s+(?:§\s*)?(\d{1,2}(?:\.\d{1,2})*)[.)]?\s+(.*)$")

TRUONG_FRONT_MATTER = [
    "epic", "brief_version", "date", "owner", "status",
    "effective_truth_pinned", "sprint_target", "prism_command", "import_scope",
]
NHAN_KICH_BAN = ["happy", "alt", "edge", "error"]
NHAN_LENS = ["industry-standard", "common", "niche"]


@dataclass
class KetQua:
    ma: str
    ten: str
    trang_thai: str
    chi_tiet: list[str] = field(default_factory=list)


@dataclass
class Brief:
    duong_dan: Path
    front_matter: dict
    than: str
    muc: dict  # "16" -> nội dung, "15.3" -> nội dung


# ---------------------------------------------------------------- đọc brief

def doc_front_matter(van_ban: str) -> tuple[dict, str]:
    if not van_ban.startswith("---"):
        return {}, van_ban
    phan = van_ban.split("\n")
    ket_thuc = next((i for i in range(1, len(phan)) if phan[i].strip() == "---"), None)
    if ket_thuc is None:
        return {}, van_ban
    khoi = "\n".join(phan[1:ket_thuc])
    than = "\n".join(phan[ket_thuc + 1:])
    try:
        import yaml  # type: ignore
        du_lieu = yaml.safe_load(khoi) or {}
        if isinstance(du_lieu, dict):
            return {str(k): ("" if v is None else str(v)) for k, v in du_lieu.items()}, than
    except Exception:
        pass
    du_lieu = {}
    for dong in khoi.splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", dong)
        if m:
            du_lieu[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return du_lieu, than


def tach_muc(than: str) -> dict:
    """Gom nội dung theo số mục. Mục cha chứa cả mục con."""
    muc: dict[str, list[str]] = {}
    dang_mo: list[str] = []
    trong_code = False
    for dong in than.splitlines():
        if dong.strip().startswith("```"):
            trong_code = not trong_code
        m = None if trong_code else RE_TIEU_DE.match(dong)
        if m:
            so = m.group(2)
            # đóng các mục không phải tổ tiên của mục mới
            dang_mo = [s for s in dang_mo if so.startswith(s + ".")]
            dang_mo.append(so)
            muc.setdefault(so, [])
        for s in dang_mo:
            muc[s].append(dong)
    return {k: "\n".join(v) for k, v in muc.items()}


def doc_brief(duong_dan: Path) -> Brief:
    van_ban = duong_dan.read_text(encoding="utf-8-sig")
    fm, than = doc_front_matter(van_ban)
    return Brief(duong_dan, fm, than, tach_muc(than))


# ---------------------------------------------------------------- đọc repo PRISM

class Repo:
    """Đọc docs của repo PRISM, tại commit nếu có, chỉ đọc."""

    def __init__(self, goc: Path, commit: str | None, thu_muc_docs: str = "docs"):
        self.goc, self.commit, self.docs = goc, commit, thu_muc_docs
        self.file: dict[str, str] = {}
        self._nap()

    def _git(self, *tham_so: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.goc), *tham_so],
            check=True, capture_output=True, text=True, encoding="utf-8", errors="replace",
        ).stdout

    def _nap(self) -> None:
        if self.commit:
            ds = self._git("ls-tree", "-r", "--name-only", self.commit, "--", self.docs).splitlines()
            for p in ds:
                if p.endswith(".md") and "/inbox/" not in p:
                    self.file[p] = self._git("show", f"{self.commit}:{p}")
        else:
            for p in (self.goc / self.docs).rglob("*.md"):
                rel = p.relative_to(self.goc).as_posix()
                if "/inbox/" not in rel:
                    self.file[rel] = p.read_text(encoding="utf-8", errors="replace")

    def ma_duoc_dinh_nghia(self) -> set[str]:
        mau = re.compile(
            rf"(?:ID:\s*|^#+\s*|^\*\*|^\|\s*)({LOAI_MA}-\d{{2,4}})\b", re.MULTILINE
        )
        return {m.group(1) for t in self.file.values() for m in mau.finditer(t)}

    def ma_xuat_hien(self) -> set[str]:
        return {f"{a}-{b}" for t in self.file.values() for a, b in RE_MA.findall(t)}

    def khoi_theo_ma(self):
        """Trả về các dòng (file, mã khối chứa dòng, US cha, dòng)."""
        mau_khoi = re.compile(rf"(?:ID:\s*|^#+\s*|^\*\*)({LOAI_MA}-\d{{2,4}})\b")
        mau_us = re.compile(r"<!--\s*US:\s*(US-\d{2,4})\s*-->")
        for duong_dan, noi_dung in self.file.items():
            khoi, us_cha = None, None
            for dong in noi_dung.splitlines():
                m_us = mau_us.search(dong)
                if m_us:
                    us_cha = m_us.group(1)
                m = mau_khoi.search(dong)
                if m:
                    khoi = m.group(1)
                yield duong_dan, khoi, us_cha, dong


# ---------------------------------------------------------------- các bước kiểm

def ma_trong(van_ban: str) -> list[str]:
    thay, ket = set(), []
    for a, b in RE_MA.findall(van_ban):
        ma = f"{a}-{b}"
        if ma not in thay:
            thay.add(ma)
            ket.append(ma)
    return ket


def k01_front_matter(b: Brief, giai_doan: str) -> KetQua:
    kq = KetQua("K01", "Front matter đủ trường, trạng thái và commit ghim", DAT)
    thieu = [t for t in TRUONG_FRONT_MATTER if not b.front_matter.get(t, "").strip()]
    if thieu:
        kq.trang_thai = LOI
        kq.chi_tiet.append("Thiếu trường: " + ", ".join(thieu))
    trang_thai = b.front_matter.get("status", "")
    ghim = b.front_matter.get("effective_truth_pinned", "")
    if giai_doan == "ban-giao":
        if "chốt" not in trang_thai.lower():
            kq.trang_thai = LOI
            kq.chi_tiet.append(f"status là '{trang_thai}', bàn giao cần 'Đã chốt'")
        if not RE_HASH.search(ghim):
            kq.trang_thai = LOI
            kq.chi_tiet.append("effective_truth_pinned chưa có commit hash")
    elif not RE_HASH.search(ghim):
        kq.chi_tiet.append("Chưa ghim commit (bình thường ở giai đoạn nháp)")
    lenh = b.front_matter.get("prism_command", "")
    if lenh and "import product" not in lenh:
        kq.trang_thai = LOI
        kq.chi_tiet.append(f"prism_command là '{lenh}', cần 'import product'")
    return kq


def k02_du_muc(b: Brief) -> KetQua:
    kq = KetQua("K02", "Đủ các mục 0–16 của mẫu brief", DAT)
    thieu = [str(i) for i in range(0, 17) if str(i) not in b.muc]
    if thieu:
        kq.trang_thai = LOI
        kq.chi_tiet.append("Không thấy mục: " + ", ".join(thieu)
                           + " (tiêu đề cần bắt đầu bằng số mục, ví dụ '## 16. Mã hiện có bị chạm')")
    return kq


def k03_ma_gia(b: Brief) -> KetQua:
    kq = KetQua("K03", "Không có mã tạm hoặc chữ giống mã (ví dụ BRD-BR-005)", DAT)
    for so_dong, dong in enumerate(b.than.splitlines(), 1):
        for m in RE_MA_TAM.finditer(dong):
            kq.trang_thai = LOI
            kq.chi_tiet.append(f"dòng {so_dong}: '{m.group(0)}'")
    return kq


def k04_ma_ton_tai(b: Brief, repo: Repo | None) -> KetQua:
    kq = KetQua("K04", "Mọi mã nhắc tới có trong effective truth (như check-ids)", DAT)
    if repo is None:
        return KetQua(kq.ma, kq.ten, KHONG_KIEM, ["Chạy lại với --repo (và --commit) để đối chiếu"])
    dinh_nghia = repo.ma_duoc_dinh_nghia()
    nguon = dinh_nghia or repo.ma_xuat_hien()
    if not dinh_nghia:
        kq.chi_tiet.append("Không nhận ra dòng định nghĩa mã trong repo; đối chiếu theo mọi chỗ mã xuất hiện")
    khong_thay = [m for m in ma_trong(b.than) if m not in nguon and not m.startswith(("RISK-", "D-"))]
    if khong_thay:
        kq.trang_thai = LOI
        kq.chi_tiet.append("Không thấy trong repo: " + ", ".join(khong_thay))
    return kq


def k05_kich_ban(b: Brief) -> KetQua:
    kq = KetQua("K05", "Kịch bản (§10): không 'chờ ...', không mã lỗi kỹ thuật, có nhãn", DAT)
    muc = b.muc.get("10")
    if muc is None:
        return KetQua(kq.ma, kq.ten, KHONG_KIEM, ["Không thấy mục 10"])
    cam = re.compile(r"chờ\s+(SA|Security|Legal|DPO|hệ thống|đội)|\bTBD\b|\[CHƯA CÓ\]", re.IGNORECASE)
    ky_thuat = re.compile(r"\bHTTP\b|status code|\bERR_[A-Z_]+|\berror[_ ]code\b|\bJSON\b|\{\s*\"")
    for so_dong, dong in enumerate(muc.splitlines(), 1):
        if cam.search(dong):
            kq.trang_thai = LOI
            kq.chi_tiet.append(f"§10 (dòng {so_dong} của mục): còn chỗ chờ hoặc chưa có: {dong.strip()[:90]}")
        # tên nút, câu chữ trong ngoặc kép hay in đậm ("Tải JSON") là chữ trên màn, không phải chi tiết kỹ thuật (kit 1.16)
        tran = re.sub(r"\"[^\"\n]*\"|“[^”\n]*”|\*\*[^*\n]+\*\*", "", dong)
        if ky_thuat.search(tran) or re.search(r"\{\s*\"", dong):
            kq.trang_thai = LOI
            kq.chi_tiet.append(f"§10 (dòng {so_dong} của mục): chi tiết kỹ thuật: {dong.strip()[:90]}")
    dem = {n: len(re.findall(rf"\b{n}\b", muc, re.IGNORECASE)) for n in NHAN_KICH_BAN}
    kq.chi_tiet.append("Đếm nhãn: " + ", ".join(f"{k} {v}" for k, v in dem.items()))
    if dem["happy"] == 0:
        kq.trang_thai = LOI
        kq.chi_tiet.append("Không có kịch bản Happy nào")
    return kq


def k06_industry_lens(b: Brief) -> KetQua:
    kq = KetQua("K06", "Industry Lens (§14): đếm nhãn khớp số đã khai", DAT)
    muc = b.muc.get("14")
    if muc is None:
        return KetQua(kq.ma, kq.ten, KHONG_KIEM, ["Không thấy mục 14"])
    dong_khai = [d for d in muc.splitlines()
                 if sum(bool(re.search(rf"\d+\s*\[?{n}\]?", d)) for n in NHAN_LENS) >= 2]
    phan_dem = "\n".join(d for d in muc.splitlines() if d not in dong_khai)
    dem = {n: len(re.findall(rf"\[{n}\]", phan_dem)) for n in NHAN_LENS}
    kq.chi_tiet.append("Đếm được: " + ", ".join(f"[{k}] {v}" for k, v in dem.items()))
    for d in dong_khai:
        for n in NHAN_LENS:
            m = re.search(rf"(\d+)\s*\[?{n}\]?", d)
            if m and int(m.group(1)) != dem[n]:
                kq.trang_thai = LOI
                kq.chi_tiet.append(f"Khai {m.group(1)} [{n}] nhưng đếm được {dem[n]}")
    if not dong_khai:
        kq.trang_thai = CAN_XET
        kq.chi_tiet.append("Không thấy dòng khai tổng số nhãn; Vision đối chiếu tay với 5 trường PROD-5")
    return kq


def k07_ngoai_pham_vi(b: Brief) -> KetQua:
    kq = KetQua("K07", "Ngoài phạm vi (§5) gắn [scheduled vN] hoặc [rejected]", DAT)
    muc = b.muc.get("5")
    if muc is None:
        return KetQua(kq.ma, kq.ten, KHONG_KIEM, ["Không thấy mục 5"])
    trong, so = False, 0
    for dong in muc.splitlines():
        if re.search(r"ngoài phạm vi|out of scope", dong, re.IGNORECASE):
            trong = True
            continue
        if trong and dong.startswith("#"):
            trong = False
        if trong and re.match(r"^\s*([-*]|\d+\.|\|)", dong) and not re.match(r"^\s*\|\s*-", dong):
            if re.search(r"^\s*\|\s*(#|mục|nội dung|việc)\s*\|", dong, re.IGNORECASE):
                continue
            so += 1
            if not re.search(r"\[(scheduled|rejected)", dong, re.IGNORECASE):
                kq.trang_thai = LOI
                kq.chi_tiet.append("Thiếu nhãn: " + dong.strip()[:90])
    if so == 0:
        kq.trang_thai = CAN_XET
        kq.chi_tiet.append("Không thấy danh sách ngoài phạm vi trong §5")
    return kq


def k08_kpi(b: Brief) -> KetQua:
    kq = KetQua("K08", "KPI (§3) đủ số nền, mục tiêu, mốc, người đo; thiếu thì có Open Risk", DAT)
    muc = b.muc.get("3")
    if muc is None:
        return KetQua(kq.ma, kq.ten, KHONG_KIEM, ["Không thấy mục 3"])
    thieu = []
    for dong in muc.splitlines():
        if not dong.strip().startswith("|") or re.match(r"^\s*\|\s*:?-", dong):
            continue
        o = [c.strip() for c in dong.strip().strip("|").split("|")]
        if any(c == "" or re.search(r"\bTBD\b|\[CHƯA CÓ\]|^\?$|chưa có", c, re.IGNORECASE) for c in o):
            thieu.append(o[0][:60])
    if thieu:
        co_risk = re.search(r"open risk|RISK-|rủi ro", b.muc.get("15", ""), re.IGNORECASE)
        kq.trang_thai = CANH_BAO if co_risk else LOI
        kq.chi_tiet.append("Dòng KPI còn ô trống hoặc TBD: " + "; ".join(thieu))
        if not co_risk:
            kq.chi_tiet.append("§15 không có Open Risk tương ứng (PROD-2)")
    return kq


def k09_must_cho_cau_hoi(b: Brief) -> KetQua:
    kq = KetQua("K09", "Story Must phụ thuộc câu hỏi chặn sprint ghi 'Chưa sẵn sàng' (PROD-1)", DAT)
    m15 = b.muc.get("15.3") or b.muc.get("15", "")
    chan = [d.strip()[:100] for d in m15.splitlines() if re.search(r"chặn sprint", d, re.IGNORECASE)
            and not re.search(r"không chặn", d, re.IGNORECASE)]
    if not chan:
        kq.chi_tiet.append("Không có câu hỏi chặn sprint")
        return kq
    kq.trang_thai = CAN_XET
    kq.chi_tiet.append(f"{len(chan)} câu hỏi chặn sprint: " + " || ".join(chan))
    must = [d.strip()[:100] for d in b.muc.get("5", "").splitlines()
            if re.search(r"\bMust\b", d) and "chưa sẵn sàng" not in d.lower()]
    if must:
        kq.chi_tiet.append("Dòng Must chưa ghi 'Chưa sẵn sàng', Vision xét từng dòng có phụ thuộc không: "
                           + " || ".join(must))
    return kq


def k10_ma_bi_cham(b: Brief, repo: Repo | None) -> KetQua:
    kq = KetQua("K10", "Mã hiện có bị chạm (§16) đủ, đối chiếu pack DRAFT (SEM-1, XS-1)", DAT)
    muc = b.muc.get("16")
    if muc is None:
        return KetQua(kq.ma, kq.ten, LOI, ["Không thấy mục 16"])
    ds = ma_trong(muc)
    kq.chi_tiet.append(f"§16 liệt kê {len(ds)} mã: " + ", ".join(ds))
    if repo is None:
        kq.trang_thai = KHONG_KIEM
        kq.chi_tiet.append("Chạy lại với --repo để tìm mã cùng hành vi bị sót và pack DRAFT trùng mã")
        return kq
    tap = set(ds)
    goi_y: dict[str, set[str]] = {}
    pack: dict[str, set[str]] = {}
    for duong_dan, khoi, us_cha, dong in repo.khoi_theo_ma():
        ma_dong = {f"{a}-{n}" for a, n in RE_MA.findall(dong)}
        cham = ma_dong & tap
        if "/changes/" in duong_dan and cham:
            pack.setdefault(duong_dan.split("/changes/")[1].split("/")[0], set()).update(cham)
            continue
        if "/changes/" in duong_dan:
            continue
        # khối khác đang dẫn tới mã bị chạm
        if cham and khoi and khoi not in tap:
            goi_y.setdefault(khoi, set()).update(cham)
        # AC cùng US cha với một AC bị chạm
        if khoi and khoi.startswith("AC-") and us_cha and khoi not in tap:
            if any(m.startswith("AC-") for m in tap) and us_cha in tap:
                goi_y.setdefault(khoi, set()).add(us_cha)
    if goi_y:
        kq.trang_thai = CAN_XET
        kq.chi_tiet.append("Khối đang dẫn tới mã bị chạm nhưng chưa có trong §16, xét từng khối có còn mô tả "
                           "hành vi cũ không: " + "; ".join(f"{k} (dẫn {', '.join(sorted(v))})"
                                                          for k, v in sorted(goi_y.items())))
    if pack:
        kq.trang_thai = CAN_XET
        kq.chi_tiet.append("Pack DRAFT khác đang chạm cùng mã (rủi ro XS-1), anh quyết đi tiếp hay hoãn: "
                           + "; ".join(f"{p}: {', '.join(sorted(v))}" for p, v in sorted(pack.items())))
    return kq


def k11_tu_dung(b: Brief) -> KetQua:
    kq = KetQua("K11", "File tự đứng được: không ảnh, không dẫn chiếu mơ hồ, không phương án đã loại", DAT)
    for so_dong, dong in enumerate(b.than.splitlines(), 1):
        if re.search(r"!\[[^\]]*\]\(", dong):
            kq.trang_thai = LOI
            kq.chi_tiet.append(f"dòng {so_dong}: nhúng ảnh, dùng mermaid")
        if re.search(r"như đã bàn|đã nói ở trên|như trên đã", dong, re.IGNORECASE):
            kq.trang_thai = LOI
            kq.chi_tiet.append(f"dòng {so_dong}: dẫn chiếu mơ hồ: {dong.strip()[:80]}")
        if re.search(r"phương án (đã )?loại|phản biện", dong, re.IGNORECASE):
            if kq.trang_thai == DAT:
                kq.trang_thai = CANH_BAO
            kq.chi_tiet.append(f"dòng {so_dong}: có vẻ đưa phần khám phá vào brief: {dong.strip()[:80]}")
    return kq


def k12_sprint_dich(b: Brief) -> KetQua:
    kq = KetQua("K12", "Sprint đích ghi một cách thống nhất (front matter và §15)", DAT)
    dich = b.front_matter.get("sprint_target", "")
    tim = lambda t: {s.lower().replace(" ", "").replace("-", "")
                     for s in re.findall(r"sprint[- ]?v?\d+", t, re.IGNORECASE)}
    dong_15 = [d for d in b.muc.get("15", "").splitlines()
               if re.search(r"đích|target|import vào", d, re.IGNORECASE) and "hoãn" not in d.lower()]
    o_fm, o_15 = tim(dich), tim("\n".join(dong_15))
    lech = o_15 - o_fm if o_fm else set()
    if lech:
        kq.trang_thai = CAN_XET
        kq.chi_tiet.append(f"Front matter: {sorted(o_fm)}; §15 nhắc thêm: {sorted(lech)}")
    return kq


RE_CHUA_SS = re.compile(r"chưa sẵn sàng", re.IGNORECASE)


def k13_cau_mo_tren_story(b: Brief) -> KetQua:
    """Kit 1.16: câu còn mở nêu mã story hay AC thì chính story đó phải mang dấu, không chỉ bảng câu hỏi."""
    kq = KetQua("K13", "Story có câu còn mở chặn sprint mang dấu 'Chưa sẵn sàng' ở chính story", DAT)
    m15 = b.muc.get("15.3") or b.muc.get("15", "")
    ngoai_15 = [d for k, v in b.muc.items() if k.isdigit() and k not in ("15", "16") for d in v.splitlines()]
    for d in m15.splitlines():
        if not re.search(r"chặn sprint", d, re.IGNORECASE) or re.search(r"không chặn|đã trả lời|đã đóng", d, re.IGNORECASE):
            continue
        for ma in [m for m in ma_trong(d) if m.startswith(("US-", "AC-", "FR-"))]:
            cham = [x for x in ngoai_15 if re.search(rf"\b{ma}\b", x)]
            if cham and not any(RE_CHUA_SS.search(x) for x in cham):
                kq.trang_thai = LOI
                kq.chi_tiet.append(f"{ma} có câu chặn sprint ở §15 mà dòng của nó chưa ghi 'Chưa sẵn sàng': {cham[0].strip()[:80]}")
    return kq


def k14_dau_vet_lab(b: Brief) -> KetQua:
    kq = KetQua("K14", "Không còn mã gói, số bản của Lab hay nguyên mẫu mà PRISM không tra được", DAT)
    re_lab = re.compile(r"\bPRD-[A-Z]\d*\b|\bC1\.\d+\b|\bB(?:6|7|10|11)\.\d+\b|\bMVP\s?\d+\b|\bLab\b")
    for so_dong, dong in enumerate(b.than.splitlines(), 1):
        if m := re_lab.search(dong):
            kq.trang_thai = CAN_XET
            kq.chi_tiet.append(f"dòng {so_dong}: '{m.group(0)}'")
    return kq


def k15_dan_chieu(b: Brief) -> KetQua:
    kq = KetQua("K15", "Dẫn chiếu §n trỏ tới mục có thật", DAT)
    for so_dong, dong in enumerate(b.than.splitlines(), 1):
        if RE_TIEU_DE.match(dong):
            continue
        for m in re.finditer(r"§\s*(\d{1,2}(?:\.\d{1,2})*)(?!\d|\.\d|\s*(?:của|trong|file))", dong):
            if m.group(1) not in b.muc and not re.search(rf"^\W*{re.escape(m.group(1))}\b", b.muc.get(m.group(1).split(".")[0], ""), re.M):
                kq.trang_thai = CAN_XET
                kq.chi_tiet.append(f"dòng {so_dong}: §{m.group(1)} không có trong brief")
    return kq


def k16_tu_cu(b: Brief, tu_cu: list[str]) -> KetQua:
    kq = KetQua("K16", "Không sót tên, mã cũ sau khi đổi (--tu-cu)", DAT)
    if not tu_cu:
        kq.chi_tiet.append("Chưa truyền --tu-cu; brief vừa đổi tên hay đổi mã thì chạy lại kèm danh sách chữ cũ")
    for tu in tu_cu:
        o = [str(i) for i, d in enumerate(b.than.splitlines(), 1) if tu.lower() in d.lower()]
        if o:
            kq.trang_thai = LOI
            kq.chi_tiet.append(f"còn '{tu}' ở dòng {', '.join(o[:10])}")
    return kq


def chay(b: Brief, repo: Repo | None, giai_doan: str, tu_cu: list[str] | None = None) -> list[KetQua]:
    return [
        k01_front_matter(b, giai_doan), k02_du_muc(b), k03_ma_gia(b), k04_ma_ton_tai(b, repo),
        k05_kich_ban(b), k06_industry_lens(b), k07_ngoai_pham_vi(b), k08_kpi(b),
        k09_must_cho_cau_hoi(b), k10_ma_bi_cham(b, repo), k11_tu_dung(b), k12_sprint_dich(b),
        k13_cau_mo_tren_story(b), k14_dau_vet_lab(b), k15_dan_chieu(b), k16_tu_cu(b, tu_cu or []),
    ]


def in_bang(b: Brief, ds: list[KetQua], repo: Repo | None) -> str:
    dem = {t: sum(k.trang_thai == t for k in ds) for t in (LOI, CAN_XET, CANH_BAO, KHONG_KIEM, DAT)}
    nguon = f"{repo.goc} @ {repo.commit or 'thư mục làm việc'}" if repo else "không đối chiếu repo"
    dong = [
        f"# Kết quả linter brief: {b.duong_dan.name}",
        "",
        f"Tổng: {dem[LOI]} lỗi, {dem[CAN_XET]} cần xét, {dem[CANH_BAO]} cảnh báo, "
        f"{dem[KHONG_KIEM]} không kiểm được, {dem[DAT]} đạt. Đối chiếu: {nguon}.",
        "",
        "| Mã | Kiểm | Kết quả | Chi tiết |",
        "|---|---|---|---|",
    ]
    for k in ds:
        ct = "<br>".join(c.replace("|", "\\|") for c in k.chi_tiet) or ""
        dong.append(f"| {k.ma} | {k.ten} | {k.trang_thai} | {ct} |")
    return "\n".join(dong)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Linter Solution brief trước khi import vào PRISM")
    p.add_argument("brief", type=Path)
    p.add_argument("--repo", type=Path, help="Thư mục repo PRISM để đối chiếu effective truth")
    p.add_argument("--commit", help="Commit đã ghim; bỏ trống thì đọc thư mục làm việc")
    p.add_argument("--docs", default="docs", help="Thư mục tài liệu trong repo (mặc định: docs)")
    p.add_argument("--giai-doan", choices=["nhap", "ban-giao"], default="nhap")
    p.add_argument("--json", action="store_true")
    p.add_argument("--tu-cu", default="", help="tên, mã cũ đã đổi, phân tách bằng dấu phẩy")
    a = p.parse_args(argv)
    try:
        b = doc_brief(a.brief)
        repo = Repo(a.repo, a.commit, a.docs) if a.repo else None
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"Không đọc được đầu vào: {e}", file=sys.stderr)
        return 2
    ds = chay(b, repo, a.giai_doan, [x.strip() for x in a.tu_cu.split(",") if x.strip()])
    if a.json:
        print(json.dumps([asdict(k) for k in ds], ensure_ascii=False, indent=2))
    else:
        print(in_bang(b, ds, repo))
    return 1 if any(k.trang_thai == LOI for k in ds) else 0


if __name__ == "__main__":
    sys.exit(main())
