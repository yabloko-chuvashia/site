import asyncio, sys
from playwright.async_api import async_playwright

BASE = 'http://127.0.0.1:8899/persons.html'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h in [(1440, 900), (768, 1024), (375, 812)]:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            errs = []
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(BASE, wait_until='load')
            await pg.wait_for_timeout(500)
            r = await pg.evaluate("""() => {
                const stats = document.querySelectorAll('.org-stats');
                const chair = document.querySelector('.org-chair');
                const cr = chair ? chair.getBoundingClientRect() : null;
                const title = document.querySelector('.org-title');
                const tr = title ? title.getBoundingClientRect() : null;
                const cs = title ? getComputedStyle(title) : null;
                return {
                    statsCount: stats.length,
                    chairH: cr ? Math.round(cr.height) : null,
                    chairW: cr ? Math.round(cr.width) : null,
                    chairExists: !!chair,
                    titleColor: cs ? cs.color : null,
                    titleFont: cs ? cs.fontFamily : null,
                    titleSize: cs ? cs.fontSize : null,
                    titleTop: tr ? Math.round(tr.top) : null,
                    overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                    gapUnderFooter: (() => {
                        const f = document.querySelector('footer');
                        if (!f) return null;
                        return Math.round(document.documentElement.scrollHeight - (f.getBoundingClientRect().bottom + window.scrollY));
                    })(),
                    peopleRows: document.querySelectorAll('.ppl-row').length,
                    sections: document.querySelectorAll('.ppl-section').length,
                    bodyText: document.body.innerText.includes('человек в руководящих органах'),
                    fontLoaded: document.fonts.check('16px Yabloko'),
                };
            }""")
            print(w, 'x', h, r, 'errors:', errs[:3])
            await pg.close()
        await b.close()

asyncio.run(main())
