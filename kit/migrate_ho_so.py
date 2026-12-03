#!/usr/bin/env python3
"""Nâng hồ sơ dự án lên phiên bản hồ sơ mà kit đang dùng.

    python kit/migrate_ho_so.py --ho-so <file .yaml>           in việc sẽ làm, chưa ghi
    python kit/migrate_ho_so.py --ho-so <file .yaml> --that    ghi thật, sao lưu bản cũ vào _cu/ cạnh hồ sơ

Hồ sơ không có trường `phien_ban_ho_so` được coi là bản 0. Mỗi bước sửa trên văn bản để giữ nguyên chú thích
của anh, sau đó đọc lại bằng YAML để chắc file vẫn hợp lệ.

Thêm bước mới (khi tăng số lớn của VERSION): viết hàm buoc_<n>_len_<n+1>(van_ban) trả (van_ban_moi, ghi_chu),
đưa vào BUOC, tăng PHIEN_BAN_HO_SO, sửa profiles/_mau/ho-so-du-an.yaml và thêm test trên hồ sơ giả.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path
from typing import Callable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PHIEN_BAN_HO_SO = 1
RE_DONG_PB = re.compile(r"^phien_ban_ho_so:.*$", re.M)


def phien_ban(hs: dict) -> int:
    try:
        return int(hs.get("phien_ban_ho_so", 0) or 0)
    except (TypeError, ValueError):
        return 0


def dat_phien_ban(van_ban: str, n: int) -> str:
    dong = f"phien_ban_ho_so: {n}       # do kit/migrate_ho_so.py ghi; đừng sửa tay"
    if RE_DONG_PB.search(van_ban):
        return RE_DONG_PB.sub(dong, van_ban, count=1)
    # chèn sau khối chú thích đầu file, trước khoá đầu tiên
    dong_cu = van_ban.splitlines(keepends=True)
    i = 0
    while i < len(dong_cu) and (not dong_cu[i].strip() or dong_cu[i].lstrip().startswith("#")):
        i += 1
    return "".join(dong_cu[:i]) + dong + "\n" + "".join(dong_cu[i:])


def buoc_0_len_1(van_ban: str) -> tuple[str, list[str]]:
    return van_ban, ["thêm dòng phien_ban_ho_so: 1",
                     "trường mới không bắt buộc: thu_muc.bai_hoc (trống = <cha của phase0>/<du_an>-bai-hoc), "
                     "nhac_ban_moi (mặc định true)"]


BUOC: dict[int, Callable[[str], tuple[str, list[str]]]] = {
    0: buoc_0_len_1,
}


def nang(van_ban: str, tu: int) -> tuple[str, list[str]]:
    ghi_chu = []
    for n in range(tu, PHIEN_BAN_HO_SO):
        van_ban, gc = BUOC[n](van_ban)
        van_ban = dat_phien_ban(van_ban, n + 1)
        ghi_chu += [f"bản {n} → {n + 1}: {x}" for x in gc]
    return van_ban, ghi_chu


def migrate(ho_so: Path, that: bool) -> tuple[int, list[str]]:
    """(mã thoát, các dòng báo). Mã 1 khi hồ sơ mới hơn kit hoặc kết quả không còn là YAML hợp lệ."""
    import yaml  # type: ignore

    van_ban = ho_so.read_text(encoding="utf-8")
    hs = yaml.safe_load(van_ban) or {}
    tu = phien_ban(hs)
    if tu > PHIEN_BAN_HO_SO:
        return 1, [f"Hồ sơ ở bản {tu}, kit này chỉ hiểu tới bản {PHIEN_BAN_HO_SO}: kéo bản kit mới hơn."]
    if tu == PHIEN_BAN_HO_SO:
        return 0, [f"giữ nguyên  {ho_so} (hồ sơ đã ở bản {tu})"]
    moi, ghi_chu = nang(van_ban, tu)
    try:
        kiem = yaml.safe_load(moi) or {}
    except yaml.YAMLError as e:
        return 1, [f"Migrate làm hỏng YAML ({e}); không ghi. Báo Tony (bot) sửa bước migrate."]
    if phien_ban(kiem) != PHIEN_BAN_HO_SO:
        return 1, ["Migrate không ghi được phien_ban_ho_so; không ghi."]
    luu = ho_so.parent / "_cu" / f"{ho_so.stem}.truoc-ban-{PHIEN_BAN_HO_SO}-{date.today().isoformat()}{ho_so.suffix}"
    bao = [f"nâng hồ sơ {ho_so} từ bản {tu} lên {PHIEN_BAN_HO_SO}", f"sao lưu    {luu}"] + ["  " + x for x in ghi_chu]
    if that:
        luu.parent.mkdir(parents=True, exist_ok=True)
        if not luu.exists():
            luu.write_text(van_ban, encoding="utf-8")
        ho_so.write_text(moi, encoding="utf-8")
    return 0, bao


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Nâng hồ sơ dự án lên phiên bản hồ sơ của kit")
    ap.add_argument("--ho-so", type=Path, required=True)
    ap.add_argument("--that", action="store_true", help="ghi thật (mặc định chỉ in việc sẽ làm)")
    a = ap.parse_args(argv)
    try:
        import yaml  # type: ignore  # noqa: F401
    except ImportError:
        print("Thiếu pyyaml: chạy 'python -m pip install pyyaml' rồi thử lại.")
        return 1
    rc, bao = migrate(a.ho_so, a.that)
    print(("ĐÃ MIGRATE" if a.that else "KẾ HOẠCH MIGRATE (chưa ghi; thêm --that để ghi)") + ":")
    for d in bao:
        print("  " + d)
    return rc


if __name__ == "__main__":
    sys.exit(main())
