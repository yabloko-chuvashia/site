# -*- coding: utf-8 -*-
"""Полная проверка сайта + скриншот секции «Бюро»."""
import json
import os
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = r"D:\IdeaProjects\yabloko-chuvashia-site"
PORT = 8813

PAGES = [
    "index.html", "pers.html", "persons.html", "petishion1.html",
    "petitions.html", "programs.html", "program-2026.html",
]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = ThreadingHTTPServer(("127.0.0.1", PORT), partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.4)

from playwright.sync_api import sync_playwright

CHECK = """
() => {
  const bad = [];
  const de = document.documentElement;
  // битые картинки
  document.querySelectorAll('img').forEach(im => {
    if (im.complete && im.naturalWidth === 0) bad.push('img:' + im.getAttribute('src'));
  });
  // невидимый текст: цвет совпадает с фактическим фоном
  function bgOf(el) {
    let n = el;
    while (n && n.nodeType === 1) {
      const b = getComputedStyle(n).backgroundColor;
      if (b && b !== 'rgba(0, 0, 0, 0)' && b !== 'transparent') return b;
      n = n.parentElement;
    }
    return getComputedStyle(document.body).backgroundColor;
  }
  document.querySelectorAll('h1,h2,h3,p,a,span,li').forEach(el => {
    if (!el.textContent.trim()) return;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    const c = getComputedStyle(el).color;
    const b = bgOf(el);
    if (c === b) bad.push('invisible:' + el.tagName + ':' + el.textContent.trim().slice(0, 24));
  });
  // просвет под футером
  const f = document.querySelector('footer');
  const gap = f ? Math.round(de.clientHeight - f.getBoundingClientRect().bottom) : null;
  return {
    overflowX: de.scrollWidth - de.clientWidth,
    badImgs: bad.filter(x => x.startsWith('img:')),
    invisible: bad.filter(x => x.startsWith('invisible:')),
    footerGap: gap,
    font: document.fonts.check('16px Yabloko'),
    links: [...document.querySelectorAll('a[href]')]
      .map(a => a.getAttribute('href'))
      .filter(h => h && !h.startsWith('#') && !h.startsWith('http') && !h.startsWith('mailto'))
  };
}
"""

report = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for vw, vh in [(1440, 900), (768, 1024), (375, 812)]:
        for page in PAGES:
            pg = b.new_page(viewport={"width": vw, "height": vh})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
            resp = pg.goto("http://127.0.0.1:%d/%s" % (PORT, page), wait_until="networkidle")
            # прокрутить весь документ, чтобы lazy-load отработал
            pg.evaluate("""async () => {
              const h = document.body.scrollHeight;
              for (let y = 0; y < h; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
              window.scrollTo(0, 0);
            }""")
            pg.wait_for_timeout(500)
            r = pg.evaluate(CHECK)
            r["status"] = resp.status if resp else None
            r["errors"] = errs
            report["%s@%dx%d" % (page, vw, vh)] = r
            pg.close()

    # скриншот секции Бюро
    pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    pg.goto("http://127.0.0.1:%d/persons.html" % PORT, wait_until="networkidle")
    pg.wait_for_timeout(400)
    sec = pg.query_selector(".byuro-list")
    sec.scroll_into_view_if_needed()
    pg.wait_for_timeout(800)
    pg.screenshot(path=os.path.join(ROOT, "_byuro_shot.png"))
    pg.close()
    b.close()

srv.shutdown()

# разбор
problems = 0
for k, v in report.items():
    msgs = []
    if v["status"] != 200:
        msgs.append("status=%s" % v["status"])
    if v["overflowX"] != 0:
        msgs.append("overflowX=%d" % v["overflowX"])
    if v["badImgs"]:
        msgs.append("битые: %s" % v["badImgs"])
    if v["invisible"]:
        msgs.append("невидимый текст: %s" % v["invisible"])
    if v["footerGap"] not in (0, 1):
        msgs.append("просвет футера=%s" % v["footerGap"])
    if not v["font"]:
        msgs.append("шрифт не загружен")
    if v["errors"]:
        msgs.append("js: %s" % v["errors"])
    if msgs:
        problems += 1
        print("ПРОБЛЕМА %-34s %s" % (k, "; ".join(msgs)))

print("проверено комбинаций:", len(report), "| с проблемами:", problems)

# битые внутренние ссылки
missing = set()
for v in report.values():
    for h in v["links"]:
        base = h.split("?")[0].split("#")[0]
        if not base:
            continue
        if not os.path.exists(os.path.join(ROOT, base.replace("/", os.sep))):
            missing.add(base)
print("битые внутренние ссылки:", sorted(missing) if missing else "нет")
print("скриншот:", os.path.join(ROOT, "_byuro_shot.png"), os.path.getsize(os.path.join(ROOT, "_byuro_shot.png")), "байт")
