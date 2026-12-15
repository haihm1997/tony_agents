"""Khối quyền Claude Code cho bot (kit 1.7): bot tự duyệt việc trong folder dự án, chỉ hỏi anh khi ra ngoài.

Anh chốt 10/12/2026:
  1. Đọc, sửa file, chạy lệnh trong folder dự án: bot tự duyệt.
  2. Thao tác, sửa, xem thông tin nhạy cảm ngoài folder dự án: hỏi anh.

Cách làm (phương án A anh chọn): ghi vào `.claude/settings.local.json` ở thư mục phiên của bot
  - permissions.defaultMode = acceptEdits: sửa file, mkdir, mv, cp trong folder dự án không hỏi.
  - permissions.additionalDirectories = mọi folder dự án (Phase 0, bàn giao, bài học, thư mục từng bot, prototype,
    repo PRISM, thư mục anh thêm). Jarvis ở mục Bots chạy trong ~/.orca/bots/<nhà> nên cần khối này mới với tới việc.
  - sandbox bật, autoAllowBashIfSandboxed: lệnh Bash chạy không hỏi nhưng hệ điều hành chỉ cho ghi trong các folder
    trên; lệnh cần ra ngoài sandbox hay gọi tên miền lạ thì Claude Code hỏi anh như cũ.
  - `orca` và `kit/mo_phien.py` (nói chuyện với ứng dụng Orca) chạy ngoài sandbox, được cho phép sẵn.
  - Đọc repo kit và hồ sơ: cho phép; ghi: không (trừ bot Tony, vốn chạy trong repo kit).
  - Chặn đọc file bí mật (~/.ssh, ~/.aws, keychain, .env...), `git push` luôn hỏi (anh push).
Windows không có sandbox: lùi về danh sách lệnh cho phép (`che_do: danh_sach`).

Gộp vào file đang có: giữ mọi khoá khác (model, rule anh tự thêm), sao lưu một lần ở *.truoc-tony-agents.
"""

from __future__ import annotations

import json
import platform
from pathlib import Path

CHE_DO_HOP_LE = ("tu_dong", "sandbox", "danh_sach", "tat")
# đọc bị chặn với công cụ Read/Edit của Claude Code (cú pháp rule: ~/ là thư mục nhà)
DUONG_BI_MAT = ["~/.ssh/**", "~/.aws/**", "~/.config/gcloud/**", "~/.azure/**", "~/.kube/**", "~/.docker/**",
                "~/.gnupg/**", "~/.netrc", "~/.npmrc", "~/.git-credentials", "~/Library/Keychains/**",
                "**/.env", "**/.env.*"]
# đọc bị chặn với lệnh Bash trong sandbox (cú pháp đường dẫn sandbox, không có glob giữa)
SANDBOX_CHAN_DOC = ["~/.ssh", "~/.aws", "~/.config/gcloud", "~/.azure", "~/.kube", "~/.docker", "~/.gnupg",
                    "~/.netrc", "~/.npmrc", "~/.git-credentials", "~/Library/Keychains"]
LUON_HOI = ["Bash(git push *)"]
# kit 1.10 (V8): push có phạm vi cho Vision, Jarvis viết `git -C <kho> push ...`; không bao giờ force, xoá nhánh, mirror
CAM_PUSH = ["Bash(git * push *--force*)", "Bash(git * push * -f*)", "Bash(git * push *+*)", "Bash(git * push *--delete*)",
            "Bash(git * push * -d *)", "Bash(git * push *--mirror*)", "Bash(git * push * :*)"]
# tên miền dựng prototype hay cần (npm, CDN, font); tên miền khác sandbox sẽ hỏi anh
MANG_MAC_DINH = ["registry.npmjs.org", "cdn.jsdelivr.net", "unpkg.com", "cdnjs.cloudflare.com",
                 "fonts.googleapis.com", "fonts.gstatic.com"]
# chế độ danh_sach (Windows): lệnh tự duyệt, vì không có sandbox để rào folder
LENH_DANH_SACH = ["Bash(python *)", "Bash(python3 *)", "Bash(py *)", "Bash(node *)", "Bash(npm *)", "Bash(npx *)",
                  "Bash(git add *)", "Bash(git commit *)", "Bash(mkdir *)"]
