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

Kit 1.10 (retro kit 1.9, anh chốt 16/12/2026) thêm:
  - PermissionRequest phân biệt lượt nền (look-around của Orca, không có transcript trên đĩa, Orca tự từ chối mọi hỏi,
    anh không phải bấm): ghi `hoi-quyen-nen`, không tính là anh phải vào pane. Lượt thường của bot ở Projects
    (`--pane`) ghi thêm `cho-anh-vao-pane`; `--bao <địa chỉ Jarvis>` gửi Jarvis một dòng "pane X đang chờ anh bấm quyền"
    (mỗi bot tối đa một tin mỗi 10 phút) để anh không phải tự đi tìm pane.
  - SessionStart (`--luu-y --bai-hoc <thư mục> --bot <bot>`): in lưu ý chờ duyệt gọn của bot (kit/luu_y.py, V14).
  - Stop của Jarvis (`--dung-jarvis --so <CAU-HOI-MO.json>`): chặn kết thúc lượt khi sổ câu hỏi còn câu anh đã trả lời
    mà chưa chuyển, hay có lời mới mà chưa đối chiếu (kit/so_cau_hoi.py, V3). Chặn một lần mỗi lượt.

Kit 1.16 (retro 24/12/2026):
  - PreToolUse `--tra-lenh-ghep` (lệnh cài chỉ thêm ở máy không có sandbox, tức Windows): lệnh ghép có gán biến, `$(...)`
    hay `cd` đứng trước lệnh khác thì trả "deny" kèm cách viết đúng, để bot tự viết lại thay vì anh phải bấm. Claude Code
    không nhớ được quyền cho dạng này nên lần nào cũng hỏi. Máy có sandbox thì lệnh đó tự chạy, không cần trả.
  - Lỗi trong hook ghi vào `<thư mục bài học>/.hook-loi.log` khi biết thư mục bài học (trước đây im lặng, nên không biết
    vì sao hai lần hỏi quyền của Bot PRISM không vào sổ).

Không bao giờ làm hỏng phiên: lỗi gì cũng thoát 0, không in gì.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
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
# script của kit cần chạy ngoài sandbox: lệnh bọc Orca, mở phiên (gọi Orca bên trong), chụp màn và chạy bộ kiểm
# prototype (Chromium lỗi Mach port; kiem_chay.py tự chặn thư mục ngoài folder dự án, kit 1.12)
SCRIPT_KIT = {(KIT_GOC / "kit" / t).as_posix() for t in ("orca_gui.py", "mo_phien.py", "chup_man.py", "kiem_chay.py")}
LENH_BOC = (KIT_GOC / "kit" / "orca_gui.py").as_posix()
PYTHON = {"python3", "python", "py"}


def la_orca(tu: str, bien: set[str]) -> bool:
    if tu in TEN_ORCA or GIA_TRI_ORCA.match(tu):
        return tu.rsplit("/", 1)[-1] in TEN_ORCA or tu.startswith("$")
    m = re.match(r"^\$\{?([A-Za-z_]\w*)\}?$", tu)
    return bool(m and m.group(1) in bien)


