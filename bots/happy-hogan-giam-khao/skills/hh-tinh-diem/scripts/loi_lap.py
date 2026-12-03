#!/usr/bin/env python3
"""Tìm lỗi lặp trong các bảng chấm của Happy Hogan để đề xuất thành luật cứng (luật chung số 12).

    python loi_lap.py <thư mục cham> [--de-xuat <thư mục de-xuat-luat>] [--lan 2] [--json]

Đọc mọi bảng chấm `cham/<việc>/vong-<n>.yaml`. Hai loại tín hiệu:
  LẶP QUA VIỆC   cùng loai_loi xuất hiện ở từ `--lan` việc khác nhau trở lên → đề xuất luật cứng cho bot thực thi.
  SỬA CHƯA ĂN    cùng loai_loi còn ở 2 vòng liên tiếp của cùng một việc → báo trong phiếu trả lại.
Loại lỗi đã có file đề xuất (dòng `loai_loi: <x>` trong thư mục de-xuat-luat) thì không đề xuất lại.

Mã thoát: 0 không có gì mới, 1 có đề xuất mới hoặc lỗi sửa chưa ăn. Script chỉ đọc file.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_VONG = re.compile(r"vong-(\d+)", re.I)


def doc_yaml(p: Path) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError:
        sys.exit("Thiếu pyyaml: chạy 'python -m pip install pyyaml' rồi thử lại.")
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def da_de_xuat(thu_muc: Path | None) -> set[str]:
    if not thu_muc or not thu_muc.is_dir():
        return set()
    ds = set()
    for f in thu_muc.glob("*.md"):
        ds |= set(re.findall(r"loai_loi:\s*`?([a-z0-9-]+)`?", f.read_text(encoding="utf-8")))
    return ds


def quet(goc: Path) -> list[dict]:
    """Mỗi phần tử: việc, vòng, bot thực thi, loại lỗi, tiêu chí, mô tả, file."""
    ra = []
    for f in sorted(goc.glob("*/*.yaml")):
        bang = doc_yaml(f)
        m = RE_VONG.search(f.stem)
        vong = int(bang.get("vong") or (m.group(1) if m else 0))
        for ma, o in (bang.get("tieu_chi") or {}).items():
            for l in (o or {}).get("loi") or []:
                if isinstance(l, dict) and l.get("loai_loi"):
                    ra.append({"viec": f.parent.name, "vong": vong, "bot": bang.get("bot_thuc_thi", ""),
                               "loai_loi": str(l["loai_loi"]), "tieu_chi": ma,
                               "mo_ta": str(l.get("mo_ta", "")), "file": f.as_posix()})
    return ra


def phan_tich(ds: list[dict], bo_qua: set[str], lan: int = 2) -> dict:
    theo_loai: dict[str, list[dict]] = defaultdict(list)
    for x in ds:
        theo_loai[x["loai_loi"]].append(x)
    lap, chua_an = [], []
    for loai, xs in sorted(theo_loai.items()):
        viec = sorted({x["viec"] for x in xs})
        if len(viec) >= lan and loai not in bo_qua:
            lap.append({"loai_loi": loai, "so_viec": len(viec), "viec": viec,
                        "bot": sorted({x["bot"] for x in xs if x["bot"]}),
                        "tieu_chi": sorted({x["tieu_chi"] for x in xs}), "vi_du": xs[0]["mo_ta"]})
        for v in viec:
            vong = sorted({x["vong"] for x in xs if x["viec"] == v})
            for a, b in zip(vong, vong[1:]):
                if b == a + 1:
                    chua_an.append({"loai_loi": loai, "viec": v, "vong": [a, b]})
    return {"lap_qua_viec": lap, "sua_chua_an": chua_an}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Tìm lỗi lặp trong bảng chấm của Happy Hogan")
    p.add_argument("cham", type=Path)
    p.add_argument("--de-xuat", type=Path, help="thư mục de-xuat-luat (bỏ qua loại lỗi đã đề xuất)")
    p.add_argument("--lan", type=int, default=2, help="số việc khác nhau để coi là lặp (mặc định 2)")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    kq = phan_tich(quet(a.cham), da_de_xuat(a.de_xuat), a.lan)
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=2))
    else:
        if not kq["lap_qua_viec"] and not kq["sua_chua_an"]:
            print("Không có lỗi lặp mới.")
        for x in kq["lap_qua_viec"]:
            print(f"LẶP QUA VIỆC  {x['loai_loi']}  ({x['so_viec']} việc: {', '.join(x['viec'])}; "
                  f"bot {', '.join(x['bot']) or '?'}; {', '.join(x['tieu_chi'])})  ví dụ: {x['vi_du']}")
        for x in kq["sua_chua_an"]:
            print(f"SỬA CHƯA ĂN   {x['loai_loi']}  việc {x['viec']}, vòng {x['vong'][0]} và {x['vong'][1]}")
    return 1 if (kq["lap_qua_viec"] or kq["sua_chua_an"]) else 0


if __name__ == "__main__":
    sys.exit(main())
