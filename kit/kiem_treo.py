#!/usr/bin/env python3
"""Nhịp kiểm workflow treo cho Jarvis (kit 1.10, V2 và V5; anh chốt 16/12/2026).

Vì sao: Jarvis chỉ thức khi có tin tới. Bot dừng ở hộp quyền, ở lời chào phiên mới, ở "đề xuất mở phiên" trong pane
thì không gửi tin, nên không ai gỡ (FM giữ phiếu 1 giờ, Vision đứng 10 phút, anh phải tự đi tìm).

    python3 <kit>/kit/kiem_treo.py --ho-so <hồ sơ> [--phut 20]      # mã 0: có chỗ treo (in danh sách), 1: không có
    python3 <kit>/kit/kiem_treo.py xong <KE-HOACH.md>                 # mã 0: đủ mục Xong khi, 1: còn thiếu

Lệnh đầu dùng làm `--precheck` cho lần kiểm 25 phút sau mỗi phiếu và automation mỗi giờ của Jarvis (kit 1.11): mã 0 thì Orca đánh thức Jarvis, khác 0 thì bỏ lượt,
không tốn lượt chạy nào khi không có gì treo. Kiểm:
  1. Phiếu Jarvis giao (`tu: jarvis`) trong việc đang mở mà quá `--phut` phút chưa có phiếu trả (`tra_loi_phieu`).
  2. Câu trong sổ câu hỏi (CAU-HOI-MO.json) anh đã trả lời mà chưa chuyển cho bot.
  3. Phiếu `noi-phien`, `can-anh`, `dung-lai` gửi Jarvis mà Jarvis chưa trả lời.
Việc đang mở: `viec/<việc>/KE-HOACH.md` trong thư mục Jarvis chưa có dòng "đóng lúc". Phiếu tìm ở `viec/<việc>/` và
`<thư mục bàn giao>/<việc>/`. Kết quả chỉ là gợi ý: Jarvis mở file kiểm trước khi gỡ.

`xong`: KE-HOACH.md có mục `## Xong khi`, mỗi điều kiện một dòng `- [x] ... · bằng chứng: <đường dẫn hay hash>`.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_FM = re.compile(r"\A---\s*\n(.*?)\n---", re.S)
RE_DONG = re.compile(r"^([a-z_]+)\s*:\s*(.*?)\s*$", re.M)
RE_XONG_KHI = re.compile(r"^##\s+Xong khi\s*$(.*?)(?=^##\s|\Z)", re.M | re.S)
RE_MUC = re.compile(r"^\s*-\s*\[( |x|X)\]\s*(.+)$", re.M)
LOAI_CAN_JARVIS = {"noi-phien", "can-anh", "dung-lai", "duyet-lo", "hoi"}


def front_matter(p: Path) -> dict:
    try:
        noi = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    m = RE_FM.match(noi)
    if not m:
        return {}
    return {k: v.strip().strip("'\"").split("#")[0].strip() for k, v in RE_DONG.findall(m.group(1))}


def so(x: str) -> str:
    x = str(x or "").strip()
    return str(int(x)) if x.isdigit() else x


def viec_dang_mo(thu_muc_jarvis: Path) -> list[Path]:
    ra = []
    for kh in sorted((thu_muc_jarvis / "viec").glob("*/KE-HOACH.md")):
        try:
            noi = kh.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if not re.search(r"đóng lúc", noi, re.I):
            ra.append(kh.parent)
    return ra


def phieu_treo(thu_muc: list[Path], phut: int, bay_gio: float | None = None) -> list[str]:
    bay_gio = bay_gio or time.time()
    phieu = []
    for tm in thu_muc:
        if tm.is_dir():
            phieu += [(p, front_matter(p)) for p in sorted(tm.glob("[0-9]*-*.md"))]
    da_tra = {(so(fm.get("tra_loi_phieu")), fm.get("den", "")) for _, fm in phieu if fm.get("tra_loi_phieu")}
    da_tra_so = {s for s, _ in da_tra}
    ra = []
    for p, fm in phieu:
        tuoi = (bay_gio - p.stat().st_mtime) / 60
        if tuoi < phut:
            continue
        s = so(fm.get("phieu") or p.name.split("-", 1)[0])
        if fm.get("tu") == "jarvis" and fm.get("den") not in ("anh", "jarvis") and s not in da_tra_so:
            ra.append(f"phiếu {s} Jarvis giao {fm.get('den', '?')} đã {int(tuoi)} phút chưa có phiếu trả: {p}")
        elif fm.get("den") == "jarvis" and (fm.get("loai") in LOAI_CAN_JARVIS or fm.get("trang_thai") in
                                             ("can-anh", "dung-lai")) and (s, fm.get("tu", "")) not in da_tra:
            ra.append(f"phiếu {s} ({fm.get('loai') or fm.get('trang_thai')}) {fm.get('tu', '?')} gửi Jarvis "
                      f"{int(tuoi)} phút chưa có phiếu đáp: {p}")
    return ra


def cau_chua_chuyen(so_cau_hoi: Path) -> list[str]:
    try:
        d = json.loads(so_cau_hoi.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [f"câu {c.get('ma')} ({c.get('bot')}) anh đã trả lời mà chưa chuyển: {str(c.get('cau', ''))[:80]}"
            for c in d.get("cau", []) if c.get("trang_thai") == "da-tra"]


def kiem_xong(ke_hoach: Path) -> list[str]:
    """Danh sách thiếu; rỗng là đủ mọi mục Xong khi."""
    try:
        noi = ke_hoach.read_text(encoding="utf-8")
    except OSError as e:
        return [f"không đọc được {ke_hoach}: {e}"]
    m = RE_XONG_KHI.search(noi)
    if not m:
        return ["chưa có mục '## Xong khi' dạng danh sách `- [ ] điều kiện · bằng chứng:` (mẫu ở skill jarvis-nhan-viec)"]
    muc = RE_MUC.findall(m.group(1))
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


def _cai_dat():
    spec = importlib.util.spec_from_file_location("cai_dat", Path(__file__).resolve().parent / "cai_dat.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("cai_dat", mod)
    spec.loader.exec_module(mod)
    return mod


def kiem_treo(hs: dict, phut: int) -> list[str]:
    cd = _cai_dat()
    jarvis = cd.thu_muc_bot(hs, "jarvis")
    bg = cd.thu_muc_ban_giao(hs)
    ra = []
    for viec in viec_dang_mo(jarvis):
        ra += phieu_treo([viec, bg / viec.name], phut)
    ra += cau_chua_chuyen(jarvis / "CAU-HOI-MO.json")
    return ra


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
    ap.add_argument("--ho-so", type=Path, required=True)
    ap.add_argument("--phut", type=int, default=20)
    a = ap.parse_args(argv)
    try:
        hs = _cai_dat().doc_ho_so(a.ho_so)
    except Exception as e:  # noqa: BLE001
        print(f"Không đọc được hồ sơ {a.ho_so}: {e}")
        return 2
    ra = kiem_treo(hs, a.phut)
    if not ra:
        print("Không có gì treo.")
        return 1
    print(f"{len(ra)} chỗ có thể treo (quá {a.phut} phút):")
    for x in ra:
        print(f"  - {x}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
