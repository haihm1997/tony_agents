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
import os
import shutil
import sqlite3
import sys
import tempfile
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
CHE_DO_AUTO = {"auto", "approve-for-me", "approveforme", "approve_for_me"}
KHOA_CHE_DO = ("permissionMode", "permission_mode", "approvalMode", "approval_mode")
KHOA_LOOK_AROUND = ("lookAround", "look_around", "lookAroundEnabled", "look_around_enabled")
KHOA_TEN = ("name", "displayName", "display_name", "title")
KHOA_MA = ("id", "botId", "bot_id", "folder", "slug", "dir", "directory", "path", "homeDir", "home")
KHONG_XAC_DINH = object()   # đọc được nguồn nhưng không thấy trường; khác None (không có nguồn nào)
CHUA_DOC = object()         # người gọi chưa đọc cấu hình: hàm kiểm tự đọc. Khác None (đã đọc, không nguồn nào cho biết)


# ------------------------------------------------ cấu hình Orca Bot: profile-state.db (kit 1.10.1) hoặc bot.json

def thu_muc_cau_hinh_orca(home: Path) -> list[Path]:
    """Nơi Orca (Electron) giữ dữ liệu ứng dụng trên từng hệ điều hành. Bản Orca trên Windows lưu cấu hình bot ở
    <đây>/profiles/<hồ sơ>/profile-state.db (SQLite), không ở ~/.orca/bots/*/bot.json."""
    ds = []
    if os.environ.get("APPDATA"):
        ds.append(Path(os.environ["APPDATA"]) / "orca")
    ds += [home / "AppData" / "Roaming" / "orca", home / "Library" / "Application Support" / "orca",
           Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "orca", home / ".orca"]
    ra = []
    for d in ds:
        if d not in ra:
            ra.append(d)
    return ra


def tim_profile_db(home: Path) -> list[Path]:
    """Mọi profile-state.db tìm thấy, hồ sơ local-default đứng đầu."""
    ra = []
    for d in thu_muc_cau_hinh_orca(home):
        for f in sorted((d / "profiles").glob("*/profile-state.db"), key=lambda f: f.parent.name != "local-default"):
            if f.is_file() and f not in ra:
                ra.append(f)
    return ra


def _doc_bang(db: Path) -> list[tuple[str, dict]]:
    """Mọi dòng của mọi bảng thành dict cột → giá trị. Mở chỉ đọc; Orca đang chạy mà khoá file thì đọc bản chép."""
    def doc(f: Path) -> list[tuple[str, dict]]:
        cn = sqlite3.connect(f"file:{f.as_posix()}?mode=ro", uri=True, timeout=2)
        try:
            ra = []
            for (bang,) in cn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
                cur = cn.execute(f'SELECT * FROM "{bang.replace(chr(34), chr(34) * 2)}"')
                cot = [c[0] for c in cur.description]
                ra += [(bang, dict(zip(cot, dong))) for dong in cur.fetchall()]
            return ra
        finally:
            cn.close()
    try:
        return doc(db)
    except sqlite3.Error:
        with tempfile.TemporaryDirectory() as tam:
            ban = Path(tam) / db.name
            for duoi in ("", "-wal", "-shm"):
                if Path(str(db) + duoi).is_file():
                    shutil.copyfile(str(db) + duoi, str(ban) + duoi)
            return doc(ban)


def _json(v):
    if isinstance(v, bytes):
        try:
            v = v.decode("utf-8")
        except UnicodeDecodeError:
            return None
    if isinstance(v, str) and v.lstrip()[:1] in ("{", "["):
        try:
            return json.loads(v)
        except ValueError:
            return None
    return None


def _khop(d: dict, ten: str, ma: str) -> bool:
    ten_ok = any(str(d.get(k, "")).strip().casefold() == ten.casefold() for k in KHOA_TEN)
    ma_ok = bool(ma) and any(Path(str(d.get(k, "")).replace("\\", "/")).name.casefold() == ma.casefold()
                             for k in KHOA_MA if d.get(k))
    return ten_ok or ma_ok


def _co_cau_hinh(d: dict) -> bool:
    return any(k in d for k in KHOA_CHE_DO + KHOA_LOOK_AROUND)


def _tim_trong(o, ten: str, ma: str, khop_cha: bool = False) -> dict | None:
    """Tìm đệ quy bản ghi của bot trong JSON: dict khớp tên (hay thư mục nhà) có trường quyền/Look around; hoặc dict
    con không tên nằm dưới khoá là tên/mã bot (dạng {"bots": {"<mã>": {...}}})."""
    if isinstance(o, dict):
        if (khop_cha or _khop(o, ten, ma)) and _co_cau_hinh(o):
            return o
        for k, v in o.items():
            kq = _tim_trong(v, ten, ma, khop_cha=isinstance(k, str) and k.casefold() in {x.casefold() for x in (ten, ma) if x})
            if kq is not None:
                return kq
    elif isinstance(o, list):
        for v in o:
            kq = _tim_trong(v, ten, ma)
            if kq is not None:
                return kq
    return None


