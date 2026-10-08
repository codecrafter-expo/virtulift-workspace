# Trybe Brand API — connected 2026-08-25

Live key stored in `.env` as `TRYBE_API_KEY` (gitignored; `.env.example` is the committable
template). Verified with a real call — `GET /v1/creators` returns 200.

| | |
|---|---|
| Base URL | `https://api.jointrybe.com/v1` |
| Auth | `Authorization: Bearer tk_live_...` |
| Spec | `https://api.jointrybe.com/v1/openapi.json` (cached as `trybe-openapi.json`) |
| Docs | https://jointrybe.com/help/api-reference |
| Health | `https://api.jointrybe.com/health` (no auth) |

There is no link to this API from the jointrybe.com marketing site and no docs subdomain —
the spec URL above is the reliable source of truth for what exists.

## Gotcha: today is not queryable

`/creator-performance` rejects `end_date` later than **yesterday UTC** with a 400
`validation_error` — only complete days are queryable, so today is never available.

## Gotcha: Cloudflare blocks the default Python UA

`api.jointrybe.com` sits behind Cloudflare, which returns **403 error 1010
(`browser_signature_banned`)** for urllib's default `Python-urllib/3.x` User-Agent — with a valid
key. Any client here must send a real `User-Agent`; `trybe.py` sets one. `curl` works as-is.

## Client

`trybe.py` — stdlib only, read-only, auto-paginates on `next_cursor`.

```
python trybe.py creators                      # all enrolled creators
python trybe.py creator <creator_id>          # one creator + program enrollment + commission
python trybe.py performance [--start D --end D]   # GMV / earnings / conversions table
python trybe.py submissions [--status pending]
python trybe.py raw /creators --limit 5       # any endpoint, raw JSON
```

Add `--json` to any command for raw output instead of the table.

## Endpoints

Read: `/creators`, `/creators/{id}`, `/creator-performance`, `/submissions`, `/submissions/{id}`.

**There is no messaging endpoint.** Probed 2026-08-25: `/messages`, `/message`, `/conversations`,
`/chat`, `/threads`, `/notifications`, `/outreach`, `/invites`, `/campaigns`, `/programs` all 404,
and the spec's only "message" strings are error fields. Creator outreach cannot be automated
through this API — it has to go through the Trybe dashboard.

Write (**not implemented in `trybe.py`, deliberately**): `POST /submissions/{id}/approve`,
`/reject`, `/request-revision`. Approving a submission pays a creator — keep that human-gated in
the Trybe dashboard.

## State at connection (2026-08-25 21:5x UTC)

- **46 creators, all `active`**, all paying **16% of GMV**. 45 in program
  `Celeste L'amour Creator Core` (`a0f2efba-7b56-499f-a18b-5eebec42e465`), 1 in
  `Celeste L'Amour Ultrasculpt Tryout`.
- Two intake waves: 19 at ~02:28 UTC, 26 between 20:54–21:16 UTC (still arriving during this run).
- **0 submissions. $0 GMV, $0 earnings, 0 conversions, 0 ads** — nobody has produced yet.

## ⚠️ Live contradiction: 16% vs 10%

`CELESTE-BRIEF-V2.md:101` — the brief already in the creators' Drive folder as a PDF and Doc —
promises **"10% of sales you drive"**. The Trybe program every one of the 46 is enrolled in pays
**16% of GMV**. Pick one and make the other match:

- keep 16% → rebuild the brief (`build_pdf_v2.py`) and re-upload the PDF + Doc;
- keep 10% → change the commission rule in the Trybe dashboard *before* the first submission
  lands, since the enrolled terms are what actually pay out.

Unresolved either way is worse than either choice: creators are enrolled at one number and
reading another. This is separate from the `$39.95` vs `3 For $99` price conflict already
tracked in the program memory.
