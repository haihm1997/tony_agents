#!/usr/bin/env python3
"""Ghi một sự kiện ở cổng duyệt của anh vào sổ sự kiện của dự án (luật chung 15).

    python ghi_su_kien.py --bai-hoc <thư mục bài học> --bot <bot> --viec <việc> cong \
        --cong <cổng> --ket-qua <kết quả> [--nhan <nhãn>] [--nhan-tu anh|bot] [--cau-anh "<câu của anh>"] [--bai-hoc-ma BH-001]
    python ghi_su_kien.py --bai-hoc <thư mục bài học> --bot <bot> --viec <việc> do --chi-so <chỉ số> --gia-tri <số>

Sổ là file `<thư mục bài học>/su-kien.jsonl`, mỗi dòng một sự kiện, chỉ thêm, không sửa dòng cũ.
Thư mục bài học nằm ngoài repo lõi (hồ sơ thu_muc.bai_hoc). Karen tổng hợp sổ thành file tuần bằng so_tuan.py.

Kit 1.16: hai bot cùng ghi một lần duyệt (cùng việc, cổng, kết quả, câu của anh, trong ngày) thì chỉ giữ dòng đầu;
lệnh sau báo "đã có" và thoát 0. Sổ từng có 2–3 dòng cho một câu của anh nên tỉ lệ duyệt ngay bị lệch.

Mã thoát: 0 đã ghi; 1 sai giá trị, thiếu nhãn khi anh không duyệt ngay, hoặc câu của anh lộ email, số điện thoại.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BOT = ("vision", "bot-prism", "foreign-minister", "karen", "happy-hogan", "dum-e", "friday", "pepper-potts",
       "jarvis", "tony")
CONG = ("chot-brief", "tra-loi-lo", "duyet-ghi-ngoai", "duyet-goi", "nghiem-thu", "duyet-diff", "dieu-phoi",
        "tran-vong", "khac")
KET_QUA = ("duyet-ngay", "sua-roi-duyet", "bac", "chen-vao", "chap-nhan-duoi-nguong")
NHAN = ("sai-nguon", "thieu-buoc", "sai-pham-vi", "sai-giong", "giao-nham", "loi-cong-cu", "khac")
# retro 07/12/2026: thêm số câu hỏi lên anh (loại D) và số câu bot tự quyết (loại A, B, C) mỗi việc,
# số vòng chấm tới ĐẠT, để thẻ điểm retro đo đội có khá lên không
CHI_SO = ("vong-validate", "diem-vong-1", "hoi-lai", "cau-hoi-anh", "tu-quyet", "vong-cham",
          "hoi-quyen",   # kit 1.9: hook của kit ghi mỗi lần Claude Code hỏi quyền anh; bot không tự ghi
          # kit 1.10 (retro kit 1.9, nhóm 8): số tầng phiếu cho một lệnh của anh (Jarvis ghi khi lệnh xong), số lần anh
          # phải vào pane (hook tự ghi khi bot ở Projects hỏi quyền; bot ghi thêm khi anh phải vào pane vì lý do khác),
          # số phút treo (Jarvis ghi khi gỡ một chỗ treo); hoi-quyen-nen: hỏi trong lượt look-around, Orca tự từ chối
          "so-tang", "cho-anh-vao-pane", "treo-phut", "hoi-quyen-nen")
RE_LUC = re.compile(r"^\d{4}-\d{2}-\d{2}( \d{2}:\d{2})?$")
TEN_SO = "su-kien.jsonl"
DAI_CAU = 200

RE_EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
RE_SDT = re.compile(r"(?<![\d-])(?:\+?84|0)\d{9,10}(?![\d-])")
RE_BH = re.compile(r"^BH-\d{3,}$")


def kiem(sk: dict) -> list[str]:
    loi = []
    if sk.get("bot") not in BOT:
        loi.append(f"bot '{sk.get('bot')}' không có trong {', '.join(BOT)}")
    if not RE_LUC.match(str(sk.get("luc", ""))):
        loi.append("lúc ghi dạng YYYY-MM-DD HH:MM, hoặc chỉ YYYY-MM-DD khi không biết giờ (không ước lượng giờ)")
    if not str(sk.get("viec", "")).strip():
        loi.append("thiếu việc (tên thư mục việc trong thư mục bàn giao)")
    if sk.get("loai") == "cong":
        if sk.get("cong") not in CONG:
            loi.append(f"cổng '{sk.get('cong')}' không có trong {', '.join(CONG)}")
        if sk.get("ket_qua") not in KET_QUA:
            loi.append(f"kết quả '{sk.get('ket_qua')}' không có trong {', '.join(KET_QUA)}")
        if sk.get("ket_qua") not in ("duyet-ngay", "chap-nhan-duoi-nguong"):
            if sk.get("nhan") not in NHAN:
                loi.append(f"anh không duyệt ngay thì phải có nhãn lý do: {', '.join(NHAN)}")
            if not str(sk.get("cau_anh", "")).strip():
                loi.append("anh không duyệt ngay thì phải dẫn câu của anh")
        if sk.get("nhan_tu") not in (None, "anh", "bot"):
            loi.append("nhan_tu chỉ nhận anh hoặc bot")
        cau = str(sk.get("cau_anh", ""))
        if len(cau) > DAI_CAU:
            loi.append(f"câu của anh dài quá {DAI_CAU} ký tự: chỉ dẫn câu chính")
        lo = [m.group(0) for m in RE_EMAIL.finditer(cau) if not m.group(1).lower().startswith("example.")]
        lo += RE_SDT.findall(cau)
        if lo:
            loi.append(f"câu của anh lộ dữ liệu ({', '.join(lo)}): thay bằng ký hiệu")
        if sk.get("bai_hoc") and not RE_BH.match(str(sk["bai_hoc"])):
            loi.append("mã bài học có dạng BH-001")
    elif sk.get("loai") == "do":
        if sk.get("chi_so") not in CHI_SO:
            loi.append(f"chỉ số '{sk.get('chi_so')}' không có trong {', '.join(CHI_SO)}")
        if not isinstance(sk.get("gia_tri"), (int, float)):
            loi.append("giá trị phải là số")
    else:
        loi.append("loại sự kiện là cong hoặc do")
    return loi


def da_co(thu_muc: Path, sk: dict) -> str:
    """Bot đã ghi đúng lần duyệt này trong cùng ngày; rỗng khi chưa ai ghi. Không có câu của anh thì chỉ coi là trùng khi
    cùng bot, cùng phút (hai lần duyệt ngay ở một cổng trong ngày là chuyện thường)."""
    if sk.get("loai") != "cong":
        return ""
    cau = re.sub(r"\W+", " ", str(sk.get("cau_anh", "")).lower()).strip()
    try:
        dong = (thu_muc / TEN_SO).read_text(encoding="utf-8").splitlines()
    except OSError:
        return ""
    for d in reversed(dong):
        try:
            x = json.loads(d)
        except ValueError:
            continue
        if not isinstance(x, dict) or any(x.get(k) != sk.get(k) for k in ("loai", "viec", "cong", "ket_qua")):
            continue
        if cau:
            if re.sub(r"\W+", " ", str(x.get("cau_anh", "")).lower()).strip() == cau \
                    and str(x.get("luc", ""))[:10] == sk["luc"][:10]:
                return str(x.get("bot"))
        elif x.get("bot") == sk["bot"] and x.get("luc") == sk["luc"] and not x.get("cau_anh"):
            return str(x.get("bot"))
    return ""


def ghi(thu_muc: Path, sk: dict) -> Path:
    thu_muc.mkdir(parents=True, exist_ok=True)
    p = thu_muc / TEN_SO
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(sk, ensure_ascii=False) + "\n")
    return p


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bai-hoc", type=Path, required=True, help="thư mục bài học của dự án (thu_muc.bai_hoc)")
    ap.add_argument("--bot", required=True)
    ap.add_argument("--viec", required=True)
    ap.add_argument("--luc", help="YYYY-MM-DD HH:MM, hoặc YYYY-MM-DD khi chỉ biết ngày; mặc định bây giờ")
    sub = ap.add_subparsers(dest="loai", required=True)
    c = sub.add_parser("cong")
    c.add_argument("--cong", required=True)
    c.add_argument("--ket-qua", required=True)
    c.add_argument("--nhan")
    c.add_argument("--nhan-tu", default="bot")
    c.add_argument("--cau-anh", default="")
    c.add_argument("--bai-hoc-ma")
    d = sub.add_parser("do")
    d.add_argument("--chi-so", required=True)
    d.add_argument("--gia-tri", type=float, required=True)
    a = ap.parse_args(argv)
    sk = {"luc": a.luc or datetime.now().strftime("%Y-%m-%d %H:%M"), "bot": a.bot, "viec": a.viec, "loai": a.loai}
    if a.loai == "cong":
        sk.update({"cong": a.cong, "ket_qua": a.ket_qua})
        if a.ket_qua not in ("duyet-ngay", "chap-nhan-duoi-nguong") or a.nhan:
            sk.update({"nhan": a.nhan, "nhan_tu": a.nhan_tu})
        if a.cau_anh:
            sk["cau_anh"] = a.cau_anh.strip()
        if a.bai_hoc_ma:
            sk["bai_hoc"] = a.bai_hoc_ma
    else:
        sk.update({"chi_so": a.chi_so, "gia_tri": int(a.gia_tri) if a.gia_tri.is_integer() else a.gia_tri})
    loi = kiem(sk)
    if loi:
        for x in loi:
            print(f"LỖI: {x}")
        return 1
    if ai := da_co(a.bai_hoc, sk):
        print(f"Lần duyệt này {ai} đã ghi, không ghi lại")
        return 0
    print(f"Đã ghi vào {ghi(a.bai_hoc, sk)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
