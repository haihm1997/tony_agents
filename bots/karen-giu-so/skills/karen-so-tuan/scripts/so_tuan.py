#!/usr/bin/env python3
"""Tổng hợp sổ sự kiện của đội bot thành file tuần để anh mang đi rà cùng Tony (luật chung 15).

    python so_tuan.py --bai-hoc <thư mục bài học> [--tuan 2026-W49] [--kit <repo lõi>] [--ra <file.md>]

Đọc `<thư mục bài học>/su-kien.jsonl` (do ghi_su_kien.py ghi). Ghi `<thư mục bài học>/so-tuan/<YYYY>-W<ww>.md`:
  1. Tỉ lệ duyệt ngay của từng bot, so với tuần trước
  2. Số lần anh can thiệp (sửa, bác, chen vào), chia theo nhãn lý do
  3. Chỉ số đo: vòng validate, điểm Giám khảo vòng 1, câu hỏi lại mỗi story
  4. Bài học đã thành luật mà còn lặp (cần --kit để đọc LESSONS.md)
  5. Can thiệp chưa quy về bài học nào: ứng viên bài học mới cho Tony
  6. Số lần Claude Code hỏi quyền anh, theo bot (kit 1.9: hook của kit tự ghi `do hoi-quyen`); lượt look-around
     của Orca đếm riêng (kit 1.10: `hoi-quyen-nen`, Orca tự từ chối, anh không phải bấm)
  7. Treo và tầng phiếu (kit 1.10): số tầng phiếu cho một lệnh của anh, số lần anh phải vào pane, số phút treo;
     so với mục tiêu retro 16/12 (lệnh git tối đa 2 phiếu, vào pane 0, không ca treo quá 20 phút)
Mã thoát: 0 đã ghi; 1 sổ có dòng hỏng (vẫn ghi file, dòng hỏng liệt kê ở cuối).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CAN_THIEP = ("sua-roi-duyet", "bac", "chen-vao")
NHAN = ("sai-nguon", "thieu-buoc", "sai-pham-vi", "sai-giong", "giao-nham", "loi-cong-cu", "khac")
CHI_SO = {"vong-validate": "Vòng validate mỗi PRD", "diem-vong-1": "Điểm Giám khảo vòng 1",
          "hoi-lai": "Câu hỏi lại mỗi story"}


def tuan_cua(luc: str) -> str:
    y, w, _ = datetime.strptime(luc[:10], "%Y-%m-%d").isocalendar()
    return f"{y}-W{w:02d}"


def tuan_truoc(tuan: str) -> str:
    y, w = tuan.split("-W")
    d = date.fromisocalendar(int(y), int(w), 1) - timedelta(days=7)
    y2, w2, _ = d.isocalendar()
    return f"{y2}-W{w2:02d}"


def doc_so(p: Path) -> tuple[list[dict], list[str]]:
    ds, hong = [], []
    if not p.is_file():
        return ds, hong
    for i, d in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not d.strip():
            continue
        try:
            sk = json.loads(d)
            sk["_tuan"] = tuan_cua(sk["luc"])
            ds.append(sk)
        except (ValueError, KeyError):
            hong.append(f"dòng {i}: {d[:80]}")
    return ds, hong


def doc_ma_bai_hoc(kit: Path | None) -> dict[str, tuple[str, str, str]]:
    """Mã BH -> (bot, bài học, đã thành luật ở đâu), đọc cột Mã (cột 5) của mọi bots/*/LESSONS.md
    và bots/*/LESSONS-luu.md (kit 1.4: dòng đã thành luật lâu không lặp được chuyển sang file lưu, vẫn giữ mã)."""
    ma = {}
    if not kit:
        return ma
    for p in sorted(kit.glob("bots/*/LESSONS-luu.md")) + sorted(kit.glob("bots/*/LESSONS.md")):
        for d in p.read_text(encoding="utf-8").splitlines():
            o = [x.strip() for x in d.strip().strip("|").split("|")]
            if len(o) >= 5 and re.match(r"^BH-\d{3,}$", o[4]):
                ma[o[4]] = (p.parent.name, o[2], o[3])
    return ma


def ty_le(n: int, tong: int) -> str:
    return f"{round(100 * n / tong)}%" if tong else "-"


def bang_bot(ds: list[dict], truoc: list[dict]) -> list[str]:
    def dem(x):
        c = defaultdict(Counter)
        for sk in x:
            if sk.get("loai") == "cong":
                c[sk["bot"]][sk["ket_qua"]] += 1
        return c
    nay, cu = dem(ds), dem(truoc)
    dong = ["| Bot | Lần trình | Duyệt ngay | Sửa rồi duyệt | Bác | Chen vào | Tỉ lệ duyệt ngay | Tuần trước |",
            "|---|---|---|---|---|---|---|---|"]
    for bot in sorted(set(nay) | set(cu)):
        c = nay.get(bot, Counter())
        trinh = sum(c[k] for k in ("duyet-ngay", "sua-roi-duyet", "bac"))
        trinh_cu = sum(cu.get(bot, Counter())[k] for k in ("duyet-ngay", "sua-roi-duyet", "bac"))
        dong.append(f"| {bot} | {trinh} | {c['duyet-ngay']} | {c['sua-roi-duyet']} | {c['bac']} | {c['chen-vao']} "
                    f"| {ty_le(c['duyet-ngay'], trinh)} | {ty_le(cu.get(bot, Counter())['duyet-ngay'], trinh_cu)} |")
    return dong


def dau_lenh(lenh: str) -> str:
    """Hai từ đầu của lệnh con đầu tiên không phải phép gán biến, để gom lệnh hay bị hỏi."""
    lenh = re.sub(r"\$\([^()]*\)", "X", str(lenh))
    for doan in re.split(r";|&&|\|\||\|", lenh):
        tu = [t for t in doan.split() if not re.match(r"^[A-Za-z_]\w*=", t)]
        if tu:
            return " ".join(tu[:2])
    return "(trống)"


def bang_hoi_quyen(ds: list[dict], truoc: list[dict]) -> list[str]:
    hoi = [sk for sk in ds if sk.get("loai") == "do" and sk.get("chi_so") == "hoi-quyen"]
    hoi_cu = [sk for sk in truoc if sk.get("loai") == "do" and sk.get("chi_so") == "hoi-quyen"]
    if not hoi and not hoi_cu:
        return ["Không có lần nào (hoặc máy chưa lên kit 1.9)."]
    nay, cu = Counter(sk["bot"] for sk in hoi), Counter(sk["bot"] for sk in hoi_cu)
    dong = ["| Bot | Số lần hỏi | Tuần trước | Lệnh hay bị hỏi |", "|---|---|---|---|"]
    for bot in sorted(set(nay) | set(cu), key=lambda b: -nay[b]):
        hay = Counter(dau_lenh(sk.get("lenh", "")) for sk in hoi if sk["bot"] == bot).most_common(3)
        dong.append(f"| {bot} | {nay[bot]} | {cu[bot]} | "
                    + ", ".join(f"`{l.replace('|', '/')}` {n}" for l, n in hay) + " |")
    return dong


MUC_TIEU_TREO = {"so-tang": ("Số tầng phiếu cho một lệnh của anh", 2), "cho-anh-vao-pane": ("Lần anh phải vào pane", 0),
                 "treo-phut": ("Phút treo mỗi ca", 20)}


def bang_treo(ds: list[dict], truoc: list[dict]) -> list[str]:
    dong = ["| Chỉ số | Số ca | Tổng | Lớn nhất | Vượt mục tiêu | Tuần trước (số ca) |", "|---|---|---|---|---|---|"]
    co = False
    for k, (ten, muc) in MUC_TIEU_TREO.items():
        x = [sk["gia_tri"] for sk in ds if sk.get("loai") == "do" and sk.get("chi_so") == k]
        y = [sk for sk in truoc if sk.get("loai") == "do" and sk.get("chi_so") == k]
        co = co or bool(x or y)
        vuot = sum(1 for v in x if v > muc) if k != "cho-anh-vao-pane" else len(x)
        dong.append(f"| {ten} | {len(x)} | {sum(x) if x else 0:g} | {max(x) if x else 0:g} | {vuot} | {len(y)} |")
    return dong if co else ["Chưa có số đo (máy chưa lên kit 1.10, hoặc tuần không có ca nào)."]


def tao(bai_hoc: Path, tuan: str | None = None, kit: Path | None = None) -> tuple[str, list[str], str]:
    tat_ca, hong = doc_so(bai_hoc / "su-kien.jsonl")
    tuan = tuan or (max(sk["_tuan"] for sk in tat_ca) if tat_ca else tuan_cua(date.today().isoformat()))
    ds = [sk for sk in tat_ca if sk["_tuan"] == tuan]
    truoc = [sk for sk in tat_ca if sk["_tuan"] == tuan_truoc(tuan)]
    ma = doc_ma_bai_hoc(kit)
    cong = [sk for sk in ds if sk.get("loai") == "cong"]
    ct = [sk for sk in cong if sk.get("ket_qua") in CAN_THIEP]
    trinh = [sk for sk in cong if sk.get("ket_qua") != "chen-vao"]
    ngay = [sk for sk in cong if sk.get("ket_qua") == "duyet-ngay"]
    ct_cu = [sk for sk in truoc if sk.get("loai") == "cong" and sk.get("ket_qua") in CAN_THIEP]

    r = [f"# Sổ tuần đội bot {tuan}", "",
         f"Tạo lúc {datetime.now():%Y-%m-%d %H:%M} từ `su-kien.jsonl`. File này ở ngoài repo lõi; "
         "trước khi gửi ra ngoài máy, soát lại cột Câu của anh không còn tên người, mã Jira thật.", "",
         "## Tóm tắt", "",
         f"- Bot trình anh {len(trinh)} lần, anh duyệt ngay {len(ngay)} ({ty_le(len(ngay), len(trinh))}).",
         f"- Anh can thiệp {len(ct)} lần (tuần trước {len(ct_cu)}).", ""]
    r += ["## 1. Theo bot", ""] + bang_bot(ds, truoc) + [""]

    r += ["## 2. Can thiệp theo nhãn", ""]
    if ct:
        nb = defaultdict(Counter)
        for sk in ct:
            nb[sk.get("nhan") or "khac"][sk["bot"]] += 1
        r += ["| Nhãn | Số lần | Bot |", "|---|---|---|"]
        for n in sorted(nb, key=lambda k: -sum(nb[k].values())):
            r.append(f"| {n} | {sum(nb[n].values())} | "
                     + ", ".join(f"{b} {k}" for b, k in nb[n].most_common()) + " |")
    else:
        r.append("Không có.")
    r.append("")

    r += ["## 3. Chỉ số đo", "", "| Chỉ số | Số lần đo | Trung bình | Tuần trước |", "|---|---|---|---|"]
    for k, ten in CHI_SO.items():
        x = [sk["gia_tri"] for sk in ds if sk.get("loai") == "do" and sk.get("chi_so") == k]
        y = [sk["gia_tri"] for sk in truoc if sk.get("loai") == "do" and sk.get("chi_so") == k]
        tb = lambda v: f"{sum(v) / len(v):.1f}" if v else "-"
        r.append(f"| {ten} | {len(x)} | {tb(x)} | {tb(y)} |")
    r.append("")

    r += ["## 4. Bài học đã thành luật mà còn lặp", ""]
    lap = Counter(sk["bai_hoc"] for sk in ct if sk.get("bai_hoc") and ma.get(sk["bai_hoc"], ("", "", ""))[2])
    if lap:
        r += ["| Mã | Bot | Bài học | Đã thành luật ở đâu | Lặp tuần này |", "|---|---|---|---|---|"]
        for m, n in lap.most_common():
            b, bh, o = ma[m]
            r.append(f"| {m} | {b} | {bh} | {o} | {n} |")
    elif not kit:
        r.append("Chưa đối chiếu (chạy kèm `--kit <repo lõi>`).")
    else:
        r.append("Không có.")
    r.append("")

    r += ["## 5. Can thiệp chưa quy về bài học", "",
          "Ứng viên bài học mới: Tony đọc mục này bằng `gom_bai_hoc.py --so-tuan`.", ""]
    chua = [sk for sk in ct if not sk.get("bai_hoc") or sk["bai_hoc"] not in ma]
    if chua:
        r += ["| Bot | Ngày | Cổng | Kết quả | Nhãn | Câu của anh |", "|---|---|---|---|---|---|"]
        for sk in chua:
            cau = str(sk.get("cau_anh", "")).replace("|", "/")
            r.append(f"| {sk['bot']} | {sk['luc'][:10]} | {sk.get('cong', '')} | {sk['ket_qua']} "
                     f"| {sk.get('nhan', '')} | {cau} |")
    else:
        r.append("Không có.")
    r += ["", "## 6. Hỏi quyền anh", "",
          "Mỗi lần Claude Code hỏi \"Allow?\" là một lần automation dừng chờ anh. Tăng thì Tony xem lệnh hay bị hỏi.", ""]
    r += bang_hoi_quyen(ds, truoc)
    nen = [sk for sk in ds if sk.get("loai") == "do" and sk.get("chi_so") == "hoi-quyen-nen"]
    if nen:
        r += ["", f"Lượt look-around của Orca (anh không phải bấm, Orca tự từ chối): {len(nen)} lần, "
                  + ", ".join(f"{b} {n}" for b, n in Counter(sk["bot"] for sk in nen).most_common()) + "."]
    r += ["", "## 7. Treo và tầng phiếu", "",
          "Mục tiêu (retro 16/12/2026): lệnh của anh tối đa 2 phiếu, anh vào pane 0 lần, không ca treo quá 20 phút.", ""]
    r += bang_treo(ds, truoc)
    r += ["", "## Ghi chú của anh", "", "(anh ghi nhận xét trước khi gửi rà)", ""]
    if hong:
        r += ["## Dòng sổ hỏng", ""] + [f"- {h}" for h in hong] + [""]
    return "\n".join(r), hong, tuan


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bai-hoc", type=Path, required=True)
    ap.add_argument("--tuan", help="YYYY-Www, mặc định tuần mới nhất trong sổ")
    ap.add_argument("--kit", type=Path)
    ap.add_argument("--ra", type=Path)
    a = ap.parse_args(argv)
    noi, hong, tuan = tao(a.bai_hoc, a.tuan, a.kit)
    ra = a.ra or a.bai_hoc / "so-tuan" / f"{tuan}.md"
    ra.parent.mkdir(parents=True, exist_ok=True)
    ra.write_text(noi, encoding="utf-8")
    print(f"Đã ghi {ra}")
    for h in hong:
        print(f"LỖI: sổ có dòng hỏng, {h}")
    return 1 if hong else 0


if __name__ == "__main__":
    sys.exit(main())
