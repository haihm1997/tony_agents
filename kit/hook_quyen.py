#!/usr/bin/env python3
"""Hook của kit cho Bash: tự duyệt lệnh gọi Orca (kit 1.8, mở rộng ở 1.9) và đếm số lần Claude Code hỏi anh (1.9).

Vì sao cần (10/12/2026): skill orchestration của Orca dạy bot gọi CLI qua biến, ví dụ
    O="${ORCA_CLI_COMMAND:-orca}"; T=$(date '+%Y-%m-%d %H:%M'); $O orchestration send ... --body "... $T"
Lệnh bắt đầu bằng biến nên rule `Bash(orca *)` và `sandbox.excludedCommands` không khớp: Claude Code hỏi anh mỗi lần.
Kit 1.9 dạy bot gọi qua lệnh bọc `kit/orca_gui.py` (khớp rule cho phép); hook này đỡ những lần bot vẫn viết dạng cũ.

PreToolUse (mặc định): chỉ trả "allow" (kèm chạy ngoài sandbox) khi mọi lệnh con là
  - gọi Orca: orca, orca-ide, orca-dev, đường dẫn tới chúng, $ORCA_CLI_COMMAND, biến vừa gán bằng các giá trị đó,
    hoặc `python3 <kit>/kit/orca_gui.py` của chính bộ kit này;
  - lệnh xem chữ vô hại (head, grep, jq...) không đọc file;
  - gán biến bằng chữ thường hoặc `$(date ...)` (1.9);
  - `cd` vào thư mục đang làm việc hay một thư mục trong additionalDirectories của settings (1.9);
và có ít nhất một lệnh gọi Orca. Có `$(...)` khác `$(date)`, dấu `, ghi ra file (trừ /dev/null, 2>&1) thì im lặng:
Claude Code xử lý như thường. Rule deny/ask (file bí mật, git push) vẫn thắng hook.

PermissionRequest (`--dem-hoi --bai-hoc <thư mục> --bot <bot>`): Claude Code sắp hỏi anh. Hook không quyết thay,
chỉ ghi một dòng `do hoi-quyen` vào `<thư mục bài học>/su-kien.jsonl` để sổ tuần của Karen đếm số lần hỏi theo bot.

Không bao giờ làm hỏng phiên: lỗi gì cũng thoát 0, không in gì.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys
from datetime import datetime
from pathlib import Path

TEN_ORCA = {"orca", "orca-ide", "orca-dev"}
GIA_TRI_ORCA = re.compile(r"^(\$\{ORCA_CLI_COMMAND(:-[\w./-]*)?\}|\$ORCA_CLI_COMMAND|[\w./~-]*/?(orca|orca-ide|orca-dev))$")
# lệnh xem chữ từ đầu ra của orca; không nhận tham số giống đường dẫn (không cho đọc file, kể cả file bí mật)
LENH_XEM = {"head", "tail", "echo", "printf", "jq", "grep", "egrep", "wc", "sort", "uniq", "cut", "tr", "true",
            "column", "sleep"}
CAM = ("$(", "`", "<(", ">(")
GAN = re.compile(r"^([A-Za-z_]\w*)=(.*)$", re.S)
TACH = {";", "&&", "||", "|", "&", "\n", "|&"}
# 1.9: $(date ...) chỉ in giờ, vô hại; thay bằng chữ trước khi xét
RE_DATE = re.compile(r"\$\(\s*date(?:\s+[^()`$;|&<>\\]*)?\)")
KIT_GOC = Path(__file__).resolve().parent.parent
# script của kit cần chạy ngoài sandbox: lệnh bọc Orca, mở phiên (gọi Orca bên trong), chụp màn (Chromium lỗi Mach port)
SCRIPT_KIT = {(KIT_GOC / "kit" / t).as_posix() for t in ("orca_gui.py", "mo_phien.py", "chup_man.py")}
LENH_BOC = (KIT_GOC / "kit" / "orca_gui.py").as_posix()
PYTHON = {"python3", "python", "py"}


def la_orca(tu: str, bien: set[str]) -> bool:
    if tu in TEN_ORCA or GIA_TRI_ORCA.match(tu):
        return tu.rsplit("/", 1)[-1] in TEN_ORCA or tu.startswith("$")
    m = re.match(r"^\$\{?([A-Za-z_]\w*)\}?$", tu)
    return bool(m and m.group(1) in bien)


def la_lenh_boc(n: list[str], j: int, cwd: str = "") -> bool:
    """`python3 <kit>/kit/orca_gui.py|mo_phien.py|chup_man.py ...` của chính bộ kit này (1.9), kể cả đường dẫn
    tương đối sau `cd <repo kit>` (Jarvis hay chạy `cd <kit> && python3 kit/mo_phien.py ...`)."""
    if j + 1 >= len(n) or n[j].rsplit("/", 1)[-1] not in PYTHON:
        return False
    try:
        return (Path(cwd or ".") / Path(os.path.expanduser(n[j + 1]))).resolve().as_posix() in SCRIPT_KIT
    except (OSError, ValueError):
        return False


def thu_muc_cho_phep(cwd: str) -> list[Path]:
    """Thư mục đang làm việc và additionalDirectories trong settings của nó (nơi `cd` vào là vô hại)."""
    if not cwd:
        return []
    ds = [Path(cwd)]
    for ten in ("settings.local.json", "settings.json"):
        try:
            cfg = json.loads((Path(cwd) / ".claude" / ten).read_text(encoding="utf-8"))
            ds += [Path(str(x)) for x in (cfg.get("permissions", {}).get("additionalDirectories") or [])]
        except (OSError, ValueError, AttributeError):
            continue
    return [p.expanduser().resolve() for p in ds]


def cd_toi(ts: list[str], cwd: str, cho_phep: list[Path]) -> str | None:
    """Thư mục `cd` tới khi nằm trong folder dự án hay là repo kit (chỉ đọc); None khi không hợp lệ."""
    if len(ts) != 1 or "$" in ts[0]:
        return None
    try:
        dich = (Path(cwd or ".") / Path(ts[0]).expanduser()).resolve()
    except (OSError, ValueError):
        return None
    if dich == KIT_GOC or any(dich == p or p in dich.parents for p in cho_phep):
        return dich.as_posix()
    return None


def xem_vo_hai(ct: str, ts: list[str]) -> bool:
    """Lệnh xem chữ chỉ được đọc đầu ra của lệnh trước, không được đọc file."""
    if any("/" in t or t.startswith("~") for t in ts):
        return False
    if ct in ("echo", "printf", "true", "sleep"):
        return True
    khong_co = [t for t in ts if not t.startswith("-")]
    if ct in ("grep", "egrep", "jq"):
        return len(khong_co) <= 1                   # chỉ mẫu tìm hay bộ lọc, không có tên file
    return all(t.isdigit() or "." not in t for t in khong_co)


def tach_lenh(lenh: str) -> list[list[str]] | None:
    lx = shlex.shlex(lenh.replace("\n", " ; "), posix=True, punctuation_chars=";&|<>")
    lx.whitespace_split = True
    lx.commenters = ""
    try:
        tu = list(lx)
    except ValueError:
        return None
    nhom, cur, i = [], [], 0
    while i < len(tu):
        t = tu[i]
        if t in TACH:
            if cur:
                nhom.append(cur)
            cur = []
        elif set(t) <= set("<>&") and ">" in t or t == "<":
            # chuyển hướng: chỉ cho 2>&1, >&2, >/dev/null, 2>/dev/null
            dich = tu[i + 1] if i + 1 < len(tu) else ""
            if t in (">&", "&>") and dich in ("1", "2"):
                i += 2
                continue
            if t in (">", ">>", "&>") and dich == "/dev/null":
                i += 2
                continue
            return None
        else:
            cur.append(t)
        i += 1
    if cur:
        nhom.append(cur)
    # "2>&1" bị tách thành "2" ">&" "1": bỏ số mô tả tệp còn treo cuối lệnh
    return [[t for j, t in enumerate(n) if not (t.isdigit() and j == len(n) - 1 and len(n) > 1)] for n in nhom]


def danh_gia(lenh: str, cwd: str = "") -> bool:
    lenh = RE_DATE.sub("GIO", lenh)
    if not lenh.strip() or any(c in lenh for c in CAM):
        return False
    cho_phep = thu_muc_cho_phep(cwd)
    nhom = tach_lenh(lenh)
    if not nhom:
        return False
    bien: set[str] = set()
    co_orca = False
    noi = cwd
    for n in nhom:
        j = 0
        while j < len(n) and GAN.match(n[j]):            # X=... đứng đầu
            ten, gt = GAN.match(n[j]).groups()
            if la_orca(gt, set()):
                bien.add(ten)
            elif "$" in gt:
                return False                                 # gán bằng biến khác: không đoán
            j += 1                                           # gán chữ thường (hay giờ từ $(date)): vô hại
        if j == len(n):
            continue                                         # chỉ là phép gán
        ct = n[j]
        if la_orca(ct, bien) or la_lenh_boc(n, j, noi):
            co_orca = True
        elif ct == "cd":
            noi = cd_toi(n[j + 1:], noi, cho_phep)
            if noi is None:
                return False
        elif ct in LENH_XEM:
            if not xem_vo_hai(ct, n[j + 1:]):
                return False
            continue
        else:
            return False
    return co_orca


TEN_BOT_SO = {"bot_prism": "bot-prism", "foreign_minister": "foreign-minister", "happy_hogan": "happy-hogan",
              "dum_e": "dum-e", "pepper_potts": "pepper-potts"}
DAI_LENH = 80


def dem_hoi(vao: dict, argv: list[str]) -> None:
    """PermissionRequest: ghi một dòng vào sổ sự kiện, không quyết thay anh."""
    a = dict(zip(argv[::2], argv[1::2]))
    bai_hoc, bot = a.get("--bai-hoc"), a.get("--bot", "")
    if not bai_hoc or not bot:
        return
    ti = vao.get("tool_input") or {}
    lenh = str(ti.get("command") or ti.get("file_path") or ti.get("url") or "")
    sk = {"luc": datetime.now().strftime("%Y-%m-%d %H:%M"), "bot": TEN_BOT_SO.get(bot, bot), "viec": "-",
          "loai": "do", "chi_so": "hoi-quyen", "gia_tri": 1, "cong_cu": str(vao.get("tool_name") or ""),
          "lenh": " ; ".join(" ".join(d.split()) for d in lenh.splitlines() if d.strip())[:DAI_LENH]}
    p = Path(bai_hoc)
    p.mkdir(parents=True, exist_ok=True)
    with (p / "su-kien.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(sk, ensure_ascii=False) + "\n")


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        vao = json.load(sys.stdin)
        if argv[:1] == ["--dem-hoi"]:
            dem_hoi(vao, argv[1:])
            return 0
        if vao.get("tool_name") != "Bash":
            return 0
        vao_tool = dict(vao.get("tool_input") or {})
        lenh = str(vao_tool.get("command") or "")
        if danh_gia(lenh, str(vao.get("cwd") or "")):
            # Orca CLI nói chuyện với ứng dụng Orca, trong sandbox không gọi được: chạy ngoài sandbox ngay,
            # khỏi một lần chạy hỏng rồi chạy lại (như sandbox.excludedCommands, mà khớp được dạng $O)
            vao_tool["dangerouslyDisableSandbox"] = True
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "allow",
                "permissionDecisionReason": "tony_agents: lệnh gọi Orca (kit/hook_quyen.py)",
                "updatedInput": vao_tool}}))
    except Exception:  # noqa: BLE001 — hook không bao giờ được làm hỏng phiên
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
