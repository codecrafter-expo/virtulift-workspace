"""Write the index a person reads before opening 255 images.

The two populations are at different stages of the same process, and an index
that flattened them into one list would be the single most misleading thing in
this folder - so the status is in every row, not just the heading.

Usage: review_index.py REVIEWDIR
"""
import os, sys, json, collections, html

BATCH = {"batch2-garment": ("Batch 2 - garment band", "confirmed"),
         "batch1-resweep": ("Batch 1 - re-sweep of delivered renders", "UNVERIFIED")}


def clip(s, n):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[:n - 1] + "…"


def table(items, verified):
    out = ["| frame | reported range | reviewer | where | image |",
           "|---|---|---|---|---|"]
    for it in sorted(items, key=lambda q: q["frame"]):
        out.append("| %d | f%d-%d | %s | %s | [%s](%s) |"
                   % (it["frame"], it["f0"], it["f1"], it["conf"] or "-",
                      clip(it["where"], 90), it["img"], it["img"]))
    return out


def md(dirpath, items, title, status, intro):
    byrank = collections.defaultdict(list)
    for it in items:
        byrank[it["rank"]].append(it)
    L = ["# %s" % title, "",
         "**%d sighting(s) over %d video(s).**" % (len(items), len(byrank)), "",
         intro, "",
         "Each image is two panels. Left: the whole frame, with the garment region",
         "boxed in yellow" + (" and the verifier's own box in red." if status == "confirmed"
                              else "."),
         "Right: that region at 3x, nearest-neighbour - no smoothing, because a",
         "resampler invents exactly the kind of small structure being judged here.",
         ""]
    for rank in sorted(byrank):
        g = byrank[rank]
        L += ["## Rank %d - `%s`" % (rank, g[0]["vid"]), ""]
        said = clip(g[0]["what"], 300)
        if said:
            L += ["> " + said, ""]
        L += table(g, status == "confirmed")
        if status == "confirmed":
            r = clip(g[0].get("reason", ""), 500)
            if r:
                L += ["", "<details><summary>verifier's reasoning (first sighting)</summary>",
                      "", r, "", "</details>"]
        L += [""]
    open(os.path.join(dirpath, "INDEX.md"), "w", encoding="utf-8").write("\n".join(L))


