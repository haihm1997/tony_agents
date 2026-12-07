#!/usr/bin/env python3
"""Kiểm một lô ghi sổ của Karen và in bản xem trước cho anh duyệt.

    python kiem_lo_ghi.py <lô.yaml> [--ho-so <hồ sơ.yaml>] [--cau-truc <cau-truc-so.yaml>] [--ra <xem-truoc.md>]
    python kiem_lo_ghi.py <lô.yaml> ... --ghi-cuc-bo <thư mục so/> --anh-da-duyet
        (chỉ khi notion.dung = false: ghi lô đã duyệt vào sổ cục bộ dạng bảng markdown)

Kiểm: đúng sổ, không thêm cột, đủ trường bắt buộc, giá trị chọn hợp lệ, ngày đúng dạng,
quyết định thay thế có dòng "Đã thay thế" đi kèm, câu hỏi "Đã trả lời" có câu trả lời,
không có dữ liệu nhạy cảm, không có rác (bản nháp, phiếu, đường dẫn máy).
Thoát mã 1 nếu có LỖI. Không gọi Notion.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CAU_TRUC_MAC_DINH = Path(__file__).resolve().parent.parent / "cau-truc-so.yaml"
NGAY = re.compile(r"^\d{4}-\d{2}-\d{2}(?:\s*(?:→|->|–)\s*\d{4}-\d{2}-\d{2})?$")
NHAY_CAM = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "địa chỉ email"),
    (re.compile(r"(?<!\d)(?:\+84|0)\d{9,10}(?!\d)"), "số điện thoại"),
    (re.compile(r"(?<!\d)\d{12}(?!\d)"), "dãy 12 số (có thể là số căn cước)"),
    (re.compile(r"(?<!\d)(?:\d[ -]?){16}(?!\d)"), "dãy 16 số (có thể là số thẻ)"),
    (re.compile(r"(?:mật\s*khẩu|password|token|api[_ -]?key|secret)\s*[:=]", re.I), "khoá hoặc mật khẩu"),
]
RAC = [
    (re.compile(r"_ban-giao|NHAT-KY|TRANG-THAI\.md|phiếu\s+\d{2}\b", re.I), "nhắc phiếu hoặc nhật ký bàn giao"),
    (re.compile(r"_NHAP\b|bản\s+nháp", re.I), "nhắc bản nháp"),
    (re.compile(r"(?:^|[\s(])(?:[A-Za-z]:\\|/Users/|/home/|~/)"), "đường dẫn máy"),
]


def doc_yaml(p: Path) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError:
        sys.exit("Thiếu pyyaml: chạy 'python -m pip install pyyaml' rồi thử lại.")
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def tieu_de(so: dict) -> str:
    return next(c for c, d in so["cot"].items() if d.get("kieu") == "tieu_de")


def kiem(lo: dict, cau_truc: dict, chu_de: list[str]) -> tuple[list[str], list[str]]:
    loi: list[str] = []
    canh_bao: list[str] = []
    ds = lo.get("dong") or []
    if not ds:
        loi.append("lô không có dòng nào")
    if not str(lo.get("nguon_lo", "")).strip():
        canh_bao.append("thiếu nguon_lo: lô từ phiếu nào, anh chốt ở đâu")

    da_thay: set[tuple[str, str]] = set()
    for d in ds:
        tt = d.get("truong") or {}
        if d.get("thao_tac") == "sua" and tt.get("Trạng thái") == "Đã thay thế":
            da_thay.add((d.get("so"), str(d.get("khoa", "")).strip()))

    gap: set[tuple[str, str]] = set()
    for i, d in enumerate(ds, 1):
        ten_so, thao_tac = d.get("so"), d.get("thao_tac", "them")
        nhan = f"dòng {i}"
        if ten_so not in cau_truc:
            loi.append(f"{nhan}: sổ '{ten_so}' không có (có: {', '.join(cau_truc)})")
            continue
        so = cau_truc[ten_so]
        cot = so["cot"]
        td = tieu_de(so)
        tt = d.get("truong") or {}
        nhan = f"dòng {i} ({so['ten']}: {str(tt.get(td) or d.get('khoa') or '').strip()[:50]})"

        if thao_tac not in ("them", "sua"):
            loi.append(f"{nhan}: thao_tac phải là them hoặc sua")
            continue
        thua = [k for k in tt if k not in cot]
        if thua:
            loi.append(f"{nhan}: cột không có trong sổ ({', '.join(thua)}); không tự thêm cột")
        if thao_tac == "sua" and not str(d.get("khoa", "")).strip():
            loi.append(f"{nhan}: sửa dòng phải có 'khoa' (tiêu đề dòng hiện có hoặc id trang)")
        if thao_tac == "them":
            thieu = [c for c, dn in cot.items() if dn.get("bat_buoc") and not str(tt.get(c, "")).strip()]
            if thieu:
                loi.append(f"{nhan}: thiếu {', '.join(thieu)}")
            khoa_moi = (ten_so, str(tt.get(td, "")).strip())
            if khoa_moi in gap:
                loi.append(f"{nhan}: trùng dòng khác trong lô")
            gap.add(khoa_moi)
        for c, v in tt.items():
            dn = cot.get(c)
            if not dn or v in (None, ""):
                continue
            if dn.get("kieu") == "chon" and dn.get("gia_tri") and v not in dn["gia_tri"]:
                loi.append(f"{nhan}: {c} = '{v}' không hợp lệ (chọn: {' / '.join(dn['gia_tri'])})")
            if dn.get("kieu") == "chon" and c == "Chủ đề" and chu_de and v not in chu_de:
                canh_bao.append(f"{nhan}: Chủ đề '{v}' chưa có trong sổ; anh thêm giá trị này trên Notion trước")
            if dn.get("kieu") == "ngay" and not NGAY.match(str(v)):
                loi.append(f"{nhan}: {c} = '{v}' phải là YYYY-MM-DD")
            if dn.get("kieu") == "co_khong" and not isinstance(v, bool):
                loi.append(f"{nhan}: {c} phải là true hoặc false")

        if ten_so == "quyet_dinh" and thao_tac == "them" and str(d.get("thay_the", "")).strip():
            if (ten_so, str(d["thay_the"]).strip()) not in da_thay:
                loi.append(f"{nhan}: thay cho '{d['thay_the']}' nhưng lô chưa có dòng sửa dòng đó thành 'Đã thay thế'")
            if str(d["thay_the"]).strip() not in str(tt.get("Lý do", "")):
                canh_bao.append(f"{nhan}: cột Lý do nên ghi là thay cho quyết định nào")
        if ten_so == "cau_hoi_mo" and tt.get("Trạng thái") == "Đã trả lời":
            if not str(tt.get("Trả lời", "")).strip():
                loi.append(f"{nhan}: 'Đã trả lời' mà cột Trả lời trống")
            if thao_tac == "sua" and not str(tt.get("Nguồn", "") or d.get("ly_do_de_xuat", "")).strip():
                canh_bao.append(f"{nhan}: đổi sang 'Đã trả lời' nên kèm nguồn câu trả lời")
        if ten_so == "quyet_dinh" and thao_tac == "them" and tt.get("Trạng thái") == "Đã chốt" \
                and "·" not in str(tt.get("Người chốt", "")):
            # retro 07/12/2026: Người chốt ghi hai phần, ai chốt · xuất xứ (lô câu hỏi, lời anh ngày, bot quyết)
            canh_bao.append(f"{nhan}: 'Đã chốt' nên ghi Người chốt dạng 'PO · lô <viec>-Q<n> câu k' (ai chốt · xuất xứ)")
        if ten_so == "action" and tt.get("Trạng thái") == "Chờ người khác" and not str(tt.get("Ghi chú", "")).strip():
            canh_bao.append(f"{nhan}: 'Chờ người khác' nên ghi chờ ai ở cột Ghi chú")

        noi = " ".join(str(v) for v in tt.values() if v is not None)
        for mau, ten in NHAY_CAM:
            if mau.search(noi):
                loi.append(f"{nhan}: có {ten}; không ghi lên sổ")
        for mau, ten in RAC:
            if mau.search(noi):
                canh_bao.append(f"{nhan}: {ten}; Notion chỉ giữ dữ liệu sạch, thay bằng link hoặc bỏ")
    return loi, canh_bao


def o(v) -> str:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "Có" if v else "Không"
    return str(v).replace("|", "\\|").replace("\n", " ")


def xem_truoc(lo: dict, cau_truc: dict, loi: list[str], canh_bao: list[str]) -> str:
    ds = lo.get("dong") or []
    ra = [f"# Lô ghi sổ {lo.get('lo', '')}", "",
          f"Nguồn: {lo.get('nguon_lo', '[CHƯA CÓ]')} · {len(ds)} dòng · {len(loi)} lỗi · {len(canh_bao)} cảnh báo", ""]
    for ten_so, so in cau_truc.items():
        cua_so = [d for d in ds if d.get("so") == ten_so]
        if not cua_so:
            continue
        cot = list(so["cot"])
        ra += [f"## {so['ten']}", "", "| Thao tác | " + " | ".join(cot) + " | Vì sao đề xuất |",
               "|---|" + "---|" * (len(cot) + 1)]
        for d in cua_so:
            tt = d.get("truong") or {}
            tac = "Thêm" if d.get("thao_tac", "them") == "them" else f"Sửa «{o(d.get('khoa'))}»"
            ra.append(f"| {tac} | " + " | ".join(o(tt.get(c)) for c in cot) + f" | {o(d.get('ly_do_de_xuat'))} |")
        ra.append("")
    if loi:
        ra += ["## Lỗi (phải sửa trước khi trình anh)", ""] + [f"- {x}" for x in loi] + [""]
    if canh_bao:
        ra += ["## Cảnh báo", ""] + [f"- {x}" for x in canh_bao] + [""]
    return "\n".join(ra)


def ghi_cuc_bo(lo: dict, cau_truc: dict, thu_muc: Path) -> list[str]:
    """Ghi lô đã duyệt vào sổ cục bộ: mỗi sổ một file bảng markdown, sửa dòng theo cột tiêu đề."""
    da_ghi = []
    thu_muc.mkdir(parents=True, exist_ok=True)
    for ten_so, so in cau_truc.items():
        cua_so = [d for d in lo.get("dong") or [] if d.get("so") == ten_so]
        if not cua_so:
            continue
        cot, td = list(so["cot"]), tieu_de(so)
        f = thu_muc / f"{ten_so.replace('_', '-')}.md"
        dong: list[dict] = []
        if f.exists():
            for line in f.read_text(encoding="utf-8").splitlines()[4:]:
                if line.startswith("|"):
                    gt = [x.strip().replace("\\|", "|") for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
                    dong.append(dict(zip(cot, gt)))
        for d in cua_so:
            tt = {k: o(v) for k, v in (d.get("truong") or {}).items()}
            if d.get("thao_tac", "them") == "sua":
                muc = next((r for r in dong if r.get(td) == str(d.get("khoa", "")).strip()), None)
                if muc is None:
                    raise SystemExit(f"Không thấy dòng «{d.get('khoa')}» trong {f}; không ghi gì.")
                muc.update(tt)
            else:
                dong.append({c: tt.get(c, "") for c in cot})
        ra = [f"# {so['ten']}", "", "| " + " | ".join(cot) + " |", "|" + "---|" * len(cot)]
        ra += ["| " + " | ".join(o(r.get(c, "")) for c in cot) + " |" for r in dong]
        f.write_text("\n".join(ra) + "\n", encoding="utf-8")
        da_ghi.append(str(f))
    return da_ghi


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("lo", type=Path)
    p.add_argument("--ho-so", type=Path)
    p.add_argument("--cau-truc", type=Path)
    p.add_argument("--ra", type=Path)
    p.add_argument("--ghi-cuc-bo", type=Path)
    p.add_argument("--anh-da-duyet", action="store_true")
    a = p.parse_args(argv)

    hs = doc_yaml(a.ho_so) if a.ho_so else {}
    so_sach = hs.get("so_sach") or {}
    duong_cau_truc = a.cau_truc or (Path(so_sach["cau_truc"]) if so_sach.get("cau_truc") else CAU_TRUC_MAC_DINH)
    cau_truc = doc_yaml(duong_cau_truc)
    lo = doc_yaml(a.lo)
    loi, canh_bao = kiem(lo, cau_truc, list(so_sach.get("chu_de") or []))
    bx = xem_truoc(lo, cau_truc, loi, canh_bao)
    if a.ra:
        a.ra.write_text(bx, encoding="utf-8")
        print(f"Đã ghi bản xem trước {a.ra}")
    else:
        print(bx)

    if a.ghi_cuc_bo:
        if loi:
            print("Lô còn lỗi: không ghi.")
            return 1
        if not a.anh_da_duyet:
            print("Chưa có --anh-da-duyet: không ghi. Chỉ ghi sau khi anh duyệt bản xem trước.")
            return 1
        if (hs.get("notion") or {}).get("dung"):
            print("Hồ sơ bật Notion: sổ nằm trên Notion, không ghi sổ cục bộ.")
            return 1
        for f in ghi_cuc_bo(lo, cau_truc, a.ghi_cuc_bo):
            print(f"Đã ghi {f}")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
