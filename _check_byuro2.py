# -*- coding: utf-8 -*-
"""Проверка секции «Бюро» в Chromium: сетка, размеры карточек, отсутствие подписей."""
import io
import json
import os
import re
import subprocess
import sys
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = r"D:\IdeaProjects\yabloko-chuvashia-site"
PORT = 8811


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = ThreadingHTTPServer(("127.0.0.1", PORT), partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.4)

from playwright.sync_api import sync_playwright

JS = """
() => {
  const list = document.querySelector('.byuro-list');
  if (!list) return {error: 'нет .byuro-list'};
  const items = [...list.querySelectorAll('.byuro-item')];
  const rects = items.map(el => {
    const r = el.getBoundingClientRect();
    return {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)};
  });
  const rows = [...new Set(rects.map(r => r.y))];
  const cols = [...new Set(rects.map(r => r.x))];
  const imgs = items.map(a => {
    const im = a.querySelector('img');
    return {src: im.getAttribute('src'), nw: im.naturalWidth, complete: im.complete};
  });
  const cs = getComputedStyle(list);
  return {
    count: items.length,
    rows: rows.length,
    cols: cols.length,
    rects, imgs,
    display: cs.display,
    template: cs.gridTemplateColumns,
    captions: list.querySelectorAll('.byuro-item__cap').length,
    spans: list.querySelectorAll('.byuro-item span').length,
    rowWidth: Math.round(list.getBoundingClientRect().width),
    overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    h: Math.round(list.getBoundingClientRect().height),
    fontOk: document.fonts.check('16px Yabloko')
  };
}
"""

out = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, name in [(1440, 900, 'desktop'), (1024, 900, 'tablet-lg'), (768, 1024, 'tablet'), (375, 812, 'mobile')]:
        pg = b.new_page(viewport={"width": w, "height": h})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
        pg.goto("http://127.0.0.1:%d/persons.html" % PORT, wait_until="networkidle")
        pg.wait_for_timeout(500)
        # прокрутить до секции, чтобы lazy-load сработал
        pg.evaluate("() => { const el = document.querySelector('.byuro-list'); if (el) el.scrollIntoView(); }")
        pg.wait_for_timeout(900)
        res = pg.evaluate(JS)
        res['errors'] = errs
        res['viewport'] = "%dx%d" % (w, h)
        out[name] = res
        pg.close()
    b.close()

srv.shutdown()
print(json.dumps(out, ensure_ascii=False, indent=1))