# kit 1.10 (V7, máy Windows 12 hộp hỏi: Jarvis 7 git và lệnh ghép, Vision 3, Bot PRISM 2): lệnh đọc mọi vai cần,
# cho sẵn ở chế độ danh_sach. Lệnh ghép `a && b` Claude Code xét từng lệnh con, nên mỗi lệnh con phải có ở đây.
LENH_DOC_CHUNG = ["Bash(ls*)", "Bash(cat *)", "Bash(head *)", "Bash(tail *)", "Bash(wc *)", "Bash(grep *)",
                  "Bash(diff *)", "Bash(sort *)", "Bash(echo *)", "Bash(pwd)", "Bash(date*)",
                  "Bash(git status*)", "Bash(git log*)", "Bash(git diff*)", "Bash(git show *)", "Bash(git rev-parse *)",
                  "Bash(git ls-files*)", "Bash(git remote -v)", "Bash(git branch --show-current)",
                  "Bash(git -C * status*)", "Bash(git -C * log*)", "Bash(git -C * diff*)", "Bash(git -C * show *)",
                  "Bash(git -C * rev-parse *)", "Bash(git -C * remote -v)", "Bash(git -C * branch --show-current)",
                  "Bash(git -C * fetch*)", "Bash(git fetch*)"]
# lệnh riêng theo vai (cộng thêm vào LENH_DOC_CHUNG)
LENH_THEO_VAI = {
    "bot_prism": ["Bash(git switch *)", "Bash(git checkout *)", "Bash(git pull --ff-only*)", "Bash(git merge --ff-only *)",
                  "Bash(git stash*)"],
}


def chon_che_do(che_do: str) -> str:
    che_do = (che_do or "tu_dong").strip()
    if che_do not in CHE_DO_HOP_LE:
        raise ValueError(f"quyen.che_do '{che_do}' không hợp lệ; chọn một trong {', '.join(CHE_DO_HOP_LE)}")
    if che_do == "tu_dong":
        return "danh_sach" if platform.system() == "Windows" else "sandbox"
    return che_do


def tuyet_doi(p: str | Path) -> str:
    """Đường dẫn tuyệt đối theo cú pháp rule Read/Edit của Claude Code (//Users/...; Windows //c/...)."""
    s = Path(p).expanduser().resolve().as_posix()
    if len(s) > 1 and s[1] == ":":                       # C:/Users → /c/Users
        s = "/" + s[0].lower() + s[2:]
    return "/" + s


DAU_HOOK = "hook_quyen.py"      # dấu nhận ra hook của kit trong settings, để thay chứ không nhân đôi


def khoi_quyen(che_do: str, thu_muc_ghi: list[Path], thu_muc_doc: list[Path], lenh_ngoai: list[str],
               mang: list[str], lenh_hook: str = "", lenh_dem_hoi: str = "", lenh_luu_y: str = "",
               lenh_dung: str = "", vai: str = "") -> dict:
    """Phần settings kit quản lý. che_do đã qua chon_che_do (sandbox | danh_sach).

    Kit 1.9 bỏ `defaultMode: auto` (1.8): Claude Code không nhận auto từ settings của dự án hay settings.local.json,
    và chat của Orca tự truyền chế độ quyền của chat. Auto mode của Jarvis chọn trong Orca (xem orca_bot.py)."""
    ghi = sorted({Path(p).expanduser().resolve().as_posix() for p in thu_muc_ghi})
    perm = {
        "defaultMode": "acceptEdits",
        "additionalDirectories": ghi,
        "allow": [f"Read({tuyet_doi(p)}/**)" for p in thu_muc_doc] + [f"Bash({l})" for l in lenh_ngoai],
        "ask": list(LUON_HOI),
        "deny": [f"Read({d})" for d in DUONG_BI_MAT] + ["Edit(**/.env)", "Edit(**/.env.*)"] + CAM_PUSH,
    }
    khoi: dict = {"permissions": perm}
    hooks: dict = {}
    if lenh_hook:   # kit 1.8: tự duyệt lệnh gọi Orca ở mọi dạng viết (O="${ORCA_CLI_COMMAND:-orca}"; $O ...)
        hooks["PreToolUse"] = [{"matcher": "Bash",
                                "hooks": [{"type": "command", "command": lenh_hook, "timeout": 10}]}]
    if lenh_dem_hoi:   # kit 1.9: đếm số lần Claude Code hỏi anh, cho sổ tuần của Karen
        hooks["PermissionRequest"] = [{"matcher": "*",
                                       "hooks": [{"type": "command", "command": lenh_dem_hoi, "timeout": 10}]}]
    if lenh_luu_y:   # kit 1.10 (V14): lưu ý chờ duyệt gọn của bot, nạp lúc mở phiên và sau mỗi lần nén
        hooks["SessionStart"] = [{"hooks": [{"type": "command", "command": lenh_luu_y, "timeout": 10}]}]
    if lenh_dung:    # kit 1.10 (V3): Jarvis không kết thúc lượt khi còn câu trả lời của anh chưa chuyển
        hooks["Stop"] = [{"hooks": [{"type": "command", "command": lenh_dung, "timeout": 10}]}]
    if hooks:
        khoi["hooks"] = hooks
    if che_do == "danh_sach":
        perm["allow"] += LENH_DANH_SACH + LENH_DOC_CHUNG + LENH_THEO_VAI.get(vai, [])
        return khoi
    khoi["sandbox"] = {
        "enabled": True,
        "autoAllowBashIfSandboxed": True,
        "excludedCommands": list(lenh_ngoai),
        "filesystem": {"denyRead": list(SANDBOX_CHAN_DOC)},
        "network": {"allowedDomains": list(mang), "allowLocalBinding": True},
    }
    return khoi


