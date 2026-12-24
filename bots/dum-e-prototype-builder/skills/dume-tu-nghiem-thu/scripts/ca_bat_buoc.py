# kiem: tang=smoke; nhan=bat-buoc; co=1366,1440
"""Bộ ca bắt buộc cho mọi nguyên mẫu (kit 1.16). Chép vào thư mục kiểm của việc, sửa đúng khối CẦN SỬA, giữ dòng nhãn.

Vì sao: bộ kiểm báo đạt hết mà anh mở ra vẫn thấy lỗi, vì ca chỉ bấm dòng đầu của danh sách, luôn mở trên dữ liệu
trắng, và không ai đo chỗ lệch hàng (retro 24/12/2026). Năm ca:
  1. Bấm từng dòng của từng danh sách ở mọi màn: không lỗi JS, không hiện undefined, NaN, null, [object Object].
  2. Mở bản mới trên dữ liệu do bản cũ lưu (KIEM_FILE_CU) trong cùng trình duyệt.
  3. Canh hàng: tiêu đề cột và ô cùng mép; trang không tràn ngang.
  4. Đường kẻ: các dòng cùng bảng có cùng đường kẻ dưới (trừ dòng cuối).
  5. Tương phản chữ và nền đạt 4,5:1 (chữ lớn 3:1).

Chạy qua kit/kiem_chay.py, lệnh đó đặt KIEM_FILE, KIEM_FILE_CU. In "LỆCH ..." cho từng chỗ hỏng.
"""

import os
import sys
from pathlib import Path

# ------------------------------------------------------------ CẦN SỬA theo nguyên mẫu
# (tên màn, các bộ chọn bấm lần lượt từ lúc mở trang để tới màn đó); đủ mọi màn trong Phạm vi và Bản đồ ảnh hưởng
MAN = [("màn đầu", [])]
# dòng bấm được trong danh sách; thêm bộ chọn nếu nguyên mẫu dùng thẻ thay cho bảng
DONG = "table tbody tr, [role=row][tabindex], [data-row], .list-item"
# ------------------------------------------------------------ hết phần cần sửa

TOI_DA_DONG = 40

JS_CHU_HONG = r"""() => {
  const m = document.body.innerText.match(/\bundefined\b|\bNaN\b|\[object Object\]|(?:^|[\s:])null(?:$|[\s.,])/);
  return m ? m[0].trim() : "";
}"""

JS_DEM = r"""(chon) => [...document.querySelectorAll(chon)].filter(e => e.getClientRects().length).length"""

JS_BAM = r"""([chon, i]) => {
  const e = [...document.querySelectorAll(chon)].filter(x => x.getClientRects().length)[i];
  if (!e) return "";
  const nut = e.querySelector("a, button, [onclick]") || e;
  nut.scrollIntoView({block: "center"});
  nut.click();
  return e.innerText.trim().slice(0, 40).replace(/\s+/g, " ") || "dòng trống";
}"""

JS_CANH = r"""() => {
  const loi = [];
  const de = document.documentElement;
  if (de.scrollWidth > de.clientWidth + 1) loi.push(`trang tràn ngang ${de.scrollWidth - de.clientWidth}px`);
  const mep = (o) => {                       // mép chữ theo hướng canh của ô
    const s = getComputedStyle(o), r = document.createRange();
    r.selectNodeContents(o);
    const b = r.getBoundingClientRect();
    if (!b.width) return null;
    const h = {start: "left", end: "right", "-webkit-center": "center"}[s.textAlign] || s.textAlign;
    return [h, h === "right" ? b.right : h === "center" ? (b.left + b.right) / 2 : b.left];
  };
  document.querySelectorAll("table").forEach((t, k) => {
    if (!t.getClientRects().length) return;
    const dau = t.tHead && t.tHead.rows[0], dong = t.tBodies[0] ? [...t.tBodies[0].rows] : [];
    const hang = dong.find(d => dau && d.cells.length === dau.cells.length && ![...d.cells].some(c => c.colSpan > 1));
    if (dau && hang) [...dau.cells].forEach((o, i) => {
      const a = mep(o), b = mep(hang.cells[i]);
      if (a && b && (a[0] !== b[0] || Math.abs(a[1] - b[1]) > 3))
        loi.push(`bảng ${k + 1} cột "${o.innerText.trim().slice(0, 24)}" lệch với ô bên dưới (${a[0]}, ${b[0]}, ${Math.round(b[1] - a[1])}px)`);
    });
    const ke = d => { const o = d.cells[0] && getComputedStyle(d.cells[0]), s = getComputedStyle(d);
      return [s, o].filter(Boolean).map(x => x.borderBottomStyle === "none" ? "0" : x.borderBottomWidth + x.borderBottomColor).join("|"); };
    const mau = new Set(dong.filter(d => d.getClientRects().length).slice(0, -1).map(ke));
    if (mau.size > 1) loi.push(`bảng ${k + 1} có ${mau.size} kiểu đường kẻ dòng khác nhau`);
  });
  return loi;
}"""

