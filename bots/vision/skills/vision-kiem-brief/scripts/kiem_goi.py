#!/usr/bin/env python3
"""Kiểm gói đặc tả trước khi gửi Happy Hogan chấm (retro 07/12/2026, topic 2).

Bắt bằng máy năm loại lỗi làm 11/12 gói ở Lab trượt vòng chấm 1, thay ô tự kiểm tay
"Mỗi Must có Happy và Error". Đọc được gói Lab (mục B6, B7, B10, B11, C1) và brief
công ty (mục §6, §7, §10, §11): tìm mục theo số, không theo tên.

    G1  Mỗi "Quy tắc n" có dòng "Kịch bản:" trỏ tới kịch bản có thật ở mục 10
    G2  Mỗi câu chữ ở mục 11 trỏ tới kịch bản có thật
    G3  Cột Hành động của mục 10 chỉ một hành động (không "rồi", không hai lần "bấm")
    G4  Mỗi gói khác được dẫn (PRD-X ...) có mặt ở mục phụ thuộc (7), mục đối chiếu (C1)
        hoặc dòng "Ràng buộc kế thừa" của mục 6
    G5  Mỗi [GIẢ ĐỊNH] hay "em suy luận" có dẫn tới dòng C1 (dạng C1.n)
    G6  Mỗi nhóm kịch bản (10.x) có ít nhất một Happy và một Error
    G7  Không có chuỗi "Ngoài phạm vi nguyên mẫu" (dùng "Chưa làm ở lát này" kèm lý do)
    G8  Mỗi kịch bản một điều kiện (cột Điều kiện không nối bằng "hoặc", "hay là")  [kit 1.16]
    G9  Mã kịch bản 10.x.y dẫn ở mọi mục khác đều có thật  [kit 1.16]
    G10 Không sót tên, mã cũ truyền qua --tu-cu  [kit 1.16]

Cách chạy:
    python kiem_goi.py <gói.md> [--goi PRD-G] [--tu-cu "tên cũ,mã cũ"] [--json]

Mã thoát: 0 khi không có LỖI, 1 khi có LỖI, 2 khi không đọc được đầu vào. Script chỉ đọc.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DAT, LOI, CANH_BAO = "ĐẠT", "LỖI", "CẢNH BÁO"

RE_TIEU_DE = re.compile(r"^#{2,4}\s+(?:§\s*)?([A-C]?\d{1,2})[.)]?\s+(.*)$")
RE_QUY_TAC = re.compile(r"^\*\*Quy tắc\s+([0-9]+[a-z]?)\b")
RE_MA_KB = re.compile(r"(?:B)?(10(?:\.\d+){1,3})")
RE_DAI_KB = re.compile(r"(?:B)?10\.(\d+)\.(\d+)\s*[–-]\s*(?:B)?(?:10\.)?(?:(\d+)\.)?(\d+)\b")
RE_GOI_KHAC = re.compile(r"\bPRD-([A-Z][0-9A-Z]*)\b")
RE_C1 = re.compile(r"\bC1(?:\.\d+)?\b")
RE_GIA_DINH = re.compile(r"\[GIẢ ĐỊNH\]|em suy luận", re.IGNORECASE)
CHUOI_CAM = ["Ngoài phạm vi nguyên mẫu"]


@dataclass
class KetQua:
    ma: str
    ten: str
    trang_thai: str = DAT
    chi_tiet: list[str] = field(default_factory=list)

    def loi(self, dong: str, muc: str = LOI) -> None:
        if self.trang_thai != LOI:
            self.trang_thai = muc
        self.chi_tiet.append(dong)


def tach_muc(dong: list[str]) -> dict[str, tuple[int, int]]:
    """Số mục (B10, 10, C1...) → (dòng đầu, dòng cuối) theo chỉ số 0."""
    dau: list[tuple[str, int, int]] = []
    for i, d in enumerate(dong):
        m = RE_TIEU_DE.match(d)
        if m:
            dau.append((m.group(1).upper(), i, d.count("#", 0, d.index(" "))))
    muc: dict[str, tuple[int, int]] = {}
    for k, (ten, i, cap) in enumerate(dau):
        het = len(dong)
        for ten2, j, cap2 in dau[k + 1:]:
            if cap2 <= cap:
                het = j
                break
        so = ten[1:] if ten[0] in "AB" and ten[1:].isdigit() else ten
        muc.setdefault(so, (i, het))
    return muc


def doan(dong: list[str], muc: dict, so: str) -> list[tuple[int, str]]:
    if so not in muc:
        return []
    a, b = muc[so]
    return [(i + 1, dong[i]) for i in range(a + 1, b)]


def o_bang(d: str) -> list[str]:
    return [o.strip() for o in d.strip().strip("|").split("|")]


def ma_kich_ban_co(dong_10: list[tuple[int, str]]) -> dict[str, tuple[int, str, list[str]]]:
    """Mã kịch bản → (dòng, nhãn, các ô) cho mọi dòng bảng ở mục 10 có cột # dạng 10.x.y."""
    kb = {}
    for so, d in dong_10:
        if not d.lstrip().startswith("|"):
            continue
        o = o_bang(d)
        if o and re.fullmatch(r"10(?:\.\d+){1,3}", o[0]):
            kb[o[0]] = (so, o[1] if len(o) > 1 else "", o)
    return kb