def _hop(cu: list, moi: list) -> list:
    ra = [x for x in cu if isinstance(x, str)]
    return ra + [x for x in moi if x not in ra]


def gop(settings: Path, khoi: dict, that: bool) -> str:
    """Gộp khối quyền vào settings: danh sách thì hợp (giữ rule của anh), sandbox thì kit giữ khối riêng.
    Trả một dòng báo; bắt đầu bằng 'CẢNH BÁO' khi không gộp được."""
    cfg: dict = {}
    if settings.exists():
        try:
            cfg = json.loads(settings.read_text(encoding="utf-8") or "{}")
        except ValueError:
            return f"CẢNH BÁO {settings} không phải JSON hợp lệ: không ghi quyền tự duyệt, anh xem lại file"
        if not isinstance(cfg, dict):
            return f"CẢNH BÁO {settings} không phải object JSON: không ghi quyền tự duyệt"
    moi = json.loads(json.dumps(cfg))
    perm = moi.setdefault("permissions", {})
    if not isinstance(perm, dict):
        return f"CẢNH BÁO {settings}: khối permissions có dạng lạ, không ghi quyền tự duyệt"
    ghi_chu = ""
    muon = khoi["permissions"]["defaultMode"]
    thu_tu = {None: 0, "": 0, "default": 0, "manual": 0, "acceptEdits": 1, "auto": 2}
    if perm.get("defaultMode") == "auto" and settings.name == "settings.local.json":
        # kit 1.8 ghi auto ở đây; Claude Code bỏ qua auto ở settings.local.json nên trả về chế độ kit dùng
        perm["defaultMode"] = muon
        ghi_chu = " (bỏ defaultMode 'auto': không có tác dụng ở settings.local.json, chọn auto trong Orca)"
    elif perm.get("defaultMode") in thu_tu and thu_tu[perm.get("defaultMode")] <= thu_tu[muon]:
        perm["defaultMode"] = khoi["permissions"]["defaultMode"]
    else:
        ghi_chu = f" (giữ defaultMode '{perm['defaultMode']}' anh đã chọn)"
    for k in ("additionalDirectories", "allow", "ask", "deny"):
        perm[k] = _hop(perm.get(k) or [], khoi["permissions"][k])
    if "hooks" in khoi:
        hooks = moi.get("hooks") if isinstance(moi.get("hooks"), dict) else {}
        for su_kien, nhom_moi in khoi["hooks"].items():
            nhom = [n for n in (hooks.get(su_kien) or []) if not (isinstance(n, dict) and any(
                DAU_HOOK in str(h.get("command", "")) for h in n.get("hooks", []) if isinstance(h, dict)))]
            hooks[su_kien] = nhom + nhom_moi
        moi["hooks"] = hooks
    if "sandbox" in khoi:
        sb = moi.get("sandbox") if isinstance(moi.get("sandbox"), dict) else {}
        for k, v in khoi["sandbox"].items():
            if isinstance(v, list):
                sb[k] = _hop(sb.get(k) or [], v)
            elif isinstance(v, dict):
                con = sb.get(k) if isinstance(sb.get(k), dict) else {}
                for k2, v2 in v.items():
                    con[k2] = _hop(con.get(k2) or [], v2) if isinstance(v2, list) else v2
                sb[k] = con
            else:
                sb[k] = v
        moi["sandbox"] = sb
    if moi == cfg:
        return f"giữ nguyên  {settings} (quyền tự duyệt đã có)"
    if that:
        settings.parent.mkdir(parents=True, exist_ok=True)
        if settings.exists() and set(cfg) - {"model"}:     # file chỉ có model là kit sinh, không cần sao lưu
            luu = settings.with_name(settings.name + ".truoc-tony-agents")
            if not luu.exists():
                luu.write_text(settings.read_text(encoding="utf-8"), encoding="utf-8")
        settings.write_text(json.dumps(moi, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return f"ghi quyền  {settings} (tự duyệt trong {len(khoi['permissions']['additionalDirectories'])} folder dự án){ghi_chu}"
