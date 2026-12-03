"""Test bộ kit trên dữ liệu giả. Chạy: python -m unittest discover -s tests -v

Không cần mạng, không cần PRISM thật. Repo PRISM giả được dựng tạm từ tests/du-lieu-gia/repo-prism.
"""

from __future__ import annotations

import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
DL = GOC / "tests" / "du-lieu-gia"


def nap(ten: str, duong_dan: Path):
    spec = importlib.util.spec_from_file_location(ten, duong_dan)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


kiem_brief = nap("kiem_brief", GOC / "bots/vision/skills/vision-kiem-brief/scripts/kiem_brief.py")
kiem_git_status = nap("kiem_git_status", GOC / "bots/bot-prism/skills/bot-prism-van-hanh/scripts/kiem_git_status.py")
so_blocker = nap("so_blocker", GOC / "bots/bot-prism/skills/bot-prism-van-hanh/scripts/so_blocker.py")
kiem_commit = nap("kiem_commit", GOC / "bots/bot-prism/skills/bot-prism-commit-cuc-bo/scripts/kiem_commit.py")
cai_dat = nap("cai_dat", GOC / "kit/cai_dat.py")
loc_comment = nap("loc_comment", GOC / "bots/foreign-minister/skills/fm-gom-cau-hoi/scripts/loc_comment.py")
kiem_story = nap("kiem_story", GOC / "bots/foreign-minister/skills/fm-soat-dor/scripts/kiem_story.py")
kiem_lo_ghi = nap("kiem_lo_ghi", GOC / "bots/karen-giu-so/skills/karen-ghi-so/scripts/kiem_lo_ghi.py")
DL_FM = DL / "foreign-minister"
DL_KAREN = DL / "karen"


def git(repo: Path, *ts: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *ts], check=True, capture_output=True, text=True).stdout.strip()


def im_lang(ham, *ts, **kw):
    with redirect_stdout(io.StringIO()) as buf:
        kq = ham(*ts, **kw)
    return kq, buf.getvalue()


class CoRepoGia(unittest.TestCase):
    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.repo = self.tam / "repo-prism"
        shutil.copytree(DL / "repo-prism", self.repo)
        git(self.repo, "init", "-q")
        git(self.repo, "add", "-A")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "gia")
        self.commit = git(self.repo, "rev-parse", "HEAD")

    def tearDown(self):
        shutil.rmtree(self.tam, ignore_errors=True)


class TestKiemBrief(CoRepoGia):
    def chay(self, ten_brief: str, giai_doan="ban-giao", commit=True):
        brief = self.tam / ten_brief
        brief.write_text((DL / ten_brief).read_text(encoding="utf-8").replace("COMMIT", self.commit),
                         encoding="utf-8")
        b = kiem_brief.doc_brief(brief)
        repo = kiem_brief.Repo(self.repo, self.commit if commit else None)
        return {k.ma: k for k in kiem_brief.chay(b, repo, giai_doan)}

    def test_brief_dat_khong_co_loi(self):
        kq = self.chay("brief-dat.md")
        self.assertEqual([m for m, k in kq.items() if k.trang_thai == kiem_brief.LOI], [])

    def test_brief_dat_van_bao_ma_sot_va_pack_draft(self):
        k10 = self.chay("brief-dat.md")["K10"]
        self.assertEqual(k10.trang_thai, kiem_brief.CAN_XET)
        noi = " ".join(k10.chi_tiet)
        self.assertIn("AC-102", noi)   # AC khác đang dẫn tới BR-002 mà §16 chưa có
        self.assertIn("pack-a", noi)   # pack DRAFT của người khác cùng sửa BR-002

    def test_brief_loi_bat_du_loi(self):
        kq = self.chay("brief-loi.md", commit=False)
        loi = {m for m, k in kq.items() if k.trang_thai == kiem_brief.LOI}
        self.assertEqual(loi, {"K01", "K03", "K04", "K05", "K06", "K07"})
        self.assertIn("PERSONA-009", " ".join(kq["K04"].chi_tiet))
        self.assertNotIn("BR-005", " ".join(kq["K04"].chi_tiet))  # BRD-BR-005 chỉ báo ở K03
        self.assertEqual(kq["K09"].trang_thai, kiem_brief.CAN_XET)

    def test_khong_repo_thi_khong_kiem_duoc(self):
        b = kiem_brief.doc_brief(DL / "brief-dat.md")
        kq = {k.ma: k for k in kiem_brief.chay(b, None, "nhap")}
        self.assertEqual(kq["K04"].trang_thai, kiem_brief.KHONG_KIEM)
        self.assertEqual(kq["K10"].trang_thai, kiem_brief.KHONG_KIEM)

    def test_ma_thoat(self):
        rc, _ = im_lang(kiem_brief.main, [str(DL / "brief-loi.md")])
        self.assertEqual(rc, 1)


