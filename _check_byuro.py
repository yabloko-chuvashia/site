# -*- coding: utf-8 -*-
"""Проверка компактного списка карточек Бюро на persons.html."""
import http.server
import socketserver
import threading
import functools
import json
import sys

ROOT = "."


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    httpd = socketserver.ThreadingTCPServer(
        ("127.0.0.1", 0), functools.partial(Handler, directory=ROOT)
    )
    httpd.daemon_threads = True
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, httpd.server_address[1]


httpd, port = serve()
BASE = "http://127.0.0.1:%d" % port

from playwright.sync_api import sync_playwright  # noqa: E402

PAGES = [
    "index.html",
    "pers.html",
    "persons.html",
    "petishion1.html",
    "petitions.html",
    "programs.html",
    "program-2026.html",
]
VIEWPORTS = [(1440, 900), (1024, 800), (768, 1024), (375, 812)]

report = {}

with sync_playwright() as p:
    b = p.chromium.launch()

    # --- детальная проверка карточек на persons.html
    detail = {}
    for w, h in VIEWPORTS:
        pg = b.new_page(viewport={"width": w, "height": h})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(BASE + "/persons.html", wait_until="load")
        pg.wait_for_timeout(600)
        pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        pg.wait_for_timeout(900)
        pg.evaluate("window.scrollTo(0, 0)")
        pg.wait_for_timeout(300)

        d = pg.evaluate(
            """() => {
            const cards = [...document.querySelectorAll('.byuro-card')];
            const rects = cards.map(c => c.getBoundingClientRect());
            const imgs = cards.map(c => c.querySelector('img'));
            const rows = new Set(rects.map(r => Math.round(r.top)));
            const capTexts = [...document.querySelectorAll('.byuro-card__cap')].map(e => e.textContent.trim());
            const bodyNames = [...document.querySelectorAll('.ppl-grid .ppl-name')].map(e => e.textContent.trim());
            // строки состава бюро: ширина и высота
            const gridRows = [...document.querySelectorAll('.ppl-grid .ppl-row')].map(r => {
                const b = r.getBoundingClientRect();
                return {w: Math.round(b.width), h: Math.round(b.height), top: Math.round(b.top)};
            });
            const h1 = document.querySelector('.org-title');
            const hc = h1 ? getComputedStyle(h1).color : null;
            return {
                count: cards.length,
                widths: [...new Set(rects.map(r => Math.round(r.width)))],
                heights: [...new Set(rects.map(r => Math.round(r.height)))],
                cols: rows.size === 1 ? cards.length : cards.length / rows.size,
                rowCount: rows.size,
                imgW: [...new Set(imgs.map(i => i.getBoundingClientRect().width))].map(v => Math.round(v)),
                imgH: [...new Set(imgs.map(i => i.getBoundingClientRect().height))].map(v => Math.round(v)),
                imgLoaded: imgs.filter(i => i.naturalWidth > 0).length,
                imgsTotal: imgs.length,
                caps: capTexts,
                bodyNames: bodyNames,
                gridRows: gridRows,
                overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                h1Color: hc,
                h1Bg: (() => {
                    let el = h1, found = 'rgba(0, 0, 0, 0)';
                    while (el) {
                        const bg = getComputedStyle(el).backgroundColor;
                        if (bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent') { found = bg; break; }
                        el = el.parentElement;
                    }
                    return found;
                })(),
                footerGap: (() => {
                    const f = document.querySelector('footer');
                    if (!f) return -1;
                    return Math.round(document.documentElement.scrollHeight -
                        (f.getBoundingClientRect().bottom + window.scrollY));
                })(),
                fullNames: bodyNames.filter(n => /[А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+/.test(n)),
            };
        }"""
        )
        d["jsErrors"] = errs
        detail["%dx%d" % (w, h)] = d
        pg.close()
    report["byuro"] = detail

    # --- общий прогон всех страниц
    sweep = {}
    for vw, vh in VIEWPORTS:
        for name in PAGES:
            pg = b.new_page(viewport={"width": vw, "height": vh})
            errs = []
            fails = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("response", lambda r: fails.append("%d %s" % (r.status, r.url)) if r.status >= 400 else None)
            pg.goto(BASE + "/" + name, wait_until="load")
            pg.wait_for_timeout(500)
            pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            pg.wait_for_timeout(700)
            pg.evaluate("window.scrollTo(0, 0)")
            pg.wait_for_timeout(200)
            r = pg.evaluate(
                """() => {
                const broken = [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.src);
                const invisible = [...document.querySelectorAll('h1,h2,h3,p,span,a,li')].filter(e => {
                    const t = (e.textContent || '').trim();
                    if (!t || e.children.length) return false;
                    const cs = getComputedStyle(e);
                    if (cs.display === 'none' || cs.visibility === 'hidden') return false;
                    const r = e.getBoundingClientRect();
                    if (r.width < 2 || r.height < 2) return false;
                    const m = cs.color.match(/\\d+/g);
                    let el = e, bg = 'rgba(0, 0, 0, 0)';
                    while (el) {
                        const b = getComputedStyle(el).backgroundColor;
                        if (b && b !== 'rgba(0, 0, 0, 0)' && b !== 'transparent') { bg = b; break; }
                        el = el.parentElement;
                    }
                    const mb = bg.match(/\\d+/g);
                    if (!m || !mb || m.length < 3 || mb.length < 3) return false;
                    return Math.abs(+m[0] - +mb[0]) + Math.abs(+m[1] - +mb[1]) + Math.abs(+m[2] - +mb[2]) < 24;
                }).map(e => (e.textContent || '').trim().slice(0, 30));
                return {
                    broken, invisible,
                    overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                    yabloko: document.fonts.check("16px Yabloko"),
                    footerGap: (() => {
                        const f = document.querySelector('footer');
                        if (!f) return -1;
                        return Math.round(document.documentElement.scrollHeight -
                            (f.getBoundingClientRect().bottom + window.scrollY));
                    })(),
                };
            }"""
            )
            r["jsErrors"] = errs
            r["httpFails"] = [f for f in fails if "favicon" not in f]
            sweep["%s@%dx%d" % (name, vw, vh)] = r
            pg.close()

    b.close()

httpd.shutdown()

print(json.dumps(report["byuro"], ensure_ascii=False, indent=1))

print("\n=== КОМПАКТНЫЙ ОБЗОР ВСЕХ СТРАНИЦ ===")
bad = 0
for k, v in sweep.items():
    problems = []
    if v["broken"]:
        problems.append("битые img: %d" % len(v["broken"]))
    if v["invisible"]:
        problems.append("невидимый текст: %s" % v["invisible"])
    if v["overflow"] > 0:
        problems.append("overflow %d" % v["overflow"])
    if v["footerGap"] not in (-1, 0, 1):
        problems.append("gapUnderFooter %d" % v["footerGap"])
    if v["jsErrors"]:
        problems.append("js %s" % v["jsErrors"])
    if v["httpFails"]:
        problems.append("http %s" % v["httpFails"])
    if not v["yabloko"]:
        problems.append("шрифт не загружен")
    if problems:
        bad += 1
        print("!! %s -> %s" % (k, "; ".join(problems)))
print("проблемных комбинаций: %d из %d" % (bad, len(sweep)))
