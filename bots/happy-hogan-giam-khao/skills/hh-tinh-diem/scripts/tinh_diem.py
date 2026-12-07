#!/usr/bin/env python3
"""Tính điểm một bảng chấm của Happy Hogan · Giám khảo và ra kết luận ĐẠT hay TRẢ LẠI.

    python tinh_diem.py <bang-cham.yaml> [--nguong 85] [--json] [--loi] [--ghi-so <thư mục bài học>]

Bảng chấm do Happy Hogan điền (khung ở mau-bang-cham.yaml cùng skill). Script kiểm bảng trước:
đủ 5 tiêu chí của rubric, mức chỉ là 0, 5 hoặc 10, mọi điểm trừ có bằng chứng (vị trí, trích nguyên văn,
mô tả, loại lỗi). Bảng chưa hợp lệ thì không tính điểm.

Kết luận ĐẠT khi: tổng ≥ ngưỡng, không tiêu chí chặn cứng nào ở mức 0, không có lỗi nghiêm trọng
(tiền, trạng thái, bảo mật). Tổng = Σ mức × trọng số × 10.

Anh chốt 07/12/2026 (retro lần 1):
- Thêm mức 7,5: tiêu chí chỉ còn lỗi nhỏ không đổi hành vi.
- Ghi chú (`ghi_chu`) không tính điểm; quá 3 ghi chú ở một tiêu chí thì tiêu chí đó không được mức 10.
- Lỗi có `anh_chap_nhan` (câu nguyên văn kèm giờ) là rủi ro anh đã chấp nhận: không được làm lý do hạ mức.
- Lỗi có `ai_sua: ben-ngoai` hoặc `anh` (chờ SA, chờ người dựng sơ đồ, chờ anh push) không phải lỗi của bot gửi:
  nếu bỏ chúng ra mà gói ĐẠT thì kết luận ĐẠT CÓ ĐIỀU KIỆN, kèm danh sách điều kiện để anh quyết.

--loi in từng tiêu chí còn lỗi nào, ai sửa (để Giám khảo chép "đường ngắn nhất để ĐẠT" từ bảng, không viết theo trí nhớ).
--ghi-so tự ghi chỉ số diem-vong-1 (khi vòng 1) vào sổ sự kiện <thư mục bài học>/su-kien.jsonl.

Mã thoát: 0 ĐẠT hoặc ĐẠT CÓ ĐIỀU KIỆN, 1 TRẢ LẠI, 2 bảng chấm chưa hợp lệ hoặc không đọc được.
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
MUC_HOP_LE = (0, 5, 7.5, 10)
TOI_DA_GHI_CHU = 3
AI_SUA = ("bot", "anh", "ben-ngoai")
CHE_DO = ("nhe", "du")
RE_LOAI_LOI = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DAT, TRA_LAI, DAT_DK = "ĐẠT", "TRẢ LẠI", "ĐẠT CÓ ĐIỀU KIỆN"


@dataclass
class KetQua:
    hop_le: bool
    loi_bang: list[str] = field(default_factory=list)
    tong: float = 0.0
    nguong: float = 85
    ket_luan: str = ""
    ly_do: list[str] = field(default_factory=list)
    diem: dict[str, float] = field(default_factory=dict)
    dieu_kien: list[str] = field(default_factory=list)
    con_loi: dict[str, list[str]] = field(default_factory=dict)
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
            loi.append(f"{ma}: mức phải là 0, 5, 7.5 hoặc 10 (đang là {muc!r})")
            continue
        ds_loi = o.get("loi") or []
        ghi_chu = o.get("ghi_chu") or []
        tinh_diem_loi = [l for l in ds_loi if isinstance(l, dict) and not str(l.get("anh_chap_nhan") or "").strip()]
        if muc < 10 and not tinh_diem_loi and len(ghi_chu) <= TOI_DA_GHI_CHU:
            loi.append(f"{ma}: mức {muc:g} mà không có lỗi tính điểm kèm bằng chứng (mọi điểm trừ phải có bằng chứng; "
                       "lỗi anh đã chấp nhận và ghi chú không là lý do hạ mức)")
        if len(ghi_chu) > TOI_DA_GHI_CHU and muc == 10:
            loi.append(f"{ma}: {len(ghi_chu)} ghi chú, quá {TOI_DA_GHI_CHU} thì không được mức 10 (anh chốt 07/12/2026)")
        for i, l in enumerate(ds_loi, 1):
            nhan = f"{ma} lỗi {i}"
            if not isinstance(l, dict):
                loi.append(f"{nhan}: phải là khối có vi_tri, trich, mo_ta, loai_loi")
                continue
            for k in ("vi_tri", "trich", "mo_ta", "loai_loi"):
                if not str(l.get(k) or "").strip():
                    loi.append(f"{nhan}: thiếu {k}")
            if str(l.get("ai_sua") or "bot") not in AI_SUA:
                loi.append(f"{nhan}: ai_sua chỉ nhận {', '.join(AI_SUA)}")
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
        con = [f"[{l.get('ai_sua') or 'bot'}] {l.get('vi_tri', '')}: {l.get('mo_ta', '')}"
               for l in tinh_diem_loi]
        if con:
            kq.con_loi[ma] = con
        ngoai = [l for l in tinh_diem_loi if str(l.get("ai_sua") or "bot") != "bot"]
        if muc < 10 and tinh_diem_loi and len(ngoai) == len(tinh_diem_loi):
            tong_dk_them = (10 - muc) * float(tc["trong_so"]) * 10
            kq.dieu_kien += [f"{ma}: {l.get('mo_ta', '')} (ai sửa: {l.get('ai_sua')})" for l in ngoai]
            kq.__dict__.setdefault("_them", 0.0)
            kq.__dict__["_them"] += tong_dk_them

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
    them = kq.__dict__.pop("_them", 0.0)
    if kq.ket_luan == TRA_LAI and kq.dieu_kien and not kq.loi_nghiem_trong:
        tong_dk = round(tong + them, 1)
        chan = [ma for ma in rubric["chan_cung"]["tieu_chi_khong_duoc_0"] if kq.diem.get(ma) == 0]
        if tong_dk >= kq.nguong and not chan:
            kq.ket_luan = DAT_DK
            kq.ly_do.append(f"phần của bot gửi đạt {tong_dk:g}; còn {len(kq.dieu_kien)} điều kiện chờ anh hoặc bên ngoài")
    else:
        kq.__dict__.pop("_them", None)
    if kq.ket_luan == DAT:
        kq.dieu_kien = []
    return kq


def ghi_so(thu_muc: Path, kq: KetQua, viec: str) -> Path | None:
    """Ghi diem-vong-1 vào sổ sự kiện (cùng định dạng ghi_su_kien.py), chỉ khi bảng là vòng 1."""
    if kq.vong != 1 or not kq.hop_le:
        return None
    from datetime import datetime
    thu_muc.mkdir(parents=True, exist_ok=True)
    p = thu_muc / "su-kien.jsonl"
    sk = {"luc": datetime.now().strftime("%Y-%m-%d %H:%M"), "bot": "happy-hogan", "viec": viec, "loai": "do",
          "chi_so": "diem-vong-1", "gia_tri": int(kq.tong) if float(kq.tong).is_integer() else kq.tong}
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(sk, ensure_ascii=False) + "\n")
    return p


def in_ket_qua(kq: KetQua) -> None:
    if not kq.hop_le:
        print("BẢNG CHẤM CHƯA HỢP LỆ, chưa tính điểm:")
        for l in kq.loi_bang:
            print(f"  - {l}")
        return
    print(f"{kq.ket_luan}  {kq.tong:g}/100 (ngưỡng {kq.nguong:g})  ·  {kq.doi_tuong}, chế độ {kq.che_do}, vòng {kq.vong}")
    print("  " + "  ".join(f"{m}={d:g}" for m, d in kq.diem.items()))
    for l in kq.ly_do:
        print(f"  - {l}")
    for l in kq.dieu_kien:
        print(f"  ? điều kiện: {l}")
    for l in kq.loi_nghiem_trong:
        print(f"  ! {l}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Tính điểm bảng chấm của Happy Hogan")
    p.add_argument("bang", type=Path)
    p.add_argument("--nguong", type=float, help="ngưỡng đạt; mặc định lấy từ rubric (85)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--loi", action="store_true", help="in từng tiêu chí còn lỗi nào, ai sửa")
    p.add_argument("--ghi-so", type=Path, help="thư mục bài học: tự ghi diem-vong-1 khi bảng là vòng 1")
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
        if a.loi and kq.hop_le:
            print("\nCòn lỗi theo tiêu chí (chép phần này vào phiếu trả):")
            for ma, ds in kq.con_loi.items():
                print(f"  {ma} (mức {kq.diem[ma]:g}):")
                for l in ds:
                    print(f"    - {l}")
    if a.ghi_so and kq.hop_le:
        viec = str(bang.get("viec") or a.bang.parent.name)
        f = ghi_so(a.ghi_so, kq, viec)
        if f:
            print(f"Đã ghi diem-vong-1 vào {f}")
    if not kq.hop_le:
        return 2
    return 0 if kq.ket_luan in (DAT, DAT_DK) else 1


if __name__ == "__main__":
    sys.exit(main())
