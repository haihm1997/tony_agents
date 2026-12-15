#!/usr/bin/env python3
"""Lệnh bọc một dòng cho mọi lần bot gọi Orca (kit 1.9).

Vì sao cần (anh chốt 10/12/2026, thread "Tìm gốc rễ Jarvis hỏi quyền liên tục"): skill của Orca dạy bot gọi CLI qua
biến shell, `O="${ORCA_CLI_COMMAND:-orca}"; T=$(date ...); $O orchestration send ...`. Lệnh có tên là biến và có
`$(...)` thì không rule cho phép nào khớp, bấm "Allow" cũng không nhớ được, nên lần nào Claude Code cũng hỏi anh.
Lệnh bọc này có đường dẫn cố định, một rule `Bash(python3 <kit>/kit/orca_gui.py *)` khớp mọi lần, trên Mac (sandbox)
lẫn Windows máy công ty (không sandbox, không auto mode).

Cách dùng: viết đúng tham số như gọi `orca`, chỉ thay chữ `orca` bằng lệnh bọc.

    python3 <kit>/kit/orca_gui.py orchestration send --type handoff --to <handle> \
        --subject "Phiếu 13: duyệt lô {GIO}" --body-file <phiếu.md>
    python3 <kit>/kit/orca_gui.py orchestration reply --id <message_id> --body "Xong, phiếu trả: <đường dẫn>"
    python3 <kit>/kit/orca_gui.py terminal list --include-visual-layouts --json
    python3 <kit>/kit/orca_gui.py huong-dan orchestration      # thay cho `orca skills get orchestration`
    python3 <kit>/kit/orca_gui.py gio                           # in giờ hiện tại, thay cho lệnh date

Lệnh bọc làm thêm ba việc để bot khỏi viết lệnh ghép:
  - Tự chọn file chạy Orca theo đúng thứ tự skill orchestration của Orca: ORCA_CLI_COMMAND, orca-dev khi có
    ORCA_DEV_REPO_ROOT, orca-ide trên Linux ngoài terminal của Orca, còn lại là orca.
  - `{GIO}` và `{NGAY}` trong mọi tham số được thay bằng giờ (YYYY-MM-DD HH:MM) và ngày hiện tại; `{ISO+10}` là giờ
    sau 10 phút dạng ISO có múi giờ, cho lời nhắc `automations create --once --by {ISO+10}` (kit 1.10).
  - `--body-file <file>` được đọc rồi chuyển thành `--body=<nội dung>` (tin dài, có dấu nháy vẫn an toàn).
  - Giá trị bắt đầu bằng `-` (phiếu mở đầu bằng dòng `---` của front matter) được gắn liền cờ, `--body=<giá trị>`:
    Orca coi chữ đứng sau cờ mà bắt đầu bằng `--` là một cờ khác (kit 1.10, Vision 15/12/2026).
  - `huong-dan <tên skill>` chạy `skills get` rồi viết lại mọi chỗ `$O`, `ORCA` trong hướng dẫn thành lệnh bọc.

Mã thoát: mã thoát của Orca; 127 khi không tìm thấy file chạy Orca (in rõ lỗi, không thử file khác).
"""

from __future__ import annotations

import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TU_GIO = {"{GIO}": "%Y-%m-%d %H:%M", "{NGAY}": "%Y-%m-%d"}
# gán biến Orca trong hướng dẫn: O="${ORCA_CLI_COMMAND:-orca}"  /  ORCA=$(...)  → bỏ cả dòng
RE_DONG_GAN = re.compile(r'^\s*(?:export\s+)?[A-Z_]*O(?:RCA)?\s*=\s*["\']?\$\{?ORCA_CLI_COMMAND.*$', re.M)
# chỗ gọi: "$O" ... / ${O} ... / $O ... / ORCA ... (chữ thay thế trong skill của Orca)
RE_GOI = re.compile(r'"\$\{?O\}?"|\$\{O\}|\$O\b')
RE_ORCA = re.compile(r'(^[ \t>]*|`|\$ )ORCA(?=[ \t]+[a-z])', re.M)   # chữ ORCA đầu dòng lệnh hay trong `...`


def lenh_boc() -> str:
    """Cách gọi lại chính lệnh này, đúng như rule cho phép ghi (python3 <đường dẫn tuyệt đối>)."""
    py = "py" if platform.system() == "Windows" else "python3"
    return f"{py} {Path(__file__).resolve().as_posix()}"


def chon_orca(env: dict | None = None, he: str | None = None) -> list[str]:
    env = os.environ if env is None else env
    he = he or platform.system()
    gt = (env.get("ORCA_CLI_COMMAND") or "").strip()
    if gt:
        if Path(gt).exists() or shutil.which(gt):
            return [gt]
        return shlex.split(gt, posix=he != "Windows")
    if env.get("ORCA_DEV_REPO_ROOT"):
        return ["orca-dev"]
    if he == "Linux" and not env.get("ORCA_TERMINAL_HANDLE"):
        return ["orca-ide"]          # /usr/bin/orca trên Linux là trình đọc màn hình GNOME
    return ["orca"]


