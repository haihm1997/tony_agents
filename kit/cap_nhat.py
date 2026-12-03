#!/usr/bin/env python3
"""Cập nhật kit trên một máy chạy dự án: một lệnh thay cho "git pull rồi chạy lại lệnh cài".

    python kit/cap_nhat.py --ho-so <hồ sơ .yaml> [--ho-so <hồ sơ khác> ...]          xem trước, chưa ghi gì
    python kit/cap_nhat.py --ho-so <hồ sơ .yaml> [--ho-so ...] --that                cập nhật thật

Các bước (dừng ngay ở bước lỗi, không làm nửa vời):
  1. Kiểm repo lõi ở máy này: đang ở nhánh main, không có file đã theo dõi bị sửa (repo ở máy dự án chỉ kéo về).
  2. git fetch origin, so bản đang cài (dấu đã cài của từng hồ sơ) với bản mới trên origin/main (hoặc --den <ref>).
  3. In mục CHANGELOG từ bản đang cài tới bản mới và nhóm file đổi.
  --that thì làm tiếp:
  4. git merge --ff-only tới bản mới.
  5. Với từng hồ sơ, chạy bằng mã MỚI vừa kéo về: migrate hồ sơ (sao lưu vào _cu/), kiem, cai --that,
     orca_bot --that (khi hồ sơ có orca_bot). Lệnh cài ghi dấu đã cài và hook nhắc bản mới.
  6. Báo những bot cần mở chat mới.

Máy không vào được GitHub (ví dụ máy công ty): chép repo mới sang bằng cách khác rồi chạy với --khong-keo.
Không push, không đổi nhánh, không xoá gì.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

THU_MUC_KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(THU_MUC_KIT))
import phien_ban  # noqa: E402

KIT = THU_MUC_KIT.parent


def git(*ts: str, kit: Path = KIT, kiem: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(kit), *ts], capture_output=True, text=True, check=kiem,
                          encoding="utf-8", errors="replace")


def nhom_file(ds: list[str]) -> list[str]:
    """Gom danh sách file đổi theo bot hay khu vực cho dễ đọc."""
    dem: dict[str, int] = {}
    for f in ds:
        p = f.split("/")
        k = "/".join(p[:2]) if p[0] in ("bots", "skills") and len(p) > 2 else p[0]
        dem[k] = dem.get(k, 0) + 1
    return [f"{k} ({n} file)" for k, n in sorted(dem.items())]


def chay_con(ten: str, ts: list[str], kit: Path) -> tuple[int, str]:
    """Chạy một lệnh của kit bằng mã trong kit (sau khi kéo về là mã mới)."""
    r = subprocess.run([sys.executable, str(kit / "kit" / ten), *ts], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=str(kit))
    return r.returncode, (r.stdout + r.stderr).rstrip()


def in_lui(van_ban: str, lui: str = "    ") -> None:
    for d in van_ban.splitlines():
        print(lui + d)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Kéo bản kit mới và cài lại cho các hồ sơ dự án trên máy này")
    ap.add_argument("--ho-so", type=Path, action="append", required=True, help="có thể lặp lại cho nhiều dự án")
    ap.add_argument("--that", action="store_true", help="cập nhật thật (mặc định chỉ xem trước)")
    ap.add_argument("--den", default="origin/main", help="ref muốn cập nhật tới, ví dụ một tag (mặc định origin/main)")
    ap.add_argument("--khong-keo", action="store_true", help="không fetch, không merge: chỉ cài lại theo repo hiện có")
    ap.add_argument("--cai-lai", action="store_true", help="cài lại kể cả khi bản đã cài trùng repo")
    ap.add_argument("--nhanh", default="main", help=argparse.SUPPRESS)
    ap.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    ho_so = [p.expanduser().resolve() for p in a.ho_so]
    thieu = [p for p in ho_so if not p.is_file()]
    if thieu:
        print("Không thấy hồ sơ: " + ", ".join(map(str, thieu)))
        return 1

    try:
        import yaml  # type: ignore
    except ImportError:
        print("Thiếu pyyaml: chạy 'python -m pip install pyyaml' rồi thử lại.")
        return 1

    # 1. repo sạch, đúng nhánh
    if git("rev-parse", "--git-dir").returncode != 0:
        print(f"{KIT} không phải repo git: không cập nhật được. Kéo repo lõi bằng git clone (CAI-DAT.md mục 1).")
        return 1
    nhanh = git("symbolic-ref", "--short", "-q", "HEAD").stdout.strip()
    if not a.khong_keo and nhanh != a.nhanh:
        print(f"Repo lõi đang ở nhánh '{nhanh or '(detached)'}', máy chạy dự án chỉ theo '{a.nhanh}'.\n"
              f"Chuyển về: git -C {KIT} switch {a.nhanh}  rồi chạy lại.")
        return 1
    sua = git("status", "--porcelain", "--untracked-files=no").stdout.strip()
    if sua:
        print("Repo lõi ở máy này có file bị sửa cục bộ, dừng để không mất bản sửa:")
        in_lui(sua, "  ")
        print("Repo ở máy chạy dự án chỉ kéo về. Sửa kit thì làm qua Tony (bot) trên nhánh rồi PR (CAP-NHAT.md).\n"
              f"Bản sửa không cần nữa thì: git -C {KIT} restore <file>.")
        return 1

    # 2. so bản
    head = git("rev-parse", "HEAD").stdout.strip()
    dich, moi_commit = head, 0
    if not a.khong_keo:
        f = git("fetch", "--quiet", "origin")
        if f.returncode != 0:
            print("CẢNH BÁO: git fetch lỗi, dùng bản đã có trên máy.")
            in_lui(f.stderr.strip(), "  ")
        r = git("rev-parse", "--verify", "-q", a.den)
        if r.returncode != 0:
            print(f"Không thấy ref '{a.den}'.")
            return 1
        dich = r.stdout.strip()
        if git("merge-base", "--is-ancestor", "HEAD", dich).returncode != 0:
            print(f"Repo ở máy có commit không nằm trên {a.den}: không kéo thẳng được (ff-only). Anh xem lại nhánh.")
            return 1
        moi_commit = int(git("rev-list", "--count", f"HEAD..{dich}").stdout.strip() or 0)

    pb_moi = git("show", f"{dich}:VERSION").stdout.strip() or phien_ban.doc_phien_ban(KIT)
    van_ban_log = git("show", f"{dich}:CHANGELOG.md").stdout
    hs_doc = {p: (yaml.safe_load(p.read_text(encoding="utf-8")) or {}) for p in ho_so}
    da_cai = {p: phien_ban.doc_da_cai(a.home, str(hs_doc[p].get("du_an", "")).strip()) for p in ho_so}
    pb_cu = min((str(d.get("phien_ban", "0")) for d in da_cai.values()), key=phien_ban.so)

    print(f"Repo lõi: {KIT}")
    print(f"  bản trên máy: {phien_ban.doc_phien_ban(KIT)} ({head[:7]}), bản mới: {pb_moi} ({dich[:7]}), "
          f"{moi_commit} commit mới")
    for p in ho_so:
        d = da_cai[p]
        print(f"  {hs_doc[p].get('du_an', p.stem)}: đang cài "
              + (f"{d.get('phien_ban')} ({str(d.get('commit', ''))[:7]}, {d.get('ngay', '')})" if d else "chưa có dấu"))

    muc = phien_ban.changelog(KIT, pb_cu, pb_moi, van_ban=van_ban_log)
    if muc:
        print("\nThay đổi từ bản đang cài:")
        for _, nd in muc:
            in_lui(nd)
            print()
    if moi_commit:
        ds = git("diff", "--name-only", f"HEAD..{dich}").stdout.split()
        print("File đổi: " + ", ".join(nhom_file(ds)))
        if phien_ban.so(pb_moi) == phien_ban.so(phien_ban.doc_phien_ban(KIT)) and any(
                x.startswith(("bots/", "skills/", "kit/", "guidelines/")) for x in ds):
            print("CẢNH BÁO: có file của bot đổi mà VERSION không tăng. Vẫn cài được; báo Tony (bot) ghi CHANGELOG.")

    can_cai = a.cai_lai or moi_commit > 0 or any(
        str(da_cai[p].get("commit", "")) != head or not da_cai[p] for p in ho_so)
    if not can_cai:
        print("\nĐã mới nhất, không có gì để cài. (--cai-lai để cài lại.)")
        return 0
    if not a.that:
        print("\nXEM TRƯỚC: chưa ghi gì. Chạy lại với --that để kéo bản mới, migrate hồ sơ, cài lại.")
        return 0

    # 4. kéo về
    if moi_commit:
        m = git("merge", "--ff-only", "--quiet", dich)
        if m.returncode != 0:
            print("git merge --ff-only lỗi, dừng:")
            in_lui(m.stderr.strip(), "  ")
            return 1
        print(f"\nĐã kéo về {pb_moi} ({dich[:7]}).")

    # 5. từng hồ sơ, bằng mã mới
    loi = 0
    mo_lai: list[str] = []
    for p in ho_so:
        print(f"\n== {p}")
        for ten, ts, bat_buoc in (
            ("migrate_ho_so.py", ["--ho-so", str(p), "--that"], True),
            ("cai_dat.py", ["kiem", "--ho-so", str(p)], True),
            ("cai_dat.py", ["cai", "--ho-so", str(p), "--that", "--home", str(a.home)], True),
        ):
            rc, ra = chay_con(ten, ts, KIT)
            print(f"  $ {ten} {ts[0] if not ts[0].startswith('--') else ''}".rstrip())
            in_lui(ra)
            if rc != 0 and bat_buoc:
                print(f"  DỪNG hồ sơ này: {ten} báo lỗi. Sửa theo dòng LỖI ở trên rồi chạy lại cap_nhat.py.")
                loi += 1
                break
        else:
            hs = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            if hs.get("orca_bot"):
                rc, ra = chay_con("orca_bot.py", ["--ho-so", str(p), "--that", "--home", str(a.home)], KIT)
                print("  $ orca_bot.py")
                in_lui(ra)
            dau = phien_ban.doc_da_cai(a.home, str(hs.get("du_an", "")).strip())
            mo_lai += [f"{b} ({hs.get('du_an')})" for b in dau.get("bot", [])]
            if hs.get("orca_bot"):
                mo_lai.append(f"Orca Bot {', '.join(map(str, hs['orca_bot']))}: bấm New chat")

    # 6. báo
    print("\n" + ("XONG" if not loi else f"XONG, {loi} hồ sơ lỗi") + f": kit {phien_ban.doc_phien_ban(KIT)}.")
    if mo_lai:
        print("Mở chat mới cho các bot (phiên đang mở vẫn chạy bản cũ): " + "; ".join(mo_lai))
    tay = [d.split("**Anh làm tay:**", 1)[1].strip() for _, nd in muc for d in nd.splitlines() if "**Anh làm tay:**" in d]
    tay = [x for x in tay if x.lower().rstrip(".") != "không"]
    if tay:
        print("Anh làm tay theo CHANGELOG:")
        for x in tay:
            print("  - " + x)
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
