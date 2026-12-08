#!/usr/bin/env python3
"""Phiên bản kit, dấu đã cài trên máy, và lời nhắc đầu phiên khi bản đã cài cũ hơn repo.

    python kit/phien_ban.py               in phiên bản kit và commit hiện tại
    python kit/phien_ban.py nhac          dùng làm hook SessionStart của Claude Code (lệnh cài tự thêm):
                                          phiên mở trong thư mục của một bot đã cài mà bản cài cũ hơn repo
                                          thì in một dòng nhắc; ngoài thư mục bot thì im lặng.

Dấu đã cài: ~/.claude/tony-agents/<du_an>/da-cai.json, do kit/cai_dat.py (cai --that) và kit/orca_bot.py ghi.
Hook không gọi mạng, không ghi gì, lỗi gì cũng im lặng để không làm hỏng phiên.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

KIT = Path(__file__).resolve().parent.parent
RE_LENH_NHAC = re.compile(r"phien_ban\.py\"?\s+nhac")   # dấu để nhận ra hook của kit trong settings.json
RE_MUC = re.compile(r"^##\s+(\d+(?:\.\d+)*)\b.*$", re.M)


def doc_phien_ban(kit: Path = KIT) -> str:
    try:
        return (kit / "VERSION").read_text(encoding="utf-8").strip() or "0"
    except OSError:
        return "0"


def so(pb: str) -> tuple[int, ...]:
    try:
        return tuple(int(x) for x in str(pb).strip().split("."))
    except ValueError:
        return (0,)


def commit(kit: Path = KIT, ref: str = "HEAD") -> str:
    try:
        return subprocess.run(["git", "-C", str(kit), "rev-parse", "--verify", "-q", ref],
                              capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def changelog(kit: Path = KIT, tu: str = "0", den: str | None = None, van_ban: str | None = None
              ) -> list[tuple[str, str]]:
    """Các mục (phiên bản, nội dung) trong CHANGELOG.md với tu < phiên bản <= den, mới nhất trước.
    van_ban: nội dung CHANGELOG đọc sẵn (ví dụ của commit chưa kéo về); trống thì đọc file trong kit."""
    if van_ban is None:
        try:
            van_ban = (kit / "CHANGELOG.md").read_text(encoding="utf-8")
        except OSError:
            return []
    t = van_ban
    den = den or doc_phien_ban(kit)
    ds = list(RE_MUC.finditer(t))
    kq = []
    for i, m in enumerate(ds):
        pb = m.group(1)
        if so(tu) < so(pb) <= so(den):
            cuoi = ds[i + 1].start() if i + 1 < len(ds) else len(t)
            kq.append((pb, t[m.start():cuoi].strip()))
    return kq


# ---------------------------------------------------------------- dấu đã cài

def file_da_cai(home: Path, du_an: str) -> Path:
    return home / ".claude" / "tony-agents" / du_an / "da-cai.json"


def doc_da_cai(home: Path, du_an: str) -> dict:
    try:
        return json.loads(file_da_cai(home, du_an).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def ghi_da_cai(home: Path, du_an: str, **truong) -> Path:
    f = file_da_cai(home, du_an)
    cu = doc_da_cai(home, du_an)
    cu.update(truong)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(cu, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return f


def dau_cai_moi(kit: Path, ho_so: Path, thu_muc: list[Path], bot: list[str]) -> dict:
    return {
        "phien_ban": doc_phien_ban(kit),
        "commit": commit(kit),
        "ngay": datetime.now().isoformat(timespec="seconds"),
        "kit": kit.as_posix(),
        "ho_so": ho_so.resolve().as_posix(),
        "thu_muc": sorted({p.resolve().as_posix() for p in thu_muc}),
        "bot": bot,
        "python": Path(sys.executable).as_posix(),
    }


# ---------------------------------------------------------------- hook đầu phiên

def lenh_hook(kit: Path = KIT) -> str:
    py = Path(sys.executable).as_posix()
    return f'"{py}" "{(kit / "kit" / "phien_ban.py").as_posix()}" nhac'


def them_hook(settings: Path, lenh: str, that: bool) -> str:
    """Thêm (hoặc thay) hook SessionStart của kit vào settings.json của người dùng, giữ nguyên mọi thứ khác.
    Trả câu mô tả bước làm; chuỗi bắt đầu bằng 'CẢNH BÁO' khi không ghi được."""
    if settings.exists():
        try:
            cfg = json.loads(settings.read_text(encoding="utf-8") or "{}")
        except ValueError:
            return f"CẢNH BÁO {settings} không phải JSON hợp lệ: không thêm hook nhắc bản mới, anh xem lại file"
        if not isinstance(cfg, dict):
            return f"CẢNH BÁO {settings} không phải object JSON: không thêm hook nhắc bản mới"
    else:
        cfg = {}
    hooks = cfg.setdefault("hooks", {})
    nhom = hooks.setdefault("SessionStart", [])
    if not isinstance(hooks, dict) or not isinstance(nhom, list):
        return f"CẢNH BÁO {settings}: khối hooks có dạng lạ, không thêm hook nhắc bản mới"
    moi = {"hooks": [{"type": "command", "command": lenh, "timeout": 10}]}
    giu = [n for n in nhom if not any(RE_LENH_NHAC.search(str(h.get("command", "")))
                                      for h in (n.get("hooks", []) if isinstance(n, dict) else []))]
    if len(giu) == len(nhom) - 1 and moi in nhom:
        return f"giữ nguyên  hook nhắc bản mới trong {settings}"
    hooks["SessionStart"] = giu + [moi]
    if that:
        settings.parent.mkdir(parents=True, exist_ok=True)
        if settings.exists():
            luu = settings.with_name(settings.name + ".truoc-tony-agents")
            if not luu.exists():
                luu.write_text(settings.read_text(encoding="utf-8"), encoding="utf-8")
        settings.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return f"thêm hook  nhắc bản mới (SessionStart) vào {settings}"


def _nam_trong(con: Path, cha: str) -> bool:
    try:
        con.relative_to(Path(cha))
        return True
    except ValueError:
        return False


def model_khop(mong: str, dang: str) -> bool:
    """'opus' khớp 'claude-opus-5-5'; tên đầy đủ thì so đúng (bỏ hậu tố như [1m])."""
    mong, dang = mong.strip().lower(), dang.strip().lower().split("[")[0]
    if not mong or not dang:
        return True
    return mong == dang or (mong in ("opus", "sonnet", "haiku", "fable") and mong in dang)


def nhac_phien(d: dict, cwd: Path, nguon: str, model: str) -> list[str]:
    """Nhắc theo phiên (retro 07/12/2026): sau khi nén thì đọc lại trạng thái; phiên mở sai model thì báo anh."""
    cau = []
    if nguon == "compact":
        cau.append("[tony_agents] Ngữ cảnh vừa được nén. Trước khi làm tiếp: đọc lại khối \"Nối phiên\" trong "
                   "TRANG-THAI.md của việc đang làm và phiếu đang mở trong thư mục bàn giao; chi tiết đã chốt lấy từ file, "
                   "không từ trí nhớ. Làm xong bước đang dở thì ghi Nối phiên và báo anh mở phiên mới, không làm tiếp "
                   "tới lần nén thứ hai (luật chung 18).")
    if model and nguon in ("startup", "clear", "resume", ""):
        bang = d.get("model_theo_thu_muc") or {}
        khop = sorted((tm for tm in bang if _nam_trong(cwd, tm)), key=len)
        mong = bang[khop[-1]] if khop else ""      # thư mục sâu nhất chứa cwd
        if mong and not model_khop(mong, model):
            cau.append(f"[tony_agents] Phiên này chạy model {model}, hồ sơ chọn {mong} cho bot ở thư mục này. "
                       f"Nhắc anh ngay đầu câu trả lời: gõ `/model {mong}` (hoặc mở lại bằng kit/mo_phien.py).")
    return cau


def nhac_ho_so(d: dict, f_da_cai: Path) -> list[str]:
    """Kit 1.4: bot đọc bản cắt hồ sơ do lệnh cài sinh; hồ sơ gốc sửa sau lần cài cuối thì bản cắt đã cũ."""
    try:
        ho_so = Path(d.get("ho_so", ""))
        if not d.get("ho_so") or ho_so.stat().st_mtime <= f_da_cai.stat().st_mtime + 1:
            return []
    except OSError:
        return []
    lenh = f"{d.get('python', 'python3')} {d.get('kit', '<kit>')}/kit/cai_dat.py cai --ho-so {ho_so.as_posix()} --that"
    return [f"[tony_agents] Hồ sơ dự án đã sửa sau lần cài cuối: bản cắt hồ sơ của bot có thể cũ. "
            f"Nhắc anh ngay đầu câu trả lời: chạy `{lenh}`; trong lúc chờ, trường vừa đổi thì đọc ở hồ sơ gốc."]


def nhac(home: Path, cwd: Path, nguon: str = "", model: str = "") -> str:
    """Câu nhắc cho phiên mở ở cwd, hoặc chuỗi rỗng."""
    goc = home / ".claude" / "tony-agents"
    cwd = cwd.resolve()
    cau = []
    for f in sorted(goc.glob("*/da-cai.json")) if goc.is_dir() else []:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        thu_muc = list(d.get("thu_muc", [])) + list(d.get("thu_muc_orca", []))
        if not any(_nam_trong(cwd, t) for t in thu_muc):
            continue
        cau += nhac_phien(d, cwd, nguon, model)
        cau += nhac_ho_so(d, f)
        kit = Path(d.get("kit", ""))
        if not (kit / "VERSION").is_file():
            continue
        repo, da_cai = doc_phien_ban(kit), str(d.get("phien_ban", "0"))
        du_an = f.parent.name
        lenh = f"{d.get('python', 'python3')} {kit.as_posix()}/kit/cap_nhat.py --ho-so {d.get('ho_so', '<hồ sơ>')} --that"
        if so(repo) > so(da_cai):
            cau.append(f"[tony_agents] Dự án {du_an}: máy đang cài kit {da_cai}, repo đã có {repo}. "
                       f"Nhắc anh ngay đầu câu trả lời: chạy `{lenh}` rồi mở chat mới.")
        elif so(repo) < so(da_cai):
            cau.append(f"[tony_agents] Dự án {du_an}: bản đã cài ({da_cai}) mới hơn repo ({repo}). "
                       "Nhắc anh kiểm nhánh của repo lõi.")
        else:
            moi = commit(kit, "refs/remotes/origin/main")
            if moi and moi != commit(kit) and d.get("commit") and moi != d.get("commit"):
                cau.append(f"[tony_agents] Dự án {du_an}: repo lõi đã fetch có commit mới trên origin/main "
                           f"chưa kéo về. Nhắc anh chạy `{lenh}` khi tiện.")
    return "\n".join(cau)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["nhac"]:
        try:
            # Claude Code gửi JSON của phiên qua stdin; cwd nằm trong đó
            cwd, nguon, model = Path.cwd(), "", ""
            if not sys.stdin.isatty():
                try:
                    vao = json.loads(sys.stdin.read() or "{}")
                    cwd = Path(vao.get("cwd") or cwd)
                    nguon = str(vao.get("source") or "")
                    m = vao.get("model")
                    model = str((m.get("id") or m.get("display_name") or "") if isinstance(m, dict) else (m or ""))
                except (ValueError, AttributeError):
                    pass
            home = Path(argv[argv.index("--home") + 1]) if "--home" in argv else Path.home()
            cau = nhac(home, cwd, nguon, model)
            if cau:
                print(cau)
        except Exception:  # noqa: BLE001 — hook không bao giờ được làm hỏng phiên
            pass
        return 0
    print(f"tony_agents {doc_phien_ban()} ({commit()[:7] or 'không rõ commit'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