class TestGitStatus(CoRepoGia):
    def test_chi_file_cho_phep(self):
        moi = self.repo / "docs/sprint-v2/product/proposals/prd-v2.md"
        moi.parent.mkdir(parents=True, exist_ok=True)
        moi.write_text("x", encoding="utf-8")
        rc, _ = im_lang(kiem_git_status.main, ["--repo", str(self.repo), "--cho-phep", "docs/sprint-v*/product/"])
        self.assertEqual(rc, 0)

    def test_file_la_thi_dung(self):
        (self.repo / "docs/product/prd.md").write_text("sửa tay", encoding="utf-8")
        rc, ra = im_lang(kiem_git_status.main, ["--repo", str(self.repo), "--cho-phep", "docs/sprint-v*/product/"])
        self.assertEqual(rc, 1)
        self.assertIn("docs/product/prd.md", ra)


class TestSoBlocker(unittest.TestCase):
    def test_tach_moi_va_cu(self):
        with tempfile.TemporaryDirectory() as t:
            a, b = Path(t) / "a.txt", Path(t) / "b.txt"
            a.write_text("blocker [XS-1]: R1-07 pack-a sửa BR-002\nok\n", encoding="utf-8")
            b.write_text("blocker [XS-1]: R2-07 pack-a sửa BR-002\nblocker [PROD-1]: US-010 thiếu persona\n",
                         encoding="utf-8")
            _, ra = im_lang(so_blocker.main, [str(a), str(b)])
            self.assertIn("Mới: 1 · Đã hết: 0 · Còn nguyên: 1", ra)


class TestKiemCommit(unittest.TestCase):
    REGEX = r"^[A-Z][A-Z0-9]+-\d+ (docs|chore)\([A-Za-z0-9-]+\): .+"

    def chay(self, message: str) -> int:
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "msg.txt"
            f.write_text(message, encoding="utf-8")
            rc, _ = im_lang(kiem_commit.main, [str(f), "--toi-da", "100", "--regex", self.REGEX,
                                               "--cam", "Co-Authored-By"])
            return rc

    def test_dat(self):
        self.assertEqual(self.chay("JIRA-01 docs(product): import gợi ý hồ sơ\n\nMã mới: BR-003\nKiểm: 4/4 chạy"), 0)

    def test_qua_dai_thieu_body_co_dong_cam(self):
        self.assertEqual(self.chay("JIRA-01 docs(product): " + "x" * 90), 1)
        self.assertEqual(self.chay("JIRA-01 docs(product): a\n\nbody\nCo-Authored-By: bot"), 1)
        self.assertEqual(self.chay("Merge branch 'sprint/2'\n\nbody"), 1)


