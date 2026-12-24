#!/usr/bin/env python3
"""Mở phiên mới cho các bot trong Projects của Orca bằng một lệnh: đúng thư mục, đúng model, đúng tên pane.

Anh chốt 07/12/2026 (retro lần 1): mỗi PRD hay topic một phiên, và cần cách mở phiên cho cả đội nhanh hơn
mở tay từng cửa sổ, gõ tên, chọn model. Lệnh dùng `orca agent launch --model` (Orca tự chọn chat hay terminal
theo cài đặt Chat | CLI của anh), rồi đặt tên pane bằng `orca chat rename` hoặc `orca terminal rename`.

    python3 kit/mo_phien.py --ho-so <file hồ sơ>                          # xem lệnh sẽ chạy, chưa mở gì
    python3 kit/mo_phien.py --ho-so <file hồ sơ> --that                   # mở phiên cho mọi bot đang bật trong Projects
    python3 kit/mo_phien.py --ho-so <file hồ sơ> --bot vision,happy_hogan --viec "PRD-H" --that
    python3 kit/mo_phien.py --ho-so <file hồ sơ> --bot vision --viec "PRD-H" --viec-dau <phiếu.md> --dong-cu --that

Không mở: Bot PRISM (Vision mở worker cho từng phiếu), bot ở mục Bots của Orca (`orca_bot` của hồ sơ: việc
mới thì mở chat mới trong bot đó; Jarvis gửi `--chat new`), Friday chạy agent Gemini (mở tay bằng agent đó).
Phiên cũ: mặc định đổi tên pane cũ cùng tên thành "<tên> (cũ)" để phiếu không gửi nhầm. Kit 1.10 (retro 16/12/2026:
pane cũ chết, trùng tên, đổi tên chat cũ lỗi `agent_session_identity_required`): `--dong-cu` đóng hẳn terminal cũ sau khi
phiên mới mở được (chat cũ không đóng được bằng lệnh thì đổi tên "(cũ)" bằng mã phiên lưu trong danh bạ). Mỗi lần mở,
lệnh ghi handle mới vào danh bạ `DANH-BA-PANE.json` ở gốc thư mục bàn giao để bot khác gửi đúng pane.

Kit 1.10 (V1): `--viec-dau <phiếu>` gửi phiếu đầu cùng lời mở phiên; lời mở luôn dặn "chào một dòng rồi làm ngay
phiếu đang chờ trong cùng lượt", nên bot không còn chào xong rồi đứng.

Kit 1.16: cùng bot, cùng việc trong 10 phút chỉ mở một lần (khoá `.khoa-mo-phien/` ở thư mục bàn giao), vì hai chat cùng
nhận một tín hiệu từng mở hai phiên cho một việc. Mở lỗi thì khoá tự gỡ; cần mở lại ngay thì `--bo-khoa`.

Jarvis mở phiên thay anh (kit 1.4, skill `jarvis-mo-phien`) thì thêm `--chi-khi-noi-phien-dat`: bot nào khối
Nối phiên trong TRANG-THAI.md (hoặc file ở `--trang-thai`) chưa ĐẠT thì không mở, để không cắt ngang việc dở.

Mã thoát: 0 mọi phiên mở được (hoặc chỉ in kế hoạch), 1 có bot không mở được, 2 hồ sơ hay Orca CLI lỗi.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import re
import sys
import time
from datetime import datetime
from pathlib import Path

_spec = importlib.util.spec_from_file_location("cai_dat", Path(__file__).resolve().parent / "cai_dat.py")
cai_dat = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("cai_dat", cai_dat)
_spec.loader.exec_module(cai_dat)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

KHONG_MO = {"bot_prism": "Vision mở worker cho từng phiếu"}
HAU_TO_CU = " (cũ)"
_spec_knp = importlib.util.spec_from_file_location(
    "kiem_noi_phien", Path(__file__).resolve().parent.parent / "skills/ban-giao-bot/scripts/kiem_noi_phien.py")
kiem_noi_phien = importlib.util.module_from_spec(_spec_knp)
_spec_knp.loader.exec_module(kiem_noi_phien)


def thu_muc(hs: dict, bot: str) -> Path:
    if bot == "vision":
        return Path(str(cai_dat.lay(hs, "thu_muc.phase0")))
    return cai_dat.thu_muc_bot(hs, bot)


def chon_bot(hs: dict, chi: list[str] | None) -> tuple[list[str], list[str]]:
    """(bot sẽ mở, ghi chú bot bỏ qua)."""
    ob = set(cai_dat.orca_bot_ds(hs))
    mo, bo = [], []
    for bot in cai_dat.BOT:
        if chi and bot not in chi:
            continue
        if not cai_dat.bot_bat(hs, bot):
            if chi:
                bo.append(f"{bot}: chưa bật trong hồ sơ")
            continue
        ten = cai_dat.TEN_DAY_DU[bot]
        if bot in KHONG_MO:
            bo.append(f"{ten}: {KHONG_MO[bot]}")
        elif bot in ob:
            bo.append(f"{ten}: ở mục Bots của Orca; việc mới thì mở chat mới trong bot (Jarvis gửi `--chat new`)")
        elif bot == "friday" and cai_dat.friday_agent(hs) != "claude":
            bo.append(f"{ten}: chạy agent {cai_dat.friday_agent(hs)}, mở tay bằng agent đó")
        else:
            mo.append(bot)
    return mo, bo


def loi_chao(viec: str, viec_dau: str = "") -> str:
    """Lời mở phiên. Kit 1.10 (V1, lặp 4 lần trên hai máy): không còn "chưa làm việc gì khác"; chào một dòng rồi
    làm ngay phiếu đang chờ trong cùng lượt."""
    dau = f"Phiên mới cho việc: {viec}. " if viec else "Phiên mới. "
    chao = ("Đọc CLAUDE.md theo thứ tự đầu phiên, rồi chào đúng một dòng: model đang chạy, kit bản mấy (file VERSION "
            "của bộ kit), việc đang mở và bước đầu tiên theo khối Nối phiên của TRANG-THAI.md (chưa có khối thì nói "
            "\"chưa có Nối phiên\"). ")
    if viec_dau:
        return (dau + chao + f"Ngay sau lời chào, trong cùng lượt, làm phiếu {viec_dau}: đọc phiếu và làm, không "
                "chờ thêm lệnh. Trả phiếu theo dòng tra_cho của phiếu.")
    return (dau + chao + "Sau lời chào: có phiếu đang chờ (dòng \"Phiếu đang mở\" của Nối phiên, hay tin gửi tới sau "
            "lời này) thì làm ngay trong cùng lượt, không chờ thêm lệnh; không có phiếu nào thì dừng sau lời chào.")


def lenh_mo(orca: str, hs: dict, bot: str, viec: str, viec_dau: str = "") -> list[str]:
    model = cai_dat.chon_model(hs, bot)[0]
    lenh = [orca, "agent", "launch", "--agent", "claude", "--worktree", f"path:{thu_muc(hs, bot).as_posix()}"]
    if model:
        lenh += ["--model", model]
    return lenh + ["--prompt", loi_chao(viec, viec_dau), "--json"]


# ---------------------------------------------------------------- danh bạ pane (kit 1.10, V4)

TEN_DANH_BA = "DANH-BA-PANE.json"


def file_danh_ba(hs: dict) -> Path:
    return cai_dat.thu_muc_ban_giao(hs) / TEN_DANH_BA


def doc_danh_ba(hs: dict) -> dict:
    try:
        d = json.loads(file_danh_ba(hs).read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def ghi_danh_ba(hs: dict, bot: str, ket_qua: dict, viec: str) -> str:
    """Ghi pane mới của bot vào danh bạ; trả chuỗi `gửi tới` (handle hay orca_session_id:...)."""
    outcome = tim(ket_qua, "outcome") or {}
    outcome = outcome if isinstance(outcome, dict) else {}
    handle = outcome.get("handle") or ""
    sid = outcome.get("sessionId") or ""
    osid = tim(ket_qua, "orcaSessionId") or ""
    gui = handle or (f"orca_session_id:{osid}" if osid else sid)
    d = doc_danh_ba(hs)
    d[bot] = {"ten": cai_dat.TEN_DAY_DU[bot], "gui_toi": gui, "handle": handle, "session_id": sid,
              "orca_session_id": osid, "viec": viec, "mo_luc": datetime.now().strftime("%Y-%m-%d %H:%M")}
    f = file_danh_ba(hs)
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError:
        pass
    return gui


PHUT_KHOA = 10


def file_khoa(hs: dict, bot: str, viec: str) -> Path:
    nhan = re.sub(r"[^\w-]+", "-", viec.strip().lower()).strip("-")[:60] or "khong-ten"
    return cai_dat.thu_muc_ban_giao(hs) / ".khoa-mo-phien" / f"{bot}--{nhan}"


def lay_khoa(hs: dict, bot: str, viec: str) -> int:
    """0 khi lấy được khoá; ngược lại số phút từ lần mở trước (ít nhất 1). Tạo file kiểu "chưa có mới tạo" nên hai lệnh
    chạy cùng lúc chỉ một lệnh lấy được."""
    f = file_khoa(hs, bot, viec)
    f.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(2):
        try:
            with open(f, "x", encoding="utf-8") as h:
                h.write(datetime.now().strftime("%Y-%m-%d %H:%M"))
            return 0
        except FileExistsError:
            try:
                tuoi = (time.time() - f.stat().st_mtime) / 60
            except FileNotFoundError:
                continue
            if tuoi < PHUT_KHOA:
                return max(1, int(tuoi))
            f.unlink(missing_ok=True)
    return 1


def tim(obj, khoa: str):
    """Tìm giá trị đầu tiên của khoá trong JSON lồng (kết quả Orca có thể bọc trong result)."""
    if isinstance(obj, dict):
        if khoa in obj:
            return obj[khoa]
        for v in obj.values():
            r = tim(v, khoa)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = tim(v, khoa)
            if r is not None:
                return r
    return None


def lenh_doi_ten(orca: str, ket_qua: dict, ten: str) -> list[str] | None:
    outcome = tim(ket_qua, "outcome") or {}
    if not isinstance(outcome, dict):
        return None
    if outcome.get("kind") == "structured" and outcome.get("sessionId"):
        return [orca, "chat", "rename", "--session", str(outcome["sessionId"]), "--name", ten, "--json"]
    if outcome.get("handle"):
        return [orca, "terminal", "rename", "--terminal", str(outcome["handle"]), "--title", ten, "--json"]
    return None


def lenh_doi_ten_cu(orca: str, du_lieu, ten: str, dong: bool = False, bo: set | None = None) -> list[list[str]]:
    """Lệnh xử lý mọi pane đang mang đúng tên `ten` (từ JSON của `terminal list` hay `agent list`): đổi tên thành
    "<ten> (cũ)", hoặc với `dong` (kit 1.10) đóng hẳn terminal. Pane terminal có `handle`; pane chat có `sessionId`
    hoặc `orcaSessionId` (chat không đóng được bằng lệnh, chỉ đổi tên). `bo`: handle, mã phiên của phiên mới."""
    ra: list[list[str]] = []
    bo = bo or set()

    def di(o):
        if isinstance(o, dict):
            if str(o.get("title", "")).strip() == ten:
                if o.get("handle"):
                    if str(o["handle"]) not in bo:
                        ra.append([orca, "terminal", "close", "--terminal", str(o["handle"]), "--json"] if dong else
                                  [orca, "terminal", "rename", "--terminal", str(o["handle"]), "--title",
                                   ten + HAU_TO_CU, "--json"])
                    return
                # `chat rename` chỉ nhận sessionId; đưa orcaSessionId thì Orca trả agent_session_identity_required (kit 1.16)
                sid = o.get("sessionId")
                if sid and str(sid) not in bo:
                    ra.append([orca, "chat", "rename", "--session", str(sid), "--name", ten + HAU_TO_CU, "--json"])
                    return
            for v in o.values():
                di(v)
        elif isinstance(o, list):
            for v in o:
                di(v)

    di(du_lieu)
    return ra


def doi_ten_pane_cu(orca: str, ten: str, dong: bool = False, bo: set | None = None, cu: dict | None = None) -> list[str]:
    """Đổi tên (hay đóng, kit 1.10) pane cũ cùng tên; trả câu báo (rỗng khi không có pane cũ). Lỗi thì bỏ qua, không
    chặn việc mở. `cu`: dòng danh bạ của phiên trước; chat cũ đổi tên bằng mã phiên lúc mở (mã `agent launch` in ra),
    vì `chat rename` không nhận mã orca_session_id (lỗi agent_session_identity_required)."""
    bao = []
    bo = set(bo or set())
    if cu and cu.get("orca_session_id") and not cu.get("session_id") and not cu.get("handle"):
        bao.append(f"chat cũ \"{ten}\" không đổi tên được bằng lệnh, anh đóng tab đó khi tiện (không gửi phiếu vào đó)")
    if cu and cu.get("session_id") and str(cu["session_id"]) not in bo:
        ma, ra = chay([orca, "chat", "rename", "--session", str(cu["session_id"]), "--name", ten + HAU_TO_CU, "--json"])
        bao.append(f"đổi tên chat cũ thành \"{ten}{HAU_TO_CU}\"" if ma == 0
                   else f"chưa đổi được tên chat cũ: {ra.strip()[:160]}")
        bo |= {str(cu["session_id"]), str(cu.get("orca_session_id") or "")}
    for lenh in ([orca, "terminal", "list", "--include-visual-layouts", "--json"], [orca, "agent", "list", "--json"]):
        ma, ra = chay(lenh)
        if ma != 0 or "{" not in ra and "[" not in ra:
            continue
        try:
            dau = min(i for i in (ra.find("{"), ra.find("[")) if i >= 0)
            du_lieu = json.loads(ra[dau:])
        except ValueError:
            continue
        for doi in lenh_doi_ten_cu(orca, du_lieu, ten, dong, bo):
            ma2, ra2 = chay(doi)
            viec = "đóng terminal cũ" if doi[2] == "close" else f"đổi tên pane cũ thành \"{ten}{HAU_TO_CU}\""
            if "agent_session_identity_required" in ra2:
                bao.append(f"chat cũ \"{ten}\" không đổi tên được bằng lệnh, anh đóng tab đó khi tiện (không gửi phiếu vào đó)")
                continue
            bao.append(viec if ma2 == 0 else f"chưa {viec}: {ra2.strip()[:160]}")
    return bao


def noi_phien_dat(hs: dict, bot: str, trang_thai: Path | None) -> tuple[bool, str]:
    f = trang_thai or (thu_muc(hs, bot) / "TRANG-THAI.md")
    try:
        loi = kiem_noi_phien.kiem(f.read_text(encoding="utf-8"))
    except OSError:
        return False, f"không đọc được {f}"
    return (not loi), ("; ".join(loi) + f" ({f})" if loi else "")


def chay(lenh: list[str]) -> tuple[int, str]:
    try:
        r = subprocess.run(lenh, capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL,
                           encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def in_lenh(lenh: list[str]) -> str:
    return " ".join(x if x.replace("-", "").replace("_", "").replace(":", "").replace("/", "").replace(".", "")
                    .isalnum() else json.dumps(x, ensure_ascii=False) for x in lenh)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mở phiên mới cho các bot trong Projects của Orca")
    ap.add_argument("--ho-so", type=Path, required=True)
    ap.add_argument("--bot", help="danh sách mã bot cách nhau dấu phẩy, ví dụ vision,happy_hogan; trống = mọi bot đang bật")
    ap.add_argument("--viec", default="", help="tên việc (PRD, topic) để bot biết phiên này cho việc gì")
    ap.add_argument("--that", action="store_true", help="mở thật; thiếu cờ này chỉ in lệnh")
    ap.add_argument("--chi-khi-noi-phien-dat", action="store_true",
                    help="chỉ mở cho bot có khối Nối phiên ĐẠT (Jarvis dùng khi mở thay anh)")
    ap.add_argument("--trang-thai", type=Path, help="TRANG-THAI.md để kiểm Nối phiên (mặc định ở thư mục bot; "
                    "Vision: TRANG-THAI.md của việc)")
    ap.add_argument("--viec-dau", default="", help="phiếu đầu tiên (đường dẫn): bot chào xong làm ngay phiếu này (kit 1.10)")
    ap.add_argument("--dong-cu", action="store_true",
                    help="đóng terminal cũ cùng tên sau khi phiên mới mở được (kit 1.10); thiếu cờ thì chỉ đổi tên (cũ)")
    ap.add_argument("--bo-khoa", action="store_true", help="mở dù cùng bot, cùng việc vừa mở trong 10 phút (kit 1.16)")
    a = ap.parse_args(argv)
    try:
        hs = cai_dat.doc_ho_so(a.ho_so)
    except OSError as e:
        print(f"Không đọc được hồ sơ {a.ho_so}: {e}")
        return 2
    chi = [x.strip() for x in a.bot.split(",")] if a.bot else None
    if chi:
        la = [x for x in chi if x not in cai_dat.BOT]
        if la:
            print(f"Mã bot không có: {', '.join(la)}. Dùng: {', '.join(cai_dat.BOT)}")
            return 2
    orca = os.environ.get("ORCA_CLI_COMMAND") or "orca"
    mo, bo = chon_bot(hs, chi)
    print(("MỞ PHIÊN" if a.that else "KẾ HOẠCH (chưa mở gì; thêm --that để mở thật)")
          + (f" cho việc: {a.viec}" if a.viec else "") + "\n")
    if a.that and not shutil.which(orca.split()[0]):
        print(f"Không thấy lệnh Orca '{orca}'. Mở Orca, hoặc đặt ORCA_CLI_COMMAND.")
        return 2
    hong = 0
    for bot in mo:
        ten = cai_dat.TEN_DAY_DU[bot]
        if a.chi_khi_noi_phien_dat:
            dat, ly_do = noi_phien_dat(hs, bot, a.trang_thai)
            if not dat:
                hong += 1
                print(f"  {ten}: KHÔNG MỞ, khối Nối phiên chưa ĐẠT: {ly_do}. Nhờ bot ghi Nối phiên trước.")
                continue
        lenh = lenh_mo(orca, hs, bot, a.viec, a.viec_dau)
        if not a.that:
            print(f"  {ten}:\n    {in_lenh(lenh)}\n    rồi đổi tên pane thành \"{ten}\" (chat rename hoặc terminal rename)"
                  + (", đóng terminal cũ cùng tên" if a.dong_cu else ""))
            continue
        if a.bo_khoa:
            file_khoa(hs, bot, a.viec).unlink(missing_ok=True)
        phut = lay_khoa(hs, bot, a.viec)
        if phut:
            hong += 1
            print(f"  {ten}: KHÔNG MỞ, phiên cho việc này vừa mở {phut} phút trước, gửi tới: "
                  f"{(doc_danh_ba(hs).get(bot) or {}).get('gui_toi') or 'xem ' + TEN_DANH_BA}. Phiên đó hỏng thật thì thêm --bo-khoa.")
            continue
        dong_cu = doc_danh_ba(hs).get(bot) or {}
        if not a.dong_cu:
            cu = doi_ten_pane_cu(orca, ten, cu=dong_cu)
        ma, ra = chay(lenh)
        if ma != 0:
            hong += 1
            file_khoa(hs, bot, a.viec).unlink(missing_ok=True)
            print(f"  {ten}: KHÔNG MỞ ĐƯỢC\n    {ra.strip()[:400]}")
            if "unknown" in ra.lower() or "not a command" in ra.lower():
                print("    Orca của anh chưa có `agent launch`: cập nhật Orca, hoặc mở tay như CAI-DAT.md.")
            continue
        try:
            kq = json.loads(ra[ra.find("{"):]) if "{" in ra else {}
        except ValueError:
            kq = {}
        gui = ghi_danh_ba(hs, bot, kq, a.viec)
        if a.dong_cu:
            moi = {x for x in (gui, gui.split(":", 1)[-1], str(tim(kq, "sessionId") or "")) if x}
            cu = doi_ten_pane_cu(orca, ten, dong=True, bo=moi, cu=dong_cu)
        doi = lenh_doi_ten(orca, kq, ten)
        if doi is None:
            print(f"  {ten}: đã mở ({cai_dat.chon_model(hs, bot)[0]}), không đọc được mã phiên để đặt tên; anh đổi tên pane tay")
            continue
        ma2, ra2 = chay(doi)
        print(f"  {ten}: đã mở ({cai_dat.chon_model(hs, bot)[0]})"
              + ("" if ma2 == 0 else f", chưa đặt được tên pane: {ra2.strip()[:200]}")
              + "".join(f"; {x}" for x in cu)
              + f"; gửi phiếu tới: {gui or doi[4]} (đã ghi {TEN_DANH_BA})"
              + (f"; phiếu đầu {a.viec_dau} đi cùng lời mở" if a.viec_dau else ""))
    if bo:
        print("\nKhông mở bằng lệnh này:")
        for x in bo:
            print(f"  - {x}")
    if a.that and mo:
        print("\nMỗi bot sẽ chào một dòng (model, kit bản, việc đang mở) rồi làm ngay phiếu đang chờ. Model khác hồ sơ "
              "thì gõ /model trong pane đó." + ("" if a.dong_cu else " Đóng tab phiên cũ khi phiên mới đã chào."))
    return 1 if hong else 0


if __name__ == "__main__":
    sys.exit(main())
