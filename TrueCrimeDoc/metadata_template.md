# Description & metadata template

Structure lifted from his current top video, in his order. Items 2–5 are the
fair-use and accuracy posture that keeps a channel carrying graphic police
material monetized. They are load-bearing. Do not drop them to save space.

---

## Description

```
[SPONSOR READ — 1–2 sentences + tracking link. Leave this block empty until
you actually have a sponsor; do not fake one.]

This video was made for educational purposes only. The video is presented to
provide genuine footage of police incidents to promote transparency in
government while providing educational, informative and newsworthy content
allowing viewers to examine and assess public safety material.

This is a fact-checked documentary using authoritative sources. We are
committed to accuracy in every case we cover. Because videos cannot be updated
after publication, any corrections, clarifications, or new information will be
documented on our official corrections page: https://corrections.[YOURDOMAIN]/

Sources for this case:
- [Agency] records request #[N], released [DATE]
- [Court], Case No. [DOCKET] — [document]
- [ME/Coroner report, if cited]

[SPONSOR LEGAL DISCLOSURES, if any]
```

**Wording note.** The second paragraph is quoted from his description because
it is a well-constructed statement of the four fair-use-relevant purposes
(educational, informative, newsworthy, government transparency). Boilerplate
legal framing of this kind is about as far from protected creative expression
as text gets — but if you want to be beyond argument, have your lawyer write
you an equivalent paragraph during the review recommended in `SOURCING.md`.

## The corrections page

He runs `corrections.drinsanity.com` as a standing subdomain. Most imitators
skip this. Do not skip it — it is cheap and it does three jobs:

1. A published video can't be edited. Errors are otherwise permanent.
2. It is concrete evidence of the "fact-checked, authoritative sources" claim,
   which is exactly the posture that supports the educational-use framing.
3. It is the difference between a channel and an aggregator, to viewers and to
   sponsors. Chime-scale advertisers diligence this.

A single static page with dated entries is enough. Ship it before video one.

## Title

Run every candidate through the engine. Ship nothing under 80.

```bash
python title_engine.py --score "Your Title Here"
```

Hard constraints it enforces (15/15 compliance in his sample):
45–59 characters, 7–10 words, Title Case, no punctuation or emoji, no victim or
defendant proper name, never a question.

## Thumbnail

Not measurable from RSS — **verify this against 10 of his videos before you
commit a template.** From the format's logic, the thumbnail must show the
concrete object the title names. That is why Rule 3 rejects abstract horror:
"Head Inside Garbage Bag" gives the thumbnail a subject, "gruesome discovery"
does not. Title and thumbnail are designed as one unit.

## Publish slot

His last three uploads: 19:00:18, 19:00:16, 19:00:20 UTC. He is moving onto a
fixed 19:00 UTC slot right now, after two years of scattered times.

Pick a *different* hour and own it — `production.py --calendar` defaults to
Thursday 17:00 UTC. Consistency of slot is the cheapest trust signal on the
platform and he has only just started buying it.

## Tags & chapters

- Chapters matter on 45–120 minute runtimes. Mark incident, response,
  investigation, interrogation, resolution at minimum.
- Tags carry little weight now; title, thumbnail and retention carry the video.
  Don't spend time here.
