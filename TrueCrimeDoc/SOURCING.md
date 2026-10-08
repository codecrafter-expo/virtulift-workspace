# Sourcing — the actual bottleneck

Editing is not the constraint. Fiverr sellers advertise "Dr Insanity style"
editing at $10 a video. Scripts in his style, $10. The edit is a commodity.

**What nobody can sell you is a cleared 90-minute case file.** Bodycam,
interrogation tape, 911 audio and trial exhibits for one case, all obtained,
all usable. That is the moat, and it is also the reason his cadence is
13.5 days ± 4.0 instead of a clean weekly slot.

If you want to beat him on consistency, this document is the part that matters.
Everything else in this repo is downstream of it.

---

## 1. Why his upload gaps look the way they do

Public-records turnaround is measured in weeks to months, and it is
unpredictable per request. If you request footage reactively — pick a case,
file, wait, publish — your upload calendar inherits the variance of a
government mailroom. A 6-day gap followed by a 20-day gap is exactly the
signature of reactive sourcing.

**The fix is inventory, not effort.** Keep 8–12 requests outstanding at all
times across staggered agencies and states. Arrivals then smooth into something
close to a Poisson process with a predictable mean, and you publish from a
backlog instead of from whatever just landed. `production.py` implements this.

This is the single highest-leverage change available to you, and it costs
nothing but organization.

## 2. Where the footage legally comes from

### Tier 1 — State public-records requests (the primary supply)

Police bodycam, dashcam, interrogation video and 911 audio are public records
in most US states. Quality of access varies enormously by state, and the
productive channels concentrate in the open ones.

Evidence this is what he does: of his four state-named titles, three name
**Florida**, **Texas** and **Utah** — all strong open-records jurisdictions.
That is not a coincidence of storytelling. It is where the footage comes from.

Highest-yield states, roughly in order:

| State | Statute | Notes |
|---|---|---|
| **Florida** | Ch. 119 F.S. ("Sunshine Law") | Broadest in the country. The reason Florida is over-represented in this entire genre. |
| **Texas** | Public Information Act, Gov't Code Ch. 552 | Bodycam addressed directly; 10-business-day response duty. |
| **Washington** | Public Records Act, RCW 42.56 | Strong, though redaction costs can be charged. |
| **Ohio / Georgia / Arizona / Nevada / Minnesota / Utah / Colorado** | various | All routinely release closed-case AV. |

**The exemption that shapes your whole calendar:** active criminal
investigations are exempt nearly everywhere (in Florida, § 119.071(2)(c)).
Records generally open up once prosecution concludes. So the format is
structurally a **closed-case format** — appeals exhausted or plea entered.
Do not build a schedule that assumes access to a live case.

### Tier 2 — Court records

Once video is admitted as a trial exhibit it is part of the public record.

- **PACER** (`pacer.uscourts.gov`) — federal dockets. Note: federal criminal
  trials are a small slice of this genre; most of your cases are state.
- State court e-filing portals and clerk of court offices — where the actual
  volume is. Request the exhibit list first, then the exhibits.

### Tier 3 — Agency press/PIO releases

Many departments publish "critical incident" briefing videos to their own
YouTube or newsroom. These are already cleared for public distribution and have
zero request latency — useful for filling calendar gaps, but everyone else has
them too, so they are commodity material.

### Tier 4 — Commercial licensing

Court TV / Law&Crime, Reuters and AP archives, Storyful, Jukin. Real money, but
instant and unambiguous. Worth it to protect a slot when the pipeline runs dry.

### Practical tooling

- **MuckRock** (`muckrock.com`) — files, tracks and archives public-records
  requests, and hosts a large library of *already-released* documents and media.
  Search it before filing; someone may have already done the waiting for you.
- **GovQA / NextRequest** — the portal software a large share of US agencies
  use. Learn both interfaces once.

## 3. The copyright question, stated accurately

Worth being precise here, because the internet is full of confident nonsense
about it:

- **17 U.S.C. § 105** removes copyright from works of the ***federal***
  government. It does **not** automatically apply to state, county or municipal
  agencies — and virtually all police bodycam is local, not federal.
- Whether a state or city can assert copyright in its own records **varies by
  state**. Many disclaim it or place records in the public domain by statute or
  case law; some do not.
- **Obtaining a record lawfully is not the same as holding a licence to it.**
  Those are separate questions and the answer to one does not settle the other.
- The backstop for this genre is **fair use** for news reporting, commentary and
  documentary — which is precisely why his description carries the "educational
  purposes", "transparency in government" and "newsworthy" language verbatim.
  That framing is load-bearing, not decoration.

**Get a media lawyer to review your first three videos.** One hour of counsel is
cheap against a channel that does 13M views a video and carries a Chime-scale
sponsor. I can build the pipeline; I can't give you the legal opinion, and you
should not treat the paragraphs above as one.

## 4. What not to source

Do not re-cut his videos, his script, his voice track or his thumbnails.
Two reasons, and the second is the one that bites:

1. Copyright exposure on his original creative contribution — the edit, the
   narration, the writing. The underlying footage may be public; **his cut of
   it is not.**
2. **YouTube's reused-content policy.** A channel built on re-uploading another
   creator's edit does not get monetized. So it fails on your own terms before
   it fails on his.

The format is free to take. The execution is not, and taking it doesn't pay.

## 5. Standing request template

File this against every closed case you shortlist. Adapt the statute citation
per state.

> **Re: Public records request — [CASE NAME / INCIDENT DATE / REPORT #]**
>
> Pursuant to [Chapter 119, Florida Statutes / Tex. Gov't Code Ch. 552 /
> RCW 42.56 / …], I request copies of the following records concerning the
> above matter, which I understand to be closed:
>
> 1. All body-worn camera footage from responding and investigating officers
> 2. All dashboard camera footage
> 3. All recorded custodial interviews and interrogations
> 4. All 911 call audio and CAD dispatch logs
> 5. The complete investigative case file, including incident and supplemental
>    reports
> 6. The evidence/exhibit list
>
> I request these in their original digital format. If any portion is withheld
> or redacted, please cite the specific statutory exemption per record.
>
> Please advise of any fees before processing if they exceed $[X].
> I am requesting these records as a member of the news media for publication;
> please advise whether a fee waiver applies.

Track every filing in `production.py` so latency becomes data you can plan
against rather than a surprise.
