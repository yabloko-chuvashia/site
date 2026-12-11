# -*- coding: utf-8 -*-
"""Проверка ряда карточек Бюро в Chromium на десктопе и мобильном."""
import http.server
import json
import socketserver
import threading
import functools

from playwright.sync_api import sync_playwright

ROOT = r"D:\IdeaProjects\yabloko-chuvashia-site"
PORT = 8931

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
Handler.log_message = lambda *a, **k: None


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


srv = Server(("127.0.0.1", PORT), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()

VIEWPORTS = [("desktop", 1440, 900), ("laptop", 1024, 768), ("tablet", 768, 1024), ("mobile", 375, 812)]

JS = r"""
() => {
  const list = document.querySelector('.byuro-list');
  const items = [...document.querySelectorAll('.byuro-item')];
  const r = (el) => { const b = el.getBoundingClientRect(); return {x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height)}; };
  const imgs = items.map(a => a.querySelector('img'));
  return {
    count: items.length,
    list: r(list),
    listScrollW: list.scrollWidth,
    listClientW: list.clientWidth,
    docScrollW: document.documentElement.scrollWidth,
    docClientW: document.documentElement.clientWidth,
    rowsY: [...new Set(items.map(a => Math.round(a.getBoundingClientRect().y)))],
    items: items.map((a, i) => ({
      rect: r(a),
      href: a.getAttribute('href'),
      nat: imgs[i].naturalWidth + 'x' + imgs[i].naturalHeight,
      loaded: imgs[i].complete && imgs[i].naturalWidth > 0,
      cap: (a.querySelector('.byuro-item__ttl') || {}).textContent,
      num: (a.querySelector('.byuro-item__num') || {}).textContent,
      capFont: getComputedStyle(a.querySelector('.byuro-item__cap')).fontSize,
    })),
    has07: !!document.querySelector('[href*="07-sostav"]'),
    ppRows: document.querySelectorAll('.ppl-grid .ppl-row').length,
    title: (document.querySelector('.org-title') || {}).textContent,
    footerGap: Math.round(document.documentElement.scrollHeight - window.innerHeight),
    font: getComputedStyle(document.body).fontFamily,
  };
}
"""

out = {}
with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, w, h in VIEWPORTS:
        page = browser.new_page(viewport={"width": w, "height": h})
        errs = []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append(str(e)))
        bad = []
        page.on("response", lambda r, b=bad: b.append((r.status, r.url)) if r.status >= 400 else None)
        page.goto("http://127.0.0.1:%d/persons.html" % PORT, wait_until="load")
        page.wait_for_timeout(900)
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(900)
        page.wait_for_function("() => [...document.images].every(i => i.complete)", timeout=15000)
        data = page.evaluate(JS)
        data["jsErrors"] = errs
        data["httpBad"] = bad
        out[name] = data
        page.close()
    browser.close()

srv.shutdown()

print(json.dumps(out, ensure_ascii=False, indent=1))