def ma_duoc_dan(chuoi: str) -> set[str]:
    """Các mã kịch bản 10.x.y được dẫn trong một chuỗi, mở cả dải 10.1.2–10.1.5."""
    ra = set(RE_MA_KB.findall(chuoi))
    for m in RE_DAI_KB.finditer(chuoi):
        nhom, dau, nhom2, cuoi = int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4))
        if nhom2 is None or int(nhom2) == nhom:
            ra |= {f"10.{nhom}.{n}" for n in range(dau, cuoi + 1)}
    return ra


def thieu(ma: set[str], kb: dict) -> list[str]:
    """Mã không có trong bảng; mã nhóm (10.4) hợp lệ khi có kịch bản 10.4.x."""
    ra = []
    for m in sorted(ma):
        if m in kb or any(k.startswith(m + ".") for k in kb):
            continue
        ra.append(m)
    return ra


def kiem(van_ban: str, goi: str = "", tu_cu: list[str] | None = None) -> list[KetQua]:
    dong = van_ban.splitlines()
    muc = tach_muc(dong)
    d10, d11 = doan(dong, muc, "10"), doan(dong, muc, "11")
    kb = ma_kich_ban_co(d10)
    ds: list[KetQua] = []

    g1 = KetQua("G1", "Mỗi Quy tắc có kịch bản có thật")
    if not d10:
        g1.loi("Không thấy mục 10 (kịch bản nghiệm thu)")
    quy_tac: list[tuple[int, str, list[str]]] = []
    for i, d in enumerate(dong):
        m = RE_QUY_TAC.match(d.strip())
        if m:
            quy_tac.append((i, m.group(1), []))
        elif quy_tac and (d.startswith("**Quy tắc") or RE_TIEU_DE.match(d)):
            quy_tac.append((i, "", []))
        elif quy_tac and quy_tac[-1][1]:
            quy_tac[-1][2].append(d)
    for i, ten, than in quy_tac:
        if not ten:
            continue
        dong_kb = [d for d in than if "Kịch bản" in d]
        if not dong_kb:
            g1.loi(f"Dòng {i + 1}: Quy tắc {ten} không có dòng \"Kịch bản:\"")
            continue
        ma = set()
        for d in dong_kb:
            ma |= ma_duoc_dan(d.split("Kịch bản", 1)[1])
        if not ma:
            g1.loi(f"Dòng {i + 1}: Quy tắc {ten} có dòng Kịch bản nhưng không dẫn mã 10.x.y nào")
        for m in thieu(ma, kb):
            g1.loi(f"Dòng {i + 1}: Quy tắc {ten} dẫn kịch bản {m} không có ở mục 10")
    ds.append(g1)

    g2 = KetQua("G2", "Mỗi câu chữ ở mục 11 trỏ kịch bản có thật")
    for so, d in d11:
        o = o_bang(d) if d.lstrip().startswith("|") else []
        if not o or not re.fullmatch(r"11\.\d+[a-z]?", o[0]):
            continue
        ma = ma_duoc_dan(o[-1])
        if not ma:
            g2.loi(f"Dòng {so}: câu {o[0]} chưa có kịch bản nào dùng", CANH_BAO)
        for m in thieu(ma, kb):
            g2.loi(f"Dòng {so}: câu {o[0]} dẫn kịch bản {m} không có ở mục 10")
    ds.append(g2)

    g3 = KetQua("G3", "Mỗi kịch bản một hành động")
    for ma, (so, _, o) in kb.items():
        hd = o[3] if len(o) > 3 else ""
        if re.search(r"\brồi\b", hd) or len(re.findall(r"\bbấm\b", hd, re.IGNORECASE)) >= 2:
            g3.loi(f"Dòng {so}: kịch bản {ma} gộp nhiều hành động: \"{hd[:80]}\"")
    ds.append(g3)

    g4 = KetQua("G4", "Gói khác được dẫn có khai ở mục 7, C1 hoặc ràng buộc kế thừa")
    vung = " ".join(d for _, d in doan(dong, muc, "7") + doan(dong, muc, "C1"))
    vung += " ".join(d for _, d in doan(dong, muc, "6") if "kế thừa" in d.lower())
    duoc_khai = set(RE_GOI_KHAC.findall(vung))
    tu_goi = goi.removeprefix("PRD-") if goi else ""
    da_bao = set()
    het_fm = 0
    if dong and dong[0].strip() == "---":
        het_fm = next((i for i in range(1, len(dong)) if dong[i].strip() == "---"), 0)
    for i, d in enumerate(dong):
        if i <= het_fm:
            continue
        d = re.sub(r"\[scheduled PRD-[^\]]*\]", "", d)
        for g in RE_GOI_KHAC.findall(d):
            if g == tu_goi or g in duoc_khai or g in da_bao:
                continue
            da_bao.add(g)
            g4.loi(f"Dòng {i + 1}: dẫn PRD-{g} nhưng mục 7, C1 và ràng buộc kế thừa không khai ảnh hưởng chéo với PRD-{g}")
    ds.append(g4)

    g5 = KetQua("G5", "Giả định và suy luận có dòng C1")
    vung_b = [(so, d) for k in map(str, range(5, 17)) for so, d in doan(dong, muc, k)]
    for i1, d in sorted(set(vung_b)):
        i = i1 - 1
        if RE_GIA_DINH.search(d) and not RE_C1.search(d) and not d.lstrip().startswith("#"):
            g5.loi(f"Dòng {i + 1}: có giả định/suy luận nhưng không dẫn C1.n: \"{d.strip()[:80]}\"", CANH_BAO)
    ds.append(g5)

    g6 = KetQua("G6", "Mỗi nhóm kịch bản có Happy và Error")
    nhom: dict[str, set[str]] = {}
    for ma, (_, nhan, _) in kb.items():
        nhom.setdefault(".".join(ma.split(".")[:2]), set()).add(nhan.strip().lower())
    so_kb = {n: sum(1 for m in kb if m.startswith(n + ".")) for n in nhom}
    for n, nhan in sorted(nhom.items()):
        chi_loi = nhan <= {"error", "edge"}          # nhóm dành riêng cho ca lỗi thì không cần Happy
        if "happy" not in nhan and not chi_loi:
            g6.loi(f"Nhóm {n}: chưa có kịch bản Happy", CANH_BAO)
        if "error" not in nhan and so_kb[n] >= 3:
            g6.loi(f"Nhóm {n}: {so_kb[n]} kịch bản mà chưa có Error (hết phiên, lỗi hệ thống ngoài, sai quyền?)", CANH_BAO)
    ds.append(g6)

    g7 = KetQua("G7", "Không có chuỗi cấm ở gói và hợp đồng dựng")
    for i, d in enumerate(dong):
        for c in CHUOI_CAM:
            if c.lower() in d.lower():
                g7.loi(f"Dòng {i + 1}: có \"{c}\"; ghi \"Chưa làm ở lát này\" kèm lý do")
    ds.append(g7)

    g8 = KetQua("G8", "Mỗi kịch bản một điều kiện")
    for ma, (so, _, o) in kb.items():
        dk = re.sub(r"\"[^\"]*\"|“[^”]*”", "", o[2]) if len(o) > 3 else ""
        if re.search(r"\b(?:hoặc|hay là)\b", dk, re.IGNORECASE):
            g8.loi(f"Dòng {so}: kịch bản {ma} gộp nhiều điều kiện, tách thành từng dòng: \"{dk[:80]}\"", CANH_BAO)
    ds.append(g8)

    g9 = KetQua("G9", "Mã kịch bản dẫn ở mục khác có thật")
    trong_10 = {so for so, _ in d10} | {so for so, _ in d11}
    if kb:
        for i, d in enumerate(dong):
            if i <= het_fm or i + 1 in trong_10 or "Kịch bản" in d or RE_TIEU_DE.match(d):
                continue                                       # mục 11 và dòng Kịch bản: của Quy tắc đã xét ở G1, G2
            ma = {m for m in ma_duoc_dan(d) if m.count(".") >= 2}
            for m in thieu(ma, kb):
                g9.loi(f"Dòng {i + 1}: dẫn kịch bản {m} không có ở mục 10")
    ds.append(g9)

    g10 = KetQua("G10", "Không sót tên, mã cũ")
    for tu in tu_cu or []:
        o = [str(i) for i, d in enumerate(dong, 1) if tu.lower() in d.lower()]
        if o:
            g10.loi(f"còn \"{tu}\" ở dòng {', '.join(o[:10])}")
    ds.append(g10)
    return ds


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Kiểm gói đặc tả trước khi gửi chấm")
    ap.add_argument("goi_md", type=Path)
    ap.add_argument("--goi", default="", help="mã gói đang kiểm, ví dụ PRD-G, để không tự báo chính nó ở G4")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--tu-cu", default="", help="tên, mã cũ đã đổi, phân tách bằng dấu phẩy")
    a = ap.parse_args(argv)
    try:
        van_ban = a.goi_md.read_text(encoding="utf-8")
    except OSError as e:
        print(f"Không đọc được {a.goi_md}: {e}")
        return 2
    goi = a.goi
    if not goi:
        m = re.search(r"\(PRD-([A-Z][0-9A-Z]*)", van_ban[:3000])
        goi = f"PRD-{m.group(1)}" if m else ""
    ds = kiem(van_ban, goi, [x.strip() for x in a.tu_cu.split(",") if x.strip()])
    if a.json:
        print(json.dumps([asdict(k) for k in ds], ensure_ascii=False, indent=2))
    else:
        print(f"Kiểm gói {a.goi_md.name}" + (f" ({goi})" if goi else "") + "\n")
        for k in ds:
            print(f"{k.ma} {k.trang_thai:9} {k.ten}")
            for c in k.chi_tiet[:15]:
                print(f"      - {c}")
            if len(k.chi_tiet) > 15:
                print(f"      ... còn {len(k.chi_tiet) - 15} dòng")
        so_loi = sum(k.trang_thai == LOI for k in ds)
        print(f"\n{so_loi} mục LỖI. LỖI thì sửa trước khi gửi Happy Hogan; CẢNH BÁO thì xét, ghi lý do nếu giữ.")
    return 1 if any(k.trang_thai == LOI for k in ds) else 0


if __name__ == "__main__":
    sys.exit(main())
