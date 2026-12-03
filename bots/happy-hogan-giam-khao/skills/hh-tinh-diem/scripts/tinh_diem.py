#!/usr/bin/env python3
"""Tính điểm một bảng chấm của Happy Hogan · Giám khảo và ra kết luận ĐẠT hay TRẢ LẠI.

    python tinh_diem.py <bang-cham.yaml> [--nguong 85] [--json]

Bảng chấm do Happy Hogan điền (khung ở mau-bang-cham.yaml cùng skill). Script kiểm bảng trước:
đủ 5 tiêu chí của rubric, mức chỉ là 0, 5 hoặc 10, mọi điểm trừ có bằng chứng (vị trí, trích nguyên văn,
mô tả, loại lỗi). Bảng chưa hợp lệ thì không tính điểm.

Kết luận ĐẠT khi: tổng ≥ ngưỡng, không tiêu chí chặn cứng nào ở mức 0, không có lỗi nghiêm trọng
(tiền, trạng thái, bảo mật). Tổng = Σ mức × trọng số × 10.

Mã thoát: 0 ĐẠT, 1 TRẢ LẠI, 2 bảng chấm chưa hợp lệ hoặc không đọc được.
Script chỉ đọc file.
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

THU_MUC_RUBRIC = Path(__file__).resolve().parent.parent / "rubric"
MUC_HOP_LE = (0, 5, 10)
CHE_DO = ("nhe", "du")
RE_LOAI_LOI = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DAT, TRA_LAI = "ĐẠT", "TRẢ LẠI"


@dataclass
class KetQua:
    hop_le: bool
    loi_bang: list[str] = field(default_factory=list)
    tong: float = 0.0
    nguong: float = 85
    ket_luan: str = ""
    ly_do: list[str] = field(default_factory=list)
    diem: dict[str, int] = field(default_factory=dict)
    loi_nghiem_trong: list[str] = field(default_factory=list)
    doi_tuong: str = ""
    che_do: str = ""
    vong: int = 0


def doc_yaml(p: Path) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError:
        sys.exit("Thiếu pyyaml: chạy 'python -m pip install pyyaml' rồi thử lại.")
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def doc_rubric(ten: str) -> dict:
    p = THU_MUC_RUBRIC / f"{ten}.yaml"
    if not p.is_file():
        raise FileNotFoundError(f"không có rubric '{ten}' ({p})")
    return doc_yaml(p)


def rubric_cho(doi_tuong: str) -> str | None:
    for p in sorted(THU_MUC_RUBRIC.glob("*.yaml")):
        if doi_tuong in (doc_yaml(p).get("doi_tuong") or []):
            return p.stem
    return None


def tinh(bang: dict, nguong: float | None = None) -> KetQua:
    loi: list[str] = []
    doi_tuong = str(bang.get("doi_tuong") or "")
    ten_rubric = str(bang.get("rubric") or "") or (rubric_cho(doi_tuong) or "")
    kq = KetQua(hop_le=False, doi_tuong=doi_tuong, che_do=str(bang.get("che_do") or ""),
                vong=int(bang.get("vong") or 0))
    try:
        rubric = doc_rubric(ten_rubric)
    except FileNotFoundError as e:
        kq.loi_bang.append(f"rubric: {e}; doi_tuong '{doi_tuong}' không khớp rubric nào")
        return kq
    if doi_tuong not in (rubric.get("doi_tuong") or []):
        loi.append(f"doi_tuong '{doi_tuong}' không thuộc rubric {ten_rubric} ({', '.join(rubric['doi_tuong'])})")
    if kq.che_do not in CHE_DO:
        loi.append(f"che_do phải là {' hoặc '.join(CHE_DO)}")
    if not str(bang.get("file_duoc_cham") or "").strip():
        loi.append("thiếu file_duoc_cham")
    if kq.che_do == "du" and not (bang.get("nguon_doi_chieu") or []):
        loi.append("chế độ đủ phải có nguon_doi_chieu (effective truth, sổ Quyết định, spec...)")

    nghiem_trong_hop_le = set(rubric["chan_cung"]["loi_nghiem_trong"])
    tc_bang = bang.get("tieu_chi") or {}
    tong = 0.0
    for tc in rubric["tieu_chi"]:
        ma = tc["ma"]
        o = tc_bang.get(ma)
        if not isinstance(o, dict):
            loi.append(f"{ma}: thiếu trong bảng chấm")
            continue
        muc = o.get("muc")
        if muc not in MUC_HOP_LE:
            loi.append(f"{ma}: mức phải là 0, 5 hoặc 10 (đang là {muc!r})")
            continue
        ds_loi = o.get("loi") or []
        if muc < 10 and not ds_loi:
            loi.append(f"{ma}: mức {muc} mà không có lỗi kèm bằng chứng (mọi điểm trừ phải có bằng chứng)")
        for i, l in enumerate(ds_loi, 1):
            nhan = f"{ma} lỗi {i}"
            if not isinstance(l, dict):
                loi.append(f"{nhan}: phải là khối có vi_tri, trich, mo_ta, loai_loi")
                continue
            for k in ("vi_tri", "trich", "mo_ta", "loai_loi"):
                if not str(l.get(k) or "").strip():
                    loi.append(f"{nhan}: thiếu {k}")
            if l.get("loai_loi") and not RE_LOAI_LOI.match(str(l["loai_loi"])):
                loi.append(f"{nhan}: loai_loi viết chữ thường không dấu nối gạch ngang, ví dụ ma-sot-muc-16")
            nt = str(l.get("nghiem_trong") or "").strip()
            if nt and nt not in nghiem_trong_hop_le:
                loi.append(f"{nhan}: nghiem_trong chỉ nhận {', '.join(sorted(nghiem_trong_hop_le))}")
            if nt:
                if muc == 10:
                    loi.append(f"{nhan}: lỗi nghiêm trọng mà tiêu chí vẫn mức 10")
                kq.loi_nghiem_trong.append(f"{ma}: {nt}: {l.get('mo_ta', '')} ({l.get('vi_tri', '')})")
        kq.diem[ma] = muc
        tong += muc * float(tc["trong_so"]) * 10

    kq.loi_bang = loi
    if loi:
        return kq
    kq.hop_le = True
    kq.tong = round(tong, 1)
    kq.nguong = float(nguong if nguong is not None else rubric.get("nguong", 85))
    if kq.tong < kq.nguong:
        kq.ly_do.append(f"tổng {kq.tong:g} dưới ngưỡng {kq.nguong:g}")
    for ma in rubric["chan_cung"]["tieu_chi_khong_duoc_0"]:
        if kq.diem.get(ma) == 0:
            kq.ly_do.append(f"{ma} ở mức 0 (tiêu chí chặn cứng)")
    if kq.loi_nghiem_trong:
        kq.ly_do.append(f"{len(kq.loi_nghiem_trong)} lỗi nghiêm trọng")
    kq.ket_luan = TRA_LAI if kq.ly_do else DAT
    return kq


def in_ket_qua(kq: KetQua) -> None:
    if not kq.hop_le:
        print("BẢNG CHẤM CHƯA HỢP LỆ, chưa tính điểm:")
        for l in kq.loi_bang:
            print(f"  - {l}")
        return
    print(f"{kq.ket_luan}  {kq.tong:g}/100 (ngưỡng {kq.nguong:g})  ·  {kq.doi_tuong}, chế độ {kq.che_do}, vòng {kq.vong}")
    print("  " + "  ".join(f"{m}={d}" for m, d in kq.diem.items()))
    for l in kq.ly_do:
        print(f"  - {l}")
    for l in kq.loi_nghiem_trong:
        print(f"  ! {l}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Tính điểm bảng chấm của Happy Hogan")
    p.add_argument("bang", type=Path)
    p.add_argument("--nguong", type=float, help="ngưỡng đạt; mặc định lấy từ rubric (85)")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    try:
        bang = doc_yaml(a.bang)
    except (OSError, Exception) as e:  # noqa: BLE001 - báo nguyên văn cho bot
        print(f"Không đọc được {a.bang}: {e}")
        return 2
    kq = tinh(bang, a.nguong)
    if a.json:
        print(json.dumps(asdict(kq), ensure_ascii=False, indent=2))
    else:
        in_ket_qua(kq)
    if not kq.hop_le:
        return 2
    return 0 if kq.ket_luan == DAT else 1


if __name__ == "__main__":
    sys.exit(main())
