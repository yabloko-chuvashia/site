import io, re, sys

p = r'D:\IdeaProjects\yabloko-chuvashia-site\persons.html'
s = io.open(p, encoding='utf-8').read()
orig = s

# 1. HTML: убрать список цифр целиком
m = re.search(r'[ \t]*<ul class="org-stats">.*?</ul>\n', s, re.S)
assert m, 'HTML ul.org-stats не найден'
s = s[:m.start()] + s[m.end():]
print('HTML ul удалён, символов:', len(m.group(0)))

# 2. CSS десктоп: .org-stats, .org-stats__num, .org-stats__cap
m = re.search(r'[ \t]*\.org-stats \{.*?\n[ \t]*\}\n[ \t]*\.org-stats__num \{.*?\n[ \t]*\}\n[ \t]*\.org-stats__cap \{.*?\n[ \t]*\}\n', s, re.S)
assert m, 'CSS .org-stats не найден'
s = s[:m.start()] + s[m.end():]
print('CSS десктоп удалён, символов:', len(m.group(0)))

# 3. CSS мобильный блок: комментарий + три правила
m = re.search(r'[ \t]*/\* Цифры в две колонки.*?\n(?:[ \t]*\.org-stats.*?\n[ \t]*\}\n)+', s, re.S)
assert m, 'CSS мобильный .org-stats не найден'
s = s[:m.start()] + s[m.end():]
print('CSS мобильный удалён, символов:', len(m.group(0)))

# 4. Поправить комментарий над шапкой
s = s.replace('короткое пояснение\n             и три цифры по составу, ниже', 'короткое пояснение,\n             ниже')

io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('итог: было', len(orig), 'стало', len(s))
print('org-stats осталось:', s.count('org-stats'))
print('скобки CSS {}:', s.count('{') - s.count('}'))