JS_TUONG_PHAN = r"""() => {
  const doc = c => { const m = c.match(/^rgba?\(([^)]+)\)$/); if (!m) return null;
    const v = m[1].split(/[\s,/]+/).filter(Boolean).map(Number); return v.length < 4 ? [...v, 1] : v; };
  const tron = (t, n) => [0, 1, 2].map(i => t[i] * t[3] + n[i] * (1 - t[3])).concat(1);
  const sang = c => { const [r, g, b] = c.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; });
    return .2126 * r + .7152 * g + .0722 * b; };
  const nen = e => { const lop = [];
    for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x);
      if (s.backgroundImage !== "none") return null;               // nền ảnh, chuyển màu: soát bằng mắt
      const c = doc(s.backgroundColor); if (!c) return null;
      if (c[3] > 0) { lop.push(c); if (c[3] === 1) break; } }
    return lop.reverse().reduce((n, c) => tron(c, n), [255, 255, 255, 1]); };
  const loi = new Map();
  const di = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (di.nextNode()) {
    const chu = di.currentNode.textContent.trim(), e = di.currentNode.parentElement;
    if (!chu || !e || /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE)$/.test(e.tagName) || !e.getClientRects().length) continue;
    const s = getComputedStyle(e);
    if (s.visibility === "hidden" || +s.opacity < 1 || e.closest("[disabled],[aria-disabled=true]")) continue;
    const n = nen(e), c = doc(s.color); if (!n || !c) continue;
    const [a, b] = [sang(tron(c, n)), sang(n)].sort((x, y) => y - x), ti = (a + .05) / (b + .05);
    const co = parseFloat(s.fontSize), lon = co >= 24 || (co >= 18.66 && +s.fontWeight >= 700);
    if (ti < (lon ? 3 : 4.5)) { const k = s.color + n; if (!loi.has(k)) loi.set(k, `"${chu.slice(0, 30)}" tương phản ${ti.toFixed(1)}:1`); }
  }
  return [...loi.values()];
}"""


def main() -> int:
    from playwright.sync_api import sync_playwright

    rong = int(sys.argv[1]) if len(sys.argv) > 1 else 1440
    moi, cu = Path(os.environ["KIEM_FILE"]).as_uri(), os.environ.get("KIEM_FILE_CU")
    lech, so = [], 0

    with sync_playwright() as pw:
        trinh = pw.chromium.launch()

        def mo(ngu_canh, url, duong):
            trang = ngu_canh.new_page()
            loi_js = []
            trang.on("pageerror", lambda e: loi_js.append(str(e).splitlines()[0][:120]))
            trang.goto(url, wait_until="load")
            for chon in duong:
                trang.click(chon, timeout=5000)
            trang.wait_for_timeout(150)
            return trang, loi_js

        def xet(trang, loi_js, o_dau):
            trang.wait_for_timeout(80)
            chu = trang.evaluate(JS_CHU_HONG)
            lech.extend(f"{o_dau}: lỗi JS {x}" for x in loi_js)
            if chu:
                lech.append(f"{o_dau}: màn hiện chữ '{chu}'")

        for ten, duong in MAN:
            nc = trinh.new_context(viewport={"width": rong, "height": 900})
            try:
                trang, loi_js = mo(nc, moi, duong)
            except Exception as e:  # noqa: BLE001 — không tới được màn cũng là lỗi cần báo
                lech.append(f"{ten}: không tới được màn ({str(e).splitlines()[0][:100]})")
                nc.close()
                continue
            so += 1
            xet(trang, loi_js, ten)
            lech.extend(f"{ten}: {x}" for x in trang.evaluate(JS_CANH) + trang.evaluate(JS_TUONG_PHAN))
            n = trang.evaluate(JS_DEM, DONG)
            if n > TOI_DA_DONG:
                print(f"LƯU Ý {ten}: {n} dòng, chỉ bấm {TOI_DA_DONG} dòng đầu")
            nc.close()
            for i in range(min(n, TOI_DA_DONG)):
                nc = trinh.new_context(viewport={"width": rong, "height": 900})   # mỗi dòng một trang sạch
                trang, loi_js = mo(nc, moi, duong)
                chu = trang.evaluate(JS_BAM, [DONG, i])
                so += 1
                xet(trang, loi_js, f"{ten}, bấm dòng {i + 1} ({chu})")
                nc.close()

        if cu:
            nc = trinh.new_context(viewport={"width": rong, "height": 900})
            for _, duong in MAN:                                                  # bản cũ tự lưu dữ liệu của nó
                try:
                    mo(nc, Path(cu).as_uri(), duong)[0].close()
                except Exception:  # noqa: BLE001 — màn mới có thể chưa có ở bản cũ
                    pass
            for ten, duong in MAN:
                so += 1
                try:
                    trang, loi_js = mo(nc, moi, duong)
                    xet(trang, loi_js, f"{ten} trên dữ liệu bản cũ")
                except Exception as e:  # noqa: BLE001
                    lech.append(f"{ten} trên dữ liệu bản cũ: không tới được màn ({str(e).splitlines()[0][:100]})")
            nc.close()
        else:
            print("LƯU Ý: chưa truyền --file-cu nên chưa kiểm nâng cấp dữ liệu từ bản cũ")
        trinh.close()

    for x in dict.fromkeys(lech):
        print(f"LỆCH {x}")
    print(f"{so} lượt mở, {len(set(lech))} chỗ lệch")
    return 1 if lech else 0


if __name__ == "__main__":
    sys.exit(main())
