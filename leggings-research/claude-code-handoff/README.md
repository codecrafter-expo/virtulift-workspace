# Claude Code: saved leggings ad research

Unzip this entire folder, open it as Claude Code's working directory, and say:

> Read CLAUDE.md and continue the cache-first leggings research with multiple agents. Finish the 15 unique-brand Product-focused hero and 15 unique-brand Social proof shortlists, then build format coverage across at least 30 distinct leggings brands. Preserve all original copy, media, evidence and search results locally. Research only; no image generation.

No external Python packages are required for the included tools. Python 3.10+ works on Windows/macOS/Linux. Keep the folder together: the gallery and lesson guide use relative image paths.

```text
python tools/library.py validate
python tools/library.py search --brand LSKD --limit 20
python tools/library.py search --text "reviews" --limit 40
python tools/library.py gallery
python tools/library.py download --ids AD_ID_1,AD_ID_2
```

Open `GALLERY.html` for the full imported cache and `checkpoint/GALLERY.html` for the current candidate shortlist. A browser can open these directly; no server is necessary. Use `references/FORMAT_GUIDE.html` for the illustrated lesson taxonomy. `PACKAGING_REPORT.json` gives the actual bundled counts and hashes. `brand-roster.json` is a research target list, not 30 verified winning brands.

API usage requires the operator to set `FOREPLAY_API_KEY` securely in the environment first. A POSIX-shell example of a **credential-free** brand request is below; PowerShell users can pass the same JSON as a single-quoted argument (legacy PowerShell quoting may require a JSON argument file or invoking from Claude's Python tool):

```text
python tools/library.py fetch brand --params '{"brand_ids":"Cz7WJ8k25JpNTblixTv6","display_format":"image","languages":"English","order":"longest_running","limit":100,"running_duration_min_days":60}' --gap 'Reviewed local LSKD records; need the next unreviewed page for aggregate social proof'
```

Check existing raw responses first: the example page may already be in the imported cache. The hashed request cache covers new tool-managed calls; older imports are stored by source filename and must also be checked before fetching. Never infer that cache-miss in the hashed folder means the query has not previously been run.

`library.json` retains all imported results, including irrelevant broad-search matches. Original copy is never rewritten. The API field `description` is primary text, while a separate Meta link description is unavailable in the observed schema. Run duration is a performance proxy, not proof of sales or profit. Images and course frames are private research references; the package does not grant ownership or permissions for publication.