class TestCaiDat(CoRepoGia):
    def ho_so(self) -> Path:
        p0 = self.tam / "phase0"
        p0.mkdir()
        hs = self.tam / "ho-so" / "du-an-gia.yaml"
        hs.parent.mkdir()
        hs.write_text(
            "du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: true\n"
            f"thu_muc:\n  phase0: '{p0.as_posix()}'\n  repo_prism: '{self.repo.as_posix()}'\n"
            "prism:\n  nhanh_sprint: sprint/2\n  lenh_import: 'import product'\n"
            "commit:\n  mau_subject: '<JIRA-KEY> <type>(<scope>): <tóm tắt>'\n",
            encoding="utf-8")
        return hs

    def test_ke_hoach_khong_ghi(self):
        hs, home = self.ho_so(), self.tam / "home"
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home)])
        self.assertEqual(rc, 0)
        self.assertIn("KẾ HOẠCH", ra)
        self.assertFalse(home.exists())
        self.assertFalse((self.tam / "phase0" / "CLAUDE.md").exists())

    def test_cai_that_va_chay_lai(self):
        hs, home = self.ho_so(), self.tam / "home"
        rc, _ = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertEqual(rc, 0)
        vision = (self.tam / "phase0" / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("Dự án giả", vision)
        self.assertNotIn("{{", vision)
        self.assertTrue((home / ".claude/tony-agents/du-an-gia/bot-prism.md").is_file())
        self.assertIn("@~/.claude/tony-agents/du-an-gia/bot-prism.md",
                      (self.repo / "CLAUDE.local.md").read_text(encoding="utf-8"))
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")  # CLAUDE.local.md bị exclude
        for ten in ("ban-giao-bot", "vision-kiem-brief", "vision-chay-vong", "bot-prism-van-hanh",
                    "bot-prism-commit-cuc-bo"):
            self.assertTrue((home / ".claude/skills" / ten / "SKILL.md").is_file(), ten)
        self.assertTrue((self.tam / "phase0" / "_ban-giao").is_dir())
        # chạy lại không nhân đôi dòng exclude
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        exclude = (self.repo / ".git/info/exclude").read_text(encoding="utf-8")
        self.assertEqual(exclude.count("CLAUDE.local.md"), 1)

    def test_khong_ghi_de_file_cua_anh(self):
        hs, home = self.ho_so(), self.tam / "home"
        (self.tam / "phase0" / "CLAUDE.md").write_text("file anh tự viết", encoding="utf-8")
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertEqual((self.tam / "phase0" / "CLAUDE.md").read_text(encoding="utf-8"), "file anh tự viết")
        self.assertTrue((self.tam / "phase0" / "CLAUDE.tony-agents-moi.md").is_file())

    def test_kiem_ho_so(self):
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(self.ho_so())])
        self.assertEqual(rc, 0, ra)


class TestLocComment(unittest.TestCase):
    def setUp(self):
        self.ds = json.loads((DL_FM / "comment.json").read_text(encoding="utf-8"))

    def test_loc_va_goi_y(self):
        kq = {x["id"]: x for x in loc_comment.loc(self.ds, ["<PO>"], {"qc": ["<QC-1>"]}, loc_comment.DAU_BOT_DOR, set())}
        self.assertNotIn("1005", kq)                                  # comment của anh bị bỏ
        self.assertEqual(kq["1002"]["vai"], "bot-dor")
        self.assertEqual(kq["1002"]["uu_tien"], "cao")                # Chưa Ready
        self.assertEqual(kq["1001"]["vai"], "qc")
        self.assertEqual(kq["1001"]["ma"], ["AC-101", "US-010"])
        self.assertEqual(kq["1003"]["loai"], "e")                     # Retest ĐẠT chỉ báo tin
        self.assertEqual(kq["1004"]["loai"], "d")
        self.assertTrue(any("yêu cầu ghi" in g for g in kq["1004"]["ghi_chu"]))
        self.assertTrue(any("anh đã comment sau" in g for g in kq["1003"]["ghi_chu"]))
        self.assertEqual(kq["chat-2026-12-05-1"]["uu_tien"], "cao")   # có @mention anh
        self.assertEqual(list(kq)[0], "1002")                         # câu chặn sprint lên đầu

    def test_bo_comment_da_co_the(self):
        with tempfile.TemporaryDirectory() as t:
            tt = Path(t) / "TRANG-THAI.md"
            tt.write_text("| `1001` | JIRA-01 | b | cho-anh |\n", encoding="utf-8")
            kq = loc_comment.loc(self.ds, ["<PO>"], {}, loc_comment.DAU_BOT_DOR, loc_comment.da_xu_ly(tt))
            self.assertNotIn("1001", [x["id"] for x in kq])


