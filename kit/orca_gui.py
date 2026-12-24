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
  - Kit 1.16, với `orchestration send | reply | worker_done`: ghi sổ giao nhận (kit/so_giao_nhan.py); phiếu trả gửi
    `bot:<tên>` mà thiếu `--chat` thì tự điền từ `tra_cho` của phiếu gốc hay `chat_dieu_phoi` của kế hoạch, không tìm
    được thì từ chối gửi (trước đây tin rơi sang chat khác của Jarvis); gửi tới một pane đã tắt, đang ở màn đăng nhập
    hay hết hạn mức thì dừng và in cách khôi phục. Chắc chắn màn bị nhận nhầm thì thêm `--bo-kiem-man`.
  - `so-phieu <thư mục việc> --tu <bot> --den <bot>` cấp số và in đường dẫn phiếu kế tiếp, không đếm tay (kit 1.16).
  - `huong-dan <tên skill>` chạy `skills get` rồi viết lại mọi chỗ `$O`, `ORCA` trong hướng dẫn thành lệnh bọc.

Mã thoát: mã thoát của Orca; 2 thiếu tham số hay địa chỉ (chưa gửi); 3 pane không nhận được tin (chưa gửi); 127 khi không tìm thấy
file chạy Orca (in rõ lỗi, không thử file khác).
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

sys.path.insert(0, str(Path(__file__).resolve().parent))   # module cùng thư mục, nạp khi cần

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
    return subprocess.run(lenh, capture_output=bat, text=True, encoding="utf-8" if bat else None,
                          errors="replace" if bat else None)


# ---------------------------------------------------------------- gửi tin (kit 1.16)

GHI_SO = {"send", "reply", "worker-done", "worker_done"}
RE_CHAT = re.compile(r"--chat[ =]([^\s\"'`]+)")


def tim_chat(phieu: Path, fm: dict, den: str, du_an: dict) -> str:
    """Chat điều phối phải nhận tin: `tra_cho` của phiếu gốc, rồi `chat_dieu_phoi` trong KE-HOACH.md của việc."""
    import so_giao_nhan as sgn
    import viec as v
    viec, so = phieu.parent.name, v.so(fm.get("tra_loi_phieu", ""))
    jarvis = (du_an.get("thu_muc_bot") or {}).get("jarvis", "")
    noi = [phieu.parent] + ([Path(du_an["ban_giao"]) / viec] if du_an.get("ban_giao") else []) \
        + ([Path(jarvis) / "viec" / viec] if jarvis else [])
    for tm in noi:
        for p, f in v.cac_phieu(tm):
            if so and v.so(f.get("phieu") or p.name.split("-", 1)[0]) == so and p != phieu:
                m = RE_CHAT.search(f.get("tra_cho", ""))
                if m and sgn.ten_bot(f["tra_cho"]) == sgn.ten_bot(den):
                    return m.group(1)
    if sgn.ten_bot(den) == "jarvis":
        for tm in noi:
            c = v.front_matter(tm / "KE-HOACH.md").get("chat_dieu_phoi", "")
            if c and "<" not in c:
                return c
    return ""


def kiem_dia_chi(tham_so: list[str]) -> tuple[list[str], str]:
    """(tham số đã điền địa chỉ, lỗi). Chỉ xét tin `send` có phiếu kèm theo; tin khác giữ nguyên."""
    import so_giao_nhan as sgn
    import viec as v
    phieu = sgn.phieu_trong_tin(tham_so)
    den = sgn.co(tham_so, "--to")
    m = RE_CHAT.search(den)
    if tham_so[1] == "send" and den.startswith("bot:") and m:   # bot dán nguyên `tra_cho` vào --to: tách thành hai cờ
        return _thay_to(tham_so, den.split(" --chat", 1)[0].strip()) + ["--chat", m.group(1)], ""
    if tham_so[1] != "send" or phieu is None or not den:
        return tham_so, ""
    fm = v.front_matter(phieu)
    if fm.get("tu") == "jarvis" and fm.get("den") not in ("jarvis", "anh", "") and not fm.get("tra_cho") \
            and not fm.get("tra_loi_phieu"):
        return tham_so, (f"phiếu {phieu.name} Jarvis giao mà thiếu `tra_cho`: ghi `tra_cho: bot:Jarvis --chat <id chat điều "
                         "phối của việc>` vào front matter rồi gửi lại (xem id bằng `orca_gui.py bot chats --bot Jarvis`)")
    if not den.startswith("bot:") or sgn.co(tham_so, "--chat") or not fm.get("tra_loi_phieu"):
        return tham_so, ""
    chat = tim_chat(phieu, fm, den, sgn.tim_du_an(Path.cwd().resolve(), phieu)[0])
    if chat:
        print(f"Điền --chat {chat} (chat đã giao phiếu {fm['tra_loi_phieu']}).", file=sys.stderr)
        return tham_so + ["--chat", chat], ""
    return tham_so, (f"phiếu trả gửi {den} mà không biết chat nào đã giao phiếu {fm['tra_loi_phieu']} (phiếu gốc không có "
                     "`tra_cho: ... --chat <id>`, KE-HOACH.md không có `chat_dieu_phoi`). Trả bằng `orchestration reply --id "
                     "<message_id của tin giao việc>`, hoặc thêm `--chat <id>`")