def doc_cau_hinh_db(db: Path, ten: str, ma: str = "") -> dict | None:
    """Bản ghi cấu hình của bot trong profile-state.db; None khi không đọc được hay không thấy bot.
    Không phụ thuộc lược đồ: dòng có cột tên khớp, hoặc giá trị JSON (kiểu bảng khoá → giá trị) chứa bản ghi bot."""
    try:
        dong = _doc_bang(db)
    except (sqlite3.Error, OSError):
        return None
    for _, d in dong:
        phang = {k: (_json(v) if _json(v) is not None else v) for k, v in d.items()}
        if _khop(phang, ten, ma):
            # cấu hình có thể nằm trong cột JSON (config, settings, data...) của dòng khớp
            if _co_cau_hinh(phang):
                return phang
            for v in phang.values():
                if isinstance(v, dict) and _co_cau_hinh(v):
                    return v
        for v in phang.values():
            kq = _tim_trong(v, ten, ma) if isinstance(v, (dict, list)) else None
            if kq is not None:
                return kq
    return None


def doc_cau_hinh_bot(nha: Path | None, ten: str, home: Path | None = None, dbs: list[Path] | None = None) -> dict | None:
    """Cấu hình Orca của bot: profile-state.db trước (bản Orca mới, Windows), bot.json trong nhà bot làm dự phòng.
    None khi không nguồn nào cho biết."""
    ma = nha.name if nha else ""
    for db in (tim_profile_db(home or Path.home()) if dbs is None else dbs):
        kq = doc_cau_hinh_db(db, ten, ma)
        if kq is not None:
            return kq
    if nha is not None:
        try:
            bj = json.loads((nha / "bot.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            bj = None
        if isinstance(bj, dict) and _co_cau_hinh(bj):
            return bj
    return None


def lay_che_do(cau_hinh: dict | None):
    """Chế độ quyền ('auto', 'ask'...), hoặc KHONG_XAC_DINH khi không thấy."""
    for k in KHOA_CHE_DO:
        v = (cau_hinh or {}).get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return KHONG_XAC_DINH


def lay_look_around(cau_hinh: dict | None):
    """True (bật), False (tắt), hoặc KHONG_XAC_DINH."""
    for k in KHOA_LOOK_AROUND:
        if k not in (cau_hinh or {}):
            continue
        v = cau_hinh[k]
        v = _json(v) if _json(v) is not None else v
        if isinstance(v, bool):
            return v
        if isinstance(v, (int,)) and v in (0, 1):
            return bool(v)
        if isinstance(v, dict):
            for kk in ("on", "enabled", "enable", "active"):
                if isinstance(v.get(kk), bool):
                    return v[kk]
                if v.get(kk) in (0, 1):
                    return bool(v[kk])
    return KHONG_XAC_DINH


def kiem_che_do_quyen(hs: dict, bot: str, nha: Path | None, cau_hinh=CHUA_DOC, home: Path | None = None) -> str | None:
    """Kit 1.9: auto mode của Orca Bot chọn trong Orca ("Approve for me"), không phải settings.local.json.
    Kit 1.10.1: đọc profile-state.db (Windows) rồi mới tới bot.json; không đọc được thì báo không xác định, không báo sai.
    Trả câu nhắc anh khi bot nằm trong quyen.auto_mode mà Orca chưa đặt "Approve for me"; None khi đã đúng."""
    if bot not in cai_dat.bot_auto_mode(hs) or bot == "friday":
        return None
    if cau_hinh is CHUA_DOC:   # kit 1.13.1: None nghĩa là đã đọc mà không thấy, không đọc lại ở thư mục nhà thật
        cau_hinh = doc_cau_hinh_bot(nha, ten_hien_thi(bot), home)
    che_do = lay_che_do(cau_hinh)
    if che_do is KHONG_XAC_DINH:
        return (f"{ten_hien_thi(bot)}: không xác định được chế độ quyền Orca đang đặt (không đọc được profile-state.db "
                f"hay bot.json). Anh tự kiểm: Bots → {ten_hien_thi(bot)} → chỗ chọn quyền phải là 'Approve for me'.")
    if che_do.casefold().replace(" ", "-") in CHE_DO_AUTO:
        return None
    dang = TEN_CHE_DO_ORCA.get(che_do, che_do)
    return (f"{ten_hien_thi(bot)}: Orca đang để quyền '{dang}'. Mở Bots → {ten_hien_thi(bot)} → chỗ chọn quyền "
            "(Permission) → chọn 'Approve for me' (auto mode). Chat đang chạy thì đổi ở ô chọn quyền cạnh khung gõ.")


def kiem_look_around(hs: dict, bot: str, nha: Path | None, cau_hinh=CHUA_DOC, home: Path | None = None) -> str | None:
    """Kit 1.10 (V6): bot trong `quyen.tat_look_around` mà Orca vẫn bật Look around thì nhắc anh tắt. Lượt look-around
    gọi Orca theo cách của Orca, không theo kit; với Pepper Potts không có đợt họp nào thì 20 lần hỏi quyền chỉ là tiếng ồn.
    Kit 1.10.1: đọc profile-state.db rồi bot.json; không đọc được thì báo không xác định."""
    tat = cai_dat.lay(hs, "quyen.tat_look_around", None)
    tat = [str(x) for x in tat] if isinstance(tat, list) else []
    if bot not in tat:
        return None
    if cau_hinh is CHUA_DOC:   # kit 1.13.1: None nghĩa là đã đọc mà không thấy, không đọc lại ở thư mục nhà thật
        cau_hinh = doc_cau_hinh_bot(nha, ten_hien_thi(bot), home)
    la = lay_look_around(cau_hinh)
    if la is False:
        return None
    if la is KHONG_XAC_DINH:
        return (f"{ten_hien_thi(bot)}: không xác định được Look around đang bật hay tắt (không đọc được profile-state.db "
                f"hay bot.json). Anh tự kiểm: Settings → Bots → {ten_hien_thi(bot)} → Look around phải tắt.")
    return (f"{ten_hien_thi(bot)}: Look around đang bật. Mở Settings → Bots → {ten_hien_thi(bot)} → Look around → tắt "
            "(bật lại khi có đợt họp cần Pepper Potts tự rà).")


TEN_NHIP_KIEM = cai_dat.TEN_NHIP_KIEM
LICH_NHIP_KIEM = "0 8-22 * * *"   # kit 1.11 (anh chốt 16/12/2026): lưới an toàn mỗi giờ thay cho 15 phút


def cac_automation(hs: dict, ho_so: Path | None) -> dict[str, list[str]]:
    """tên → tham số `automations create` của các automation đội bot cần (kit 1.16)."""
    pre = cai_dat.lenh_precheck_treo(ho_so)
    ra = {TEN_NHIP_KIEM: ["automations", "create", "--bot", "Jarvis", "--name", TEN_NHIP_KIEM, "--trigger", LICH_NHIP_KIEM,
                          "--precheck", pre, "--prompt",
                          f"Nhịp kiểm treo (kit 1.11): chạy {pre}, rồi gỡ theo skill jarvis-dieu-phoi mục Nhịp kiểm treo. "
                          "Cần anh thì báo một dòng; không còn gì thì im.", "--json"]}
    if cai_dat.bot_bat(hs, "karen"):
        ra[cai_dat.TEN_SO_TUAN] = [
            "automations", "create", "--name", cai_dat.TEN_SO_TUAN, "--trigger", "30 11 * * 5", "--prompt",
            "Làm sổ tuần đội bot theo karen-so-tuan (kể cả bước dọn rác), báo anh một dòng", "--provider", "claude",
            "--workspace", cai_dat.thu_muc_bot(hs, "karen").as_posix(), "--json"]
    return ra


def tao_automation(hs: dict, ho_so: Path | None, that: bool) -> int:
    """Kit 1.16: tạo automation còn thiếu, đọc lại để chắc tên đúng (Windows từng lưu tên tiếng Việt hỏng khi chép lệnh
    qua terminal). Không đụng automation đã có, kể cả đang tắt."""
    import man_hinh
    hong = 0
    for ten, tham_so in cac_automation(hs, ho_so).items():
        try:
            bat = man_hinh.automation(ten)
            if bat is None:
                hong += 1
            print(f"  {ten}: " + ("đã có, đang bật" if bat else "Orca không trả lời, mở Orca rồi chạy lại" if bat is None
                                  else "đã có nhưng đang TẮT, anh bật lại trong Orca mục Automations"))
            continue
        except KeyError:
            pass
        if not that:
            print(f"  {ten}: chưa có, sẽ tạo (thêm --that)")
            continue
        ma, ra = man_hinh.goi(tham_so)
        try:
            co = man_hinh.automation(ten)
        except KeyError:
            co = None
        if co is None:
            hong += 1
            print(f"  {ten}: CHƯA TẠO ĐƯỢC (mã {ma}): {ra.strip()[:300]}")
        else:
            print(f"  {ten}: đã tạo" + ("" if co else ", đang TẮT, anh bật trong Orca"))
    return 1 if hong else 0


def lenh_nhip_kiem(hs: dict, ho_so: Path | None) -> str:
    """Lệnh tạo automation mỗi giờ cho Jarvis (kit 1.10 V2, giãn ở 1.11): precheck kiem_treo.py chỉ đánh thức Jarvis khi
    có chỗ treo, nên giờ không có việc chỉ chạy một script, không tốn token. Lần kiểm nhanh sau mỗi phiếu do Jarvis tự
    hẹn (cai_dat.lenh_kiem_phieu)."""
    pre = cai_dat.lenh_precheck_treo(ho_so)
    return (f'orca automations create --bot Jarvis --name "{TEN_NHIP_KIEM}" --trigger "{LICH_NHIP_KIEM}" '
            f'--precheck "{pre}" --prompt "Nhịp kiểm treo (kit 1.11): chạy {pre}, rồi gỡ theo skill jarvis-dieu-phoi '
            'mục Nhịp kiểm treo. Cần anh thì báo một dòng; không còn gì thì im." --json')


def chay(hs: dict, thu_muc_bots: Path, that: bool, home: Path | None = None, ho_so: Path | None = None,
         profile_db: Path | None = None) -> int:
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

    buoc, can_anh, nha_da_ghi, nha_orca = [], [], [], {}
    dbs = [profile_db] if profile_db else tim_profile_db(home or Path.home())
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
        nha_orca[bot] = nha_da_ghi[-1]
        cau_hinh = doc_cau_hinh_bot(nha, ten, home, dbs)
        for nhac in (kiem_che_do_quyen(hs, bot, nha, cau_hinh), kiem_look_around(hs, bot, nha, cau_hinh)):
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
        cai_dat.phien_ban.ghi_da_cai(home or Path.home(), du_an, thu_muc_orca=sorted(nha_da_ghi),
                                       nha_orca=nha_orca)       # kit 1.16: sổ giao nhận biết bot nào gửi
    print(("ĐÃ GHI" if that else "KẾ HOẠCH (chưa ghi gì; thêm --that để ghi thật)") + " SOUL.md cho Orca Bot:\n")
    for b in buoc or ["(không có bước nào)"]:
        print("  " + b)
    if can_anh:
        print("\nCần anh làm:")
        for c in can_anh:
            print("  - " + c)
    if "jarvis" in ds and cai_dat.bot_bat(hs, "jarvis"):
        print("\nNhịp kiểm treo của Jarvis (kit 1.11, chạy một lần; đã có thì bỏ qua, xem bằng `orca automations list`; "
              "còn automation \"Kiểm treo 15 phút\" của bản 1.10 thì xoá nó trong Orca):\n  "
              + lenh_nhip_kiem(hs, ho_so)
              + "\n  (kit 1.16: để lệnh tự tạo cả nhịp này lẫn sổ tuần của Karen: thêm --tao-automation --that)")
    print("\nTiếp theo: nối Slack và đặt Who can ask theo CAI-DAT-ORCA-BOT.md.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Ghi SOUL.md cho bot trong khối orca_bot của hồ sơ")
    ap.add_argument("--ho-so", required=True, type=Path)
    ap.add_argument("--that", action="store_true", help="ghi thật (mặc định chỉ in kế hoạch)")
    ap.add_argument("--thu-muc-bots", type=Path, default=Path.home() / ".orca" / "bots",
                    help="thư mục chứa nhà các Orca Bot (mặc định ~/.orca/bots)")
    ap.add_argument("--profile-db", type=Path, default=None,
                    help="file profile-state.db của Orca (mặc định tự tìm, ví dụ Windows: "
                         "%%APPDATA%%/orca/profiles/local-default/profile-state.db)")
    ap.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    ap.add_argument("--tao-automation", action="store_true",
                    help="chỉ tạo automation còn thiếu: nhịp kiểm treo, sổ tuần của Karen (kit 1.16)")
    a = ap.parse_args(argv)
    if a.tao_automation:
        return tao_automation(cai_dat.doc_ho_so(a.ho_so), a.ho_so, a.that)
    return chay(cai_dat.doc_ho_so(a.ho_so), a.thu_muc_bots.expanduser(), a.that, a.home, a.ho_so,
                a.profile_db.expanduser() if a.profile_db else None)


if __name__ == "__main__":
    sys.exit(main())
