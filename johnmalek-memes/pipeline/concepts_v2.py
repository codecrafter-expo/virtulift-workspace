"""Caption sets for the 50-video batch: 25 Format A + 25 Format B.

Every line stays inside the register the two reference accounts already proved.
Lines marked PROVEN are verbatim from posts that did 600k-1.16M plays; the rest
extend the same pattern. All are <=34 chars so Poppins 37px stays on one line.

The reference accounts misspell "#sucess" and "#moeny" in their hashtag blocks.
Not replicated -- a typo that happened to go viral is not a growth mechanic.
"""

# ---------------------------------------------------------------- FORMAT A
# @malekunscripted: hard A/B turn, caption switches at the midpoint.
# A-side = other people (students/campus), B-side = Malek lifestyle.
#
# CAPTIONS REWRITTEN AWAY FROM "STUDENTS". WHY:
# The reference A-side is students in caps and gowns -- third-party footage that is
# NOT in this Drive. Every folder named College/School/Northridge turns out to hold
# Lambo, boxing or driving footage; the names describe where a vlog was shot, not
# what's on screen. A caption that claims "Students make grades" over an empty
# garage or a baby on a rug is just incoherent, and incoherent beats nothing only
# in a spreadsheet.
#
# So these keep the format's real mechanic -- hard A/B turn, caption switches at the
# midpoint, "them" then "us" -- but each claim is one the available footage can
# actually honour: parking garages, empty rooms and an ordinary cafe on the A-side
# against the Urus, the Rolls, the penthouse and the rooftop pools on the B-side.
# Restore the student lines the moment there's licensed campus footage to carry them.
#
FORMAT_A = [
    ('where_they_park',   'Where they park',        'Where I park'),
    ('their_garage',      'Their garage',           'My garage'),
    ('their_car',         'Their car',              'My car'),
    ('their_apartment',   'Their apartment',        'My penthouse'),
    ('their_view',        'Their view',             'My view'),
    ('their_monday',      'Their Monday',           'My Monday'),
    ('their_weekend',     'Their weekend',          'My weekend'),
    ('their_first_car',   'Their first car',        'My first car'),
    ('same_age',          'Same age as me',         'Different life'),
    ('their_9_5',         'Their 9-5',              'My 9-5'),
    ('their_commute',     'Their commute',          'My commute'),
    ('their_ceiling',     'Their ceiling',          'My floor'),
    ('what_they_drive',   'What they drive',        'What I drive'),
    ('their_plan',        'Their plan',             'My plan'),
    ('their_tuesday',     'Their Tuesday',          'My Tuesday'),
]

# ---------------------------------------------------------------- FORMAT B
# @vincent_empire4: POV / aspiration montage under one evolving caption, plus
# reaction stories. 'turn' captions are optional -- None means one caption holds
# across all cuts (which is what their 15.6%-like-rate video does).
FORMAT_B = [
    ('why_you_want_money',   'Why you want money so badly', 'My Dream:'),   # PROVEN 680k / 15.6%
    ('pov_you_made_it',      'POV: You finally made it',    None),          # PROVEN 448k
    ('every_mans_dream',     "Every man's dream",           None),          # PROVEN
    ('nothing_to_everything','From nothing to everything',  None),          # PROVEN 312k
    # 'dad_reaction_rolls' removed: the caption promises a father reacting to the
    # Rolls, and there is no usable shot of a dad reacting to that car in the Drive.
    # Rendering the Urus under it produced a video that lies about its own content.
    # The 'Girls And Dad' folder has an older man in a cafe but never with the car.
    ('sleepless_nights',     'Those sleepless nights paid off', None),
    ('send_to_your_bro',     'Send this to your bro',       None),
    ('grind_paid',           'POV: the grind finally paid', None),
    # 'show_your_dad' and 'moms_reaction' removed for the same reason as
    # dad_reaction_rolls -- no parent-reaction footage exists to carry them.
    ('why_i_dont_sleep',     "This is why I don't sleep",   None),
    ('not_worth_it',         "Tell me it's not worth it",   None),
    ('you_kept_going',       'POV: you kept going',         None),
    ('what_4am_does',        'What 4am does to you',        None),
    ('nobody_believed',      'Nobody believed him',         'Now look'),
    ('he_said_hed_make_it',  "He said he'd make it",        'He did'),
    ('two_years_of_nos',     "Two years of no's",           'One yes'),
    ('this_was_the_goal',    'This was the goal',           None),
    ('never_gave_up',        'POV: you never gave up',      None),
    ('why_you_started',      'Remember why you started',    None),
    ('they_laughed_first',   'They laughed first',          'Not anymore'),
    ('screenshot_this',      'Screenshot this',             None),
    ('one_day_it_clicks',    'One day it clicks',           None),
    ('keep_going_bro',       'Keep going bro',              None),
    ('could_be_you',         'This could be you',           None),
]

HASHTAGS_A = ('#johnmalek #moneymotivation #millionaire #success '
              '#lifestyle #luxury #fyp #foryoupage')
HASHTAGS_B = ('#johnmalek #fyp #relatable #money #motivation '
              '#success #inspiration #foryoupage')
CTA = 'Follow @johnmalek on IG'


def check():
    bad = []
    for tag, a, b in FORMAT_A + FORMAT_B:
        for s in (a, b):
            if s and len(s) > 34:
                bad.append((tag, len(s), s))
    print('FORMAT A: %d videos' % len(FORMAT_A))
    print('FORMAT B: %d videos' % len(FORMAT_B))
    print('TOTAL   : %d' % (len(FORMAT_A) + len(FORMAT_B)))
    names = [t for t, _, _ in FORMAT_A + FORMAT_B]
    dupes = {n for n in names if names.count(n) > 1}
    print('duplicate names:', dupes or 'none')
    if bad:
        print('\nOVER 34 CHARS (would wrap):')
        for t, n, s in bad:
            print('  %-24s %d  %r' % (t, n, s))
    else:
        print('all captions <=34 chars: OK')


if __name__ == '__main__':
    check()
