"""Ghi SOUL.md cho các bot anh đưa lên mục Bots của Orca (hồ sơ: khối `orca_bot`).

Orca Bot sống ở ~/.orca/bots/<thư mục>/: SOUL.md và MEMORY.md là của anh, còn AGENTS.md, CLAUDE.md, bot.json
do Orca tự ghi lại. Vì vậy lệnh này ghi SOUL.md: một lối vào ngắn trỏ về CLAUDE.md trong thư mục làm việc
của bot (do kit/cai_dat.py sinh), để vai, skill, file trạng thái vẫn một nguồn.

Kit 1.4: skill của bot không còn ở ~/.claude/skills (mọi bot thấy) mà ở thư mục của từng bot. Phiên của Orca Bot
chạy trong nhà bot, nên lệnh này chép skill của bot vào <nhà bot>/.claude/skills/ (Claude Code nạp skill của thư
mục đang mở). Friday chạy Gemini vẫn lấy skill ở ~/.agents/skills do lệnh cài chép.

Cách dùng (tạo bot trong Orca trước, xem CAI-DAT-ORCA-BOT.md):
    python3 kit/orca_bot.py --ho-so <file hồ sơ>            # xem kế hoạch, chưa ghi gì
    python3 kit/orca_bot.py --ho-so <file hồ sơ> --that     # ghi thật
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from datetime import date
from pathlib import Path

_spec = importlib.util.spec_from_file_location("cai_dat", Path(__file__).resolve().parent / "cai_dat.py")
cai_dat = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("cai_dat", cai_dat)
_spec.loader.exec_module(cai_dat)

KIT = cai_dat.KIT
DAU_SINH_SOUL = "<!-- sinh bởi tony_agents/kit/orca_bot.py; sửa mẫu bots/<bot>/SOUL.md trong repo lõi rồi chạy lại -->"
# bot được phép lên mục Bots → agent chọn khi tạo bot trong Orca (anh chốt 03/12/2026: bốn bot làm việc trực tiếp với anh)
ORCA_BOT_HO_TRO = {
    "jarvis": "Claude Code",
    "friday": "Antigravity",
    "foreign_minister": "Claude Code",
    "pepper_potts": "Claude Code",
}
SOUL_MAU_KHOI_DAU = "here: what it is for, how it talks, and what it must never do."


def ten_hien_thi(bot: str) -> str:
    return cai_dat.BOT_RIENG[bot]


def file_vai(hs: dict, bot: str) -> str:
    """File bot đọc đầu mỗi chat. Friday chạy Gemini nên đọc AGENTS.md (cùng nội dung CLAUDE.md)."""
    return "AGENTS.md" if bot == "friday" and cai_dat.friday_agent(hs) != "claude" else "CLAUDE.md"


def sinh_soul(hs: dict, bot: str) -> str:
    mau = (KIT / "bots" / cai_dat.BOT[bot][0] / "SOUL.md").read_text(encoding="utf-8")
    dau = mau.find("<!--")
    if dau != -1 and not mau[:dau].strip():
        mau = mau[mau.find("-->", dau) + 3:].lstrip("\n")
    thu_muc = cai_dat.thu_muc_bot(hs, bot).as_posix()
    noi_dung = (mau.replace("{{TEN_DU_AN}}", str(cai_dat.lay(hs, "ten_hien_thi")))
                .replace("{{THU_MUC_BOT}}", thu_muc))
    if bot == "friday":
        noi_dung = noi_dung.replace(f"{thu_muc}/AGENTS.md", f"{thu_muc}/{file_vai(hs, bot)}")
    # dấu sinh để cuối: Orca lấy đoạn văn đầu không phải tiêu đề làm chuyên môn của bot
    return noi_dung.rstrip("\n") + "\n\n" + DAU_SINH_SOUL + "\n"


def chep_skill_nha(hs: dict, bot: str, nha: Path, that: bool) -> list[str]:
    """Chép skill của bot vào <nhà bot>/.claude/skills/ (kit 1.4). Friday chạy Gemini thì bỏ qua."""
    if bot == "friday" and cai_dat.friday_agent(hs) != "claude":
        return []
    kh = cai_dat.KeHoach(that)
    for nguon in cai_dat.skill_cua_bot(bot):
        kh.chep_skill(nguon, nha / ".claude" / "skills" / nguon.name)
    return kh.buoc + [f"CẢNH BÁO {c}" for c in kh.canh_bao]


def doan_dau(soul: str) -> str:
    for doan in soul.split("\n\n"):
        doan = doan.strip()
        if doan and not doan.startswith("#") and not doan.startswith("<!--"):
            return " ".join(doan.split())
    return ""


def tim_nha_bot(thu_muc_bots: Path, ten: str) -> Path | None:
    if not thu_muc_bots.is_dir():
        return None
    for bj in sorted(thu_muc_bots.glob("*/bot.json")):
        try:
            ban_ghi = json.loads(bj.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if str(ban_ghi.get("name", "")).strip().casefold() == ten.casefold():
            return bj.parent
    return None


TEN_CHE_DO_ORCA = {"ask": "Ask for approval", "accept-edits": "Accept edits", "auto": "Approve for me",
                   "full-access": "Full access"}


def kiem_che_do_quyen(hs: dict, bot: str, nha: Path) -> str | None:
    """Kit 1.9: auto mode của Orca Bot chọn trong Orca (bot.json → permissionMode), không phải settings.local.json.
    Trả câu nhắc anh khi bot nằm trong quyen.auto_mode mà Orca chưa đặt "Approve for me"; None khi đã đúng."""
    if bot not in cai_dat.bot_auto_mode(hs) or bot == "friday":
        return None
    try:
        che_do = json.loads((nha / "bot.json").read_text(encoding="utf-8")).get("permissionMode")
    except (OSError, ValueError, AttributeError):
        che_do = None
    if che_do == "auto":
        return None
    dang = TEN_CHE_DO_ORCA.get(str(che_do), "mặc định của chat (thường là Ask for approval)")
    return (f"{ten_hien_thi(bot)}: Orca đang để quyền '{dang}'. Mở Bots → {ten_hien_thi(bot)} → chỗ chọn quyền "
            "(Permission) → chọn 'Approve for me' (auto mode). Chat đang chạy thì đổi ở ô chọn quyền cạnh khung gõ.")


def kiem_look_around(hs: dict, bot: str, nha: Path) -> str | None:
    """Kit 1.10 (V6): bot trong `quyen.tat_look_around` mà Orca vẫn bật Look around thì nhắc anh tắt. Lượt look-around
    gọi Orca theo cách của Orca, không theo kit; với Pepper Potts không có đợt họp nào thì 20 lần hỏi quyền chỉ là tiếng ồn."""
    tat = cai_dat.lay(hs, "quyen.tat_look_around", None)
    tat = [str(x) for x in tat] if isinstance(tat, list) else []
    if bot not in tat:
        return None
    try:
        la = (json.loads((nha / "bot.json").read_text(encoding="utf-8")).get("lookAround") or {})
    except (OSError, ValueError, AttributeError):
        la = {}
    if isinstance(la, dict) and la.get("on") is False:
        return None
    return (f"{ten_hien_thi(bot)}: Look around đang bật. Mở Settings → Bots → {ten_hien_thi(bot)} → Look around → tắt "
            "(bật lại khi có đợt họp cần Pepper Potts tự rà).")


def lenh_nhip_kiem(hs: dict, ho_so: Path | None) -> str:
    """Lệnh tạo automation 15 phút cho Jarvis (kit 1.10, V2): precheck kiem_treo.py chỉ đánh thức Jarvis khi có chỗ treo."""
    py = "py" if sys.platform.startswith("win") else "python3"
    hs_p = (ho_so.resolve().as_posix() if ho_so else "<hồ sơ>")
    kt = (KIT / "kit" / "kiem_treo.py").as_posix()
    return (f'orca automations create --bot Jarvis --name "Kiểm treo 15 phút" --trigger "*/15 8-22 * * *" '
            f'--precheck "{py} {kt} --ho-so {hs_p}" --prompt "Nhịp kiểm treo (kit 1.10): chạy {py} {kt} --ho-so '
            f'{hs_p}, rồi gỡ theo skill jarvis-dieu-phoi mục Nhịp kiểm treo. Cần anh thì báo một dòng; không còn gì thì im." '
            "--json")


def chay(hs: dict, thu_muc_bots: Path, that: bool, home: Path | None = None, ho_so: Path | None = None) -> int:
    ds = cai_dat.lay(hs, "orca_bot", []) or []
    if not isinstance(ds, list):
        print("orca_bot trong hồ sơ phải là danh sách, ví dụ: [jarvis, friday]")
        return 1
    sai = [b for b in ds if b not in ORCA_BOT_HO_TRO]
    if sai:
        print(f"orca_bot có bot chưa hỗ trợ: {', '.join(map(str, sai))}. Hỗ trợ: {', '.join(ORCA_BOT_HO_TRO)}")
        return 1
    if not ds:
        print("Hồ sơ chưa có bot nào trong orca_bot: không có gì để làm.")
        return 0

    buoc, can_anh, nha_da_ghi = [], [], []
    for bot in ds:
        ten = ten_hien_thi(bot)
        if not cai_dat.bot_bat(hs, bot):
            can_anh.append(f"{ten}: đang tắt trong bot_bat. Bật rồi chạy cai_dat.py cai trước, bỏ qua.")
            continue
        vai = cai_dat.thu_muc_bot(hs, bot) / file_vai(hs, bot)
        if not vai.is_file():
            can_anh.append(f"{ten}: chưa có {vai}. Chạy 'python3 kit/cai_dat.py cai --ho-so ... --that' trước.")
        soul = sinh_soul(hs, bot)
        model = "mặc định của agent" if bot == "friday" else cai_dat.chon_model(hs, bot)[0]
        nha = tim_nha_bot(thu_muc_bots, ten)
        if nha is None:
            can_anh.append(f"{ten}: chưa thấy bot tên '{ten}' trong {thu_muc_bots}. Tạo ở mục Bots → New bot "
                           f"(Agent: {ORCA_BOT_HO_TRO[bot]}, model: {model}), Identity dán câu: \"{doan_dau(soul)}\" "
                           "rồi chạy lại lệnh này.")
            continue
        nha_da_ghi.append(nha.resolve().as_posix())
        for nhac in (kiem_che_do_quyen(hs, bot, nha), kiem_look_around(hs, bot, nha)):
            if nhac:
                can_anh.append(nhac)
        if bot != "friday" and cai_dat.che_do_quyen(hs) != "tat":
            # kit 1.7: phiên Orca Bot chạy trong nhà bot, ngoài folder dự án: cấp quyền tự duyệt folder dự án
            buoc.append(cai_dat.ghi_quyen(hs, ho_so, home or Path.home(),
                                          nha / ".claude" / "settings.local.json", that, bot))
        dich = nha / "SOUL.md"
        cu = dich.read_text(encoding="utf-8") if dich.is_file() else ""
        if cu == soul:
            buoc.append(f"giữ nguyên  {dich} (không đổi)")
            buoc += chep_skill_nha(hs, bot, nha, that)
            continue
        if cu and DAU_SINH_SOUL not in cu and SOUL_MAU_KHOI_DAU not in cu:
            luu = nha / f"SOUL.truoc-kit-{date.today().isoformat()}.md"
            buoc.append(f"lưu bản cũ {dich} → {luu.name}")
            if that:
                luu.write_text(cu, encoding="utf-8")
        buoc.append(f"ghi        {dich}")
        if that:
            dich.write_text(soul, encoding="utf-8")
        buoc += chep_skill_nha(hs, bot, nha, that)

    du_an = str(cai_dat.lay(hs, "du_an")).strip()
    if that and nha_da_ghi and du_an:
        # để hook nhắc bản mới (kit/phien_ban.py nhac) nhận ra cả phiên mở trong nhà của Orca Bot
        cai_dat.phien_ban.ghi_da_cai(home or Path.home(), du_an, thu_muc_orca=sorted(nha_da_ghi))
    print(("ĐÃ GHI" if that else "KẾ HOẠCH (chưa ghi gì; thêm --that để ghi thật)") + " SOUL.md cho Orca Bot:\n")
    for b in buoc or ["(không có bước nào)"]:
        print("  " + b)
    if can_anh:
        print("\nCần anh làm:")
        for c in can_anh:
            print("  - " + c)
    if "jarvis" in ds and cai_dat.bot_bat(hs, "jarvis"):
        print("\nNhịp kiểm treo của Jarvis (kit 1.10, chạy một lần; đã có thì bỏ qua, xem bằng `orca automations list`):\n  "
              + lenh_nhip_kiem(hs, ho_so))
    print("\nTiếp theo: nối Slack và đặt Who can ask theo CAI-DAT-ORCA-BOT.md.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Ghi SOUL.md cho bot trong khối orca_bot của hồ sơ")
    ap.add_argument("--ho-so", required=True, type=Path)
    ap.add_argument("--that", action="store_true", help="ghi thật (mặc định chỉ in kế hoạch)")
    ap.add_argument("--thu-muc-bots", type=Path, default=Path.home() / ".orca" / "bots",
                    help="thư mục chứa nhà các Orca Bot (mặc định ~/.orca/bots)")
    ap.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    return chay(cai_dat.doc_ho_so(a.ho_so), a.thu_muc_bots.expanduser(), a.that, a.home, a.ho_so)


if __name__ == "__main__":
    sys.exit(main())