def la_lenh_boc(n: list[str], j: int, cwd: str = "") -> bool:
    """`python3 <kit>/kit/orca_gui.py|mo_phien.py|chup_man.py|kiem_chay.py ...` của chính bộ kit này (1.9), kể cả đường dẫn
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


CACH_VIET = ("Mỗi lần gọi Bash một lệnh, viết thẳng giá trị vào lệnh. Thay biến bằng đường dẫn tuyệt đối; thay `cd X && git ...` "
             "bằng `git -C X ...`; script thì gọi bằng đường dẫn tuyệt đối; cần đứng ở thư mục khác thì gọi `cd X` thành một "
             "lệnh riêng trước. Lọc, đếm nhiều bước thì ghi script .py vào `cong-cu/` rồi chạy `py <script>`. Cần giờ thì "
             "`orca_gui.py gio`.")


def lenh_ghep(lenh: str) -> str:
    """Lý do trả lại một lệnh ghép (kit 1.16); rỗng khi để Claude Code xử như thường. Không chắc thì không trả."""
    if "<<" in lenh:                                         # heredoc: nội dung bên trong không phải lệnh
        return ""
    trong_nhay_don = re.sub(r"'[^']*'", "''", lenh)          # chữ trong nháy đơn không được shell thay
    if "$(" in trong_nhay_don or "`" in trong_nhay_don:
        return "lệnh có `$(...)`"
    lx = shlex.shlex(lenh.replace("\\\n", " ").replace("\n", " ; "), posix=True, punctuation_chars=";&|")
    lx.whitespace_split = True
    lx.commenters = ""
    try:
        tu = list(lx)
    except ValueError:
        return ""
    nhom: list[list[str]] = [[]]
    for t in tu:
        if t in TACH:
            nhom.append([])
        else:
            nhom[-1].append(t)
    nhom = [n for n in nhom if n]
    for i, n in enumerate(nhom):
        if all(GAN.match(t) for t in n):
            return f"lệnh gán biến `{n[0][:40]}` rồi mới gọi lệnh khác" if len(nhom) > 1 else ""
        if n[0] == "cd" and i + 1 < len(nhom):
            return "lệnh `cd` ghép với lệnh khác"
    return ""


def ghi_loi(argv: list[str], e: Exception) -> None:
    """Một dòng lỗi vào `.hook-loi.log` của thư mục bài học; không biết thư mục thì thôi."""
    try:
        bh = doc_co(argv).get("--bai-hoc")
        if bh and bh is not True:
            with (Path(str(bh)) / ".hook-loi.log").open("a", encoding="utf-8") as f:
                f.write(f"{datetime.now():%Y-%m-%d %H:%M} {' '.join(argv)[:120]}: {type(e).__name__}: {e}\n")
    except Exception:  # noqa: BLE001
        pass


TEN_BOT_SO = {"bot_prism": "bot-prism", "foreign_minister": "foreign-minister", "happy_hogan": "happy-hogan",
              "dum_e": "dum-e", "pepper_potts": "pepper-potts"}
DAI_LENH = 80
TEN_PANE = {"vision": "Vision", "bot_prism": "Bot PRISM", "foreign_minister": "Foreign Minister",
            "karen": "Karen · Giữ sổ", "happy_hogan": "Happy Hogan · Giám khảo", "dum_e": "Dum-E · Prototype builder",
            "pepper_potts": "Pepper Potts", "friday": "Friday", "tony": "Tony"}


def doc_co(argv: list[str]) -> dict:
    """--khoa giá-trị ...; cờ đứng một mình (--pane) thành True."""
    a, i = {}, 0
    while i < len(argv):
        if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
            a[argv[i]] = argv[i + 1]
            i += 2
        else:
            a[argv[i]] = True
            i += 1
    return a


def la_luot_nen(vao: dict) -> bool:
    """Lượt look-around (và dọn trí nhớ) của Orca chạy không lưu transcript (persistSession: false), Orca tự từ chối
    mọi lần hỏi: anh không thấy hộp nào. Lượt thường luôn có transcript trên đĩa."""
    tp = str(vao.get("transcript_path") or "")
    return not tp or not Path(tp).expanduser().is_file()


GIAN_CACH_BAO = 600   # giây: mỗi bot tối đa một tin báo Jarvis mỗi 10 phút


def bao_jarvis(bai_hoc: Path, bot: str, dia_chi: str, lenh: str, cwd: str) -> None:
    """Gửi Jarvis một dòng: pane của bot đang chờ anh bấm quyền (kit 1.10, V7). Không chờ Orca trả lời."""
    moc = bai_hoc / ".bao-quyen.json"
    try:
        d = json.loads(moc.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    if time.time() - float(d.get(bot, 0)) < GIAN_CACH_BAO:
        return
    d[bot] = time.time()
    moc.write_text(json.dumps(d), encoding="utf-8")
    ten = TEN_PANE.get(bot, bot)
    boc = [sys.executable, LENH_BOC, "orchestration", "send", "--type", "handoff", "--to", dia_chi,
           "--subject", f"Pane {ten} đang chờ anh bấm quyền",
           "--body=" + f"Pane {ten} ({cwd}) đang dừng ở hộp hỏi quyền: {lenh[:DAI_LENH]}. Báo anh một dòng kèm tên pane; "
                       "không gửi lại việc cho bot này tới khi anh bấm. (hook_quyen.py, kit 1.10)"]
    subprocess.Popen(boc, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def dem_hoi(vao: dict, argv: list[str]) -> None:
    """PermissionRequest: ghi sổ sự kiện, báo Jarvis nếu được cấu hình; không quyết thay anh."""
    a = doc_co(argv)
    bai_hoc, bot = a.get("--bai-hoc"), str(a.get("--bot", ""))
    if not bai_hoc or not bot or bai_hoc is True:
        return
    ti = vao.get("tool_input") or {}
    lenh = str(ti.get("command") or ti.get("file_path") or ti.get("url") or "")
    lenh = " ; ".join(" ".join(d.split()) for d in lenh.splitlines() if d.strip())
    nen = la_luot_nen(vao)
    goc = {"luc": datetime.now().strftime("%Y-%m-%d %H:%M"), "bot": TEN_BOT_SO.get(bot, bot), "viec": "-",
           "loai": "do", "gia_tri": 1, "cong_cu": str(vao.get("tool_name") or ""), "lenh": lenh[:DAI_LENH]}
    dong = [dict(goc, chi_so="hoi-quyen-nen" if nen else "hoi-quyen")]
    if a.get("--pane") and not nen:
        dong.append(dict(goc, chi_so="cho-anh-vao-pane"))
    p = Path(bai_hoc)
    p.mkdir(parents=True, exist_ok=True)
    with (p / "su-kien.jsonl").open("a", encoding="utf-8") as f:
        for sk in dong:
            f.write(json.dumps(sk, ensure_ascii=False) + "\n")
    dia_chi = a.get("--bao")
    if dia_chi and dia_chi is not True and not nen:
        bao_jarvis(p, bot, str(dia_chi), lenh, str(vao.get("cwd") or ""))


def luc_loi_moi(transcript: str) -> str:
    """Giờ (ISO, UTC) của tin không phải kết quả công cụ mới nhất trong transcript: lời anh hay tin bot gửi tới."""
    try:
        with open(transcript, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 400_000))
            dong = f.read().decode("utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    for d in reversed(dong):
        try:
            x = json.loads(d)
        except ValueError:
            continue
        if x.get("type") != "user" or x.get("isMeta"):
            continue
        nd = (x.get("message") or {}).get("content")
        if isinstance(nd, list) and nd and all(isinstance(k, dict) and k.get("type") == "tool_result" for k in nd):
            continue
        try:
            return datetime.fromisoformat(str(x.get("timestamp", "")).replace("Z", "+00:00")) \
                .astimezone(timezone.utc).isoformat(timespec="seconds")
        except ValueError:
            return ""
    return ""


def dung_jarvis(vao: dict, argv: list[str]) -> None:
    """Stop của Jarvis: chặn kết thúc lượt khi sổ câu hỏi còn câu phải chuyển (một lần mỗi lượt)."""
    if vao.get("stop_hook_active"):
        return
    so = doc_co(argv).get("--so")
    if not so or so is True:
        return
    sch = _nap("so_cau_hoi")
    try:
        d = sch.doc(Path(str(so)))
    except (OSError, ValueError):
        return
    ly_do = sch.ly_do_chan(d, luc_loi_moi(str(vao.get("transcript_path") or "")))
    if ly_do:
        print(json.dumps({"decision": "block", "reason": f"tony_agents (sổ câu hỏi {so}): {ly_do}"},
                         ensure_ascii=False))


def luu_y(argv: list[str]) -> None:
    a = doc_co(argv)
    if a.get("--bai-hoc") and a.get("--bot"):
        ra = _nap("luu_y").in_luu_y(str(a["--bai-hoc"]), str(a["--bot"]))
        if ra:
            print(ra)


def _nap(ten: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(ten, Path(__file__).resolve().parent / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        vao = json.load(sys.stdin)
        if argv[:1] == ["--dem-hoi"]:
            dem_hoi(vao, argv[1:])
            return 0
        if argv[:1] == ["--luu-y"]:
            luu_y(argv[1:])
            return 0
        if argv[:1] == ["--dung-jarvis"]:
            dung_jarvis(vao, argv[1:])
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
        elif "--tra-lenh-ghep" in argv and (ly_do := lenh_ghep(lenh)):
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": f"tony_agents (luật chung 22): {ly_do}, Claude Code sẽ hỏi anh lần nào cũng "
                                            f"vậy. {CACH_VIET}"}}, ensure_ascii=False))
    except Exception as e:  # noqa: BLE001 — hook không bao giờ được làm hỏng phiên
        ghi_loi(argv, e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
