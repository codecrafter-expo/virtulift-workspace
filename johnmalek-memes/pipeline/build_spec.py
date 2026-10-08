"""Turn the concept table into a validated render spec.

Concepts reference clips by the CLIP ID burned into the contact sheets, so the
thing I reviewed is provably the thing that renders. Every in/out is checked
against the real probed duration -- a typo fails here, not silently mid-render.
"""
import json, sys

clips = {c['id']: c for c in json.load(open('clips.json'))}
P = 'props/'

# (clip_id, in, out, text, prop)
# Copy is deliberately kept to a single line (<=26 chars). The reference never
# wraps, and a wrapped second line reads badly against the centred layout.
# A-side cuts stay near the head of each clip -- these are handheld iPhone takes
# that pan off the subject after ~2s.
CONCEPTS = [
    ('01_sunday_reset', [
        (13, 1.5, 5.0,  'Sunday scaries',        P + 'cortisol_high.png'),
        (27, 4.0, 9.0,  'Sunday in Medellin',    P + 'cortisol_low.png'),
        (29, 3.0, 6.5,  'Sunday in Medellin',    P + 'cortisol_low.png'),
    ]),
    # The spa takes pan off him after ~1.5s, so the setup is two short beats.
    ('02_staying_in', [
        (84, 0.15, 1.65, 'Me at 9pm',            None),
        (82, 0.2, 1.5,  'Me at 9pm',             None),
        (48, 3.0, 6.5,  'Me at 1am',             None),
        (60, 2.0, 5.0,  'Me at 1am',             None),
        (116, 5.0, 7.5, 'Me at 1am',             None),
    ]),
    ('03_bro_vs_her', [
        (12, 1.0, 5.0,  'Her: we need to talk',  P + 'cortisol_high.png'),
        (48, 8.0, 12.0, 'Bro: I got bottles',    P + 'cortisol_low.png'),
        (6,  1.0, 4.5,  'Bro: I got bottles',    P + 'cortisol_low.png'),
    ]),
    ('04_sphere', [
        (87, 0.5, 9.0,  'The Sphere in person',  None),
    ]),
    ('05_told_my_mom', [
        (109, 3.0, 6.5, 'What I told my mom',    None),
        (48, 3.0, 7.0,  'What I actually did',   None),
        (112, 8.0, 12.0, 'What I actually did',  None),
        (60, 2.0, 5.0,  'What I actually did',   None),
    ]),
    ('06_ufc_seats', [
        (102, 35.5, 39.0, 'Bro: the seats are mid', None),
        (103, 2.0, 6.0, 'The seats:',            None),
        (105, 20.0, 26.0, 'The seats:',          None),
    ]),
    ('07_ringside', [
        (74, 0.3, 2.8,  'I got us decent seats', None),
        (69, 1.0, 5.0,  'Decent seats:',         None),
        (67, 10.0, 16.0, 'Decent seats:',        None),
    ]),
    ('08_business_class', [
        (34, 1.0, 4.5,  'Me booking the 6am flight', None),
        (33, 1.0, 5.0,  'Bro upgrading us',      P + 'dopamine_high.png'),
        (36, 0.5, 3.5,  'Bro upgrading us',      None),
        (37, 2.0, 5.0,  'Bro upgrading us',      None),
    ]),
    ('09_thai_food', [
        (38, 1.0, 4.5,  '$18 Thai food in America', None),
        (98, 0.5, 5.0,  '$6 Thai food in Thailand', None),
        (97, 3.0, 7.0,  '$6 Thai food in Thailand', None),
    ]),
    ('10_my_monday', [
        (11, 0.5, 4.0,  'Everyone else on Monday', P + 'cortisol_high.png'),
        (29, 3.0, 7.0,  'Me on Monday',          P + 'cortisol_low.png'),
        (82, 1.0, 4.5,  'Me on Monday',          P + 'cortisol_low.png'),
    ]),
]


def main():
    videos, errs = [], []
    for name, segs in CONCEPTS:
        out_segs, total = [], 0.0
        for cid, tin, tout, text, prop in segs:
            c = clips.get(cid)
            if not c:
                errs.append('%s: clip %d not in clips.json' % (name, cid))
                continue
            if tout > c['dur']:
                errs.append('%s: clip %d out=%.1f exceeds duration %.1f'
                            % (name, cid, tout, c['dur']))
                continue
            if tin < 0 or tout <= tin:
                errs.append('%s: clip %d bad range %.1f-%.1f' % (name, cid, tin, tout))
                continue
            if text and len(text) > 26:
                errs.append('%s: copy %d chars would wrap to 2 lines: %r'
                            % (name, len(text), text))
                continue
            seg = {'src': c['file'].replace('\\', '/'),
                   'in': tin, 'out': tout, 'text': text}
            if prop:
                seg['prop'] = prop
            out_segs.append(seg)
            total += tout - tin
        if out_segs:
            videos.append({'name': name, 'segments': out_segs})
            print('%-20s %d segs  %.1fs' % (name, len(out_segs), total))

    if errs:
        print('\nERRORS:')
        for e in errs:
            print(' ', e)
        sys.exit(1)

    json.dump({'outdir': 'out', 'videos': videos},
              open('spec.json', 'w'), indent=1)
    print('\nwrote spec.json  (%d videos)' % len(videos))


if __name__ == '__main__':
    main()
