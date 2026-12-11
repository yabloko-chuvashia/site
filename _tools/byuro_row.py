# -*- coding: utf-8 -*-
"""Переверстка карточек Бюро: горизонтальный ряд из 6 карточек, без последней."""
import io
import sys

PATH = r"D:\IdeaProjects\yabloko-chuvashia-site\persons.html"

with io.open(PATH, encoding="utf-8") as f:
    src = f.read()

orig_len = len(src)


def rep(old, new, label):
    global src
    n = src.count(old)
    if n != 1:
        raise SystemExit("FAIL [%s]: найдено %d вхождений, ожидалось 1" % (label, n))
    src = src.replace(old, new)
    print("ok  %s" % label)


# ---------- 1. CSS: карточки в один горизонтальный ряд ----------
old_css = """        /* Карточки о работе Бюро — готовые макеты карусели 2026 (4:5).
           Не сетка превью, а список крупных изображений: каждая карточка
           во всю ширину колонки, подпись в нижней плашке. Клик открывает
           полный размер в новой вкладке. */
        .byuro-list {
            display: flex;
            flex-direction: column;
            gap: 18px;
            margin: 18px 0 30px;
        }
        .byuro-item {
            display: block;
            overflow: hidden;
            text-decoration: none;
            border: 1px solid #e4e6e9;
            border-radius: 14px;
            background: #fff;
            transition: border-color .15s ease, box-shadow .15s ease;
        }
        .byuro-item:hover {
            border-color: #4aa147;
            box-shadow: 0 6px 18px rgba(19, 175, 75, .13);
        }
        .byuro-item img {
            display: block;
            width: 100%;
            height: auto;
            background: #eceef0;
        }
        .byuro-item__cap {
            display: flex;
            align-items: baseline;
            gap: 10px;
            padding: 12px 16px;
            border-top: 1px solid #eef0f2;
            font-size: 14px;
            line-height: 1.35;
            color: #282c31;
        }
        .byuro-item__num {
            flex: 0 0 auto;
            font-size: 12px;
            font-weight: bold;
            letter-spacing: .5px;
            color: #9aa0a6;
        }
        .byuro-item:hover .byuro-item__cap {
            color: #3f8f3c;
        }
        .byuro-item:hover .byuro-item__num {
            color: #4aa147;
        }"""

new_css = """        /* Карточки о работе Бюро — макеты карусели 2026 (4:5) в один
           горизонтальный ряд. Шесть карточек делят ширину колонки поровну:
           картинка сверху, подпись в нижней плашке, клик открывает полный
           размер в новой вкладке. На экранах уже 768px ряд прокручивается
           по горизонтали и карточки не мельчают. */
        .byuro-list {
            display: grid;
            grid-auto-flow: column;
            grid-auto-columns: minmax(0, 1fr);
            gap: 12px;
            margin: 18px 0 30px;
        }
        .byuro-item {
            display: flex;
            flex-direction: column;
            overflow: hidden;
            text-decoration: none;
            border: 1px solid #e4e6e9;
            border-radius: 12px;
            background: #fff;
            transition: border-color .15s ease, box-shadow .15s ease;
        }
        .byuro-item:hover {
            border-color: #4aa147;
            box-shadow: 0 6px 18px rgba(19, 175, 75, .13);
        }
        .byuro-item img {
            display: block;
            width: 100%;
            height: auto;
            background: #eceef0;
        }
        .byuro-item__cap {
            display: block;
            flex: 1 1 auto;
            padding: 9px 10px 10px;
            border-top: 1px solid #eef0f2;
            font-size: 11px;
            line-height: 1.3;
            color: #282c31;
        }
        .byuro-item__num {
            display: block;
            margin-bottom: 3px;
            font-size: 10px;
            font-weight: bold;
            letter-spacing: .5px;
            color: #9aa0a6;
        }
        .byuro-item__ttl {
            display: block;
        }
        .byuro-item:hover .byuro-item__cap {
            color: #3f8f3c;
        }
        .byuro-item:hover .byuro-item__num {
            color: #4aa147;
        }"""
rep(old_css, new_css, "CSS карточек")

# ---------- 2. Медиазапрос ----------
old_mq = """            .byuro-list {
                gap: 14px;
                margin-bottom: 24px;
            }
            .byuro-item {
                border-radius: 12px;
            }
            .byuro-item__cap {
                padding: 10px 12px;
                font-size: 13px;
            }"""

new_mq = """            /* Ряд остаётся в одну линию, но прокручивается пальцем:
               карточки сохраняют читаемый размер. */
            .byuro-list {
                grid-auto-columns: 128px;
                gap: 10px;
                margin-bottom: 24px;
                overflow-x: auto;
                -webkit-overflow-scrolling: touch;
                scroll-snap-type: x proximity;
                padding-bottom: 6px;
            }
            .byuro-item {
                border-radius: 10px;
                scroll-snap-align: start;
            }
            .byuro-item__cap {
                padding: 7px 8px 8px;
                font-size: 10px;
            }"""
rep(old_mq, new_mq, "медиазапрос 767.98")

# ---------- 3. Текст-лид: семь -> шесть ----------
rep(
    """избирается раз в два года. Ниже — семь готовых карточек о его работе
                        и составе. Нажмите на карточку, чтобы открыть её в полном размере.""",
    """избирается раз в два года. Ниже — шесть готовых карточек о его работе
                        и составе. Нажмите на карточку, чтобы открыть её в полном размере.""",
    "лид семь->шесть",
)

# ---------- 4. HTML: ряд из 6 карточек ----------
cards = [
    ("01-byuro.jpg", "Бюро регионального отделения", "Что такое Бюро"),
    ("02-politika.jpg", "Политическое руководство", "Политическое руководство"),
    ("03-vybory.jpg", "Организация и участие в выборах", "Выборы и наблюдатели"),
    ("04-kadry.jpg", "Кадровая и внутрипартийная работа", "Кадровая работа"),
    ("05-akcii.jpg", "Общественно-политические акции", "Общественные акции"),
    ("06-byudzhet.jpg", "Хозяйственная и финансовая деятельность", "Бюджет и хозяйство"),
]

blocks = []
for i, (fname, alt, ttl) in enumerate(cards, start=1):
    blocks.append(
        """                        <a class="byuro-item" href="img/byuro/%s" target="_blank" rel="noopener">
                            <img src="img/byuro/%s" alt="%s" loading="lazy" width="720" height="900">
                            <span class="byuro-item__cap">
                                <span class="byuro-item__num">%02d / 06</span>
                                <span class="byuro-item__ttl">%s</span>
                            </span>
                        </a>"""
        % (fname, fname, alt, i, ttl)
    )

new_html = '                    <div class="byuro-list">\n' + "\n".join(blocks) + "\n                    </div>"

start = src.index('                    <div class="byuro-list">')
end_marker = '                        </a>\n                    </div>'
end = src.index(end_marker, start) + len(end_marker)
old_html = src[start:end]

if old_html.count('<a class="byuro-item"') != 7:
    raise SystemExit("FAIL: в старом блоке не 7 карточек")
if "07-sostav.jpg" not in old_html:
    raise SystemExit("FAIL: 7-я карточка не найдена в старом блоке")

src = src[:start] + new_html + src[end:]
print("ok  HTML: 7 карточек -> 6 в один ряд")

with io.open(PATH, "w", encoding="utf-8", newline="") as f:
    f.write(src)

print("готово: %d -> %d символов" % (orig_len, len(src)))
print("07-sostav в файле:", src.count("07-sostav.jpg"))
