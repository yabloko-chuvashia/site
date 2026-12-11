# -*- coding: utf-8 -*-
"""Компактный список карточек Бюро + сокращение ФИО членов Бюро до фамилий."""
import io
import re
import sys

P = "persons.html"
src = io.open(P, encoding="utf-8").read()
orig = src


def must_replace(text, old, new, label):
    n = text.count(old)
    if n != 1:
        print("FAIL %s: найдено %d вхождений" % (label, n))
        sys.exit(1)
    print("OK %s" % label)
    return text.replace(old, new)


# 1. CSS карточек: крупные плитки 2x3 -> компактный список мелких превью
css_old_start = "        /* Карточки о работе Бюро"
css_old_end = "        .byuro-card:hover .byuro-card__cap {\n            color: #4aa147;\n        }\n"
m = re.search(re.escape(css_old_start) + r".*?" + re.escape(css_old_end), src, re.S)
if not m:
    print("FAIL css-блок карточек не найден")
    sys.exit(1)

css_new = u"""        /* Карточки о работе Бюро — готовые макеты карусели 2026 (4:5).
           Компактный список: мелкое превью 44x55 слева, подпись справа;
           две колонки на десктопе, одна на мобильном. Клик открывает
           полный размер в новой вкладке. */
        .byuro-cards {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 8px 22px;
            margin: 14px 0 26px;
        }
        .byuro-card {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 6px 10px 6px 6px;
            text-decoration: none;
            border: 1px solid #e4e6e9;
            border-radius: 10px;
            background: #fff;
            transition: border-color .15s ease, background-color .15s ease;
        }
        .byuro-card:hover {
            border-color: #4aa147;
            background: #f6fbf6;
        }
        .byuro-card img {
            display: block;
            flex: 0 0 auto;
            width: 44px;
            height: 55px;
            border-radius: 6px;
            object-fit: cover;
            background: #eceef0;
        }
        .byuro-card__cap {
            display: block;
            font-size: 13px;
            line-height: 1.3;
            color: #282c31;
        }
        .byuro-card:hover .byuro-card__cap {
            color: #3f8f3c;
        }
"""
src = src[:m.start()] + css_new + src[m.end():]
print("OK css карточек заменён")

# 2. Медиазапросы: одна колонка списка на мобильном, правило для 399 px больше не нужно
mq_old = u"""        @media (max-width: 767.98px) {
            /* На узких экранах состав идёт в одну колонку, карточки
               остаются попарно — они мелкие, по две читаются нормально. */
            .ppl-grid {
                grid-template-columns: minmax(0, 1fr);
                gap: 0;
            }
            .byuro-cards {
                gap: 12px;
                margin-bottom: 28px;
            }
            .byuro-card__cap {
                padding: 8px 10px 9px;
                font-size: 12px;
            }
        }

        @media (max-width: 399.98px) {
            /* Совсем узко — карточки в одну колонку, иначе подписи рвутся. */
            .byuro-cards {
                grid-template-columns: minmax(0, 1fr);
            }
        }
"""
mq_new = u"""        @media (max-width: 767.98px) {
            /* На узких экранах и состав, и компактный список карточек
               идут в одну колонку. */
            .ppl-grid {
                grid-template-columns: minmax(0, 1fr);
                gap: 0;
            }
            .byuro-cards {
                grid-template-columns: minmax(0, 1fr);
                gap: 7px;
                margin-bottom: 22px;
            }
            .byuro-card {
                padding: 5px 9px 5px 5px;
            }
            .byuro-card img {
                width: 40px;
                height: 50px;
            }
            .byuro-card__cap {
                font-size: 12.5px;
            }
        }
"""
src = must_replace(src, mq_old, mq_new, "медиазапросы")

# 3. Разметка: плоские ссылки -> компактные строки (текст подписи в обёртке)
cards = [
    ("01-chto-takoe.jpg", "Что такое Бюро"),
    ("02-politika.jpg", "Политическое руководство"),
    ("03-vybory.jpg", "Организация выборов"),
    ("04-kadry.jpg", "Кадровая работа"),
    ("05-akcii.jpg", "Общественные акции"),
    ("06-byudzhet.jpg", "Бюджет и хозяйство"),
]

html_old = u"""                    <div class="byuro-cards">
                    <a class="byuro-card" href="img/byuro/01-chto-takoe.jpg" target="_blank" rel="noopener">
                        <img src="img/byuro/01-chto-takoe.jpg" alt="Что такое Бюро" loading="lazy">
                        <span class="byuro-card__cap">Что такое Бюро</span>
                    </a>
                    <a class="byuro-card" href="img/byuro/02-politika.jpg" target="_blank" rel="noopener">
                        <img src="img/byuro/02-politika.jpg" alt="Политическое руководство" loading="lazy">
                        <span class="byuro-card__cap">Политическое руководство</span>
                    </a>
                    <a class="byuro-card" href="img/byuro/03-vybory.jpg" target="_blank" rel="noopener">
                        <img src="img/byuro/03-vybory.jpg" alt="Организация выборов" loading="lazy">
                        <span class="byuro-card__cap">Организация выборов</span>
                    </a>
                    <a class="byuro-card" href="img/byuro/04-kadry.jpg" target="_blank" rel="noopener">
                        <img src="img/byuro/04-kadry.jpg" alt="Кадровая работа" loading="lazy">
                        <span class="byuro-card__cap">Кадровая работа</span>
                    </a>
                    <a class="byuro-card" href="img/byuro/05-akcii.jpg" target="_blank" rel="noopener">
                        <img src="img/byuro/05-akcii.jpg" alt="Общественные акции" loading="lazy">
                        <span class="byuro-card__cap">Общественные акции</span>
                    </a>
                    <a class="byuro-card" href="img/byuro/06-byudzhet.jpg" target="_blank" rel="noopener">
                        <img src="img/byuro/06-byudzhet.jpg" alt="Бюджет и хозяйство" loading="lazy">
                        <span class="byuro-card__cap">Бюджет и хозяйство</span>
                    </a>
                    </div>
"""

rows = []
for f, cap in cards:
    rows.append(
        u'                    <a class="byuro-card" href="img/byuro/%s" target="_blank" rel="noopener">\n'
        u'                        <img src="img/byuro/%s" alt="%s" loading="lazy">\n'
        u'                        <span class="byuro-card__cap">%s</span>\n'
        u'                    </a>' % (f, f, cap, cap)
    )
html_new = u'                    <div class="byuro-cards">\n' + u"\n".join(rows) + u"\n                    </div>\n"

src = must_replace(src, html_old, html_new, "разметка карточек")

# 4. ФИО членов Бюро -> «Фамилия И. О.» (только внутри раздела Бюро)
names = [
    ("Аркадьев Михаил Владиславович", "Аркадьев М. В."),
    ("Васильева Елена Николаевна", "Васильева Е. Н."),
    ("Карпушин Дмитрий Вячеславович", "Карпушин Д. В."),
    ("Питернов Алексей Юрьевич", "Питернов А. Ю."),
    ("Стеньшин Виктор Васильевич", "Стеньшин В. В."),
]
for full, short in names:
    # в тексте <p class="ppl-name">, alt у фото не трогаем
    old = u'<p class="ppl-name">%s</p>' % full
    new = u'<p class="ppl-name">%s</p>' % short
    src = must_replace(src, old, new, "ФИО %s" % short)

io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("---")
print("было символов: %d, стало: %d" % (len(orig), len(src)))