def page(root, data):
    """One scrollable page, because 255 files is not a review."""
    P = ["<!doctype html><html><head><meta charset='utf-8'>",
         "<title>Halara mark review</title>",
         "<style>",
         "body{background:#14161a;color:#dfe3e8;font:14px/1.5 system-ui,sans-serif;margin:0;padding:24px}",
         "h1{font-size:20px;margin:0 0 4px}h2{font-size:16px;margin:28px 0 8px;color:#ffd479}",
         "h3{font-size:14px;margin:20px 0 6px;color:#9fd0ff;font-weight:600}",
         ".note{background:#1d2027;border-left:3px solid #ffd479;padding:10px 14px;margin:14px 0;border-radius:3px}",
         ".bad{border-left-color:#ff8f6b}",
         ".card{display:inline-block;margin:0 10px 16px 0;vertical-align:top;max-width:520px}",
         ".card img{max-width:520px;border:1px solid #2b3039;border-radius:3px;display:block;cursor:zoom-in}",
         ".card img.z{max-width:none;cursor:zoom-out}",
         ".cap{font-size:12px;color:#9aa3ad;padding:4px 2px}",
         ".tag{display:inline-block;font-size:11px;padding:1px 6px;border-radius:9px;margin-right:6px}",
         ".ok{background:#1e3a26;color:#8fe0a4}.un{background:#3a2a1e;color:#ffb37a}",
         ".shipped{background:#4a1d1d;color:#ff9b8a;font-weight:700}.rej{background:#23262c;color:#7c8694}",
         ".sure{color:#ffd479}.possible{color:#8d96a0}",
         "</style></head><body>",
         "<h1>Halara mark review</h1>",
         "<div class='note'>Click any image to see it at full size. Left panel: whole frame, "
         "garment region in yellow, verifier's box in red where there is one. "
         "Right panel: that region at 3x, nearest-neighbour.</div>"]
    for key, (title, status) in BATCH.items():
        items = data["batch2" if key.startswith("batch2") else "batch1"]
        cls = "note" if status == "confirmed" else "note bad"
        if status != "confirmed":
            n_ship = sum(1 for i in items if i.get("status") == "SHIPPED")
            n_rej = sum(1 for i in items if i.get("status") == "rejected")
            n_un = sum(1 for i in items if i.get("status") == "UNVERIFIED")
        blurb = ("Verified: a second agent re-examined each of these at full resolution "
                 "against the source video and confirmed the mark is really there. The box "
                 "is a separate claim and about half of them measured badly, so judge the mark, "
                 "not the box."
                 if status == "confirmed" else
                 "<b>%d CONFIRMED unremoved marks on renders that have already been "
                 "delivered</b>, %d rejected, %d not yet judged. The verify stage runs behind "
                 "the look stage, so the confirmed count will grow. A rejected row is good news: "
                 "on an already-de-branded render a small bright mark can be the repair itself, "
                 "and that is what the verify pass tells apart." % (n_ship, n_rej, n_un))
        P += ["<h2>%s &mdash; %d sighting(s)</h2>" % (html.escape(title), len(items)),
              "<div class='%s'>%s</div>" % (cls, blurb)]
        byrank = collections.defaultdict(list)
        for it in items:
            byrank[it["rank"]].append(it)
        for rank in sorted(byrank):
            order = {"SHIPPED": 0, "UNVERIFIED": 1, "rejected": 2, "confirmed": 0}
            g = sorted(byrank[rank],
                       key=lambda q: (order.get(q.get("status"), 1), q["frame"]))
            P.append("<h3>Rank %d &mdash; %s &mdash; %d sighting(s)</h3>"
                     % (rank, html.escape(g[0]["vid"]), len(g)))
            for it in g:
                st = it.get("status", status)
                tag = {"confirmed": "<span class='tag ok'>confirmed</span>",
                       "SHIPPED": "<span class='tag shipped'>SHIPPED WITH LOGO</span>",
                       "rejected": "<span class='tag rej'>rejected</span>",
                       }.get(st, "<span class='tag un'>unverified</span>")
                P.append(
                    "<div class='card'><img loading='lazy' src='%s/%s' "
                    "onclick='this.classList.toggle(\"z\")'>"
                    "<div class='cap'>%s frame %d &middot; <span class='%s'>%s</span><br>%s</div></div>"
                    % (key, it["img"], tag, it["frame"],
                       "sure" if it["conf"] == "sure" else "possible",
                       html.escape(it["conf"] or "-"), html.escape(clip(it["where"], 120))))
    P.append("</body></html>")
    open(os.path.join(root, "index.html"), "w", encoding="utf-8").write("\n".join(P))


if __name__ == "__main__":
    root = sys.argv[1]
    data = json.load(open(os.path.join(root, "_items.json"), encoding="utf-8"))
    md(os.path.join(root, "batch2-garment"), data["batch2"],
       "Batch 2 - garment band - confirmed marks", "confirmed",
       "Every row here was seen by a reviewer on the sweep pages and then re-examined "
       "at full resolution by a second agent working from the source video, which "
       "confirmed the mark. 87 further sightings were examined the same way and "
       "rejected; they are not in this folder.")
    md(os.path.join(root, "batch1-resweep"), data["batch1"],
       "Batch 1 - re-sweep of delivered renders - FIRST PASS, NOT VERIFIED", "UNVERIFIED",
       "**Nothing has verified these.** They are first-pass reports from re-reading the "
       "20 renders already delivered, through the rebuilt sweep. On a render that was "
       "already de-branded, a small bright mark can be an unremoved logo OR the repair "
       "itself - telling those apart is the verify pass, which is queued in the review "
       "still running. Treat every row as a question, not a finding.")
    page(root, data)
    print("wrote INDEX.md x2 and index.html under", root)
