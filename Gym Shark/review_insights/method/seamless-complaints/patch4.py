p = r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints\final.py'
s = open(p, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:60], s.count(old))
    s = s.replace(old, new)


rep('''            if NEG_BEFORE.search(pre):
                pre2 = t[max(0, m.start() - 70):m.start()]
                if not WISH_BEFORE.search(pre2):
                    continue  # genuinely negated ("they are not see through")''',
    '''            if NEG_BEFORE.search(pre):
                pre2 = t[max(0, m.start() - 70):m.start()]
                if theme != 'see_through' or not WISH_BEFORE.search(pre2):
                    continue  # genuinely negated ("they are not see through", "they didn't roll down")
        if theme == 'waistband_roll' and re.search(r"n't|\\bnot\\b|never", m.group(0)) and not re.search(r"stay|go\\s+up|opposite", m.group(0)):
            continue  # "waistband did not roll" inside the match''')
rep('''(?<!so\\s)\\btorn\\b''', '''(?<!so\\s)\\btorn\\b''')  # no-op sanity
open(p, 'w', encoding='utf-8').write(s)
print('patched4')