def _thay_to(tham_so: list[str], den: str) -> list[str]:
    ra, i = [], 0
    while i < len(tham_so):
        if tham_so[i] == "--to":
            ra += ["--to", den]
            i += 2
        else:
            ra.append(f"--to={den}" if tham_so[i].startswith("--to=") else tham_so[i])
            i += 1
    return ra


def kiem_pane(tham_so: list[str]) -> str:
    """Lỗi khi pane nhận (handle terminal) không nhận được tin; rỗng khi gửi được hay không biết."""
    import man_hinh
    import so_giao_nhan as sgn
    den = sgn.co(tham_so, "--to")
    if tham_so[1] != "send" or not den or re.match(r"(bot|dispatch|orca_session_id|run|task):", den):
        return ""
    con, man = man_hinh.doc_man(den)
    if con is False:
        return (f"pane {den} không còn. Mở phiên mới kèm phiếu: mo_phien.py --ho-so <hồ sơ> --bot <mã bot> --viec \"<việc>\" "
                "--viec-dau <phiếu> --that (Jarvis hay Vision chạy; bot khác báo Jarvis). Đừng gửi lại tới handle cũ")
    tt = man_hinh.xep(man) if con else ""
    if tt == "dang-nhap":
        return f"pane {den} đang ở màn đăng nhập hay chọn tài khoản: báo anh một dòng kèm tên pane, anh đăng nhập xong mới gửi"
    if tt == "het-han-muc":
        mo = man_hinh.gio_mo_lai(man)
        if mo is None:
            return f"pane {den} hết hạn mức, màn không ghi giờ mở lại: báo anh một dòng"
        hen = (mo + timedelta(minutes=5)).astimezone().isoformat(timespec="seconds")
        return (f"pane {den} hết hạn mức tới {mo:%H:%M %d/%m}. Hẹn gửi lại: automations create --bot Jarvis --name \"Gửi lại "
                f"sau hạn mức\" --once --by \"{hen}\" --prompt \"Gửi lại phiếu <đường dẫn>\"")
    if tt == "cho-quyen":
        print(f"LƯU Ý: pane {den} đang chờ anh bấm hộp hỏi quyền; tin vẫn gửi, bot đọc sau khi anh bấm.", file=sys.stderr)
    return ""


def cap_so_phieu(tham_so: list[str]) -> int:
    import so_giao_nhan as sgn
    import viec as v
    tu, den = sgn.ten_bot(sgn.co(tham_so, "--tu")), sgn.ten_bot(sgn.co(tham_so, "--den"))
    tm = Path(tham_so[0]).expanduser() if tham_so and not tham_so[0].startswith("-") else None
    if tm is None or not tm.is_dir() or not tu or not den:
        print("LỖI: dùng `orca_gui.py so-phieu <thư mục việc có thật> --tu <bot> --den <bot>`", file=sys.stderr)
        return 2
    n = v.so_phieu_ke(tm)
    (tm / ".so-phieu").write_text(f"{n}\n", encoding="utf-8")
    print((tm / f"{n:02d}-{tu}-den-{den}.md").as_posix())
    return 0


def gui_tin(orca: list[str], tham_so: list[str]) -> int:
    """Gửi một tin orchestration: kiểm địa chỉ, kiểm pane, gửi, ghi sổ giao nhận."""
    bo_kiem = "--bo-kiem-man" in tham_so
    tham_so = [t for t in tham_so if t != "--bo-kiem-man"]
    tham_so, loi = kiem_dia_chi(tham_so)
    if loi:
        print(f"CHƯA GỬI: {loi}.", file=sys.stderr)
        return 2
    loi = "" if bo_kiem else kiem_pane(tham_so)
    if loi:
        print(f"CHƯA GỬI: {loi}.", file=sys.stderr)
        return 3
    kq = chay(orca + doc_body_file(tham_so), bat=True)
    sys.stdout.write(kq.stdout or "")
    sys.stderr.write(kq.stderr or "")
    if kq.returncode == 0:
        try:
            import so_giao_nhan
            so_giao_nhan.ghi(tham_so, kq.stdout or "")
        except Exception as e:  # noqa: BLE001 — tin đã gửi, lỗi ghi sổ không được làm bot gửi lại
            print(f"LƯU Ý: tin đã gửi, chưa ghi được sổ giao nhận: {e}", file=sys.stderr)
    return kq.returncode


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "gio":
        print(datetime.now().strftime(TU_GIO["{GIO}"]))
        return 0
    if argv[0] == "so-phieu":
        return cap_so_phieu(argv[1:])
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
        if argv[0] == "orchestration" and len(argv) > 1 and argv[1] in GHI_SO:
            return gui_tin(orca, thay_gio(argv))
        tham_so = doc_body_file(thay_gio(argv))
    except OSError as e:
        print(f"LỖI: không đọc được --body-file: {e}", file=sys.stderr)
        return 2
    return chay(orca + tham_so).returncode


if __name__ == "__main__":
    sys.exit(main())
