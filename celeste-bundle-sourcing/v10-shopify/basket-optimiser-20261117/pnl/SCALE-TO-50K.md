# Getting to $50,000 a month at the 13–22 December rate

Sessions are from ShopifyQL, **human only and with The Bronx excluded** (your own
traffic). Orders are binned by store time so they fall in the same days the session
figures do. 22 December was still running when this was measured.

## The base period

| | |
|---|---:|
| Sessions (10 days) | 857 |
| Orders | 24 |
| **Conversion rate** | **2.80%** |
| Average order value | $34.00 |
| Revenue per session | **$0.9520** |
| Gross margin | 58.4% |
| Profit per session | $0.5557 |
| Sessions per day, actual | 86 |

## The answer

| | 30-day month | 31-day month |
|---|---:|---:|
| **Sessions needed** | **52,519** | **52,519** |
| **Sessions per day** | **1,751** | **1,694** |
| Orders needed | 1,471 | 1,471 |
| Orders per day | 49.0 | 47.4 |
| Leggings shipped | 2,574 | 2,574 |
| Revenue per day | $1,666.67 | $1,612.90 |
| Fulfilment cost per day | $693.88 | $671.49 |
| **Profit per day** | **$972.79** | **$941.41** |
| **Profit for the month** | **$29,183.72** | **$29,183.72** |

After payment processing (4.6% of revenue, a floor — one order carries no fee
record): **$896.58 per day, $26,897.29 for the month**.

That is **20x your current traffic** — 86 sessions a day today, 1,751 needed.

## How much to trust 2.80%

24 conversions is a small sample. The 95% confidence interval is **1.89% to 4.13%**,
and the traffic requirement moves by more than twofold across it:

| If the true rate is | Sessions needed | Per day (30) |
|---|---:|---:|
| 1.89% (low end) | 77,860 | 2,595 |
| **2.80% (measured)** | 52,519 | 1,751 |
| 4.13% (high end) | 35,584 | 1,186 |

So plan on **1,200–2,600 sessions a day**, not a single figure.

## The part that decides whether this works

**Your traffic is organic, not paid.** Over the same window:

| Source | Sessions |
|---|---:|
| social → instagram | 650 |
| direct | 181 |
| search → google | 18 |
| social → facebook | 4 |
| other | 4 |

Exactly **one** session carried a paid campaign (`Interest Testing`,
`Facebook_Instream_Video`). 542 arrived tagged `utm_source=ig / utm_medium=social`
with no campaign at all — that is the organic posting, not an ad. Sessions ran at
4–43 a day through early December and jumped to 181 on the 13th, which lines up
with the scheduler rather than with spend.

That is why the profit figures above carry no ad cost: **there is almost none to
charge.** It also means the constraint on getting to $50,000 is content output and
reach, not budget. 20x the sessions means roughly 20x the organic reach.

### If you tried to buy the traffic instead

| | |
|---|---:|
| Most you can pay per session before breakeven | **$0.5557** |
| CTR required at this account's $63 CPM | **11.3%** |
| Realistic CTR | 1–2% |

| At this CTR | A session costs | Versus the $0.5557 it earns |
|---|---:|---:|
| 1% | $6.30 | **11.3x too much** |
| 2% | $3.15 | **5.7x too much** |

Paid acquisition does not work at this AOV and margin — it is **5.7x short**. To make
it work, profit per session has to reach about $3.15 against today's $0.5557, which
means moving conversion rate, AOV or margin — not spend.

**AOV is the obvious lever.** At $34.00 it is the weakest input in the model, and the
P&L shows why: margin falls from 67% on a single-pair order to 43% on a three-pair
one, because the multi-buy ladder discounts faster than pack sourcing saves.
Raising AOV *without* deepening the discount would lift revenue per session and the
traffic requirement would fall with it.

---

Rebuild: `python -I pnl/scale_to_50k.py && python -I pnl/make_scale_report.py`