class TestKiemStory(unittest.TestCase):
    def chay(self, ten: str) -> dict:
        st = kiem_story.doc_story(DL_FM / ten)
        ma = kiem_story.doc_ma(DL_FM / "ma-hop-le.txt")
        return {k.ma: k for k in kiem_story.kiem(st, ma, kiem_story.MAU_TITLE)}

    def test_story_dat(self):
        kq = self.chay("story-dat.md")
        self.assertEqual([m for m, k in kq.items() if k.trang_thai == kiem_story.LOI], [])
        self.assertEqual(kq["D2"].trang_thai, kiem_story.BOT_XET)

    def test_story_loi(self):
        kq = self.chay("story-loi.md")
        loi = {m for m, k in kq.items() if k.trang_thai == kiem_story.LOI}
        self.assertEqual(loi, {"D1", "D4", "D6", "S1", "S2", "S4", "S5"})
        self.assertIn("AC-999", " ".join(kq["S4"].chi_tiet))
        rc, _ = im_lang(kiem_story.main, [str(DL_FM / "story-loi.md")])
        self.assertEqual(rc, 1)


class TestKiemLoGhi(unittest.TestCase):
    def setUp(self):
        self.cau_truc = kiem_lo_ghi.doc_yaml(kiem_lo_ghi.CAU_TRUC_MAC_DINH)

    def test_lo_dat(self):
        loi, canh_bao = kiem_lo_ghi.kiem(kiem_lo_ghi.doc_yaml(DL_KAREN / "lo-dat.yaml"), self.cau_truc, [])
        self.assertEqual(loi, [])
        self.assertEqual(canh_bao, [])

    def test_lo_loi(self):
        loi, _ = kiem_lo_ghi.kiem(kiem_lo_ghi.doc_yaml(DL_KAREN / "lo-loi.yaml"), self.cau_truc, [])
        noi = "\n".join(loi)
        for y in ("không tự thêm cột", "thiếu Nguồn", "YYYY-MM-DD", "không hợp lệ", "Đã thay thế",
                  "email", "phải có 'khoa'", "cột Trả lời trống", "so_la"):
            self.assertIn(y, noi)

    def test_chu_de_moi_canh_bao(self):
        _, canh_bao = kiem_lo_ghi.kiem(kiem_lo_ghi.doc_yaml(DL_KAREN / "lo-dat.yaml"), self.cau_truc, ["consent"])
        self.assertTrue(any("liên kết" in c for c in canh_bao))

    def test_ghi_cuc_bo_can_duyet_va_sua_dong(self):
        with tempfile.TemporaryDirectory() as t:
            so = Path(t) / "so"
            lo = str(DL_KAREN / "lo-dat.yaml")
            rc, _ = im_lang(kiem_lo_ghi.main, [lo, "--ghi-cuc-bo", str(so)])
            self.assertEqual(rc, 1)                                   # chưa có --anh-da-duyet
            self.assertFalse(so.exists())
            # dòng cũ phải có sẵn thì mới sửa được
            so.mkdir()
            (so / "quyet-dinh.md").write_text(
                "# Quyết định\n\n| Quyết định | Chủ đề | Ngày | Người chốt | Lý do | Phương án bị loại | Nguồn | Trạng thái |\n"
                "|---|---|---|---|---|---|---|---|\n"
                "| Epic-A: cài lại app là thiết bị mới | liên kết | 2026-11-20 | PO | x |  | y | Đã chốt |\n",
                encoding="utf-8")
            rc, _ = im_lang(kiem_lo_ghi.main, [lo, "--ghi-cuc-bo", str(so), "--anh-da-duyet"])
            self.assertEqual(rc, 0)
            qd = (so / "quyet-dinh.md").read_text(encoding="utf-8")
            self.assertIn("| Epic-A: cài lại app là thiết bị mới | liên kết | 2026-11-20 | PO | x |  | y | Đã thay thế |", qd)
            self.assertIn("Epic-A: cài lại app trên cùng máy là thiết bị cũ", qd)
            self.assertTrue((so / "cau-hoi-mo.md").is_file())


