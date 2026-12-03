#!/usr/bin/env python3
"""Soát một story Jira (đã chép về markdown theo khung trong SKILL.md) theo Checklist DoR bản 0 và khung story v0.2.

    python kiem_story.py <story.md> [--ho-so <hồ sơ.yaml>] [--ma-hop-le <file mã>]

Kết quả mỗi dòng: ĐẠT, LỖI, CẢNH BÁO, BOT XÉT (script không tự kiểm được, bot đọc và xét).
Thoát mã 1 nếu có LỖI. Script chỉ đọc file, không gọi Jira.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DAT, LOI, CANH_BAO, BOT_XET = "ĐẠT", "LỖI", "CẢNH BÁO", "BOT XÉT"

MUC_DESCRIPTION = [
    "Nguồn PRISM", "Câu US", "Sơ đồ nghiệp vụ", "Nguyên tắc chính", "Các tình huống",
    "Câu chữ hiển thị", "Kèm sửa US cũ", "Không làm trong ticket này", "Còn chờ xác nhận", "Tài liệu",
]
MUC_BAT_BUOC = {"Nguồn PRISM", "Câu US", "Nguyên tắc chính", "Các tình huống", "Câu chữ hiển thị"}
MAU_TITLE = [
    r"^US-\d+: .+",
    r"^\[US-\d+(?: \+ US-\d+)+\] .+",
    r"^US-\d+ \(\+ Enhance\): .+",
    r"^\[S\d+-Enhance\] US-\d+: .+",
]
QUY_DOI_PRIORITY = {"must": "High", "should": "Medium", "could": "Low"}
CHUA_CHOT = re.compile(r"\bTBD\b|\[CHƯA CÓ\]|\bchờ\s+(?:SA|PO|xác nhận|Security|Legal)", re.I)
MA = re.compile(r"\b(?:US|AC|BR|FR|NFR)-\d+\b")
TRUONG_TOI_DA = 32000


@dataclass
class KetQua:
    ma: str
    ten: str
    trang_thai: str
    chi_tiet: list[str] = field(default_factory=list)


@dataclass
class Story:
    meta: dict
    description: dict[str, str]
    thu_tu_muc: list[str]
    ac: dict[str, dict[str, str]]
    tho_description: str
    tho_ac: str


def doc_yaml_chuoi(s: str) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError:
        sys.exit("Thiếu pyyaml: chạy 'python -m pip install pyyaml' rồi thử lại.")
    return yaml.safe_load(s) or {}


def doc_story(p: Path) -> Story:
    van_ban = p.read_text(encoding="utf-8")
    meta: dict = {}
    if van_ban.startswith("---"):
        _, fm, van_ban = van_ban.split("---", 2)
        meta = doc_yaml_chuoi(fm)
    phan_desc, _, phan_ac = van_ban.partition("## Acceptance criteria")
    description: dict[str, str] = {}
    thu_tu: list[str] = []
    for khoi in re.split(r"^### ", phan_desc, flags=re.M)[1:]:
        ten, _, noi_dung = khoi.partition("\n")
        ten = ten.strip()
        thu_tu.append(ten)
        description[ten] = noi_dung.strip()
    ac: dict[str, dict[str, str]] = {}
    for khoi in re.split(r"^#### ", phan_ac, flags=re.M)[1:]:
        ten, _, noi_dung = khoi.partition("\n")
        noi_dung = re.split(r"^### ", noi_dung, flags=re.M)[0]
        truong = {}
        for m in re.finditer(r"^\s*-\s*(Tình huống|Khi|Kết quả|Ghi chú)\s*:\s*(.*)$", noi_dung, re.M):
            truong[m.group(1)] = m.group(2).strip()
        ac[ten.strip()] = truong
    return Story(meta, description, thu_tu, ac, phan_desc, phan_ac)


def co_noi_dung(s: str) -> bool:
    s = re.sub(r"<!--.*?-->", "", s or "", flags=re.S).strip()
    return bool(s) and s.lower() not in {"-", "—", "không", "không có", "n/a"}


def kiem(st: Story, ma_hop_le: set[str] | None, mau_title: list[str]) -> list[KetQua]:
    kq: list[KetQua] = []

    # D1: mọi AC có kết quả kiểm được
    d1 = KetQua("D1", "Mọi AC có kết quả kiểm được", DAT)
    if not st.ac:
        d1.trang_thai, d1.chi_tiet = LOI, ["không thấy AC nào (khối '#### AC-...')"]
    for ten, t in st.ac.items():
        if not co_noi_dung(t.get("Kết quả", "")):
            d1.trang_thai = LOI
            d1.chi_tiet.append(f"{ten}: thiếu 'Kết quả'")
        elif CHUA_CHOT.search(" ".join(t.values())):
            d1.trang_thai = LOI
            d1.chi_tiet.append(f"{ten}: còn điểm chưa chốt ({CHUA_CHOT.search(' '.join(t.values())).group(0)})")
    kq.append(d1)

    kq.append(KetQua("D2", "Cách tính trạng thái, trường suy ra có phạm vi tính", BOT_XET,
                     ["đọc Nguyên tắc chính và AC theo cột 'Cách xét' của checklist"]))

    d3 = KetQua("D3", "Phạm vi ticket rõ, phần chờ bên khác đã tách", DAT)
    if not co_noi_dung(st.description.get("Không làm trong ticket này", "")):
        d3.trang_thai = CANH_BAO
        d3.chi_tiet.append("mục 'Không làm trong ticket này' trống")
    if co_noi_dung(st.description.get("Còn chờ xác nhận", "")):
        d3.trang_thai = BOT_XET
        d3.chi_tiet.append("mục 'Còn chờ xác nhận' có nội dung: AC nào phụ thuộc điểm này thì đề xuất tách ticket")
    kq.append(d3)

    links = st.meta.get("issue_links") or []
    d4 = KetQua("D4", "Có issue link tới story cũ và ticket theo dõi US", DAT if links else LOI,
                [] if links else ["issue_links trống"])
    if links and co_noi_dung(st.description.get("Kèm sửa US cũ", "")):
        cu = {m for m in MA.findall(st.description["Kèm sửa US cũ"]) if m.startswith("US-")}
        if cu:
            d4.trang_thai = BOT_XET
            d4.chi_tiet.append(f"sửa {', '.join(sorted(cu))}: kiểm mỗi US cũ có link tới story cũ")
    kq.append(d4)

    kq.append(KetQua("D5", "AC khớp quyết định mới nhất của SA và PO", BOT_XET,
                     ["tra sổ Quyết định theo Chủ đề của Epic, các dòng sau lần sửa story cuối"]))

    d6 = KetQua("D6", "Câu chữ hiển thị đủ, có ca hết phiên và lỗi mạng", DAT)
    cau_chu = st.description.get("Câu chữ hiển thị", "")
    if not co_noi_dung(cau_chu):
        d6.trang_thai, d6.chi_tiet = LOI, ["mục 'Câu chữ hiển thị' trống"]
    else:
        toan_bo = cau_chu + " " + st.description.get("Các tình huống", "") + " " + st.tho_ac
        for ten, mau in (("hết phiên", r"hết\s+phiên|phiên\s+hết\s+hạn|session"), ("lỗi mạng", r"mạng|network|kết\s+nối")):
            if not re.search(mau, toan_bo, re.I):
                d6.trang_thai = CANH_BAO
                d6.chi_tiet.append(f"không nhắc ca {ten}: xét có cần không")
    kq.append(d6)

    title = str(st.meta.get("title", "")).strip()
    s1 = KetQua("S1", "Title đúng quy tắc", DAT if any(re.match(m, title) for m in mau_title) else LOI,
                [] if any(re.match(m, title) for m in mau_title) else [f"title: {title or '(trống)'}"])
    kq.append(s1)

    s2 = KetQua("S2", "Description đủ mục, đúng thứ tự", DAT)
    thieu = [m for m in MUC_BAT_BUOC if not co_noi_dung(st.description.get(m, ""))]
    if thieu:
        s2.trang_thai = LOI
        s2.chi_tiet.append("thiếu hoặc trống: " + ", ".join(m for m in MUC_DESCRIPTION if m in thieu))
    co_mat = [m for m in st.thu_tu_muc if m in MUC_DESCRIPTION]
    if co_mat != sorted(co_mat, key=MUC_DESCRIPTION.index):
        s2.trang_thai = s2.trang_thai if s2.trang_thai == LOI else CANH_BAO
        s2.chi_tiet.append("thứ tự mục khác khung v0.2")
    la = [m for m in st.thu_tu_muc if m not in MUC_DESCRIPTION]
    if la:
        s2.trang_thai = s2.trang_thai if s2.trang_thai == LOI else CANH_BAO
        s2.chi_tiet.append("mục ngoài khung: " + ", ".join(la))
    kq.append(s2)

    s3 = KetQua("S3", "Mỗi tình huống dẫn tới AC", DAT)
    for dong in st.description.get("Các tình huống", "").splitlines():
        dong = dong.strip()
        if dong.startswith(("-", "*", "|")) and not re.search(r"\bAC-\d+\b", dong) and not re.match(r"^\|[\s:-]+\|", dong):
            if dong.startswith("|") and re.search(r"tình huống", dong, re.I):
                continue  # dòng tiêu đề bảng
            s3.trang_thai = CANH_BAO
            s3.chi_tiet.append(f"không dẫn AC: {dong[:80]}")
    kq.append(s3)

    s4 = KetQua("S4", "Không có mã tự đặt", BOT_XET if ma_hop_le is None else DAT)
    tat_ca_ma = set(MA.findall(st.tho_description + " " + st.tho_ac + " " + title))
    if ma_hop_le is None:
        s4.chi_tiet.append("không có --ma-hop-le: đối chiếu tay với bản đang hiệu lực")
    else:
        la_ma = sorted(tat_ca_ma - ma_hop_le)
        if la_ma:
            s4.trang_thai = LOI
            s4.chi_tiet.append("mã không có ở bản hiệu lực: " + ", ".join(la_ma))
    kq.append(s4)

    moscow = str(st.meta.get("moscow", "")).strip().lower()
    s5 = KetQua("S5", "Priority khớp quy đổi MoSCoW", BOT_XET if not moscow else DAT)
    if moscow:
        mong = QUY_DOI_PRIORITY.get(moscow)
        if mong and str(st.meta.get("priority", "")).strip() != mong:
            s5.trang_thai = LOI
            s5.chi_tiet.append(f"{moscow.title()} → {mong}, story đang {st.meta.get('priority') or '(trống)'}")
    else:
        s5.chi_tiet.append("không có moscow trong front matter")
    kq.append(s5)

    s6 = KetQua("S6", "Số AC và độ dài trường", DAT)
    if len(st.ac) > 15:
        s6.trang_thai = CANH_BAO
        s6.chi_tiet.append(f"{len(st.ac)} AC: cân nhắc tách story")
    for ten, noi in (("Description", st.tho_description), ("AC", st.tho_ac)):
        if len(noi) > TRUONG_TOI_DA:
            s6.trang_thai = CANH_BAO
            s6.chi_tiet.append(f"{ten} {len(noi)} ký tự > {TRUONG_TOI_DA}: đề xuất tách")
    kq.append(s6)
    return kq


def doc_ma(p: Path | None) -> set[str] | None:
    if not p:
        return None
    return set(MA.findall(p.read_text(encoding="utf-8")))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("story", type=Path)
    p.add_argument("--ho-so", type=Path)
    p.add_argument("--ma-hop-le", type=Path)
    a = p.parse_args(argv)

    mau_title = MAU_TITLE
    if a.ho_so:
        hs = doc_yaml_chuoi(a.ho_so.read_text(encoding="utf-8"))
        mau_title = ((hs.get("jira") or {}).get("mau_title") or MAU_TITLE)
    kq = kiem(doc_story(a.story), doc_ma(a.ma_hop_le), mau_title)
    print("| Dòng | Kiểm | Kết quả | Chi tiết |\n|---|---|---|---|")
    for k in kq:
        print(f"| {k.ma} | {k.ten} | {k.trang_thai} | {'; '.join(k.chi_tiet)} |")
    so_loi = sum(k.trang_thai == LOI for k in kq)
    print(f"\n{so_loi} lỗi, {sum(k.trang_thai == CANH_BAO for k in kq)} cảnh báo, "
          f"{sum(k.trang_thai == BOT_XET for k in kq)} dòng bot xét.")
    return 1 if so_loi else 0


if __name__ == "__main__":
    sys.exit(main())
