#!/usr/bin/env python3
"""Đọc việc và phiếu: dùng chung cho kiem_treo.py, don_rac.py, orca_gui.py (kit 1.16). Chỉ đọc file, không có lệnh.

Vì sao tách ra: kiem_treo.py và don_rac.py mỗi nơi tự nhận "việc đã đóng" bằng đúng chữ "đóng lúc" gõ tay, trong khi
Jarvis hay ghi "Đóng việc", "XONG" hay chỉ đánh dấu đủ mục Xong khi. Kết quả là báo treo hàng chục việc đã đóng
(retro 24/12/2026). Nay một chỗ quyết định.
"""

from __future__ import annotations

import re
from pathlib import Path

RE_FM = re.compile(r"\A---\s*\n(.*?)\n---", re.S)
RE_DONG = re.compile(r"^([a-z_]+)\s*:\s*(.*?)\s*$", re.M)
RE_PHIEU = re.compile(r"^(\d{2,3})-([a-z0-9-]+?)-den-([a-z0-9-]+)\.md$")
RE_XONG_KHI = re.compile(r"^##\s+Xong khi\s*$(.*?)(?=^##\s|\Z)", re.M | re.S)
RE_MUC = re.compile(r"^\s*-\s*\[( |x|X)\]\s*(.+)$", re.M)
RE_GIAI_DOAN = re.compile(r"^\|\s*Giai đoạn\s*\|\s*([a-z-]+)\s*\|", re.M)
# "đóng lúc <giờ thật>": mẫu còn chỗ trống `<giờ>` hay "chưa đóng lúc nào" không phải dấu đóng
RE_DONG_LUC = re.compile(r"(?<!chưa )đóng lúc\s*:?\s*(?!<)(?=\S)", re.I)
# dòng mở đầu bằng dấu đóng, có thể sau #, -, *, > hay **; "XONG" phải viết hoa để không nhầm "## Xong khi"
RE_DAU_DONG = re.compile(r"^[\s#>*|-]*(?:(?:Đã đóng|ĐÃ ĐÓNG|Đóng|ĐÓNG) (?:việc|VIỆC|item|ITEM)\b|ĐÃ ĐÓNG\b|XONG\b)(?P<sau>.*)$", re.M)
RE_CHUA_DONG = re.compile(r"chưa|khi nào|\bkhi\b|sau khi|<[^>]+>", re.I)


def doc(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def front_matter_chu(noi: str) -> dict:
    m = RE_FM.match(noi)
    if not m:
        return {}
    return {k: v.strip().strip("'\"").split(" #")[0].strip().strip("'\"") if not v.startswith("#") else ""
            for k, v in RE_DONG.findall(m.group(1))}


def front_matter(p: Path) -> dict:
    return front_matter_chu(doc(p)[:4000])


def so(x: str) -> str:
    x = str(x or "").strip()
    return str(int(x)) if x.isdigit() else x


def ke_hoach_dong(noi: str) -> str:
    """Lý do coi KE-HOACH.md là đã đóng; rỗng khi việc còn mở."""
    if RE_DONG_LUC.search(noi):
        return "KE-HOACH có dòng đóng lúc"
    for m in RE_DAU_DONG.finditer(noi):
        if not RE_CHUA_DONG.search(m.group("sau")[:60]):
            return f"KE-HOACH ghi \"{m.group(0).strip()[:60]}\""
    k = RE_XONG_KHI.search(noi)
    muc = RE_MUC.findall(k.group(1)) if k else []
    if muc and all(d != " " for d, _ in muc):
        return "mọi mục Xong khi đã đánh dấu [x]"
    return ""


def dau_dong(tm: Path) -> str:
    """Lý do coi thư mục việc là đã đóng: TRANG-THAI ở ket-thuc, KE-HOACH đã đóng, hay có phiếu ket-thuc."""
    m = RE_GIAI_DOAN.search(doc(tm / "TRANG-THAI.md"))
    if m and m.group(1) == "ket-thuc":
        return "TRANG-THAI ở giai đoạn ket-thuc"
    ly_do = ke_hoach_dong(doc(tm / "KE-HOACH.md"))
    if ly_do:
        return ly_do
    for p in sorted(tm.glob("[0-9]*-*.md")):
        if RE_PHIEU.match(p.name) and front_matter(p).get("loai") == "ket-thuc":
            return f"phiếu ket-thuc {p.name}"
    return ""


def cac_phieu(tm: Path) -> list[tuple[Path, dict]]:
    return [(p, front_matter(p)) for p in sorted(tm.glob("[0-9]*-*.md"))] if tm.is_dir() else []


def so_phieu_ke(tm: Path) -> int:
    """Số phiếu kế tiếp trong thư mục việc, tính cả số đã cấp mà chưa ghi file (dấu `.so-phieu`)."""
    co = [int(m.group(1)) for p in tm.glob("*.md") if (m := RE_PHIEU.match(p.name))]
    dau = doc(tm / ".so-phieu").strip()
    if dau.isdigit():
        co.append(int(dau))
    return max(co, default=0) + 1
