#!/usr/bin/env python3
"""Thẻ điểm retro: so chỉ số của đội bot giữa các kỳ, để biết đội có khá lên sau mỗi lần retro không.

    python the_diem.py --so <thư mục bài học>/su-kien.jsonl --moc 2026-12-07 [--moc 2026-12-21] [--nguong 85] [--bot vision]

Các mốc chia sổ thành kỳ: trước mốc 1, từ mốc 1 tới trước mốc 2, ... Mốc thường là ngày retro (ngày bản kit
mới được cài). Mỗi chỉ số một dòng, mỗi kỳ một cột, cột cuối là xu hướng kỳ cuối so với kỳ trước:
"tốt lên", "xấu đi", "như cũ", hoặc "-" khi một trong hai kỳ không có dữ liệu.

Chỉ số (từ sổ sự kiện, luật chung 15):
  duyệt ngay (%)           cổng duyệt anh đồng ý không sửa / mọi lần anh trả lời ở cổng (không tính tran-vong)  cao là tốt
  anh chen vào (lần)       số lần anh sửa khi bot chưa trình                                                     thấp là tốt
  luật có rồi vẫn lặp      sự kiện có mã BH-xxx                                                                 thấp là tốt
  điểm chấm vòng 1 (TB)    diem-vong-1                                                                          cao là tốt
  đạt ngay vòng 1 (%)      diem-vong-1 >= --nguong                                                              cao là tốt
  vòng chấm tới ĐẠT (TB)   vong-cham                                                                            thấp là tốt
  vòng validate (TB)       vong-validate                                                                        thấp là tốt
  câu hỏi lên anh / việc   cau-hoi-anh, trung bình theo việc                                                    thấp là tốt
  bot tự quyết (%)         tu-quyet / (tu-quyet + cau-hoi-anh)                                                  cao là tốt
  hỏi lại / story (TB)     hoi-lai                                                                              thấp là tốt

Script chỉ đọc file. Mã thoát 0; 2 khi không đọc được sổ.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# (tên, hướng): +1 cao là tốt, -1 thấp là tốt
CHI_SO = [
    ("duyệt ngay (%)", 1),
    ("anh chen vào (lần)", -1),
    ("luật có rồi vẫn lặp", -1),
    ("điểm chấm vòng 1 (TB)", 1),
    ("đạt ngay vòng 1 (%)", 1),
    ("vòng chấm tới ĐẠT (TB)", -1),
    ("vòng validate (TB)", -1),
    ("câu hỏi lên anh / việc", -1),
    ("bot tự quyết (%)", 1),
    ("hỏi lại / story (TB)", -1),
]


def doc_so(p: Path) -> list[dict]:
    ra = []
    for dong in p.read_text(encoding="utf-8").splitlines():
        dong = dong.strip()
        if not dong:
            continue
        try:
            ra.append(json.loads(dong))
        except json.JSONDecodeError:
            continue  # dòng hỏng không chặn cả thẻ điểm
    return ra


def chia_ky(su_kien: list[dict], moc: list[str]) -> list[list[dict]]:
    moc = sorted(moc)
    ky: list[list[dict]] = [[] for _ in range(len(moc) + 1)]
    for sk in su_kien:
        ngay = str(sk.get("luc", ""))[:10]
        i = sum(1 for m in moc if ngay >= m)
        ky[i].append(sk)
    return ky


def tb(xs: list[float]) -> float | None:
    return round(sum(xs) / len(xs), 1) if xs else None


def ti_le(tu: int, mau: int) -> float | None:
    return round(100 * tu / mau, 1) if mau else None


def tinh(ds: list[dict], nguong: float) -> dict[str, float | None]:
    cong = [s for s in ds if s.get("loai") == "cong" and s.get("cong") != "tran-vong"]
    do: dict[str, list[tuple[str, float]]] = {}
    for s in ds:
        if s.get("loai") == "do" and isinstance(s.get("gia_tri"), (int, float)):
            do.setdefault(s.get("chi_so"), []).append((str(s.get("viec", "")), float(s["gia_tri"])))

    def gia(chi_so: str) -> list[float]:
        return [g for _, g in do.get(chi_so, [])]

    diem = gia("diem-vong-1")
    hoi_anh = do.get("cau-hoi-anh", [])
    tu_quyet = sum(gia("tu-quyet"))
    tong_hoi = sum(g for _, g in hoi_anh)
    so_viec_hoi = len({v for v, _ in hoi_anh})
    return {
        "duyệt ngay (%)": ti_le(sum(1 for s in cong if s.get("ket_qua") == "duyet-ngay"), len(cong)),
        "anh chen vào (lần)": float(sum(1 for s in cong if s.get("ket_qua") == "chen-vao")) if cong else None,
        "luật có rồi vẫn lặp": float(sum(1 for s in ds if s.get("bai_hoc"))) if cong else None,
        "điểm chấm vòng 1 (TB)": tb(diem),
        "đạt ngay vòng 1 (%)": ti_le(sum(1 for d in diem if d >= nguong), len(diem)),
        "vòng chấm tới ĐẠT (TB)": tb(gia("vong-cham")),
        "vòng validate (TB)": tb(gia("vong-validate")),
        "câu hỏi lên anh / việc": round(tong_hoi / so_viec_hoi, 1) if so_viec_hoi else None,
        "bot tự quyết (%)": ti_le(int(tu_quyet), int(tu_quyet + tong_hoi)),
        "hỏi lại / story (TB)": tb(gia("hoi-lai")),
    }


def xu_huong(truoc: float | None, sau: float | None, huong: int) -> str:
    if truoc is None or sau is None:
        return "-"
    if sau == truoc:
        return "như cũ"
    return "tốt lên" if (sau - truoc) * huong > 0 else "xấu đi"


def ve(ky: list[list[dict]], moc: list[str], nguong: float) -> str:
    moc = sorted(moc)
    ten = [f"trước {moc[0]}"] + [f"từ {m}" for m in moc]
    so = [tinh(k, nguong) for k in ky]
    dong = ["| Chỉ số | " + " | ".join(ten) + " | Xu hướng |",
            "|---|" + "---|" * len(ten) + "---|"]
    for chi_so, huong in CHI_SO:
        gt = [s[chi_so] for s in so]
        o = ["-" if g is None else (f"{g:g}") for g in gt]
        dong.append(f"| {chi_so} | " + " | ".join(o) + f" | {xu_huong(gt[-2], gt[-1], huong)} |")
    dem = " · ".join(f"{t}: {len(k)} sự kiện" for t, k in zip(ten, ky))
    return "\n".join(dong) + f"\n\nSố sự kiện mỗi kỳ: {dem}."


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--so", type=Path, required=True, help="file su-kien.jsonl")
    ap.add_argument("--moc", action="append", required=True, help="ngày mốc YYYY-MM-DD, lặp lại được")
    ap.add_argument("--nguong", type=float, default=85, help="ngưỡng ĐẠT của Happy Hogan (giam_khao.nguong)")
    ap.add_argument("--bot", help="chỉ tính sự kiện của một bot")
    a = ap.parse_args(argv)
    try:
        su_kien = doc_so(a.so)
    except OSError as e:
        print(f"Không đọc được sổ: {e}")
        return 2
    if a.bot:
        su_kien = [s for s in su_kien if s.get("bot") == a.bot]
    print(ve(chia_ky(su_kien, a.moc), a.moc, a.nguong))
    return 0


if __name__ == "__main__":
    sys.exit(main())
