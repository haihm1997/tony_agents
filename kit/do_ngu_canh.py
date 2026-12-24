#!/usr/bin/env python3
"""Đo phần mỗi bot nạp vào ngữ cảnh lúc mở phiên, trên chính máy dự án (kit 1.4, anh chốt 08/12/2026).

Đếm ký tự của: CLAUDE.md (và CLAUDE.local.md, file @import) mà Claude Code tự nạp ở thư mục làm việc và các thư mục
cha; các file CLAUDE.md của bot bảo đọc đầu phiên (luật chung, ma trận, danh bạ, hồ sơ cắt, bài học, TRANG-THAI.md);
phần lưu ý chờ duyệt hook đầu phiên in ra (kit 1.10, kit/luu_y.py, trần khoảng 450 token);
và mô tả của các skill bot thấy. Đổi ra token theo tỷ lệ khoảng 2,2 ký tự tiếng Việt mỗi token (sai số ±25%;
số chính xác: gõ /context trong phiên của bot).
Đường dẫn thư mục của máy (repo lõi, thư mục nhà, thư mục dự án) tính cố định 30 ký tự mỗi chỗ, để cùng một bản kit ra
cùng kết luận trên mọi máy (kit 1.16.1).

    python3 kit/do_ngu_canh.py --ho-so <hồ sơ>                  # bảng tóm tắt mọi bot đang bật
    python3 kit/do_ngu_canh.py --ho-so <hồ sơ> --chi-tiet       # thêm từng file
    python3 kit/do_ngu_canh.py --ho-so <hồ sơ> --bot vision

Ngân sách: `ngan_sach_nap` của hồ sơ (token, mặc định 40000) cho phần CLAUDE.md và file đọc đầu phiên. Vượt thì dọn lịch sử
việc đã đóng trước; không rút chữ của luật và vai để cho vừa (kit 1.17, anh chốt 25/12/2026). Hồ sơ còn ghi 15000 là mặc định
cũ của mẫu, tính như 40000.
Mã thoát: 0 mọi bot trong ngân sách, 1 có bot vượt, 2 hồ sơ lỗi.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location("cai_dat", Path(__file__).resolve().parent / "cai_dat.py")
cai_dat = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("cai_dat", cai_dat)
_spec.loader.exec_module(cai_dat)

_spec_v = importlib.util.spec_from_file_location("viec", Path(__file__).resolve().parent / "viec.py")
viec = importlib.util.module_from_spec(_spec_v)
_spec_v.loader.exec_module(viec)

_spec_ly = importlib.util.spec_from_file_location("luu_y", Path(__file__).resolve().parent / "luu_y.py")
luu_y = importlib.util.module_from_spec(_spec_ly)
_spec_ly.loader.exec_module(luu_y)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

KY_TU_MOI_TOKEN = 2.2
NGAN_SACH_MAC_DINH = 40000   # khoảng 7% ngưỡng phiên 600 nghìn của Opus
NGAN_SACH_CU = 15000         # mặc định trước kit 1.17, mẫu hồ sơ ghi sẵn vào hồ sơ của từng máy
NGAN_SACH_LOI = 20000        # trần phần luật và vai của kit, khi chưa có dữ liệu dự án; bộ test giữ
KY_TU_MOI_GOC = 30
RE_IMPORT = re.compile(r"(?:^|\s)@(~?[\w./\\:\-]+\.md)\b")
RE_DUONG_DAN = re.compile(r"`([^`\n]+?\.(?:md|yaml|yml))`")


def token(ky_tu: int) -> int:
    return round(ky_tu / KY_TU_MOI_TOKEN)


def doc(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def goc_may(hs: dict, ho_so: Path | None, home: Path) -> list[str]:
    """Các thư mục gốc của máy có thể nằm trong file nạp, dài trước ngắn sau để thư mục con được thay trước thư mục cha."""
    tm = hs.get("thu_muc") if isinstance(hs.get("thu_muc"), dict) else {}
    ds = [cai_dat.KIT, home, *(Path(v).expanduser() for v in tm.values() if isinstance(v, str) and v.strip()),
          cai_dat.thu_muc_ban_giao(hs), cai_dat.thu_muc_bai_hoc(hs),
          *(cai_dat.thu_muc_lam_viec(hs, b) for b in cai_dat.BOT if cai_dat.bot_bat(hs, b))]
    if ho_so:
        ds.append(ho_so.absolute().parent)
    ra = set()
    for p in ds:
        if p.is_absolute() and p != Path(p.anchor):
            for q in (p, p.resolve()):
                ra |= {str(q), q.as_posix()}
    return sorted(ra, key=lambda x: (-len(x), x))


def dem_ky_tu(chu: str, goc: list[str]) -> int:
    """Số ký tự của file nạp, mỗi thư mục gốc của máy tính KY_TU_MOI_GOC ký tự."""
    if not goc:
        return len(chu)
    mau = re.compile("(?:" + "|".join(re.escape(g) for g in goc) + r")(?![\w.-])")
    return len(mau.sub("x" * KY_TU_MOI_GOC, chu))


def file_tu_nap(tm: Path, home: Path, ten: tuple[str, ...]) -> list[Path]:
    """File ngữ cảnh agent tự nạp: ở thư mục làm việc và mọi thư mục cha, cộng file người dùng, cộng @import."""
    ds: list[Path] = []
    for d in [tm, *tm.parents]:
        ds += [d / t for t in ten if (d / t).is_file()]
    nguoi_dung = home / ".claude" / "CLAUDE.md"
    if "CLAUDE.md" in ten and nguoi_dung.is_file():
        ds.append(nguoi_dung)
    da, hang = [], list(ds)
    while hang:
        p = hang.pop(0)
        if p.resolve() in {x.resolve() for x in da}:
            continue
        da.append(p)
        for m in RE_IMPORT.finditer(doc(p)):
            raw = m.group(1)
            q = Path(raw.replace("~", str(home), 1)) if raw.startswith("~") else (p.parent / raw)
            if q.is_file() and len(da) < 30:
                hang.append(q)
    return da


def file_doc_dau_phien(vai: str, tm: Path) -> list[Path]:
    """Đường dẫn trong dòng "Đầu mỗi phiên" của CLAUDE.md đã sinh (đường dẫn tuyệt đối, hoặc tương đối với tm)."""
    dong = next((d for d in vai.splitlines() if d.startswith("Đầu mỗi phiên")), "")
    ds = []
    for m in RE_DUONG_DAN.finditer(dong):
        p = Path(m.group(1))
        p = p if p.is_absolute() else tm / p
        if p.is_file():
            ds.append(p)
    return ds


def mo_ta_skill(thu_muc: Path) -> tuple[int, int]:
    """(số skill, tổng ký tự name + description) của các skill trong một thư mục skills."""
    so = ky_tu = 0
    if not thu_muc.is_dir():
        return 0, 0
    for f in sorted(thu_muc.glob("*/SKILL.md")):
        phan = doc(f).split("---")
        if len(phan) >= 3:
            so += 1
            ky_tu += len(phan[1])
    return so, ky_tu


def do_bot(hs: dict, bot: str, home: Path, ho_so: Path | None = None) -> dict:
    goc = goc_may(hs, ho_so, home)
    tm = cai_dat.thu_muc_lam_viec(hs, bot)
    gemini = bot == "friday" and cai_dat.friday_agent(hs) != "claude"
    ten_ngu_canh = ("AGENTS.md", "GEMINI.md") if gemini else ("CLAUDE.md", "CLAUDE.local.md")
    tu_nap = file_tu_nap(tm, home, ten_ngu_canh)
    if bot == "bot_prism":
        vai = doc(home / ".claude" / "tony-agents" / str(cai_dat.lay(hs, "du_an")) / "bot-prism.md")
    elif bot == "tony":
        vai = doc(tm / "CLAUDE.local.md")
    else:
        vai = doc(tm / ("AGENTS.md" if gemini else "CLAUDE.md"))
    if not any(d.startswith("Đầu mỗi phiên") for d in vai.splitlines()):
        # dự án có CLAUDE.md riêng nạp vai của kit bằng @import (kit 1.17: trước đó bỏ sót luật chung, ma trận của Vision)
        vai = next((n for n in map(doc, tu_nap) if any(d.startswith("Đầu mỗi phiên") for d in n.splitlines())), vai)
    doc_dau = [p for p in file_doc_dau_phien(vai, tm) if p.resolve() not in {x.resolve() for x in tu_nap}]
    them = []
    if (tm / "TRANG-THAI.md").is_file():
        them.append(tm / "TRANG-THAI.md")
    if bot == "vision":
        # bot chỉ đọc việc đang mở; việc đã đóng không tính (kit 1.17)
        viec_jarvis = cai_dat.thu_muc_bot(hs, "jarvis") / "viec"
        them += [p for p in sorted(cai_dat.thu_muc_ban_giao(hs).glob("*/TRANG-THAI.md"))
                 if not viec.dau_dong(p.parent) and not viec.dau_dong(viec_jarvis / p.parent.name)]
    if bot == "jarvis":
        them += [p for p in sorted((tm / "viec").glob("*/KE-HOACH.md")) if not viec.dau_dong(p.parent)]
        vtt = cai_dat.thu_muc_ban_giao(hs) / "_viec-truc-tiep.md"
        if vtt.is_file():
            them.append(vtt)
    doc_dau += [p for p in them if p.resolve() not in {x.resolve() for x in doc_dau + tu_nap}]
    nha_skill = [home / ".claude" / "skills", tm / ".claude" / "skills"]
    if gemini:
        nha_skill = [home / ".agents" / "skills"]
    so_skill = ky_tu_skill = 0
    for d in nha_skill:
        s, k = mo_ta_skill(d)
        so_skill, ky_tu_skill = so_skill + s, ky_tu_skill + k
    file_ds = [(p, dem_ky_tu(doc(p), goc)) for p in tu_nap + doc_dau]
    if not gemini:
        # kit 1.10 (V14): lưu ý chờ duyệt hook SessionStart in vào ngữ cảnh; đo đúng phần sẽ nạp
        ly = luu_y.in_luu_y(cai_dat.thu_muc_bai_hoc(hs), bot)
        if ly:
            file_ds.append((Path(cai_dat.thu_muc_bai_hoc(hs)) / f"{luu_y.TEN_FILE.get(bot, bot)}.md (lưu ý, hook)",
                            dem_ky_tu(ly, goc)))
    kt_nap = sum(k for _, k in file_ds)
    return {"bot": bot, "thu_muc": tm, "file": file_ds, "ky_tu_nap": kt_nap, "so_skill": so_skill,
            "ky_tu_skill": ky_tu_skill, "token_nap": token(kt_nap), "token_skill": token(ky_tu_skill)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đo phần mỗi bot nạp vào ngữ cảnh lúc mở phiên")
    ap.add_argument("--ho-so", type=Path, required=True)
    ap.add_argument("--bot", help="mã bot cách nhau dấu phẩy; trống = mọi bot đang bật")
    ap.add_argument("--chi-tiet", action="store_true", help="in từng file")
    ap.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    try:
        hs = cai_dat.doc_ho_so(a.ho_so)
    except OSError as e:
        print(f"Không đọc được hồ sơ {a.ho_so}: {e}")
        return 2
    chi = [x.strip() for x in a.bot.split(",")] if a.bot else None
    ngan_sach = int(cai_dat.lay(hs, "ngan_sach_nap", NGAN_SACH_MAC_DINH) or NGAN_SACH_MAC_DINH)
    if ngan_sach == NGAN_SACH_CU:
        ngan_sach = NGAN_SACH_MAC_DINH
    ds = [b for b in cai_dat.BOT if cai_dat.bot_bat(hs, b) and (not chi or b in chi)]
    if not ds:
        print("Không có bot nào để đo (kiểm bot_bat hoặc --bot).")
        return 2
    print(f"Phần nạp đầu phiên (≈ token, {KY_TU_MOI_TOKEN} ký tự/token, ±25%; ngân sách {ngan_sach} token):\n")
    print(f"{'Bot':26} {'File nạp':>9} {'≈ token':>8} {'Skill thấy':>10} {'≈ token':>8}  Ghi chú")
    vuot = 0
    for bot in ds:
        r = do_bot(hs, bot, a.home, a.ho_so)
        ghi_chu = ""
        if r["token_nap"] > ngan_sach:
            vuot += 1
            ghi_chu = "VƯỢT ngân sách"
        if not r["file"]:
            ghi_chu = "không thấy file nào: đã cài trên máy này chưa?"
        print(f"{cai_dat.TEN_DAY_DU[bot]:26} {r['ky_tu_nap']:>9} {r['token_nap']:>8} {r['so_skill']:>10} "
              f"{r['token_skill']:>8}  {ghi_chu}")
        if a.chi_tiet:
            for p, k in sorted(r["file"], key=lambda x: -x[1]):
                print(f"    {k:>7} ký tự  {p}")
    print("\nChưa tính: nền Claude Code (system prompt, công cụ; thường 15–25 nghìn token) và thân skill bot gọi "
          "trong phiên (ban-giao-bot khoảng 4 nghìn token).")
    if vuot:
        print(f"{vuot} bot vượt ngân sách: chạy lại với --chi-tiet để xem file nào lớn. TRANG-THAI.md lớn thì chạy "
              "kit/gon_trang_thai.py --ho-so <hồ sơ> --that; file khác thì gửi Tony (bot). Không rút luật hay vai để cho vừa; muốn bớt câu nào thì đưa anh duyệt đúng câu đó.")
    return 1 if vuot else 0


if __name__ == "__main__":
    sys.exit(main())
