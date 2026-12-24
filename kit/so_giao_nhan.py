#!/usr/bin/env python3
"""Sổ giao nhận: mọi tin `orchestration send | reply | worker_done` đi qua lệnh bọc được ghi tự động (kit 1.16).

Vì sao: kiem_treo.py chỉ thấy phiếu trả dạng file. Bot trả bằng `reply` hay một tin không kèm file thì phiếu bị báo
treo mãi; ngược lại không ai biết một câu trả lời của anh đã tới bot hay chưa. Bot cũng không nhớ ghi các số đo
`so-tang`, `treo-phut` (sổ tuần trống ở cả hai máy, retro 24/12/2026). `orca_gui.py` gọi module này sau mỗi lần gửi
thành công, bot không phải làm gì thêm.

Sổ: `<thư mục bàn giao>/SO-GIAO-NHAN.jsonl`, mỗi dòng một tin: luc, lenh, tu, den, loai, viec, phieu, so_phieu,
tra_loi_phieu, tra_loi_tin, tin, tieu_de. Chỉ thêm. Không ghi thân tin.

    python3 <kit>/kit/so_giao_nhan.py --ho-so <hồ sơ> xem [--viec <việc>] [--gan 20]

Tìm dự án theo dấu đã cài (`~/.claude/tony-agents/<dự án>/da-cai.json`): thư mục phiên đang chạy, rồi đường dẫn phiếu.
Không tìm được thì không ghi, không báo lỗi: ghi sổ không bao giờ được làm hỏng lần gửi.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


sys.path.insert(0, str(Path(__file__).resolve().parent))
import viec as viec_  # noqa: E402

TEN_SO = "SO-GIAO-NHAN.jsonl"
RE_TIN = re.compile(r'"(?:messageId|message_id)"\s*:\s*"([^"]+)"')
RE_DUONG_PHIEU = re.compile(r"((?:[A-Za-z]:)?[^\s\"'`<>()\[\],;]*[/\\]\d{2,3}-[a-z0-9-]+-den-[a-z0-9-]+\.md)")
RE_SO_PHIEU = re.compile(r"phiếu\s+(\d{1,3})\b", re.I)


def _nam_trong(con: Path, cha: str) -> int:
    """Độ dài đường dẫn cha khi `con` nằm trong đó, 0 khi không."""
    try:
        c = Path(cha).expanduser().resolve()
        con.relative_to(c)
        return len(c.as_posix())
    except (ValueError, OSError):
        return 0


def tim_du_an(cwd: Path, phieu: Path | None = None, home: Path | None = None) -> tuple[dict, str]:
    """(dấu đã cài của dự án, mã bot theo thư mục phiên); ({}, "") khi không biết."""
    goc = (home or Path.home()) / ".claude" / "tony-agents"
    tot, diem, bot = {}, 0, ""
    for f in sorted(goc.glob("*/da-cai.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not d.get("ban_giao"):
            continue                                     # máy chưa cài lại từ bản 1.16
        for ma, tm in [*(d.get("thu_muc_bot") or {}).items(), *(d.get("nha_orca") or {}).items()]:
            n = _nam_trong(cwd, tm)
            if n > diem:
                tot, diem, bot = d, n, ma
        for tm in [d["ban_giao"], *(d.get("thu_muc") or []), *(d.get("thu_muc_orca") or [])]:
            n = _nam_trong(cwd, tm)
            if n > diem:
                tot, diem, bot = d, n, ""
            if phieu is not None and not tot and _nam_trong(phieu, tm):
                tot = d
    return tot, bot


def file_so(ban_giao: Path) -> Path:
    return ban_giao / TEN_SO


def doc_so(ban_giao: Path) -> list[dict]:
    ra = []
    for d in viec_.doc(file_so(ban_giao)).splitlines():
        try:
            x = json.loads(d)
        except ValueError:
            continue
        if isinstance(x, dict) and x.get("luc"):
            ra.append(x)
    return ra


def giay(luc: str) -> float:
    try:
        return datetime.strptime(luc, "%Y-%m-%d %H:%M:%S").timestamp()
    except ValueError:
        return 0.0


def co(tham_so: list[str], ten: str) -> str:
    """Giá trị của cờ `--x v` hay `--x=v`; rỗng khi không có."""
    for i, t in enumerate(tham_so):
        if t == ten and i + 1 < len(tham_so):
            return tham_so[i + 1]
        if t.startswith(ten + "="):
            return t.split("=", 1)[1]
    return ""


def phieu_trong_tin(tham_so: list[str]) -> Path | None:
    """File phiếu của tin: `--body-file`, rồi đường dẫn phiếu có thật nhắc trong thân hay tiêu đề."""
    f = co(tham_so, "--body-file")
    if f and f != "-":
        p = Path(f).expanduser()
        if viec_.RE_PHIEU.match(p.name):
            return p.resolve()
    for m in RE_DUONG_PHIEU.finditer(co(tham_so, "--body") + " " + co(tham_so, "--subject")):
        p = Path(m.group(1)).expanduser()
        if p.is_file():
            return p.resolve()
    return None


def ten_bot(chu: str) -> str:
    """Mã bot thống nhất (`dum-e`) từ tên hiển thị, mã hồ sơ (`dum_e`) hay địa chỉ `bot:Jarvis`."""
    x = str(chu or "").split(" --")[0].removeprefix("bot:").split("·")[0].strip().lower()
    return re.sub(r"[\s_]+", "-", x)


def bot_nhan(den: str, ban_giao: Path) -> str:
    """Mã bot của địa chỉ nhận: `bot:<tên>`, hay handle tra trong DANH-BA-PANE.json."""
    if den.startswith("bot:"):
        return ten_bot(den)
    try:
        for ma, d in json.loads(viec_.doc(ban_giao / "DANH-BA-PANE.json") or "{}").items():
            if den and den in (d.get("gui_toi"), d.get("handle"), d.get("session_id"),
                               f"orca_session_id:{d.get('orca_session_id')}"):
                return ten_bot(ma)
    except (ValueError, AttributeError):
        pass
    return ""


def ghi(tham_so: list[str], dau_ra: str, cwd: Path | None = None, home: Path | None = None) -> dict | None:
    """Ghi một dòng cho lần gửi vừa xong. `tham_so`: tham số bot viết (trước khi thay --body-file)."""
    phieu = phieu_trong_tin(tham_so)
    du_an, bot = tim_du_an((cwd or Path.cwd()).resolve(), phieu, home)
    if not du_an:
        return None
    bg = Path(du_an["ban_giao"])
    fm = viec_.front_matter(phieu) if phieu else {}
    lenh = tham_so[1].replace("_", "-") if len(tham_so) > 1 else ""
    den = co(tham_so, "--to")
    tieu_de = co(tham_so, "--subject")
    m = RE_SO_PHIEU.search(tieu_de)
    tin = RE_TIN.search(dau_ra or "")
    x = {"luc": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "lenh": lenh, "tu": ten_bot(fm.get("tu") or bot),
         "den": den, "bot_nhan": ten_bot(fm.get("den", "")) or bot_nhan(den, bg), "loai": co(tham_so, "--type"),
         "viec": phieu.parent.name if phieu else "", "phieu": phieu.as_posix() if phieu else "",
         "so_phieu": viec_.so(fm.get("phieu") or (phieu.name.split("-", 1)[0] if phieu else "")),
         "tra_loi_phieu": viec_.so(fm.get("tra_loi_phieu", "")),
         "tra_loi_tin": (co(tham_so, "--id") if lenh == "reply" else ""), "tin": tin.group(1) if tin else "",
         "nhac_phieu": viec_.so(m.group(1)) if m else "", "tieu_de": tieu_de[:120]}
    bg.mkdir(parents=True, exist_ok=True)
    with file_so(bg).open("a", encoding="utf-8") as f:
        f.write(json.dumps(x, ensure_ascii=False) + "\n")
    return x


def da_tra(so_gn: list[dict], phieu: Path, so_phieu: str, bot: str, luc_giao: float) -> bool:
    """Phiếu đã có lời đáp trong sổ: reply đúng tin đã gửi phiếu; phiếu trả dẫn số; hay tin của bot nhận nhắc số phiếu
    hoặc cùng việc, sau lúc giao. `bot`: mã bot nhận phiếu."""
    viec = phieu.parent.name
    tin = {x["tin"] for x in so_gn if x.get("tin") and x.get("phieu") == phieu.as_posix()}
    for x in so_gn:
        if x.get("tra_loi_tin") and x["tra_loi_tin"] in tin:
            return True
        if x.get("tu") != ten_bot(bot) or giay(x["luc"]) < luc_giao:
            continue
        if x.get("viec") == viec and (x.get("tra_loi_phieu") == so_phieu or not x.get("tra_loi_phieu")):
            return True
        if not x.get("viec") and x.get("nhac_phieu") == so_phieu:
            return True
    return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ho-so", type=Path, required=True)
    sub = ap.add_subparsers(dest="lenh", required=True)
    x = sub.add_parser("xem")
    x.add_argument("--viec", default="")
    x.add_argument("--gan", type=int, default=20)
    a = ap.parse_args(argv)
    import cai_dat as cd
    ds = [d for d in doc_so(cd.thu_muc_ban_giao(cd.doc_ho_so(a.ho_so))) if not a.viec or d.get("viec") == a.viec]
    print(f"{len(ds)} tin" + (f" của {a.viec}" if a.viec else "") + (":" if ds else "."))
    for d in ds[-a.gan:]:
        print(f"  {d['luc']} {d.get('tu') or '?'} → {d.get('bot_nhan') or d.get('den') or d.get('tra_loi_tin') or '?'} "
              f"[{d.get('lenh')}] {d.get('viec')} {d.get('so_phieu')} {d.get('tieu_de')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
