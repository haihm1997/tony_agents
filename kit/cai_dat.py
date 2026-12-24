#!/usr/bin/env python3
"""Cài bộ kit tony_agents cho một dự án (đợt 1: Vision, Bot PRISM; đợt 2: Foreign Minister, Karen · Giữ sổ;
đợt 3: Happy Hogan · Giám khảo, gói bàn giao dev, question pack, báo cáo tuần;
đợt 4: Dum-E · Prototype builder, Friday, Pepper Potts, Jarvis, Tony).

Hai lệnh:
    python kit/cai_dat.py kiem --ho-so <hồ sơ dự án .yaml>
        Kiểm hồ sơ và máy: trường bắt buộc, thư mục, Python, pyyaml, git, hook PRISM, Orca CLI.
    python kit/cai_dat.py cai --ho-so <hồ sơ dự án .yaml>          (chỉ in kế hoạch, không ghi)
    python kit/cai_dat.py cai --ho-so <hồ sơ dự án .yaml> --that   (ghi thật)
        - Sinh CLAUDE.md của Vision vào thư mục Phase 0.
        - Sinh hướng dẫn Bot PRISM vào ~/.claude/tony-agents/<du_an>/bot-prism.md và tạo
          CLAUDE.local.md trong repo PRISM (một dòng import), thêm vào .git/info/exclude.
        - Đợt 2, 3 (khi bot_bat bật): sinh CLAUDE.md của Foreign Minister, Karen, Happy Hogan vào thư mục riêng
          của từng bot (cạnh thư mục Phase 0, không nằm trong nó), tạo thư mục con và TRANG-THAI.md ban đầu.
        - Chọn model cho từng bot theo khối `model` của hồ sơ: tạo .claude/settings.json trong thư mục của bot
          (repo PRISM: .claude/settings.local.json, đã exclude). Chỉ tạo khi chưa có; đã có thì báo anh tự thêm.
          Happy Hogan rơi về model dự phòng khi model_co_san.happy_hogan = khong.
        - Đợt 4: Dum-E, Pepper Potts, Jarvis như bot đợt 2, 3. Friday thêm AGENTS.md (cùng nội dung CLAUDE.md, agent
          Gemini không đọc CLAUDE.md) và GEMINI.md một đoạn trỏ về AGENTS.md (kit 1.4: không nạp đôi), chép skill
          của Friday thêm vào ~/.agents/skills/; chỉ tạo
          .claude/settings.json khi friday.agent = claude (dự phòng). Tony (bot) nạp qua CLAUDE.local.md ở gốc
          repo lõi (thu_muc.tony), file đã nằm trong .gitignore.
        - Kit 1.4: skill của mỗi bot chép vào <thư mục làm việc của bot>/.claude/skills/ (bot chỉ thấy skill của mình);
          chỉ `ban-giao-bot` và skill của Bot PRISM (worker mở trong worktree repo PRISM) ở ~/.claude/skills/. Skill
          kit cũ còn ở ~/.claude/skills/ thì gỡ. Bot ở mục Bots của Orca nhận skill qua kit/orca_bot.py.
        - Kit 1.4: hồ sơ cắt theo bot ở ~/.claude/tony-agents/<du_an>/ho-so/<bot>.yaml, chỉ các khối bot đó dùng.
        - Kit 1.7: ghi quyền tự duyệt vào .claude/settings.local.json ở thư mục phiên của mỗi bot (kit/quyen.py):
          trong folder dự án bot tự sửa file và chạy lệnh (sandbox), ra ngoài hay đụng file bí mật thì hỏi anh.
        - Tạo thư mục bàn giao và thư mục bài học (thu_muc.bai_hoc, ngoài repo lõi).
        - Ghi dấu đã cài ~/.claude/tony-agents/<du_an>/da-cai.json (phiên bản kit, commit, thư mục bot) và thêm
          hook SessionStart "phien_ban.py nhac" vào ~/.claude/settings.json (giữ nguyên mọi thứ khác, sao lưu một lần
          ở settings.json.truoc-tony-agents; tắt bằng nhac_ban_moi: false). Cập nhật kit về sau: kit/cap_nhat.py.

Không ghi đè file không do kit sinh ra; gặp file như vậy thì ghi bản mới cạnh nó và báo.
Không chạy lệnh git ghi, không đụng file nào khác trong repo PRISM.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import migrate_ho_so  # noqa: E402
import phien_ban  # noqa: E402
import quyen  # noqa: E402
DAU_SINH = "<!-- sinh bởi tony_agents/kit/cai_dat.py; sửa mẫu trong repo lõi rồi chạy lại lệnh cài -->"
# dòng đầu bản hồ sơ cắt theo bot (yaml không dùng được ghi chú HTML của DAU_SINH)
DAU_SINH_HO_SO = "# sinh bởi tony_agents/kit/cai_dat.py"
DAU_SKILL = ".tony-agents"
# bot (khoá trong bot_bat) → (thư mục bot trong kit, mặc định bật khi hồ sơ không ghi)
BOT = {
    "vision": ("vision", True),
    "bot_prism": ("bot-prism", True),
    "foreign_minister": ("foreign-minister", False),
    "karen": ("karen-giu-so", False),
    "happy_hogan": ("happy-hogan-giam-khao", False),
    "dum_e": ("dum-e-prototype-builder", False),
    "friday": ("friday", False),
    "pepper_potts": ("pepper-potts", False),
    "jarvis": ("jarvis", False),
    "tony": ("tony", False),
}
# bot chạy thường trực trong thư mục riêng, cạnh thư mục Phase 0 → tên hiển thị
BOT_RIENG = {
    "foreign_minister": "Foreign Minister",
    "karen": "Karen · Giữ sổ",
    "happy_hogan": "Happy Hogan · Giám khảo",
    "dum_e": "Dum-E · Prototype builder",
    "friday": "Friday",
    "pepper_potts": "Pepper Potts",
    "jarvis": "Jarvis",
}
THU_MUC_CON = {
    "foreign_minister": ["hang-doi", "the", "soat-dor", "goi-ban-giao", "question-pack"],
    "karen": ["lo-ghi", "doi-chieu", "trang", "bao-cao-tuan"],
    "happy_hogan": ["cham", "de-xuat-luat"],
    "dum_e": ["prototype"],
    "friday": ["ban-tin", "ban-tin-tuan", "research", "moodboard"],
    "pepper_potts": ["tong-hop", "hop"],
    "jarvis": ["viec"],
}
# Friday chạy agent Gemini (anh chốt 02/12): ghi thêm hai tên file ngữ cảnh mà agent Gemini đọc
FRIDAY_AGENT_HOP_LE = ("agy", "gemini", "claude")
FRIDAY_FILE_NGU_CANH = ["AGENTS.md", "GEMINI.md"]
# kit 1.4: GEMINI.md chỉ trỏ về AGENTS.md, để agent nạp cả hai file không phải nạp đôi vai
FRIDAY_GEMINI_TRO = ("Vai đầy đủ của em ở `AGENTS.md` cùng thư mục này. Chưa thấy nội dung file đó trong ngữ cảnh "
                     "thì đọc nó trước khi làm bất cứ việc gì.\n")
# Skill ở ~/.claude/skills (mọi phiên thấy): giao thức chung, và Bot PRISM vì worker mở trong worktree repo PRISM
SKILL_CHUNG = ["ban-giao-bot"]
BOT_SKILL_TOAN_MAY = {"bot_prism"}
# skill của bot khác mà bot cần đọc khuôn hay checklist (mượn, chép cùng)
SKILL_MUON = {"vision": ["dume-hop-dong-dung"], "happy_hogan": ["fm-soat-dor"]}
# Hồ sơ cắt theo bot (kit 1.4): khối luôn có, và khối riêng mỗi bot dùng. Cần khối khác thì bot đọc hồ sơ gốc.
KHOI_HO_SO_CHUNG = ["du_an", "ten_hien_thi", "co_prism", "kenh_trao_doi", "kenh_ten", "orca_bot", "thu_muc", "bot_bat",
                    "su_that_du_an"]     # kit 1.10 (V10): quyết định nghiệp vụ anh đã nêu, mọi bot đọc trước khi hỏi
KHOI_HO_SO_BOT = {
    "vision": ["nguon_chan_ly", "lang_kinh_linh_vuc", "may", "prism", "commit", "giam_khao", "story", "prototype",
               "notion", "friday", "quyen_vision"],
    "bot_prism": ["nguon_chan_ly", "may", "prism", "commit", "story"],
    "foreign_minister": ["nguon_chan_ly", "prism", "commit", "jira", "dor", "giam_khao", "story", "question_pack",
                         "notion"],
    "karen": ["nguon_chan_ly", "commit", "notion", "so_sach", "story", "bao_cao_tuan", "don_rac"],
    "happy_hogan": ["nguon_chan_ly", "lang_kinh_linh_vuc", "prism", "dor", "giam_khao", "story", "model",
                    "model_co_san"],
    "dum_e": ["prototype"],
    "pepper_potts": ["nguon_chan_ly", "so_sach", "pepper", "prototype", "notion"],
    "jarvis": ["quyen_jarvis", "quyen_vision", "model", "model_co_san", "notion", "prototype", "friday"],
}
# Friday chạy Gemini: không nhận khối dự án nào ngoài khối friday và thư mục nó cần
KHOI_HO_SO_FRIDAY = ["ten_hien_thi", "kenh_trao_doi", "kenh_ten", "orca_bot", "friday"]
THU_MUC_FRIDAY = ["ban_giao", "bai_hoc", "friday"]
TRUONG_BAT_BUOC = ["du_an", "ten_hien_thi", "thu_muc.phase0"]
# Model mặc định anh chốt 03/12/2026 khi hồ sơ không ghi khối `model`
MODEL_MAC_DINH = {
    "vision": "opus",
    "bot_prism": "opus",
    "foreign_minister": "sonnet",
    "karen": "sonnet",
    "happy_hogan": "claude-fable-5-2",
    # đợt 4: anh chốt 03/12/2026 Sonnet; kit 1.12 (anh chốt 16/12/2026): Opus, giữ ngữ cảnh dài tốt hơn, ít nối phiên
    "dum_e": "opus",
    "pepper_potts": "opus",
    "jarvis": "opus",                 # retro 07/12/2026: anh đổi Sonnet lên Opus (cửa chính anh làm việc)
    "tony": "claude-fable-5-2",
}
MODEL_DU_PHONG = {"happy_hogan": "opus", "tony": "opus", "friday": "sonnet"}
TRUONG_PRISM = ["thu_muc.repo_prism", "prism.nhanh_sprint", "prism.lenh_import", "commit.mau_subject"]


def doc_ho_so(p: Path) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError:
        sys.exit("Thiếu pyyaml: chạy 'python -m pip install pyyaml' rồi thử lại.")
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def lay(hs: dict, khoa: str, mac_dinh=""):
    cur = hs
    for k in khoa.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return mac_dinh
        cur = cur[k]
    return mac_dinh if cur is None else cur


def bot_bat(hs: dict, bot: str) -> bool:
    bat = lay(hs, "bot_bat", {}) or {}
    gt = bat.get(bot, BOT[bot][1]) if isinstance(bat, dict) else BOT[bot][1]
    if bot == "bot_prism":
        return bool(gt) and bool(lay(hs, "co_prism", False))
    return bool(gt)


def skill_rieng(bot: str) -> list[Path]:
    """Skill của chính bot trong kit (thư mục có SKILL.md)."""
    goc = KIT / "bots" / BOT[bot][0] / "skills"
    return sorted(x for x in goc.iterdir() if (x / "SKILL.md").is_file()) if goc.is_dir() else []


def tat_ca_skill_kit() -> dict[str, Path]:
    """Tên → thư mục của mọi skill trong kit (dùng chung và của mọi bot)."""
    ds = {p.name: p for p in (KIT / "skills").iterdir() if (p / "SKILL.md").is_file()}
    for bot in BOT:
        ds.update({p.name: p for p in skill_rieng(bot)})
    return ds


def skill_cua_bot(bot: str) -> list[Path]:
    """Skill chép vào thư mục làm việc của bot (kit 1.4): của chính bot và skill mượn."""
    tat_ca = tat_ca_skill_kit()
    return skill_rieng(bot) + [tat_ca[t] for t in SKILL_MUON.get(bot, []) if t in tat_ca]


def skill_nguon(hs: dict) -> list[Path]:
    """Skill cài ở ~/.claude/skills (mọi phiên trên máy thấy): dùng chung và của Bot PRISM."""
    ds = [KIT / "skills" / t for t in SKILL_CHUNG]
    for bot in BOT_SKILL_TOAN_MAY:
        if bot_bat(hs, bot):
            ds += skill_rieng(bot)
    return ds


def skill_toan_may_cu(hs: dict) -> list[str]:
    """Skill kit bản trước 1.4 chép ở ~/.claude/skills mà nay cài theo thư mục bot: lệnh cài gỡ đi."""
    giu = {p.name for p in skill_nguon(hs)}
    return sorted(t for t in tat_ca_skill_kit() if t not in giu)


def thu_muc_lam_viec(hs: dict, bot: str) -> Path:
    """Thư mục phiên của bot mở trong Projects: Vision ở Phase 0, Bot PRISM ở repo PRISM, còn lại thư mục riêng."""
    if bot == "vision":
        return Path(str(lay(hs, "thu_muc.phase0")))
    if bot == "bot_prism":
        return Path(str(lay(hs, "thu_muc.repo_prism")))
    return thu_muc_bot(hs, bot)


def co_ho_so_bot(bot: str | None) -> bool:
    return bool(bot) and (bot in KHOI_HO_SO_BOT or bot == "friday")


def file_ho_so_bot(home: Path, hs: dict, bot: str) -> Path:
    return home / ".claude" / "tony-agents" / str(lay(hs, "du_an")) / "ho-so" / f"{BOT[bot][0]}.yaml"


def cat_ho_so(hs: dict, bot: str) -> dict:
    """Phần hồ sơ bot cần nạp đầu phiên (kit 1.4)."""
    if bot == "friday":
        ra = {k: hs[k] for k in KHOI_HO_SO_FRIDAY if k in hs}
        tm = hs.get("thu_muc") if isinstance(hs.get("thu_muc"), dict) else {}
        ra["thu_muc"] = {k: tm[k] for k in THU_MUC_FRIDAY if k in tm}
        return ra
    khoi = KHOI_HO_SO_CHUNG + KHOI_HO_SO_BOT.get(bot, [])
    return {k: hs[k] for k in hs if k in khoi}


def sinh_ho_so_bot(hs: dict, bot: str, ho_so: Path) -> str:
    import yaml  # type: ignore
    dau = (f"{DAU_SINH_HO_SO}: bản cắt hồ sơ cho {TEN_DAY_DU[bot]}, chỉ các khối bot này dùng.\n"
           f"# Hồ sơ gốc: {ho_so.resolve().as_posix()}. Đừng sửa file này: sửa hồ sơ gốc rồi chạy lại lệnh cài.\n"
           + ("# Friday chạy Gemini: không đọc hồ sơ gốc, thiếu gì thì hỏi bot gửi phiếu.\n" if bot == "friday" else
              "# Cần trường không có ở đây thì đọc hồ sơ gốc.\n"))
    return dau + yaml.safe_dump(cat_ho_so(hs, bot), allow_unicode=True, sort_keys=False, width=120)


def thu_muc_bot(hs: dict, bot: str) -> Path:
    """Thư mục làm việc của bot chạy riêng (đợt 2, 3, 4). Trống thì đặt cạnh thư mục Phase 0.
    Tony (bot) làm việc trong repo lõi: trống thì là chính repo lõi này."""
    rieng = str(lay(hs, f"thu_muc.{bot}")).strip()
    if rieng:
        return Path(rieng)
    if bot == "tony":
        return KIT
    return Path(str(lay(hs, "thu_muc.phase0"))).parent / f"{lay(hs, 'du_an')}-{BOT[bot][0]}"


def nam_trong(con: Path, cha_str: str) -> bool:
    if not cha_str.strip():
        return False
    try:
        con.resolve().relative_to(Path(cha_str).resolve())
        return True
    except ValueError:
        return False


def co_plugin(ten: str, home: Path | None = None) -> bool:
    """Skill cài dạng plugin Claude Code: tên nằm trong ~/.claude/plugins/installed_plugins.json."""
    f = (home or Path.home()) / ".claude" / "plugins" / "installed_plugins.json"
    try:
        return f'"{ten}@' in f.read_text(encoding="utf-8")
    except OSError:
        return False


def friday_agent(hs: dict) -> str:
    return str(lay(hs, "friday.agent", "agy") or "agy").strip().lower()


# Ngưỡng nối phiên theo model, nghìn token. 08/12/2026: căn cứ ở danh-gia/2026-12-08_nguong-phien_v0.1.md.
# 10/12/2026 (kit 1.9, anh chốt Opus/Fable 600k/800k, Sonnet 300k/600k): nâng vì 300k làm mở phiên quá dày; Claude Code trên máy anh tự nén ở ~967k,
# căn cứ ở retro/2026-12-10_retro-08-10-12_phan-tich_v0.1.md
NGUONG_PHIEN = {"opus": (600, 800), "fable": (600, 800), "sonnet": (300, 600), "haiku": (100, 150),
                "gemini": (100, 128)}


def nguong_phien(hs: dict, bot: str) -> tuple[int, int]:
    """(nên nối phiên ở, chậm nhất), nghìn token, theo model bot đang chạy. Model lạ thì theo Opus."""
    if bot == "friday" and friday_agent(hs) != "claude":
        return NGUONG_PHIEN["gemini"]
    model = chon_model(hs, bot)[0].lower()
    return next((v for k, v in NGUONG_PHIEN.items() if k in model), NGUONG_PHIEN["opus"])


def mo_ta_nguong(hs: dict, bot: str) -> str:
    """Kit 1.10 (V13, anh chốt 16/12/2026): chỉ kiểm ngưỡng lúc nhận việc mới giao xuống; phiên đang làm dở thì chạy
    tiếp, để Claude Code tự nén. Phiếu tiếp của cùng việc dùng mức chậm nhất (nâng ngưỡng khi đang dở việc)."""
    nen, cham = nguong_phien(hs, bot)
    return (f"chỉ kiểm lúc nhận phiếu mới: việc mới thì nối phiên khi trên {nen} nghìn token, phiếu tiếp của cùng việc "
            f"khi trên {cham} nghìn; đang làm dở thì làm tiếp, không xin phiên giữa chừng")


def chon_model(hs: dict, bot: str) -> tuple[str, str]:
    """(model dùng, ghi chú). Happy Hogan lùi về model dự phòng khi anh ghi model_co_san.happy_hogan: khong.
    Friday: trả tên agent Gemini (agy, gemini); friday.agent = claude thì trả model Claude dự phòng."""
    if bot == "friday":
        agent = friday_agent(hs)
        if agent != "claude":
            return agent, ""
        du_phong = str(lay(hs, "model.friday_du_phong", "") or "").strip() or MODEL_DU_PHONG["friday"]
        return du_phong, f"Friday đang chạy Claude dự phòng ({du_phong}), không phải Gemini"
    model = str(lay(hs, f"model.{bot}", "") or "").strip()
    if not model and bot == "happy_hogan":
        model = str(lay(hs, "giam_khao.model")).strip()      # khoá cũ của đợt 3
    model = model or MODEL_MAC_DINH.get(bot, "")
    if bot in MODEL_DU_PHONG and bot != "friday":
        du_phong = str(lay(hs, f"model.{bot}_du_phong", "") or "").strip() or MODEL_DU_PHONG[bot]
        co_san = str(lay(hs, f"model_co_san.{bot}", "") or "").strip().lower()
        if co_san == "khong":
            return du_phong, f"ĐANG DÙNG DỰ PHÒNG {du_phong}: tài khoản chưa có {model}"
        if co_san != "co":
            return model, (f"chưa xác nhận tài khoản có {model}: mở phiên bot, gõ /model xem có không; "
                           f"không có thì ghi model_co_san.{bot}: khong để lùi về {du_phong}")
    return model, ""


def file_model(hs: dict, bot: str) -> Path | None:
    if bot == "vision":
        return Path(str(lay(hs, "thu_muc.phase0"))) / ".claude" / "settings.json"
    if bot == "bot_prism":
        return Path(str(lay(hs, "thu_muc.repo_prism"))) / ".claude" / "settings.local.json"
    if bot == "friday" and friday_agent(hs) != "claude":
        return None
    if bot == "tony":
        return thu_muc_bot(hs, bot) / ".claude" / "settings.local.json"
    if bot in BOT_RIENG:
        return thu_muc_bot(hs, bot) / ".claude" / "settings.json"
    return None


def thu_muc_bai_hoc(hs: dict) -> Path:
    """Nơi bot ở máy dự án ghi đề xuất bài học: ngoài repo lõi, để repo ở máy này chỉ kéo về, không sửa."""
    rieng = str(lay(hs, "thu_muc.bai_hoc")).strip()
    if rieng:
        return Path(rieng)
    return Path(str(lay(hs, "thu_muc.phase0"))).parent / f"{lay(hs, 'du_an')}-bai-hoc"


def thu_muc_ban_giao(hs: dict) -> Path:
    bg = lay(hs, "thu_muc.ban_giao")
    return Path(bg) if bg else Path(lay(hs, "thu_muc.phase0")) / "_ban-giao"


# ---------------------------------------------------------------- quyền tự duyệt (kit 1.7)

def che_do_quyen(hs: dict) -> str:
    """sandbox | danh_sach | tat (hồ sơ: quyen.che_do, mặc định tu_dong = sandbox, Windows thì danh_sach)."""
    return quyen.chon_che_do(str(lay(hs, "quyen.che_do", "tu_dong") or "tu_dong"))


def che_do_quyen_an_toan(hs: dict) -> str:
    """Như che_do_quyen, nhưng giá trị sai trong hồ sơ thì trả "tat" (dòng kiểm quyền đã báo lỗi đó)."""
    try:
        return che_do_quyen(hs)
    except ValueError:
        return "tat"


def thu_muc_du_an(hs: dict) -> list[Path]:
    """Folder dự án: nơi bot được tự đọc, sửa, chạy lệnh không hỏi anh (anh chốt 10/12/2026).
    Repo kit không nằm trong đây: bot chỉ đọc (trừ Tony, vốn chạy trong repo kit)."""
    ds = [Path(str(lay(hs, "thu_muc.phase0"))), thu_muc_ban_giao(hs), thu_muc_bai_hoc(hs)]
    if lay(hs, "co_prism", False) and str(lay(hs, "thu_muc.repo_prism")).strip():
        ds.append(Path(str(lay(hs, "thu_muc.repo_prism"))))
    ds += [thu_muc_bot(hs, b) for b in BOT_RIENG if bot_bat(hs, b)]
    if str(lay(hs, "prototype.thu_muc")).strip():
        ds.append(Path(str(lay(hs, "prototype.thu_muc"))))
    them = lay(hs, "quyen.thu_muc_them", []) or []
    ds += [Path(str(x)) for x in them] if isinstance(them, list) else []
    ra, thay = [], set()
    for p in ds:
        k = p.expanduser().resolve().as_posix()
        if k not in thay:
            thay.add(k)
            ra.append(p)
    return ra


def thu_muc_chi_doc(hs: dict, ho_so: Path | None, home: Path) -> list[Path]:
    ds = [KIT, home / ".claude" / "tony-agents" / str(lay(hs, "du_an"))]
    return ds


def lenh_ngoai_sandbox() -> list[str]:
    """Lệnh nói chuyện với ứng dụng Orca: chạy ngoài sandbox, được cho phép sẵn."""
    mo = (KIT / "kit" / "mo_phien.py").as_posix()
    ds = ["orca *", "orca-ide *", "orca-dev *", f"python3 {mo} *", f"python {mo} *"]
    # kit 1.10 (V6): lượt look-around của Orca không đọc CLAUDE.md của kit, gọi CLI đúng dạng chữ Orca dạy
    # (`"${ORCA_CLI_COMMAND:-orca}" bot item list`): trong sandbox không gọi được Orca, chạy lại ngoài sandbox thì hỏi
    ds += ['"${ORCA_CLI_COMMAND:-orca}" *', "${ORCA_CLI_COMMAND:-orca} *", '"$ORCA_CLI_COMMAND" *']
    # kit 1.9: lệnh bọc mọi lần gọi Orca; lệnh chụp màn chung (Chromium lỗi Mach port trong sandbox macOS)
    # kit 1.12: lệnh chạy bộ kiểm prototype (cùng lý do Chromium; tự chặn thư mục ngoài folder dự án)
    # gop_nhanh.py (kit 1.16) không vào danh sách này: chỉ Vision có, và chỉ khi hồ sơ có quyen_vision.merge
    for ten in ("orca_gui.py", "chup_man.py", "kiem_chay.py"):
        p = (KIT / "kit" / ten).as_posix()
        ds += [f"python3 {p} *", f"python {p} *", f"py {p} *"]
    return ds


def kho_jarvis_push(hs: dict) -> list[Path]:
    """Kho trong quyen_jarvis.push thành đường dẫn: tuyệt đối thì giữ, tên thì tìm trong Phase 0, cạnh Phase 0, thư mục
    bàn giao. Không thấy thì bỏ qua (lệnh cài báo)."""
    q = lay(hs, "quyen_jarvis", {}) or {}
    ra = []
    for x in (q.get("push") or []) if isinstance(q, dict) else []:
        x = str(x).strip()
        if not x:
            continue
        p0 = Path(str(lay(hs, "thu_muc.phase0")))
        ung = [Path(x).expanduser()] if Path(x).expanduser().is_absolute() else \
            [p0 / x, p0.parent / x, thu_muc_ban_giao(hs) / x]
        thay = next((c for c in ung if c.is_dir()), None)
        if thay:
            ra.append(thay.resolve())
    return ra


NHANH_PUSH_MAC_DINH = ["docs/*", "sprint/*"]


def kho_vision_push(hs: dict) -> list[Path]:
    """Kho Vision được push (kit 1.10, V8 phương án A anh chọn 16/12/2026): hồ sơ `quyen_vision.push`. Giá trị
    `repo_prism` là thu_muc.repo_prism; tên khác tìm như kho của Jarvis; đường dẫn tuyệt đối thì giữ."""
    q = lay(hs, "quyen_vision", {}) or {}
    ds = [str(x).strip() for x in (q.get("push") or [])] if isinstance(q, dict) else []
    ra = []
    for x in ds:
        if x == "repo_prism":
            rp = str(lay(hs, "thu_muc.repo_prism")).strip()
            if rp and Path(rp).expanduser().is_dir():
                ra.append(Path(rp).expanduser().resolve())
        elif x:
            ra += kho_jarvis_push({**hs, "quyen_jarvis": {"push": [x]}})
    return ra


def nhanh_vision_push(hs: dict) -> list[str]:
    q = lay(hs, "quyen_vision", {}) or {}
    ds = q.get("nhanh") if isinstance(q, dict) else None
    return [str(x).strip() for x in ds if str(x).strip()] if isinstance(ds, list) and ds else list(NHANH_PUSH_MAC_DINH)


def lenh_push_vision(hs: dict) -> list[str]:
    """Mẫu lệnh push Vision được chạy không hỏi: đúng kho, đúng nhánh; force, xoá nhánh bị chặn ở deny (quyen.CAM_PUSH)."""
    ra = []
    for kho in kho_vision_push(hs):
        for nh in nhanh_vision_push(hs):
            ra += [f"git -C {kho.as_posix()} push origin {nh}", f"git -C {kho.as_posix()} push -u origin {nh}"]
    return ra


def kho_vision_merge(hs: dict) -> list[Path]:
    """Kho Vision được gộp nhánh theo lời anh (kit 1.16): `quyen_vision.merge`, mặc định trống. Cùng cách ghi với push."""
    q = lay(hs, "quyen_vision", {}) or {}
    ds = q.get("merge") if isinstance(q, dict) else None
    return kho_vision_push({**hs, "quyen_vision": {"push": ds}}) if isinstance(ds, list) else []


def worktree_khac(repo: Path) -> list[Path]:
    """Các git worktree của repo ngoài thư mục chính. Orca có thể mở worker Bot PRISM ở đó, mà file quyền và hook nằm
    trong `.claude/settings.local.json` không được git mang theo (kit 1.16)."""
    try:
        r = subprocess.run(["git", "-C", repo.as_posix(), "worktree", "list", "--porcelain"], capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return []
    ds = [Path(d[9:]) for d in r.stdout.splitlines() if d.startswith("worktree ")] if r.returncode == 0 else []
    return [p for p in ds if p.is_dir() and p.resolve() != repo.resolve()]


def remote_origin(kho: Path) -> str:
    try:
        r = subprocess.run(["git", "-C", kho.as_posix(), "remote", "get-url", "origin"], capture_output=True, text=True,
                           timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def url_https(url: str) -> str:
    """URL HTTPS tương ứng khi remote đang là SSH (git@host:a/b.git, ssh://git@host/a/b.git); rỗng khi đã HTTPS."""
    url = (url or "").strip()
    m = re.match(r"^ssh://(?:[\w.-]+@)?([\w.-]+)(?::\d+)?/(.+)$", url) or re.match(r"^[\w.-]+@([\w.-]+):(?!/)(.+)$", url)
    return f"https://{m.group(1)}/{m.group(2).lstrip('/')}" if m else ""


def bot_auto_mode(hs: dict) -> list[str]:
    """Bot chạy auto mode của Claude Code (anh chốt 10/12/2026: chỉ Jarvis). Kit 1.9: chế độ này chọn trong Orca
    (Bots → bot → Permission "Approve for me"), lệnh orca_bot.py kiểm và nhắc; kit không ghi defaultMode auto nữa."""
    ds = lay(hs, "quyen.auto_mode", None)
    return [str(x) for x in ds] if isinstance(ds, list) else ["jarvis"]


def ghi_quyen(hs: dict, ho_so: Path | None, home: Path, settings: Path, that: bool, bot: str = "") -> str:
    che_do = che_do_quyen(hs)
    mang = lay(hs, "quyen.mang_cho_phep", None)
    mang = [str(x) for x in mang] if isinstance(mang, list) else quyen.MANG_MAC_DINH
    py = Path(sys.executable).as_posix()
    hook = f'"{py}" "{(KIT / "kit" / "hook_quyen.py").as_posix()}"'
    bh = thu_muc_bai_hoc(hs).as_posix()
    dem = f'{hook} --dem-hoi --bai-hoc "{bh}" --bot {bot}' if bot else ""
    if dem and bot not in orca_bot_ds(hs):
        dem += " --pane"                       # kit 1.10: bot ở Projects, mỗi hộp hỏi là một lần anh phải vào pane
    if dem and bot != "jarvis" and bot_bat(hs, "jarvis") and "jarvis" in orca_bot_ds(hs):
        dem += " --bao bot:Jarvis"             # kit 1.10 (V7): hộp hỏi còn hiện thì Jarvis báo anh tên pane
    luu_y = f'{hook} --luu-y --bai-hoc "{bh}" --bot {bot}' if bot else ""
    dung = (f'{hook} --dung-jarvis --so "{(thu_muc_bot(hs, "jarvis") / "CAU-HOI-MO.json").as_posix()}"'
            if bot == "jarvis" else "")
    khoi = quyen.khoi_quyen(che_do, thu_muc_du_an(hs), thu_muc_chi_doc(hs, ho_so, home), lenh_ngoai_sandbox(), mang,
                            # kit 1.16: không có sandbox thì trả lệnh ghép về cho bot viết lại, anh khỏi bấm
                            hook + (f' --tra-lenh-ghep --bai-hoc "{bh}"' if che_do == "danh_sach" else ""),
                            dem, luu_y, dung, bot)
    if ho_so is not None:     # chỉ file hồ sơ, không cả thư mục chứa nó (có thể là thư mục chung nhiều dự án)
        khoi["permissions"]["allow"].insert(0, f"Read({quyen.tuyet_doi(ho_so)})")
    lenh = []
    if bot == "jarvis":
        # kit 1.9 (retro 08–10/12): kho anh cho Jarvis push (quyen_jarvis.push) push ngoài sandbox, vì sandbox chặn
        # đọc ~/.ssh. Chỉ dạng `git -C <kho> push ...`; git push dạng khác vẫn hỏi anh.
        lenh = [f"git -C {k.as_posix()} push *" for k in kho_jarvis_push(hs)]
    elif bot == "vision":
        # kit 1.10 (V8, phương án A): Vision push đúng kho, đúng nhánh trong quyen_vision; không force (deny)
        lenh = lenh_push_vision(hs)
        if kho_vision_merge(hs):
            lenh += [f"{p} {(KIT / 'kit' / 'gop_nhanh.py').as_posix()} *" for p in ("python3", "python", "py")]
    khoi["permissions"]["allow"] += [f"Bash({l})" for l in lenh]
    if "sandbox" in khoi and lenh:
        khoi["sandbox"]["excludedCommands"] += lenh
    return quyen.gop(settings, khoi, that)


def file_quyen(hs: dict, bot: str) -> Path | None:
    if bot == "friday" and friday_agent(hs) != "claude":
        return None
    return thu_muc_lam_viec(hs, bot) / ".claude" / "settings.local.json"


# ---------------------------------------------------------------- kiem

def kiem(hs: dict, duong_dan_ho_so: Path) -> int:
    dong: list[tuple[str, str, str]] = []

    def ghi(viec: str, ok: bool | None, ct: str = "") -> None:
        dong.append((viec, "ĐẠT" if ok else ("CẢNH BÁO" if ok is None else "LỖI"), ct))

    co_prism = bool(lay(hs, "co_prism", False))
    for k in TRUONG_BAT_BUOC + (TRUONG_PRISM if co_prism else []):
        ghi(f"Trường {k}", bool(str(lay(hs, k)).strip()), "" if str(lay(hs, k)).strip() else "đang trống")

    pb_hs = migrate_ho_so.phien_ban(hs)
    if pb_hs > migrate_ho_so.PHIEN_BAN_HO_SO:
        ghi("Hồ sơ theo phiên bản kit", False,
            f"hồ sơ bản {pb_hs}, kit chỉ hiểu tới bản {migrate_ho_so.PHIEN_BAN_HO_SO}: kéo bản kit mới hơn")
    else:
        ghi("Hồ sơ theo phiên bản kit", pb_hs == migrate_ho_so.PHIEN_BAN_HO_SO or None,
            f"bản {pb_hs}" + ("" if pb_hs == migrate_ho_so.PHIEN_BAN_HO_SO else
                              f", kit dùng bản {migrate_ho_so.PHIEN_BAN_HO_SO}: chạy kit/cap_nhat.py hoặc kit/migrate_ho_so.py"))
    bh = thu_muc_bai_hoc(hs)
    ghi("Thư mục bài học nằm ngoài repo lõi", not nam_trong(bh, str(KIT)), str(bh))

    try:
        duong_dan_ho_so.resolve().relative_to(KIT)
        ghi("Hồ sơ nằm ngoài repo lõi", False, "chép hồ sơ ra ngoài repo, file đã điền không được commit")
    except ValueError:
        ghi("Hồ sơ nằm ngoài repo lõi", True)

    ghi("Python 3.10 trở lên", sys.version_info >= (3, 10), sys.version.split()[0])
    ghi("git có trên máy", shutil.which("git") is not None)

    p0 = Path(str(lay(hs, "thu_muc.phase0")))
    ghi("Thư mục Phase 0 tồn tại", p0.is_dir(), str(p0))
    mau = str(lay(hs, "thu_muc.mau_brief"))
    ghi("Mẫu brief tồn tại", Path(mau).is_file() if mau else None, mau or "chưa khai, Vision sẽ hỏi anh")
    kho_bg = str(lay(hs, "thu_muc.kho_ban_giao")).strip()
    if kho_bg:       # kit 1.15: brief theo luồng; trống thì dự án không dùng, không in dòng nào
        ghi("Thư mục dự án trong kho bàn giao (brief theo luồng) tồn tại", Path(kho_bg).expanduser().is_dir(), kho_bg)

    if co_prism:
        repo = Path(str(lay(hs, "thu_muc.repo_prism")))
        ghi("Repo PRISM là repo git", (repo / ".git").exists(), str(repo))
        ghi("Hook PRISM cho Claude Code (.claude/settings.json)", (repo / ".claude" / "settings.json").is_file()
            or None, "không thấy; mở repo bằng Claude Code xem hook PRISM có nạp không")

    orca = os.environ.get("ORCA_CLI_COMMAND") or shutil.which("orca")
    ghi("Orca CLI", bool(orca) or None, orca or "không thấy lệnh orca: dùng cách bàn giao bằng file, hoặc mở terminal trong Orca rồi chạy lại")
    kenh = str(lay(hs, "kenh_trao_doi"))
    ghi("Kênh trao đổi", kenh in ("slack", "telegram") or None, kenh or "chưa chọn (checklist cài đặt dòng 3)")
    if kenh:
        ten_kenh = str(lay(hs, "kenh_ten")).strip()
        ghi("Tên kênh", bool(ten_kenh) or None, ten_kenh or "kenh_ten đang trống")
    if co_prism:
        lenh = [str(x) for x in (lay(hs, "prism.lenh_kiem", []) or [])]
        con_cho = [x for x in lenh if "<đường dẫn>" in x]
        ghi("Lệnh kiểm PRISM có đường dẫn thật", (not con_cho) if lenh else None,
            "; ".join(con_cho) if con_cho else ("" if lenh else "prism.lenh_kiem đang trống"))

    for bot, ten in BOT_RIENG.items():
        if not bot_bat(hs, bot):
            continue
        tm = thu_muc_bot(hs, bot)
        trong = [k for k in ("thu_muc.phase0", "thu_muc.repo_prism") if nam_trong(tm, str(lay(hs, k)))]
        ghi(f"Thư mục {ten} không nằm trong Phase 0 hay repo PRISM", not trong,
            f"{tm}" + (f" nằm trong {', '.join(trong)}: Claude Code sẽ nạp cả CLAUDE.md của thư mục cha" if trong else ""))

    if bot_bat(hs, "foreign_minister"):
        cach = str(lay(hs, "jira.cach_noi")).strip()
        ghi("Jira: cách nối", cach in ("orca", "mcp") or None,
            cach or "chưa nối: Foreign Minister chỉ nhận comment anh dán tay")
        if cach:
            ghi("Jira: JQL quét", bool(str(lay(hs, "jira.jql_quet")).strip()) or None,
                str(lay(hs, "jira.jql_quet")) or "jira.jql_quet đang trống, bot sẽ hỏi anh")
        ghi("Jira: tên của anh (ten_po)", bool(lay(hs, "jira.ten_po", []) or []) or None,
            "" if lay(hs, "jira.ten_po", []) else "trống: không lọc được comment của chính anh")
        if lay(hs, "jira.chi_doc_khi_tag", False):
            ten_tag = lay(hs, "jira.ten_tag", []) or lay(hs, "jira.ten_po", []) or []
            ghi("Jira: chỉ đọc comment tag anh (ten_tag)", bool(ten_tag) or None,
                ", ".join(map(str, ten_tag)) if ten_tag else "bật chi_doc_khi_tag mà ten_tag và ten_po đều trống: "
                "Foreign Minister sẽ bỏ mọi comment trừ bot DoR")
        ck = str(lay(hs, "dor.checklist")).strip()
        ghi("Checklist DoR", (Path(ck).is_file() if ck else None) if ck else None,
            ck or "dùng Checklist DoR bản 0 của kit (chờ anh duyệt)")

    if bot_bat(hs, "karen"):
        if lay(hs, "notion.dung", False):
            thieu = [k for k in ("so_quyet_dinh", "so_cau_hoi_mo", "so_action") if not str(lay(hs, f"notion.{k}")).strip()]
            ghi("Notion: link 3 sổ chính", not thieu or None, ("thiếu " + ", ".join(thieu)) if thieu else "")
        else:
            ghi("Notion", None, "notion.dung = false: Karen giữ sổ cục bộ trong thư mục của Karen")
        ct = str(lay(hs, "so_sach.cau_truc")).strip()
        if ct:
            ghi("Cấu trúc sổ riêng của dự án", Path(ct).is_file(), ct)
        if lay(hs, "notion.dung", False):
            ghi("Báo cáo tuần: trang Notion", bool(str(lay(hs, "bao_cao_tuan.trang_bao_cao")).strip()) or None,
                str(lay(hs, "bao_cao_tuan.trang_bao_cao")) or "trống: Karen chỉ giữ bản nháp trong thư mục")
        ghi("Báo cáo tuần: mục tiêu", bool(lay(hs, "bao_cao_tuan.muc_tieu", []) or []) or None,
            "" if lay(hs, "bao_cao_tuan.muc_tieu", []) else "trống: Karen sẽ hỏi anh ở báo cáo đầu tiên")

    if bot_bat(hs, "foreign_minister"):
        sk = str(lay(hs, "story.skill_du_an")).strip()
        ghi("Skill story Jira của dự án", bool(sk) or None,
            sk or "trống: Foreign Minister soạn story theo khung v0.2 của kit")

    if bot_bat(hs, "happy_hogan"):
        nguong = lay(hs, "giam_khao.nguong", 85)
        ghi("Giám khảo: ngưỡng", isinstance(nguong, (int, float)) and 0 < nguong <= 100, str(nguong))

    if bot_bat(hs, "dum_e"):
        duong = str(lay(hs, "prototype.duong", "html") or "html").strip()
        ghi("Prototype: đường design", duong in ("html", "figma", "tat"), duong)
        if duong == "html":
            sk = str(lay(hs, "prototype.skill_dung", "ui-ux-pro-max") or "ui-ux-pro-max").strip()
            co = (Path.home() / ".claude" / "skills" / sk / "SKILL.md").is_file() or co_plugin(sk)
            ghi(f"Prototype: skill {sk} trên máy", co or None,
                "" if co else "không thấy ở ~/.claude/skills hay plugin đã cài: cài skill, hoặc Dum-E dựng HTML thuần và ghi rõ trong báo cáo")
        if duong == "figma" and not lay(hs, "prototype.figma_cho_phep", False):
            ghi("Prototype: nhánh Figma", None, "prototype.figma_cho_phep = false: Dum-E sẽ dừng và hỏi anh")

    if bot_bat(hs, "friday"):
        agent = friday_agent(hs)
        ghi("Friday: agent", agent in FRIDAY_AGENT_HOP_LE, agent)
        if agent in ("agy", "gemini"):
            ghi(f"Friday: lệnh {agent} trên máy", bool(shutil.which(agent)) or None,
                "" if shutil.which(agent) else f"không thấy lệnh {agent}: cài và đăng nhập Google trước (Friday dự tính chạy ở máy cá nhân)")
        ghi("Friday: từ cấm của dự án", bool(lay(hs, "friday.tu_cam", []) or []) or None,
            "" if lay(hs, "friday.tu_cam", []) else "friday.tu_cam trống: kiem_ban_tin không chặn được tên dự án lọt vào bản tin")

    if bot_bat(hs, "pepper_potts"):
        ghi("Pepper Potts: BO theo vai", bool(lay(hs, "pepper.bo", []) or []) or None,
            "" if lay(hs, "pepper.bo", []) else "pepper.bo trống: Pepper sẽ hỏi anh BO là ai")
        ghi("Pepper Potts: nguồn biên bản", bool(str(lay(hs, "so_sach.nguon_bien_ban")).strip()) or None,
            str(lay(hs, "so_sach.nguon_bien_ban")) or "so_sach.nguon_bien_ban trống: anh dán biên bản tay")

    if bot_bat(hs, "jarvis"):
        khac = [b for b in BOT if b not in ("jarvis", "tony") and bot_bat(hs, b)]
        ghi("Jarvis: đủ 3 bot để điều phối", len(khac) >= 3 or None,
            f"{len(khac)} bot đang bật" + ("" if len(khac) >= 3 else ": bản thiết kế chỉ dựng Jarvis khi có từ 3 bot"))

    # kit 1.10 (V8, V9): kho được push; remote SSH hay lỗi mạng (3 lần 11–15/12), đề xuất HTTPS
    for ai, khos in (("Jarvis", kho_jarvis_push(hs)), ("Vision", kho_vision_push(hs))):
        for kho in khos:
            url = remote_origin(kho)
            https = url_https(url)
            ghi(f"{ai} push {kho.name}: remote HTTPS", (not https) if url else None,
                (f"remote đang là SSH ({url}); đổi: git -C {kho.as_posix()} remote set-url origin {https}"
                 if https else url or "không đọc được remote origin"))

    if bot_bat(hs, "tony"):
        tm = thu_muc_bot(hs, "tony")
        ghi("Tony: thư mục là repo lõi (git, có bots/)", ((tm / ".git").exists() and (tm / "bots").is_dir()) or None, str(tm))

    if bot_bat(hs, "jarvis") and "jarvis" in orca_bot_ds(hs):
        import man_hinh  # nạp muộn: cần Orca đang chạy
        for ten, muc in ((TEN_NHIP_KIEM, "phiếu treo không ai gỡ"), (TEN_SO_TUAN, "không có sổ tuần để đo đội bot")):
            if ten == TEN_SO_TUAN and not bot_bat(hs, "karen"):
                continue
            try:
                bat = man_hinh.automation(ten)
                ghi(f"Automation \"{ten}\"", bat or None, "đang bật" if bat else "không đọc được từ Orca" if bat is None
                    else f"đang TẮT ({muc}): bật lại trong Orca, mục Automations")
            except KeyError:
                ghi(f"Automation \"{ten}\"", None, f"chưa có ({muc}): chạy kit/orca_bot.py --ho-so <hồ sơ> --tao-automation --that")

    if co_prism and che_do_quyen_an_toan(hs) != "tat":
        thieu = [p.as_posix() for p in worktree_khac(Path(str(lay(hs, "thu_muc.repo_prism"))))
                 if not (p / ".claude" / "settings.local.json").is_file()]
        if thieu:
            ghi("Quyền và hook ở các worktree của repo PRISM", None,
                "; ".join(thieu) + ": chưa có quyền tự duyệt, bot mở ở đó sẽ hỏi anh và không vào sổ. Chạy lại cai_dat.py cai --that")

    for bot in BOT_RIENG:
        f = thu_muc_bot(hs, bot) / "TRANG-THAI.md"
        if bot_bat(hs, bot) and f.is_file():
            n = len(f.read_text(encoding="utf-8", errors="replace"))
            if n > TRAN_TRANG_THAI:
                ghi(f"{BOT_RIENG[bot]}: TRANG-THAI.md gọn", None,
                    f"{n} ký tự, nạp lại ở mỗi phiên mới: chạy kit/gon_trang_thai.py --ho-so <hồ sơ> --that")

    try:
        cd = che_do_quyen(hs)
        mo_ta = {"sandbox": "sandbox: lệnh Bash tự chạy, chỉ ghi được trong folder dự án",
                 "danh_sach": "danh sách lệnh cho phép (không có sandbox, ví dụ Windows)",
                 "tat": "tắt: kit không ghi quyền, bot hỏi anh như Claude Code mặc định"}[cd]
        ghi("Quyền tự duyệt (kit 1.7)", None if cd == "tat" else True,
            f"{mo_ta}; {len(thu_muc_du_an(hs))} folder dự án")
    except ValueError as e:
        ghi("Quyền tự duyệt (kit 1.7)", False, str(e))

    for bot in BOT:
        if not bot_bat(hs, bot):
            continue
        model, ghi_chu = chon_model(hs, bot)
        ghi(f"Model {bot}", None if ghi_chu else True, f"{model}" + (f" — {ghi_chu}" if ghi_chu else ""))
        f = file_model(hs, bot)
        if f and f.is_file():
            try:
                hien = json.loads(f.read_text(encoding="utf-8")).get("model", "")
            except (ValueError, AttributeError):
                hien = ""
            if hien != model:
                ghi(f"Model {bot} trong {f.name}", None,
                    f"file đang ghi '{hien or 'không có'}', hồ sơ chọn '{model}': anh sửa tay \"model\" trong {f}")
    if bot_bat(hs, "happy_hogan") and bot_bat(hs, "vision") and chon_model(hs, "happy_hogan")[0] == chon_model(hs, "vision")[0]:
        ghi("Giám khảo khác model bot viết", None,
            f"Happy Hogan và Vision cùng {chon_model(hs, 'vision')[0]}: chấm độc lập chỉ còn dựa vào phiên riêng và bằng chứng")

    rong = max(len(d[0]) for d in dong)
    for viec, kq, ct in dong:
        print(f"{viec.ljust(rong)}  {kq:9}  {ct}")
    so_loi = sum(d[1] == "LỖI" for d in dong)
    print(f"\n{so_loi} lỗi, {sum(d[1] == 'CẢNH BÁO' for d in dong)} cảnh báo.")
    return 1 if so_loi else 0


# ---------------------------------------------------------------- cai

TEN_DAY_DU = {"vision": "Vision", "bot_prism": "Bot PRISM", "tony": "Tony", **BOT_RIENG}
VAI_NGAN = {
    "vision": "Phase 0, brief/gói đặc tả, dẫn vòng PRISM, giao Dum-E",
    "bot_prism": "worker PRISM: import, feedback, validate, commit cục bộ",
    "foreign_minister": "Jira, comment QC/TL, gói bàn giao dev, question pack",
    "karen": "sổ Quyết định, Câu hỏi mở, Action; sổ tuần đội bot",
    "happy_hogan": "chấm độc lập; soát căn cứ quyết định bot tự đưa",
    "dum_e": "dựng nguyên mẫu HTML theo hợp đồng của Vision",
    "friday": "research công khai, bản tin, gói kiến thức ngành; không nhận dữ liệu dự án",
    "pepper_potts": "gom yêu cầu BO, chuẩn bị họp, tổng hợp đối chiếu",
    "jarvis": "cửa vào của anh, điều phối, gác cổng, gom câu hỏi",
    "tony": "kiến trúc sư đội bot, sửa kit (chỉ anh giao)",
}


def orca_bot_ds(hs: dict) -> list[str]:
    ds = lay(hs, "orca_bot", []) or []
    return [str(x).strip() for x in ds] if isinstance(ds, list) else []


def file_doi_bot(hs: dict) -> Path:
    return thu_muc_ban_giao(hs) / "DOI-BOT.md"


def sinh_doi_bot(hs: dict) -> str:
    """Danh bạ đội ở máy này: bot nào bật, ở Bots hay Projects, gửi bằng gì, model, thư mục (retro 07/12/2026)."""
    ob = orca_bot_ds(hs)
    dong = [DAU_SINH, f"# Đội bot của dự án {lay(hs, 'ten_hien_thi')} ở máy này", "",
            "Vai và ai gửi được cho ai: `guidelines/ma-tran-doi-bot.md` của bộ kit. File này do lệnh cài sinh từ hồ sơ; "
            "bật hay tắt bot thì cài lại.", "",
            "| Bot | Vai | Ở đâu trong Orca | Gửi bằng | Model | Nối phiên ở (nghìn token) | Thư mục làm việc |",
            "|---|---|---|---|---|---|---|"]
    for bot in BOT:
        if not bot_bat(hs, bot):
            continue
        ten = TEN_DAY_DU[bot]
        if bot == "vision":
            tm = str(lay(hs, "thu_muc.phase0"))
        elif bot == "bot_prism":
            tm = str(lay(hs, "thu_muc.repo_prism"))
        else:
            tm = thu_muc_bot(hs, bot).as_posix()
        if bot in ob:
            o, gui = "Bots (khung Chat, Slack)", f"`--to bot:{ten}`"
        elif bot == "bot_prism":
            o, gui = "worker do Vision mở", "chỉ Vision, Task orchestration"
        else:
            o, gui = "Projects (pane)", f"tìm pane \"{ten}\" (ban-giao-bot mục Tìm bot nhận)"
        model = "agent " + friday_agent(hs) if bot == "friday" and friday_agent(hs) != "claude" else chon_model(hs, bot)[0]
        nen, cham = nguong_phien(hs, bot)
        dong.append(f"| {ten} | {VAI_NGAN[bot]} | {o} | {gui} | {model} | {nen} (chậm nhất {cham}) | `{tm}` |")
    dong += ["", "Bot không có trong bảng là chưa bật ở máy này: không gửi phiếu cho nó, việc của nó báo Jarvis hoặc anh."]
    return "\n".join(dong) + "\n"


def mo_ta_quyen_jarvis(hs: dict) -> str:
    """Khối quyen_jarvis của hồ sơ thành câu cho SOUL/CLAUDE của Jarvis (anh chốt 07/12/2026, retro topic 13)."""
    q = lay(hs, "quyen_jarvis", {}) or {}
    q = q if isinstance(q, dict) else {}
    push = [str(x) for x in (q.get("push") or [])]
    duyet = [str(x) for x in (q.get("duyet_thay") or [])]
    cau = []
    cau.append("Được push: " + (", ".join(f"`{x}`" for x in push) if push else "không kho nào")
               + (" (luôn viết `git -C <đường dẫn tuyệt đối của kho> push ...`, một lệnh riêng; dạng này lệnh cài "
                  "đã cho chạy ngoài sandbox nên không hỏi anh)" if push else "") + ".")
    cau.append("Được duyệt thay anh: " + ("; ".join(duyet) if duyet else "không loại việc nào") + ".")
    cau.append("Tự chọn việc tiếp theo trong kế hoạch anh đã giao: "
               + ("được" if q.get("tu_chon_viec_tiep") else "không, hỏi anh") + ".")
    cau.append("Tự mở phiên mới cho bot theo luật chung 18 (skill `jarvis-mo-phien`): "
               + ("không, chỉ nhắc anh lệnh cần chạy" if q.get("mo_phien") is False else "được") + ".")
    cau.append("Luôn là cổng của anh: merge, approve, ghi Jira, Confluence, Notion, Drive, câu hỏi loại D của ma trận đội bot.")
    return " ".join(cau)


def mo_ta_quyen_vision(hs: dict) -> str:
    """Khối quyen_vision thành câu cho CLAUDE.md của Vision (kit 1.10, V8 phương án A)."""
    kho = kho_vision_push(hs)
    if gop := kho_vision_merge(hs):
        merge = (" Được gộp vào `sprint/*` ở " + ", ".join(f"`{k.as_posix()}`" for k in gop) + " khi có lời anh, "
                 f"chỉ bằng `{lenh_python()} {(KIT / 'kit' / 'gop_nhanh.py').as_posix()} --ho-so <hồ sơ> --kho <kho> --tu <nhánh> "
                 "--vao sprint/<n> --loi-anh \"<nguyên văn, giờ>\"`; `main` vẫn là của anh.")
    else:
        merge = " Không được merge."
    if not kho:
        return ("Không được push kho nào (hồ sơ chưa ghi `quyen_vision.push`): lệnh push của anh giao Bot PRISM như cũ." + merge)
    nh = ", ".join(f"`{x}`" for x in nhanh_vision_push(hs))
    return ("Được push: " + ", ".join(f"`{k.as_posix()}`" for k in kho) + f", chỉ nhánh {nh}, luôn viết "
            "`git -C <kho> push origin <nhánh>` (một lệnh riêng; lệnh cài đã cho phép đúng dạng này nên không hỏi anh). "
            "Không force, không xoá nhánh (bị chặn)." + merge)


TEN_NHIP_KIEM = "Kiểm treo mỗi giờ"
TRAN_TRANG_THAI = 12000   # ký tự; quá thì `kiem` cảnh báo (kit 1.17)
TEN_SO_TUAN = "Karen sổ tuần đội bot"
PHUT_KIEM_PHIEU = 25   # kit 1.11 (anh chốt 16/12/2026): hẹn một lần kiểm 25 phút sau mỗi phiếu Jarvis giao


def lenh_python() -> str:
    return "py" if sys.platform.startswith("win") else "python3"


def lenh_precheck_treo(ho_so: Path | None) -> str:
    """Lệnh precheck của mọi lần kiểm treo: mã 0 khi có chỗ treo (Orca đánh thức Jarvis), khác 0 thì bỏ lượt, không tốn token."""
    hs_p = ho_so.resolve().as_posix() if ho_so else "<hồ sơ>"
    return f"{lenh_python()} {(KIT / 'kit' / 'kiem_treo.py').as_posix()} --ho-so {hs_p}"


def lenh_kiem_phieu(ho_so: Path | None) -> str:
    """Kit 1.11: lệnh Jarvis chạy sau mỗi lần giao phiếu hay mở phiên: hẹn một lần kiểm sau 25 phút, có precheck, nên
    phiếu đã trả thì lượt đó bỏ qua. Hết việc thì không còn lần kiểm nào; nhịp mỗi giờ chỉ là lưới an toàn."""
    return (f'{lenh_python()} {(KIT / "kit" / "orca_gui.py").as_posix()} automations create --bot Jarvis '
            f'--name "Kiểm phiếu <số phiếu>" --once --by "{{ISO+{PHUT_KIEM_PHIEU}}}" '
            f'--precheck "{lenh_precheck_treo(ho_so)}" '
            '--prompt "Kiểm treo sau phiếu <đường dẫn phiếu>: gỡ theo jarvis-dieu-phoi mục Nhịp kiểm treo." --json')


def sinh_tu_mau(mau: Path, hs: dict, ho_so: Path, bot: str | None = None, home: Path | None = None) -> str:
    noi_dung = mau.read_text(encoding="utf-8")
    # bỏ khối ghi chú của mẫu
    dau, cuoi = noi_dung.find("<!-- Mẫu trong repo lõi"), -1
    if dau != -1:
        cuoi = noi_dung.find("-->", dau)
        noi_dung = noi_dung[:dau] + noi_dung[cuoi + 3:].lstrip("\n")
    thay = {
        "{{TEN_DU_AN}}": str(lay(hs, "ten_hien_thi")),
        "{{HO_SO}}": ho_so.resolve().as_posix(),
        "{{KIT}}": KIT.as_posix(),
        "{{BAI_HOC}}": thu_muc_bai_hoc(hs).as_posix(),
        "{{DOI_BOT}}": file_doi_bot(hs).as_posix(),
        "{{BAN_GIAO}}": thu_muc_ban_giao(hs).as_posix(),
        "{{QUYEN_JARVIS}}": mo_ta_quyen_jarvis(hs),
        "{{QUYEN_VISION}}": mo_ta_quyen_vision(hs),
        "{{LENH_KIEM_PHIEU}}": lenh_kiem_phieu(ho_so),
        "{{THU_MUC_BOT}}": (thu_muc_lam_viec(hs, bot).as_posix() if bot in BOT else ""),
        "{{NGUONG_PHIEN}}": mo_ta_nguong(hs, bot) if bot in BOT else mo_ta_nguong(hs, "vision"),
        "{{HO_SO_BOT}}": (file_ho_so_bot(home or Path.home(), hs, bot).as_posix() if co_ho_so_bot(bot)
                          else ho_so.resolve().as_posix()),
    }
    for k, v in thay.items():
        noi_dung = noi_dung.replace(k, v)
    return DAU_SINH + "\n" + noi_dung


class KeHoach:
    def __init__(self, that: bool):
        self.that, self.buoc, self.canh_bao = that, [], []

    def ghi_file(self, dich: Path, noi_dung: str) -> None:
        if dich.exists():
            cu = dich.read_text(encoding="utf-8", errors="replace")
            if cu == noi_dung:
                self.buoc.append(f"giữ nguyên  {dich} (không đổi)")
                return
            if DAU_SINH not in cu and not cu.startswith(DAU_SINH_HO_SO):
                moi = dich.with_name(dich.stem + ".tony-agents-moi" + dich.suffix)
                self.canh_bao.append(f"{dich} đã có và không do kit sinh ra: ghi bản mới ở {moi}, anh tự gộp")
                dich = moi
        self.buoc.append(f"ghi        {dich}")
        if self.that:
            dich.parent.mkdir(parents=True, exist_ok=True)
            dich.write_text(noi_dung, encoding="utf-8")

    def chep_skill(self, nguon: Path, dich: Path) -> None:
        if dich.exists() and not (dich / DAU_SKILL).exists():
            self.canh_bao.append(f"Skill {dich.name} đã có ở {dich} và không do kit cài: bỏ qua, anh xem lại")
            return
        self.buoc.append(f"chép skill {nguon.name} → {dich}")
        if self.that:
            if dich.exists():
                shutil.rmtree(dich)
            shutil.copytree(nguon, dich, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            (dich / DAU_SKILL).write_text(f"Cài từ {KIT.as_posix()}\n", encoding="utf-8")

    def go_skill(self, dich: Path) -> None:
        """Gỡ skill kit cũ ở ~/.claude/skills (chỉ thư mục có dấu kit cài; skill anh tự cài không đụng)."""
        if not (dich / DAU_SKILL).exists():
            return
        self.buoc.append(f"gỡ skill   {dich} (kit 1.4: nay cài theo thư mục bot)")
        if self.that:
            shutil.rmtree(dich)

    def them_exclude(self, repo: Path, mau: str) -> None:
        exclude = repo / ".git" / "info" / "exclude"
        cu = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
        if mau in cu.splitlines():
            self.buoc.append(f"giữ nguyên  {exclude} (đã có {mau})")
            return
        self.buoc.append(f"thêm dòng  '{mau}' vào {exclude}")
        if self.that:
            exclude.parent.mkdir(parents=True, exist_ok=True)
            with exclude.open("a", encoding="utf-8") as f:
                f.write(("" if cu.endswith("\n") or not cu else "\n") + mau + "\n")

    def tao_neu_chua_co(self, dich: Path, noi_dung: str) -> None:
        """File bot tự sửa về sau (TRANG-THAI.md): chỉ tạo lần đầu, không bao giờ ghi đè."""
        if dich.exists():
            self.buoc.append(f"giữ nguyên  {dich} (đã có, bot đang dùng)")
            return
        self.buoc.append(f"tạo        {dich}")
        if self.that:
            dich.parent.mkdir(parents=True, exist_ok=True)
            dich.write_text(noi_dung, encoding="utf-8")

    def tao_thu_muc(self, p: Path) -> None:
        self.buoc.append(f"tạo        {p}" if not p.exists() else f"giữ nguyên  {p} (đã có)")
        if self.that:
            p.mkdir(parents=True, exist_ok=True)


def ten_bot(bot: str) -> str:
    return {"vision": "Vision", "bot_prism": "Bot PRISM", "tony": "Tony"}.get(bot) or BOT_RIENG[bot]


def model_theo_thu_muc(hs: dict) -> dict[str, str]:
    """Thư mục làm việc → model hồ sơ chọn, để hook đầu phiên báo khi phiên mở sai model (retro 07/12/2026)."""
    ra = {}
    for bot in BOT:
        if not bot_bat(hs, bot) or (bot == "friday" and friday_agent(hs) != "claude"):
            continue
        model = chon_model(hs, bot)[0]
        if bot == "vision":
            tm = str(lay(hs, "thu_muc.phase0")).strip()
        elif bot == "bot_prism":
            tm = str(lay(hs, "thu_muc.repo_prism")).strip()
        else:
            tm = thu_muc_bot(hs, bot).as_posix()
        if tm and model:
            ra[Path(tm).resolve().as_posix()] = model
    return ra


def thu_muc_da_cai(hs: dict) -> list[Path]:
    """Thư mục làm việc của các bot đang bật: hook nhắc bản mới chỉ lên tiếng trong các thư mục này."""
    ds = []
    for bot in BOT:
        if not bot_bat(hs, bot) or bot == "tony":   # Tony sửa chính repo lõi: VERSION đổi liên tục, không nhắc
            continue
        if bot == "vision":
            ds.append(Path(str(lay(hs, "thu_muc.phase0"))))
        elif bot == "bot_prism":
            ds.append(Path(str(lay(hs, "thu_muc.repo_prism"))))
        else:
            ds.append(thu_muc_bot(hs, bot))
    return ds


def cai(hs: dict, ho_so: Path, that: bool, home: Path) -> int:
    kh = KeHoach(that)
    du_an = str(lay(hs, "du_an")).strip()
    if not du_an or not str(lay(hs, "thu_muc.phase0")).strip():
        print("Hồ sơ thiếu du_an hoặc thu_muc.phase0. Chạy lệnh 'kiem' trước.")
        return 1
    try:
        che_do_quyen(hs)
    except ValueError as e:
        print(f"Hồ sơ lỗi: {e}")
        return 1
    if bot_bat(hs, "vision"):
        kh.ghi_file(Path(str(lay(hs, "thu_muc.phase0"))) / "CLAUDE.md",
                    sinh_tu_mau(KIT / "bots" / "vision" / "CLAUDE.md", hs, ho_so, "vision", home))

    if bot_bat(hs, "bot_prism"):
        ban_prism = home / ".claude" / "tony-agents" / du_an / "bot-prism.md"
        kh.ghi_file(ban_prism, sinh_tu_mau(KIT / "bots" / "bot-prism" / "CLAUDE.md", hs, ho_so, "bot_prism", home))
        repo = Path(str(lay(hs, "thu_muc.repo_prism")))
        kh.ghi_file(repo / "CLAUDE.local.md",
                    f"{DAU_SINH}\n# Bot PRISM ({lay(hs, 'ten_hien_thi')})\n\n"
                    f"- @~/.claude/tony-agents/{du_an}/bot-prism.md\n")
        kh.them_exclude(repo, "CLAUDE.local.md")

    for bot in BOT_RIENG:
        if not bot_bat(hs, bot):
            continue
        tm = thu_muc_bot(hs, bot)
        goc = KIT / "bots" / BOT[bot][0]
        vai = sinh_tu_mau(goc / "CLAUDE.md", hs, ho_so, bot, home)
        kh.ghi_file(tm / "CLAUDE.md", vai)
        if bot == "friday":
            kh.ghi_file(tm / "AGENTS.md", vai)
            kh.ghi_file(tm / "GEMINI.md", DAU_SINH + "\n" + FRIDAY_GEMINI_TRO)
        kh.tao_neu_chua_co(tm / "TRANG-THAI.md", (goc / "mau-trang-thai.md").read_text(encoding="utf-8"))
        con = THU_MUC_CON[bot] + (["so"] if bot == "karen" and not lay(hs, "notion.dung", False) else [])
        for c in con:
            kh.tao_thu_muc(tm / c)

    # kit 1.10 (V8, V9): kho được push; remote SSH hay lỗi mạng (3 lần 11–15/12), đề xuất HTTPS
    for ai, khos in (("Jarvis", kho_jarvis_push(hs)), ("Vision", kho_vision_push(hs))):
        for kho in khos:
            url = remote_origin(kho)
            https = url_https(url)
            # kit 1.10.1: bước cài không có hàm ghi của bước kiểm (NameError ở 1.10); nhắc qua kế hoạch cài
            if https:
                kh.canh_bao.append(f"{ai} push {kho.name}: remote đang là SSH ({url}); đổi: "
                                   f"git -C {kho.as_posix()} remote set-url origin {https}")
            elif url:
                kh.buoc.append(f"kiểm       {ai} push {kho.name}: remote HTTPS ({url})")
            else:
                kh.canh_bao.append(f"{ai} push {kho.name}: không đọc được remote origin của {kho.as_posix()}")

    if bot_bat(hs, "tony"):
        tm = thu_muc_bot(hs, "tony")
        kh.ghi_file(tm / "CLAUDE.local.md", sinh_tu_mau(KIT / "bots" / "tony" / "CLAUDE.md", hs, ho_so, "tony", home))
        if (tm / ".git").exists():
            kh.them_exclude(tm, "CLAUDE.local.md")
            kh.them_exclude(tm, ".claude/settings.local.json")

    for bot in BOT:
        if not bot_bat(hs, bot):
            continue
        model, ghi_chu = chon_model(hs, bot)
        f = file_model(hs, bot)
        if not model or f is None:
            continue
        if f.exists():
            try:
                hien = json.loads(f.read_text(encoding="utf-8")).get("model", "")
            except (ValueError, AttributeError, OSError):
                hien = ""
            if hien == model:
                kh.buoc.append(f"giữ nguyên  {f} (model {model})")
            else:
                kh.canh_bao.append(f"{f} đã có: lệnh cài không sửa. File ghi '{hien or 'không có'}', hồ sơ chọn "
                                   f"cho {bot} là '{model}': anh tự sửa \"model\": \"{model}\" nếu muốn")
        else:
            kh.tao_neu_chua_co(f, json.dumps({"model": model}, ensure_ascii=False, indent=2) + "\n")
        if ghi_chu:
            kh.canh_bao.append(f"Model {bot}: {ghi_chu}")
        if bot == "bot_prism":
            kh.them_exclude(Path(str(lay(hs, "thu_muc.repo_prism"))), ".claude/settings.local.json")

    # quyền tự duyệt trong folder dự án (kit 1.7, anh chốt 10/12/2026)
    if che_do_quyen(hs) != "tat":
        for bot in BOT:
            f = file_quyen(hs, bot) if bot_bat(hs, bot) else None
            if f is None:
                continue
            bao = ghi_quyen(hs, ho_so, home, f, that, bot)
            (kh.canh_bao if bao.startswith("CẢNH BÁO") else kh.buoc).append(bao.removeprefix("CẢNH BÁO "))
            if bot == "bot_prism":                       # kit 1.16: worker có thể mở ở worktree khác của repo
                for wt in worktree_khac(f.parent.parent):
                    bao = ghi_quyen(hs, ho_so, home, wt / ".claude" / "settings.local.json", that, bot)
                    (kh.canh_bao if bao.startswith("CẢNH BÁO") else kh.buoc).append(bao.removeprefix("CẢNH BÁO "))
            if (f.parent.parent / ".git").exists():
                kh.them_exclude(f.parent.parent, ".claude/settings.local.json")
                kh.them_exclude(f.parent.parent, ".claude/*.truoc-tony-agents")

    # hồ sơ cắt theo bot (kit 1.4)
    for bot in BOT:
        if bot_bat(hs, bot) and co_ho_so_bot(bot):
            kh.ghi_file(file_ho_so_bot(home, hs, bot), sinh_ho_so_bot(hs, bot, ho_so))

    # skill: dùng chung và Bot PRISM ở ~/.claude/skills; bot khác ở thư mục làm việc của bot (kit 1.4)
    for nguon in skill_nguon(hs):
        if (nguon / "SKILL.md").is_file():
            kh.chep_skill(nguon, home / ".claude" / "skills" / nguon.name)
    for ten in skill_toan_may_cu(hs):
        kh.go_skill(home / ".claude" / "skills" / ten)
    for bot in BOT:
        if not bot_bat(hs, bot) or bot in BOT_SKILL_TOAN_MAY or (bot == "friday" and friday_agent(hs) != "claude"):
            continue
        tm = thu_muc_lam_viec(hs, bot)
        for nguon in skill_cua_bot(bot):
            kh.chep_skill(nguon, tm / ".claude" / "skills" / nguon.name)
        if (tm / ".git").exists():
            kh.them_exclude(tm, ".claude/skills/")
    if bot_bat(hs, "friday") and friday_agent(hs) != "claude":
        # agent Gemini tìm skill ở ~/.agents/skills (Gemini CLI; Antigravity chưa kiểm)
        for nguon in [KIT / "skills" / "ban-giao-bot"] + sorted((KIT / "bots" / "friday" / "skills").iterdir()):
            if (nguon / "SKILL.md").is_file():
                kh.chep_skill(nguon, home / ".agents" / "skills" / nguon.name)

    kh.tao_thu_muc(thu_muc_ban_giao(hs))
    kh.tao_thu_muc(thu_muc_bai_hoc(hs))
    kh.ghi_file(file_doi_bot(hs), sinh_doi_bot(hs))
    for bot in BOT_RIENG:
        if bot_bat(hs, bot):
            kh.tao_thu_muc(thu_muc_bot(hs, bot) / "cong-cu")

    # dấu đã cài và hook nhắc bản mới (CAP-NHAT.md)
    kh.buoc.append(f"ghi dấu    {phien_ban.file_da_cai(home, du_an)} (kit {phien_ban.doc_phien_ban(KIT)})")
    if that:
        phien_ban.ghi_da_cai(home, du_an, **phien_ban.dau_cai_moi(
            KIT, ho_so, thu_muc_da_cai(hs), [ten_bot(b) for b in BOT if bot_bat(hs, b)]),
            model_theo_thu_muc=model_theo_thu_muc(hs),
            # kit 1.16: lệnh bọc Orca tìm sổ giao nhận và chat điều phối từ thư mục phiên đang chạy
            ban_giao=thu_muc_ban_giao(hs).resolve().as_posix(),
            thu_muc_bot={b: thu_muc_lam_viec(hs, b).resolve().as_posix() for b in BOT
                         if bot_bat(hs, b) and b != "tony" and str(thu_muc_lam_viec(hs, b)) not in ("", ".")})
    if lay(hs, "nhac_ban_moi", True) is not False:
        bao = phien_ban.them_hook(home / ".claude" / "settings.json", phien_ban.lenh_hook(KIT), that)
        (kh.canh_bao if bao.startswith("CẢNH BÁO") else kh.buoc).append(bao.removeprefix("CẢNH BÁO "))

    print(("ĐÃ CÀI" if that else "KẾ HOẠCH (chưa ghi gì; thêm --that để ghi thật)") + f" cho dự án {du_an}:\n")
    for b in kh.buoc:
        print("  " + b)
    if kh.canh_bao:
        print("\nCần anh xem:")
        for c in kh.canh_bao:
            print("  - " + c)
    print("\nBước tiếp theo (làm tay một lần, xem CAI-DAT.md):")
    print("  1. Cài skill của Orca: npx skills add https://github.com/stablyai/orca --skill orca-cli --skill orchestration --global")
    print("  2. Mở Orca Settings → Orchestration (nhóm AI Capabilities), kiểm Orchestration skill báo Installed.")
    if lay(hs, "co_prism", False):
        print("  3. Thêm thư mục Phase 0 và repo PRISM vào Orca; mở Vision ở thư mục Phase 0.")
    else:
        print("  3. Thêm thư mục Phase 0 vào Orca; mở Vision ở thư mục Phase 0 (dự án không có PRISM).")
    print("  4. Thử: hỏi Vision 'đọc hồ sơ dự án và tóm tắt vai của em'.")
    rieng = [(b, t) for b, t in BOT_RIENG.items() if bot_bat(hs, b)]
    if rieng:
        print("  5. Đợt 2–4: thêm vào Orca thư mục của " + ", ".join(f"{t} ({thu_muc_bot(hs, b)})" for b, t in rieng)
              + "; mở một phiên ở mỗi thư mục, đặt tên pane đúng tên hiển thị (CAI-DAT.md mục Đợt 2, 3, 4).")
    if bot_bat(hs, "friday") and friday_agent(hs) != "claude":
        print(f"  6. Friday: mở phiên bằng agent '{friday_agent(hs)}' (không phải Claude Code) trong thư mục Friday; "
              "ba điểm cần anh thử ở CAI-DAT.md mục Đợt 4. "
              "Settings → Orchestration: bấm Install for Antigravity.")
    if bot_bat(hs, "tony"):
        print(f"  7. Tony (bot): mở Claude Code ở {thu_muc_bot(hs, 'tony')}, đặt tên pane 'Tony'.")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Cài bộ kit tony_agents cho một dự án")
    sub = p.add_subparsers(dest="lenh", required=True)
    for ten in ("kiem", "cai"):
        s = sub.add_parser(ten)
        s.add_argument("--ho-so", type=Path, required=True)
        if ten == "cai":
            s.add_argument("--that", action="store_true", help="ghi thật (mặc định chỉ in kế hoạch)")
            s.add_argument("--home", type=Path, default=Path.home(), help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    hs = doc_ho_so(a.ho_so)
    if a.lenh == "kiem":
        return kiem(hs, a.ho_so)
    return cai(hs, a.ho_so, a.that, a.home)


if __name__ == "__main__":
    sys.exit(main())
