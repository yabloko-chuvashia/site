# -*- coding: utf-8 -*-
"""Пересборка секции «Бюро» на persons.html: карточки в два ряда без подписей."""
import io
import re
import sys

PATH = r"D:\IdeaProjects\yabloko-chuvashia-site\persons.html"

src = io.open(PATH, encoding="utf-8").read()
orig = src

CARDS = [
    ("01-byuro.jpg", "Что такое Бюро регионального отделения"),
    ("02-politika.jpg", "Политическое руководство"),
    ("03-vybory.jpg", "Организация и участие в выборах"),
    ("04-kadry.jpg", "Кадровая и внутрипартийная работа"),
    ("05-akcii.jpg", "Общественно-политические акции"),
    ("06-byudzhet.jpg", "Хозяйственная и финансовая деятельность"),
]

items = []
for name, alt in CARDS:
    items.append(
        '                        <a class="byuro-item" href="img/byuro/{n}" target="_blank" rel="noopener">\n'
        '                            <img src="img/byuro/{n}" alt="{a}" loading="lazy" width="720" height="900">\n'
        '                        </a>'.format(n=name, a=alt)
    )

new_block = '                    <div class="byuro-list">\n' + "\n".join(items) + "\n                    </div>"

# 1. HTML: заменить содержимое ряда карточек
pat_html = re.compile(
    r'                    <div class="byuro-list">.*?\n                    </div>',
    re.S,
)
m = pat_html.search(src)
assert m, "HTML-блок byuro-list не найден"
old_html = m.group(0)
assert old_html.count('class="byuro-item"') == 6, "ожидалось 6 карточек, найдено %d" % old_html.count('class="byuro-item"')
src = src[:m.start()] + new_block + src[m.end():]

# 2. Лид: убрать упоминание состава в карточках
old_lead = ("избирается раз в два года. Ниже — шесть готовых карточек о его работе\n"
            "                        и составе. Нажмите на карточку, чтобы открыть её в полном размере.")
new_lead = ("избирается раз в два года. Ниже — шесть карточек о его работе.\n"
            "                        Нажмите на карточку, чтобы открыть её в полном размере.")
assert old_lead in src, "лид не найден"
src = src.replace(old_lead, new_lead, 1)

# 3. CSS: заменить блок правил карточек
css_start = "        /* Карточки о работе Бюро"
css_end = "        /* Состав бюро в две колонки"
i = src.find(css_start)
j = src.find(css_end)
assert i != -1 and j != -1 and i < j, "CSS-блок карточек не найден"

new_css = """        /* Карточки о работе Бюро — макеты карусели 2026 (4:5) сеткой по три
           в ряд, то есть двумя рядами. Подписей нет: карточки читаются как
           изображения, клик открывает полный размер в новой вкладке. */
        .byuro-list {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 16px;
            margin: 20px 0 30px;
        }
        .byuro-item {
            display: block;
            overflow: hidden;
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

"""
src = src[:i] + new_css + src[j:]

# 4. Медиа 767: убрать старые правила прокрутки, дать по две в ряд
old_mq = """            /* Ряд остаётся в одну линию, но прокручивается пальцем:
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
            }
"""
new_mq = """            /* На планшете карточки идут по две в ряд. */
            .byuro-list {
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 12px;
                margin-bottom: 24px;
            }
            .byuro-item {
                border-radius: 10px;
            }
"""
assert old_mq in src, "медиа-блок карточек не найден"
src = src.replace(old_mq, new_mq, 1)

# 5. Медиа 575: по одной в ряд
anchor = "    </style>"
assert anchor in src, "не найден конец style"
extra = """        @media (max-width: 575.98px) {
            /* На телефоне карточки идут по одной — иначе макеты нечитаемы. */
            .byuro-list {
                grid-template-columns: minmax(0, 1fr);
                gap: 10px;
                margin-bottom: 20px;
            }
        }

"""
src = src.replace(anchor, extra + anchor, 1)

# контроль: подписи и старые классы вычищены
for bad in ("byuro-item__cap", "byuro-item__ttl", "byuro-item__num", "grid-auto-flow"):
    assert bad not in src, "остался след: " + bad

io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("ok: карточки перестроены, было %d симв., стало %d" % (len(orig), len(src)))
print("карточек в разметке:", src.count('class="byuro-item"'))
