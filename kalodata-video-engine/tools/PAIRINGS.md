# Which sweep and which grouping go with which accept file

Three numbers have to agree before anything is painted: the accept file names GROUP
indices, the groups file turns a group index into CHAIN indices, and the sweep file turns
a chain index into the frames and positions that get erased. Mix two batches and the
painter runs happily, reports no error, and erases whatever those indices happen to hit
in the other batch's sweep.

That happened: `accept_g.json` was run against `groups_r60.json` + `sweep_r60/`, which
exist, cover the same videos and have no index overflow. Group 0 of
`7600168647008587038` resolved to a different set of chains entirely, and 24 delivered
files were rebuilt from it before the mismatch showed up in an audit.

| accept | groups | sweep | videos |
|---|---|---|---|
| `accept_g.json`  | `groups_0.66.json` | `sweep2/`   | 60 (24 carriers) |
| `accept_b4.json` | `groups_b4.json`   | `sweep_b4/` | 20 (8 carriers)  |
| `accept_b5.json` | `groups_b5.json`   | `sweep_b5/` | 20 (8 carriers)  |

The `*_r*` files (`groups_r60`, `sweep_r60`, `groups_rb4`, `sweep_rb4`, `sweep_r`) are
later re-sweeps of the carriers alone, at a different floor. Their chain numbering is
their own. No accept file in this directory was reviewed against them.

## How to check a pairing in one command, rather than trusting the table

Resolve an accepted group to its chains and read their frame ranges back. They have to
land where the review said the mark was. Two that are known:

    7664509981424667917  accept_g  g0 -> chain 0 at f362-418
    7701010234139217183  accept_b4 g1 -> chain 1 at f62-75   (the cut is at f76)

```
python -c "
import json,sys
v,gf,sw,gi = sys.argv[1:5]
g=json.load(open(gf))[v]; t=json.load(open(sw+'/'+v+'.json'))['tracks']
ids=[int(c) for c in (g[int(gi)] if isinstance(g,list) else g[gi])]
print([(i,t[i]['f0'],t[i]['f1']) for i in ids[:6]])
" 7664509981424667917 groups_0.66.json sweep2 0
```

An index that overflows the track list is the easy case and raises. The dangerous case is
the one that resolves.
