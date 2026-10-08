p = r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints\final.py'
s = open(p, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:60], s.count(old))
    s = s.replace(old, new)


rep(r'''|squad[\s-]*proof|''', r'''|(?:not|n't|ei)\s+(?:\w+\s+){0,2}squad[\s-]*proof|''')
rep(r'''NEG_BEFORE = re.compile(r"(?:\bnot|n't|\bnon|\bnever|\bno)[\s-]+(?:\w+\s+){0,2}$")''',
    r'''NEG_BEFORE = re.compile(r"(?:\bnot|n't|\bnon|\bnever|\bno|\bnão|\bej|\binte|\bikke|\bnicht)[\s-]+(?:\w+\s+){0,2}$")''')
open(p, 'w', encoding='utf-8').write(s)
print('patched5')
