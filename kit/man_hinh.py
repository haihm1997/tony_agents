#!/usr/bin/env python3
"""Nhìn màn của một pane trong Orca để biết bot còn nhận việc được không (kit 1.16). Chỉ đọc.

Vì sao: bot dừng ở hộp hỏi quyền, màn đăng nhập hay hết hạn mức thì không gửi tin nào, nên Jarvis không biết; tin gửi
vào pane đó nằm im (retro 24/12/2026: có bản dựng xong đứng khoảng 51 giờ). Orca cho đọc khung hình đang hiện bằng
`terminal read --terminal <handle> --screen --json`; module này đọc khung đó và nhận bốn trạng thái:

    cho-quyen   hộp hỏi quyền của Claude Code đang hiện
    dang-nhap   màn đăng nhập hay chọn tài khoản
    het-han-muc hết hạn mức; kèm giờ mở lại khi màn có ghi
    ""          không thấy dấu nào ở trên (không có nghĩa là bot đang chạy)

Chỉ xét các dòng cuối màn, để chữ cũ trong hội thoại không bị nhận nhầm. Không đọc được thì coi như không biết.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orca_gui  # noqa: E402

DONG_CUOI = 18
GIAY_DOC = 8
RE_HOI = re.compile(r"Do you want to|Would you like to proceed", re.I)
RE_CHON = re.compile(r"(?:^|\s)(?:❯|>)?\s*1\.\s*Yes\b", re.I | re.M)
RE_DANG_NHAP = re.compile(r"Select login method|Please run /login|Invalid API key|OAuth token (?:has )?expired|"
                          r"Choose an account|Select an account", re.I)
RE_HAN_MUC = re.compile(r"(?:usage|session|weekly|5-hour|opus|sonnet) limit reached|(?:hit|reached) your [\w -]*limit|"
                        r"limit reached\s*[∙·|-]\s*resets", re.I)
RE_RESET = re.compile(r"resets?\s+(?:at\s+)?(?:(?P<thang>[A-Z][a-z]{2})\w*\s+(?P<ngay>\d{1,2})(?:,)?\s*(?:at\s+)?)?"
                      r"(?P<gio>\d{1,2})(?::(?P<phut>\d{2}))?\s*(?P<ap>am|pm)?", re.I)
THANG = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
TEN_TRANG_THAI = {"cho-quyen": "đang chờ anh bấm hộp hỏi quyền", "dang-nhap": "đang ở màn đăng nhập hay chọn tài khoản",
                  "het-han-muc": "hết hạn mức"}


def xep(man: str) -> str:
    cuoi = "\n".join([d for d in man.splitlines() if d.strip()][-DONG_CUOI:])
    if RE_HOI.search(cuoi) and RE_CHON.search(cuoi):
        return "cho-quyen"
    if RE_DANG_NHAP.search(cuoi):
        return "dang-nhap"
    if RE_HAN_MUC.search(cuoi):
        return "het-han-muc"
    return ""


def gio_mo_lai(man: str, bay_gio: datetime | None = None) -> datetime | None:
    """Giờ hạn mức mở lại, đọc từ chữ "resets 3pm", "resets Dec 25 at 9:30am"; None khi màn không ghi."""
    bay_gio = bay_gio or datetime.now()
    ds = list(RE_RESET.finditer(man))
    if not ds:
        return None
    m = ds[-1]
    gio, phut, ap = int(m["gio"]), int(m["phut"] or 0), (m["ap"] or "").lower()
    if ap:
        gio = gio % 12 + (12 if ap == "pm" else 0)
    try:
        luc = bay_gio.replace(hour=gio, minute=phut, second=0, microsecond=0)
        if m["thang"]:
            luc = luc.replace(month=THANG.index(m["thang"].lower()) + 1, day=int(m["ngay"]))
            return luc if luc > bay_gio - timedelta(days=1) else luc.replace(year=luc.year + 1)
    except ValueError:
        return None
    return luc if luc > bay_gio else luc + timedelta(days=1)


def _chu(o) -> list[str]:
    if isinstance(o, str):
        return [o]
    if isinstance(o, dict):
        return [c for v in o.values() for c in _chu(v)]
    if isinstance(o, list):
        return [c for v in o for c in _chu(v)]
    return []


def goi(tham_so: list[str]) -> tuple[int, str]:
    """(mã thoát, đầu ra) của một lệnh Orca; 127 khi máy không có lệnh Orca hay Orca không trả lời."""
    orca = orca_gui.chon_orca()
    if not (Path(orca[0]).exists() or shutil.which(orca[0])):
        return 127, ""
    try:
        r = subprocess.run(orca + tham_so, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=GIAY_DOC, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return 127, ""
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def doc_json(chu: str):
    i = min((k for k in (chu.find("{"), chu.find("[")) if k >= 0), default=-1)
    if i < 0:
        return None
    try:
        return json.JSONDecoder().raw_decode(chu[i:])[0]
    except ValueError:
        return None


def doc_man(handle: str) -> tuple[bool | None, str]:
    """(pane còn không, chữ đang hiện). None: không biết (Orca không trả lời, bản Orca không có `--screen`)."""
    ma, ra = goi(["terminal", "read", "--terminal", handle, "--screen", "--json"])
    if re.search(r"terminal_handle_stale|terminal_not_found|terminal not found|no such terminal", ra, re.I):
        return False, ""
    d = doc_json(ra)
    if ma != 0 or d is None:
        return None, ""
    return True, "\n".join(_chu(d))


def cac_pane(ten: set[str]) -> dict[str, list[str]] | None:
    """tên pane → các handle, từ `terminal list`; pane chat (`agent list`) có tên nhưng danh sách handle rỗng.
    None khi Orca không trả lời."""
    ra: dict[str, list[str]] = {}
    duoc = False

    def di(o):
        if isinstance(o, dict):
            t = str(o.get("title", "")).strip()
            if t in ten:
                ds = ra.setdefault(t, [])
                ds += [h for h in {str(x["handle"]) for x in _co_handle(o)} if h not in ds]
                return
            for v in o.values():
                di(v)
        elif isinstance(o, list):
            for v in o:
                di(v)

    for lenh in (["terminal", "list", "--include-visual-layouts", "--json"], ["agent", "list", "--json"]):
        ma, chu = goi(lenh)
        d = doc_json(chu)
        if ma == 0 and d is not None:
            duoc = duoc or lenh[0] == "terminal"
            di(d)
    return ra if duoc else None


def _co_handle(o) -> list[dict]:
    if isinstance(o, dict):
        return ([o] if o.get("handle") else []) + [x for v in o.values() for x in _co_handle(v)]
    if isinstance(o, list):
        return [x for v in o for x in _co_handle(v)]
    return []


def automation(ten: str) -> bool | None:
    """True: có và đang bật; False: có mà đang tắt; None: không biết. Không có trong danh sách: KeyError."""
    ma, chu = goi(["automations", "list", "--json"])
    d = doc_json(chu)
    if ma != 0 or d is None:
        return None

    def tim(o):
        if isinstance(o, dict):
            if str(o.get("name", "")).strip() == ten:
                return o
            return next((x for v in o.values() if (x := tim(v)) is not None), None)
        if isinstance(o, list):
            return next((x for v in o if (x := tim(v)) is not None), None)
        return None

    a = tim(d)
    if a is None:
        raise KeyError(ten)
    if "enabled" in a:
        return bool(a["enabled"])
    if "disabled" in a:
        return not a["disabled"]
    tt = str(a.get("status") or a.get("state") or "").lower()
    return False if tt in ("disabled", "paused", "off") else (True if tt else None)
