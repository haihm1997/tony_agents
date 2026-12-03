#!/usr/bin/env python3
"""Cài bộ kit tony_agents cho một dự án (đợt 1: Vision, Bot PRISM; đợt 2: Foreign Minister, Karen · Giữ sổ;
đợt 3: Happy Hogan · Giám khảo, gói bàn giao dev, question pack, báo cáo tuần).

Hai lệnh:
    python kit/cai_dat.py kiem --ho-so <hồ sơ dự án .yaml>
        Kiểm hồ sơ và máy: trường bắt buộc, thư mục, Python, pyyaml, git, hook PRISM, Orca CLI.
    python kit/cai_dat.py cai --ho-so <hồ sơ dự án .yaml>          (chỉ in kế hoạch, không ghi)
    python kit/cai_dat.py cai --ho-so <hồ sơ dự án .yaml> --that   (ghi thật)
        - Sinh CLAUDE.md của Vision vào thư mục Phase 0.
        - Sinh hướng dẫn Bot PRISM vào ~/.claude/tony-agents/<du_an>/bot-prism.md và tạo
          CLAUDE.local.md trong repo PRISM (một dòng import), thêm vào .git/info/exclude.
        - Đợt 2, 3 (khi bot_bat bật): sinh CLAUDE.md của Foreign Minister, Karen, Happy Hogan vào thư mục riêng
          của từng bot (cạnh thư mục Phase 0, không nằm trong nó), tạo thư mục con và TRANG-THAI.md ban đầu.
          Happy Hogan có giam_khao.model thì tạo .claude/settings.json chọn model đó (chỉ lần đầu).
        - Chép skill của dùng chung và của các bot đang bật vào ~/.claude/skills/.
        - Tạo thư mục bàn giao.

Không ghi đè file không do kit sinh ra; gặp file như vậy thì ghi bản mới cạnh nó và báo.
Không chạy lệnh git ghi, không đụng file nào khác trong repo PRISM.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

KIT = Path(__file__).resolve().parent.parent
DAU_SINH = "<!-- sinh bởi tony_agents/kit/cai_dat.py; sửa mẫu trong repo lõi rồi chạy lại lệnh cài -->"
DAU_SKILL = ".tony-agents"
# bot (khoá trong bot_bat) → (thư mục bot trong kit, mặc định bật khi hồ sơ không ghi)
BOT = {
    "vision": ("vision", True),
    "bot_prism": ("bot-prism", True),
    "foreign_minister": ("foreign-minister", False),
    "karen": ("karen-giu-so", False),
    "happy_hogan": ("happy-hogan-giam-khao", False),
}
# bot chạy thường trực trong thư mục riêng, cạnh thư mục Phase 0 → tên hiển thị
BOT_RIENG = {
    "foreign_minister": "Foreign Minister",
    "karen": "Karen · Giữ sổ",
    "happy_hogan": "Happy Hogan · Giám khảo",
}
THU_MUC_CON = {
    "foreign_minister": ["hang-doi", "the", "soat-dor", "goi-ban-giao", "question-pack"],
    "karen": ["lo-ghi", "doi-chieu", "trang", "bao-cao-tuan"],
    "happy_hogan": ["cham", "de-xuat-luat"],
}
TRUONG_BAT_BUOC = ["du_an", "ten_hien_thi", "thu_muc.phase0"]
TRUONG_PRISM = ["thu_muc.repo_prism", "prism.nhanh_sprint", "prism.lenh_import", "commit.mau_subject"]


def doc_ho_so(p: Path) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError:
        sys.exit("Thiếu pyyaml: chạy 'python -m pip install pyyaml' rồi thử lại.")
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def lay(hs: dict, khoa: str, mac_dinh=""):
    cur = hs
    for k in khoa.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return mac_dinh
        cur = cur[k]
    return mac_dinh if cur is None else cur


def bot_bat(hs: dict, bot: str) -> bool:
    bat = lay(hs, "bot_bat", {}) or {}
    gt = bat.get(bot, BOT[bot][1]) if isinstance(bat, dict) else BOT[bot][1]
    if bot == "bot_prism":
        return bool(gt) and bool(lay(hs, "co_prism", False))
    return bool(gt)


def skill_nguon(hs: dict) -> list[Path]:
    ds = [KIT / "skills" / "ban-giao-bot"]
    for bot, (thu_muc, _) in BOT.items():
        goc = KIT / "bots" / thu_muc / "skills"
        if bot_bat(hs, bot) and goc.is_dir():
            ds += sorted(x for x in goc.iterdir() if x.is_dir())
    return ds


def thu_muc_bot(hs: dict, bot: str) -> Path:
    """Thư mục làm việc của bot chạy riêng (đợt 2, 3). Trống thì đặt cạnh thư mục Phase 0."""
    rieng = str(lay(hs, f"thu_muc.{bot}")).strip()
    if rieng:
        return Path(rieng)
    return Path(str(lay(hs, "thu_muc.phase0"))).parent / f"{lay(hs, 'du_an')}-{BOT[bot][0]}"


def nam_trong(con: Path, cha_str: str) -> bool:
    if not cha_str.strip():
        return False
    try:
        con.resolve().relative_to(Path(cha_str).resolve())
        return True
    except ValueError:
        return False


def thu_muc_ban_giao(hs: dict) -> Path:
    bg = lay(hs, "thu_muc.ban_giao")
    return Path(bg) if bg else Path(lay(hs, "thu_muc.phase0")) / "_ban-giao"


# ---------------------------------------------------------------- kiem

def kiem(hs: dict, duong_dan_ho_so: Path) -> int:
    dong: list[tuple[str, str, str]] = []

    def ghi(viec: str, ok: bool | None, ct: str = "") -> None:
        dong.append((viec, "ĐẠT" if ok else ("CẢNH BÁO" if ok is None else "LỖI"), ct))

    co_prism = bool(lay(hs, "co_prism", False))
    for k in TRUONG_BAT_BUOC + (TRUONG_PRISM if co_prism else []):
        ghi(f"Trường {k}", bool(str(lay(hs, k)).strip()), "" if str(lay(hs, k)).strip() else "đang trống")

    try:
        duong_dan_ho_so.resolve().relative_to(KIT)
        ghi("Hồ sơ nằm ngoài repo lõi", False, "chép hồ sơ ra ngoài repo, file đã điền không được commit")
    except ValueError:
        ghi("Hồ sơ nằm ngoài repo lõi", True)

    ghi("Python 3.10 trở lên", sys.version_info >= (3, 10), sys.version.split()[0])
    ghi("git có trên máy", shutil.which("git") is not None)

    p0 = Path(str(lay(hs, "thu_muc.phase0")))
    ghi("Thư mục Phase 0 tồn tại", p0.is_dir(), str(p0))
    mau = str(lay(hs, "thu_muc.mau_brief"))
    ghi("Mẫu brief tồn tại", Path(mau).is_file() if mau else None, mau or "chưa khai, Vision sẽ hỏi anh")

    if co_prism:
        repo = Path(str(lay(hs, "thu_muc.repo_prism")))
        ghi("Repo PRISM là repo git", (repo / ".git").exists(), str(repo))
        ghi("Hook PRISM cho Claude Code (.claude/settings.json)", (repo / ".claude" / "settings.json").is_file()
            or None, "không thấy; mở repo bằng Claude Code xem hook PRISM có nạp không")

    orca = os.environ.get("ORCA_CLI_COMMAND") or shutil.which("orca")
    ghi("Orca CLI", bool(orca) or None, orca or "không thấy lệnh orca: dùng cách bàn giao bằng file, hoặc mở terminal trong Orca rồi chạy lại")
    kenh = str(lay(hs, "kenh_trao_doi"))
    ghi("Kênh trao đổi", kenh in ("slack", "telegram") or None, kenh or "chưa chọn (checklist cài đặt dòng 3)")
    if kenh:
        ten_kenh = str(lay(hs, "kenh_ten")).strip()
        ghi("Tên kênh", bool(ten_kenh) or None, ten_kenh or "kenh_ten đang trống")
    if co_prism:
        lenh = [str(x) for x in (lay(hs, "prism.lenh_kiem", []) or [])]
        con_cho = [x for x in lenh if "<đường dẫn>" in x]
        ghi("Lệnh kiểm PRISM có đường dẫn thật", (not con_cho) if lenh else None,
            "; ".join(con_cho) if con_cho else ("" if lenh else "prism.lenh_kiem đang trống"))

    for bot, ten in BOT_RIENG.items():
        if not bot_bat(hs, bot):
            continue
        tm = thu_muc_bot(hs, bot)
        trong = [k for k in ("thu_muc.phase0", "thu_muc.repo_prism") if nam_trong(tm, str(lay(hs, k)))]
        ghi(f"Thư mục {ten} không nằm trong Phase 0 hay repo PRISM", not trong,
            f"{tm}" + (f" nằm trong {', '.join(trong)}: Claude Code sẽ nạp cả CLAUDE.md của thư mục cha" if trong else ""))

    if bot_bat(hs, "foreign_minister"):
        cach = str(lay(hs, "jira.cach_noi")).strip()
        ghi("Jira: cách nối", cach in ("orca", "mcp") or None,
            cach or "chưa nối: Foreign Minister chỉ nhận comment anh dán tay")
        if cach:
            ghi("Jira: JQL quét", bool(str(lay(hs, "jira.jql_quet")).strip()) or None,
                str(lay(hs, "jira.jql_quet")) or "jira.jql_quet đang trống, bot sẽ hỏi anh")
        ghi("Jira: tên của anh (ten_po)", bool(lay(hs, "jira.ten_po", []) or []) or None,
            "" if lay(hs, "jira.ten_po", []) else "trống: không lọc được comment của chính anh")
        ck = str(lay(hs, "dor.checklist")).strip()
        ghi("Checklist DoR", (Path(ck).is_file() if ck else None) if ck else None,
            ck or "dùng Checklist DoR bản 0 của kit (chờ anh duyệt)")

    if bot_bat(hs, "karen"):
        if lay(hs, "notion.dung", False):
            thieu = [k for k in ("so_quyet_dinh", "so_cau_hoi_mo", "so_action") if not str(lay(hs, f"notion.{k}")).strip()]
            ghi("Notion: link 3 sổ chính", not thieu or None, ("thiếu " + ", ".join(thieu)) if thieu else "")
        else:
            ghi("Notion", None, "notion.dung = false: Karen giữ sổ cục bộ trong thư mục của Karen")
        ct = str(lay(hs, "so_sach.cau_truc")).strip()
        if ct:
            ghi("Cấu trúc sổ riêng của dự án", Path(ct).is_file(), ct)
        if lay(hs, "notion.dung", False):
            ghi("Báo cáo tuần: trang Notion", bool(str(lay(hs, "bao_cao_tuan.trang_bao_cao")).strip()) or None,
                str(lay(hs, "bao_cao_tuan.trang_bao_cao")) or "trống: Karen chỉ giữ bản nháp trong thư mục")
        ghi("Báo cáo tuần: mục tiêu", bool(lay(hs, "bao_cao_tuan.muc_tieu", []) or []) or None,
            "" if lay(hs, "bao_cao_tuan.muc_tieu", []) else "trống: Karen sẽ hỏi anh ở báo cáo đầu tiên")

    if bot_bat(hs, "foreign_minister"):
        sk = str(lay(hs, "story.skill_du_an")).strip()
        ghi("Skill story Jira của dự án", bool(sk) or None,
            sk or "trống: Foreign Minister soạn story theo khung v0.2 của kit")

    if bot_bat(hs, "happy_hogan"):
        nguong = lay(hs, "giam_khao.nguong", 85)
        ghi("Giám khảo: ngưỡng", isinstance(nguong, (int, float)) and 0 < nguong <= 100, str(nguong))
        ghi("Giám khảo: model riêng", bool(str(lay(hs, "giam_khao.model")).strip()) or None,
            str(lay(hs, "giam_khao.model")) or "trống: Happy Hogan chạy cùng model với bot thực thi (rubric khuyến nghị tách)")

    rong = max(len(d[0]) for d in dong)
    for viec, kq, ct in dong:
        print(f"{viec.ljust(rong)}  {kq:9}  {ct}")
    so_loi = sum(d[1] == "LỖI" for d in dong)
    print(f"\n{so_loi} lỗi, {sum(d[1] == 'CẢNH BÁO' for d in dong)} cảnh báo.")
    return 1 if so_loi else 0


# ---------------------------------------------------------------- cai

def sinh_tu_mau(mau: Path, hs: dict, ho_so: Path) -> str:
    noi_dung = mau.read_text(encoding="utf-8")
    # bỏ khối ghi chú của mẫu
    dau, cuoi = noi_dung.find("<!-- Mẫu trong repo lõi"), -1
    if dau != -1:
        cuoi = noi_dung.find("-->", dau)
        noi_dung = noi_dung[:dau] + noi_dung[cuoi + 3:].lstrip("\n")
    thay = {
        "{{TEN_DU_AN}}": str(lay(hs, "ten_hien_thi")),
        "{{HO_SO}}": ho_so.resolve().as_posix(),
        "{{KIT}}": KIT.as_posix(),
    }
    for k, v in thay.items():
        noi_dung = noi_dung.replace(k, v)
    return DAU_SINH + "\n" + noi_dung


class KeHoach:
    def __init__(self, that: bool):
        self.that, self.buoc, self.canh_bao = that, [], []

    def ghi_file(self, dich: Path, noi_dung: str) -> None:
        if dich.exists():
            cu = dich.read_text(encoding="utf-8", errors="replace")
            if cu == noi_dung:
                self.buoc.append(f"giữ nguyên  {dich} (không đổi)")
                return
            if DAU_SINH not in cu:
                moi = dich.with_name(dich.stem + ".tony-agents-moi" + dich.suffix)
                self.canh_bao.append(f"{dich} đã có và không do kit sinh ra: ghi bản mới ở {moi}, anh tự gộp")
                dich = moi
        self.buoc.append(f"ghi        {dich}")
        if self.that:
            dich.parent.mkdir(parents=True, exist_ok=True)
            dich.write_text(noi_dung, encoding="utf-8")

    def chep_skill(self, nguon: Path, dich: Path) -> None:
        if dich.exists() and not (dich / DAU_SKILL).exists():
            self.canh_bao.append(f"Skill {dich.name} đã có ở {dich} và không do kit cài: bỏ qua, anh xem lại")
            return
        self.buoc.append(f"chép skill {nguon.name} → {dich}")
        if self.that:
            if dich.exists():
                shutil.rmtree(dich)
            shutil.copytree(nguon, dich, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            (dich / DAU_SKILL).write_text(f"Cài từ {KIT.as_posix()}\n", encoding="utf-8")

    def them_exclude(self, repo: Path, mau: str) -> None:
        exclude = repo / ".git" / "info" / "exclude"
        cu = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
        if mau in cu.splitlines():
            self.buoc.append(f"giữ nguyên  {exclude} (đã có {mau})")
            return
        self.buoc.append(f"thêm dòng  '{mau}' vào {exclude}")
        if self.that:
            exclude.parent.mkdir(parents=True, exist_ok=True)
            with exclude.open("a", encoding="utf-8") as f:
                f.write(("" if cu.endswith("\n") or not cu else "\n") + mau + "\n")

    def tao_neu_chua_co(self, dich: Path, noi_dung: str) -> None:
        """File bot tự sửa về sau (TRANG-THAI.md): chỉ tạo lần đầu, không bao giờ ghi đè."""
        if dich.exists():
            self.buoc.append(f"giữ nguyên  {dich} (đã có, bot đang dùng)")
            return
        self.buoc.append(f"tạo        {dich}")
        if self.that:
            dich.parent.mkdir(parents=True, exist_ok=True)
            dich.write_text(noi_dung, encoding="utf-8")

    def tao_thu_muc(self, p: Path) -> None:
        self.buoc.append(f"tạo        {p}" if not p.exists() else f"giữ nguyên  {p} (đã có)")
        if self.that:
            p.mkdir(parents=True, exist_ok=True)


def cai(hs: dict, ho_so: Path, that: bool, home: Path) -> int:
    kh = KeHoach(that)
    du_an = str(lay(hs, "du_an")).strip()
    if not du_an or not str(lay(hs, "thu_muc.phase0")).strip():
        print("Hồ sơ thiếu du_an hoặc thu_muc.phase0. Chạy lệnh 'kiem' trước.")
        return 1
    if bot_bat(hs, "vision"):
        kh.ghi_file(Path(str(lay(hs, "thu_muc.phase0"))) / "CLAUDE.md",
                    sinh_tu_mau(KIT / "bots" / "vision" / "CLAUDE.md", hs, ho_so))

    if bot_bat(hs, "bot_prism"):
        ban_prism = home / ".claude" / "tony-agents" / du_an / "bot-prism.md"
        kh.ghi_file(ban_prism, sinh_tu_mau(KIT / "bots" / "bot-prism" / "CLAUDE.md", hs, ho_so))
        repo = Path(str(lay(hs, "thu_muc.repo_prism")))
        kh.ghi_file(repo / "CLAUDE.local.md",
                    f"{DAU_SINH}\n# Bot PRISM ({lay(hs, 'ten_hien_thi')})\n\n"
                    f"- @~/.claude/tony-agents/{du_an}/bot-prism.md\n")
        kh.them_exclude(repo, "CLAUDE.local.md")

    for bot in BOT_RIENG:
        if not bot_bat(hs, bot):
            continue
        tm = thu_muc_bot(hs, bot)
        goc = KIT / "bots" / BOT[bot][0]
        kh.ghi_file(tm / "CLAUDE.md", sinh_tu_mau(goc / "CLAUDE.md", hs, ho_so))
        kh.tao_neu_chua_co(tm / "TRANG-THAI.md", (goc / "mau-trang-thai.md").read_text(encoding="utf-8"))
        con = THU_MUC_CON[bot] + (["so"] if bot == "karen" and not lay(hs, "notion.dung", False) else [])
        for c in con:
            kh.tao_thu_muc(tm / c)
        model = str(lay(hs, "giam_khao.model")).strip()
        if bot == "happy_hogan" and model:
            import json
            kh.tao_neu_chua_co(tm / ".claude" / "settings.json",
                               json.dumps({"model": model}, ensure_ascii=False, indent=2) + "\n")

    for nguon in skill_nguon(hs):
        if (nguon / "SKILL.md").is_file():
            kh.chep_skill(nguon, home / ".claude" / "skills" / nguon.name)

    kh.tao_thu_muc(thu_muc_ban_giao(hs))

    print(("ĐÃ CÀI" if that else "KẾ HOẠCH (chưa ghi gì; thêm --that để ghi thật)") + f" cho dự án {du_an}:\n")
    for b in kh.buoc:
        print("  " + b)
    if kh.canh_bao:
        print("\nCần anh xem:")
        for c in kh.canh_bao:
            print("  - " + c)
    print("\nBước tiếp theo (làm tay một lần, xem CAI-DAT.md):")
    print("  1. Cài skill của Orca: npx skills add https://github.com/stablyai/orca --skill orca-cli --skill orchestration --global")
    print("  2. Bật Orca Settings → Experimental → Orchestration.")
    print("  3. Thêm thư mục Phase 0 và repo PRISM vào Orca; mở Vision ở thư mục Phase 0.")
    print("  4. Thử: hỏi Vision 'đọc hồ sơ dự án và tóm tắt vai của em'.")
    rieng = [(b, t) for b, t in BOT_RIENG.items() if bot_bat(hs, b)]
    if rieng:
        print("  5. Đợt 2, 3: thêm vào Orca thư mục của " + ", ".join(f"{t} ({thu_muc_bot(hs, b)})" for b, t in rieng)
              + "; mở một phiên Claude Code ở mỗi thư mục, đặt tên pane đúng tên hiển thị (CAI-DAT.md mục Đợt 2, Đợt 3).")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Cài bộ kit tony_agents cho một dự án")
    sub = p.add_subparsers(dest="lenh", required=True)
    for ten in ("kiem", "cai"):
        s = sub.add_parser(ten)
        s.add_argument("--ho-so", type=Path, required=True)
        if ten == "cai":
            s.add_argument("--that", action="store_true", help="ghi thật (mặc định chỉ in kế hoạch)")
            s.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    hs = doc_ho_so(a.ho_so)
    if a.lenh == "kiem":
        return kiem(hs, a.ho_so)
    return cai(hs, a.ho_so, a.that, a.home)


if __name__ == "__main__":
    sys.exit(main())