class TestCaiDatDot2(CoRepoGia):
    def ho_so(self, them: str = "") -> Path:
        p0 = self.tam / "phase0"
        p0.mkdir(exist_ok=True)
        hs = self.tam / "ho-so" / "du-an-gia.yaml"
        hs.parent.mkdir(exist_ok=True)
        hs.write_text(
            "du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: true\n"
            f"thu_muc:\n  phase0: '{p0.as_posix()}'\n  repo_prism: '{self.repo.as_posix()}'\n{them}"
            "prism:\n  nhanh_sprint: sprint/2\n  lenh_import: 'import product'\n"
            "commit:\n  mau_subject: '<JIRA-KEY> <type>(<scope>): <tóm tắt>'\n"
            "jira:\n  cach_noi: orca\n  jql_quet: 'project = KEY'\n  ten_po: ['<PO>']\n"
            "bot_bat:\n  vision: true\n  bot_prism: true\n  foreign_minister: true\n  karen: true\n",
            encoding="utf-8")
        return hs

    def test_cai_dot_2(self):
        hs, home = self.ho_so(), self.tam / "home"
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertEqual(rc, 0, ra)
        fm, karen = self.tam / "du-an-gia-foreign-minister", self.tam / "du-an-gia-karen-giu-so"
        noi = (fm / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("Foreign Minister", noi)
        self.assertNotIn("{{", noi)
        self.assertNotIn("{{", (karen / "CLAUDE.md").read_text(encoding="utf-8"))
        for d in ("hang-doi", "the", "soat-dor"):
            self.assertTrue((fm / d).is_dir(), d)
        for d in ("lo-ghi", "doi-chieu", "trang", "so"):
            self.assertTrue((karen / d).is_dir(), d)
        for ten in ("fm-gom-cau-hoi", "fm-soan-tra-loi", "fm-soat-dor", "fm-dang-jira",
                    "karen-ghi-so", "karen-doi-chieu", "karen-trang-tong-hop", "vision-chay-vong"):
            self.assertTrue((home / ".claude/skills" / ten / "SKILL.md").is_file(), ten)
        self.assertTrue((home / ".claude/skills/fm-soat-dor/checklist-dor-ban-0.md").is_file())
        # TRANG-THAI.md bot đã sửa thì chạy lại không ghi đè
        (fm / "TRANG-THAI.md").write_text("bot đã ghi", encoding="utf-8")
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertEqual((fm / "TRANG-THAI.md").read_text(encoding="utf-8"), "bot đã ghi")
        self.assertFalse(list(fm.glob("*.tony-agents-moi*")))
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(hs)])
        self.assertEqual(rc, 0, ra)

    def test_khong_bat_thi_khong_cai(self):
        hs, home = self.ho_so(), self.tam / "home"
        hs.write_text(hs.read_text(encoding="utf-8").replace("foreign_minister: true", "foreign_minister: false"),
                      encoding="utf-8")
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertFalse((self.tam / "du-an-gia-foreign-minister").exists())
        self.assertFalse((home / ".claude/skills/fm-gom-cau-hoi").exists())
        self.assertTrue((home / ".claude/skills/karen-ghi-so").is_dir())

    def test_thu_muc_bot_trong_phase0_la_loi(self):
        hs = self.ho_so(f"  karen: '{(self.tam / 'phase0' / 'karen').as_posix()}'\n")
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(hs)])
        self.assertEqual(rc, 1)
        self.assertIn("thu_muc.phase0", ra)


class TestSkillHopLe(unittest.TestCase):
    def test_moi_skill_co_front_matter(self):
        for f in GOC.glob("**/skills/*/SKILL.md"):
            dau = f.read_text(encoding="utf-8").split("---")
            self.assertGreaterEqual(len(dau), 3, f)
            self.assertIn(f"name: {f.parent.name}", dau[1], f)
            self.assertIn("description:", dau[1], f)


if __name__ == "__main__":
    unittest.main()