RE_ISO_CONG = re.compile(r"\{ISO\+(\d{1,4})\}")


def thay_gio(tham_so: list[str], luc: datetime | None = None) -> list[str]:
    """{GIO}, {NGAY}; kit 1.10: {ISO+N} = giờ sau N phút, ISO 8601 có múi giờ, cho `automations create --once --by`."""
    luc = luc or datetime.now()
    ra = []
    for t in tham_so:
        for k, dang in TU_GIO.items():
            t = t.replace(k, luc.strftime(dang))
        t = RE_ISO_CONG.sub(lambda m: (luc + timedelta(minutes=int(m.group(1)))).astimezone()
                            .isoformat(timespec="seconds"), t)
        ra.append(t)
    return ra


# không đọc file bí mật làm nội dung tin (rule chặn đọc của kit không áp vào script)
BI_MAT = re.compile(r"(^|/)(\.ssh|\.aws|\.gnupg|\.kube|\.docker|\.azure|Keychains)(/|$)|(^|/)\.config/gcloud(/|$)"
                    r"|(^|/)(\.env(\..*)?|\.netrc|\.npmrc|\.git-credentials)$")


def doc_file_tin(duong_dan: str) -> str:
    p = Path(duong_dan).expanduser().resolve()
    if BI_MAT.search(p.as_posix()):
        raise OSError(f"{duong_dan} là file bí mật, không gửi qua Orca")
    return p.read_text(encoding="utf-8").strip()


# cờ mang chữ tự do: giá trị bắt đầu bằng "-" phải gắn liền cờ bằng "=" (parser của Orca: `--x --y` là hai cờ)
CO_CHU = {"--body", "--subject", "--text", "--comment", "--note", "--reason", "--title", "--description",
          "--prompt", "--ask", "--option", "--why", "--done-means", "--name"}


def doc_body_file(tham_so: list[str]) -> list[str]:
    ra, i = [], 0
    while i < len(tham_so):
        t = tham_so[i]
        if t == "--body-file" and i + 1 < len(tham_so) and tham_so[i + 1] != "-":
            ra.append("--body=" + doc_file_tin(tham_so[i + 1]))
            i += 2
            continue
        if t.startswith("--body-file=") and t != "--body-file=-":
            ra.append("--body=" + doc_file_tin(t.split("=", 1)[1]))
            i += 1
            continue
        if t in CO_CHU and i + 1 < len(tham_so) and tham_so[i + 1].startswith("-"):
            ra.append(f"{t}={tham_so[i + 1]}")
            i += 2
            continue
        ra.append(t)
        i += 1
    return ra


def viet_lai_huong_dan(chu: str, boc: str | None = None) -> str:
    boc = boc or lenh_boc()
    chu = RE_DONG_GAN.sub("", chu)
    chu = RE_GOI.sub(boc, chu)
    chu = RE_ORCA.sub(lambda m: m.group(1) + boc, chu)
    dau = (f"> Kit tony_agents: gọi Orca bằng `{boc} <tham số>`, mỗi lần gọi Bash một lệnh, không gán biến, "
           "không `$(...)`. Cần giờ thì viết `{GIO}` trong tham số. Tin dài thì `--body-file <file>`.\n\n")
    return dau + chu


def chay(lenh: list[str], bat: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(lenh, capture_output=bat, text=True, encoding="utf-8" if bat else None)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "gio":
        print(datetime.now().strftime(TU_GIO["{GIO}"]))
        return 0
    orca = chon_orca()
    if not (Path(orca[0]).exists() or shutil.which(orca[0])):
        print(f"LỖI: không thấy lệnh Orca '{orca[0]}'. Mở Orca (chat của Orca tự đặt ORCA_CLI_COMMAND) "
              "hoặc báo anh; không thử lệnh khác.", file=sys.stderr)
        return 127
    if argv[0] == "huong-dan":
        ten = argv[1:] or ["orchestration"]
        kq = chay(orca + ["skills", "get"] + ten, bat=True)
        if kq.returncode != 0:
            sys.stderr.write(kq.stderr or kq.stdout)
            return kq.returncode
        print(viet_lai_huong_dan(kq.stdout))
        return 0
    try:
        tham_so = doc_body_file(thay_gio(argv))
    except OSError as e:
        print(f"LỖI: không đọc được --body-file: {e}", file=sys.stderr)
        return 2
    return chay(orca + tham_so).returncode


if __name__ == "__main__":
    sys.exit(main())
