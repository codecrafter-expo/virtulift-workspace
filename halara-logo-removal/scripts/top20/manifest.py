"""Final per-video treatment, after human review of every paint list.

Track sources differ on purpose:
  verified  - paint lists I reviewed frame-by-frame earlier today (26 contact sheets)
  retrack   - new lists, QC'd by eye in this run
  none      - review found no Halara logo in the footage; nothing to paint
"""
import os
PRIOR = r"%s" % os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MANIFEST = {
 "7579050132944014605": {"rank":1,  "track": os.path.join(PRIOR,"track9_B2.json"), "src":"verified"},
 "7561198947209973022": {"rank":2,  "track": None, "src":"none"},
 "7572072268587715895": {"rank":3,  "track": os.path.join(PRIOR,"track9_C.json"),  "src":"verified"},
 "7575311573435092255": {"rank":4,  "track": None, "src":"none"},
 "7572614249713831199": {"rank":5,  "track": None, "src":"none"},
 "7588232373490158879": {"rank":6,  "track": None, "src":"none"},
 "7574625623411264798": {"rank":7,  "track": None, "src":"none"},
 "7550412285655764279": {"rank":8,  "track": None, "src":"none"},
 "7549302586478791966": {"rank":9,  "track": None, "src":"none"},
 "7442724689773858078": {"rank":10, "track": "RETRACK", "src":"retrack"},
 "7577221092314451231": {"rank":11, "track": "RETRACK", "src":"retrack"},
 "7663103314921327903": {"rank":12, "track": None, "src":"none"},
 "7571680182533229837": {"rank":13, "track": None, "src":"none"},
 "7571281505339706654": {"rank":14, "track": None, "src":"none"},
 "7572726480719875341": {"rank":15, "track": "RETRACK", "src":"retrack"},
 "7601616411261275447": {"rank":16, "track": "RETRACK", "src":"retrack"},
 "7602366880669617438": {"rank":17, "track": None, "src":"none"},
 "7533800861458320695": {"rank":18, "track": None, "src":"none"},
 "7625049757303524622": {"rank":19, "track": None, "src":"none"},
 "7573443558061919502": {"rank":20, "track": os.path.join(PRIOR,"track9_A.json"),  "src":"verified"},
}
