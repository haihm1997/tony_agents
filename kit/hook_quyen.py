#!/usr/bin/env python3
"""Hook PreToolUse (Bash) của kit 1.8: tự duyệt lệnh gọi Orca, ở mọi dạng viết.

Vì sao cần (10/12/2026): skill orchestration của Orca dạy bot gọi CLI qua biến, ví dụ
    O="${ORCA_CLI_COMMAND:-orca}"; $O orchestration --help 2>&1 | head -40
Lệnh bắt đầu bằng biến nên rule `Bash(orca *)` và `sandbox.excludedCommands` không khớp: lệnh chạy trong sandbox,
không gọi được ứng dụng Orca, bot chạy lại ngoài sandbox, Claude Code hỏi anh mỗi lần.

Hook đọc lệnh, chỉ trả "allow" (kèm chạy ngoài sandbox) khi mọi lệnh con là gọi Orca (orca, orca-ide, orca-dev, đường dẫn tới chúng,
$ORCA_CLI_COMMAND, hoặc biến vừa gán bằng một trong các giá trị đó) hay lệnh xem chữ vô hại (head, grep, jq...),
và có ít nhất một lệnh gọi Orca. Có $(...), dấu `, ghi ra file (trừ /dev/null, 2>&1) thì im lặng: Claude Code
xử lý như thường. Rule deny/ask (file bí mật, git push) vẫn thắng hook.

Không bao giờ làm hỏng phiên: lỗi gì cũng thoát 0, không in gì.
"""

from __future__ import annotations

import json
import re
import shlex
import sys

TEN_ORCA = {"orca", "orca-ide", "orca-dev"}
GIA_TRI_ORCA = re.compile(r"^(\$\{ORCA_CLI_COMMAND(:-[\w./-]*)?\}|\$ORCA_CLI_COMMAND|[\w./~-]*/?(orca|orca-ide|orca-dev))$")
# lệnh xem chữ từ đầu ra của orca; không nhận tham số giống đường dẫn (không cho đọc file, kể cả file bí mật)
LENH_XEM = {"head", "tail", "echo", "printf", "jq", "grep", "egrep", "wc", "sort", "uniq", "cut", "tr", "true",
            "column", "sleep"}
CAM = ("$(", "`", "<(", ">(")
GAN = re.compile(r"^([A-Za-z_]\w*)=(.*)$", re.S)
TACH = {";", "&&", "||", "|", "&", "\n", "|&"}


def la_orca(tu: str, bien: set[str]) -> bool:
    if tu in TEN_ORCA or GIA_TRI_ORCA.match(tu):
        return tu.rsplit("/", 1)[-1] in TEN_ORCA or tu.startswith("$")
    m = re.match(r"^\$\{?([A-Za-z_]\w*)\}?$", tu)
    return bool(m and m.group(1) in bien)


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


def danh_gia(lenh: str) -> bool:
    if not lenh.strip() or any(c in lenh for c in CAM):
        return False
    nhom = tach_lenh(lenh)
    if not nhom:
        return False
    bien: set[str] = set()
    co_orca = False
    for n in nhom:
        j = 0
        while j < len(n) and GAN.match(n[j]):            # X=... đứng đầu
            ten, gt = GAN.match(n[j]).groups()
            if la_orca(gt, set()):
                bien.add(ten)
            elif gt:
                return False                                 # gán giá trị lạ: không đoán
            j += 1
        if j == len(n):
            continue                                         # chỉ là phép gán
        ct = n[j]
        if la_orca(ct, bien):
            co_orca = True
        elif ct in LENH_XEM:
            if not xem_vo_hai(ct, n[j + 1:]):
                return False
            continue
        else:
            return False
    return co_orca


def main() -> int:
    try:
        vao = json.load(sys.stdin)
        if vao.get("tool_name") != "Bash":
            return 0
        vao_tool = dict(vao.get("tool_input") or {})
        lenh = str(vao_tool.get("command") or "")
        if danh_gia(lenh):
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
