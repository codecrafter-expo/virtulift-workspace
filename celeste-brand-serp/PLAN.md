# Celeste L'Amour — Brand SERP Program

**Generated:** 2026-09-24 · 15 agents, 7 dimensions, each adversarially verified (51 claims overturned)

> Read [baseline/2026-09-24-baseline.md](baseline/2026-09-24-baseline.md) first — it is the before-snapshot
> every checkpoint in Phase 7 diffs against.

---

## The verdict

Alo and Halara look like brands on Google because Google has resolved them as entities — corroborated by Wikipedia, Wikidata, real press, verified social profiles and a clean, coherent domain. Celeste has none of that, and worse, the domain is actively teaching Google the wrong things: I confirmed live today that celestelamour.com has no favicon at all (/favicon.ico is a 404 and there is no rel="icon" tag anywhere), no meta description (zero occurrences of name="description"), an Organization schema whose sameAs is literally six empty strings, no About page (/pages/about 301s to the homepage), and ~45 verbatim scraped articles from seven college-admissions publishers still returning HTTP 200. On top of that the homepage publishes FAQ markup promising free exchanges and a $125 shipping threshold that its own refund and shipping policies contradict. What is realistically winnable: the circular brand icon, a real controlled snippet, correct product/merchant markup, and eventually sitelinks. What is not: a knowledge panel, an AI Overview, People Also Ask, or Alo's map pack — those are algorithmic outputs or need physical retail, and nobody can promise them. The honest framing is that this program makes the brand eligible and removes the things currently disqualifying it; Google decides the rest.

### Root cause

The domain is a liability before it is an asset: ~45 verbatim scraped articles from seven publishers (still live, still in the sitemap, still carrying another company's phone number and byline), eleven competitor-trademark collection URLs with two linked from the homepage, and machine-readable false policy claims — so the largest, most coherent content signal on an activewear domain is college-admissions spam plus Halara and Gymshark, and no amount of schema can build a brand entity on top of that.

---

## What is actually winnable

| Feature | Verdict | Timeframe |
|---|---|---|
| Circular brand icon (favicon) replacing the generic globe in the brand result | **winnable** | Ship in under an hour; appears 2-6 weeks after Google recrawls the homepage |
| A controlled, category-bearing snippet under the brand result | **winnable** | Ship in minutes; live in Search within days to ~3 weeks |
| Site name rendering as 'Celeste L'Amour' in the result header | **winnable** | Already correct |
| Product rich results / merchant listing eligibility on the 354 PDPs | **winnable** | 2-4 weeks of work, eligibility within weeks of deploy |
| Expanded sitelinks block (up to ~6 links) | **possible** | 3-6+ months after the cleanup, if at all |
| Google Merchant Center Brand Profile | **possible** | Check quarterly once the entity resolves; not self-serve today |
| AI Overview that describes Celeste L'Amour instead of L'amour Nails & Spa | **unlikely** | 6+ months, conditional on off-site corroboration |
| Brand knowledge panel | **unlikely** | Not plannable |
| 'Nearby places' map pack like Alo's | **not-controllable** | Never, as currently structured |
| People Also Ask questions about the brand | **not-controllable** | n/a |
| FAQ rich results | **not-controllable** | n/a |
| Removing 'Did you mean: celeste l'amour' and the nail-salon hijack | **possible** | 6-12 months, indirect only |

<details><summary>Why, for each</summary>

**Circular brand icon (favicon) replacing the generic globe in the brand result** — _winnable_

Verified live: zero rel="icon" tags on the homepage and /favicon.ico returns 404, 0 bytes. This is the one target feature with a hard mechanical prerequisite that is currently unmet. Google's current spec wants a square that is a multiple of 48px (96x96 is the practical target), on the homepage, crawlable. Caveat in Google's own words: a favicon is not guaranteed to appear even when every guideline is met.

**A controlled, category-bearing snippet under the brand result** — _winnable_

Verified live: the homepage has zero meta description tags, so Google is scraping body copy (the 'Celeste means of the sky' etymology paragraph) which contains no product words. Writing one is a Shopify Preferences field. Google may still rewrite it, but right now there is nothing to choose from.

**Site name rendering as 'Celeste L'Amour' in the result header** — _winnable_

og:site_name is already 'Celeste L’Amour' and the title matches. This is the one thing the site already does as well as Alo and Halara. Do not spend effort rewriting the homepage title for the brand query.

**Product rich results / merchant listing eligibility on the 354 PDPs** — _winnable_

PDP Product schema already exists and correctly omits aggregateRating. Adding itemCondition, an accurate MerchantReturnPolicy and real shipping rates makes it eligible. This is the highest-certainty structured-data win available and it is independent of entity recognition.

**Expanded sitelinks block (up to ~6 links)** — _possible_

Google states plainly that sitelinks are automated with no submission mechanism and no markup. The only levers it names are informative titles and headings, logical structure with links to important pages, concise internal anchor text, and avoiding repetition. Celeste fails three of those four today (58 of 60 collections have no SEO title, six duplicate collection clusters, two best-seller URLs linked from the homepage). Fixing them improves the raw material. The count is also chosen per query and per device — you cannot engineer 'exactly six'.

**Google Merchant Center Brand Profile** — _possible_

It is claimed by searching your exact business name and clicking a 'Manage this brand profile' box that only appears if Google has already generated an eligible profile. For a brand whose exact-name query returns 'Did you mean' and a Bronx nail salon, there is nothing to claim yet. It is the same algorithmic entity gate as the knowledge panel with a management UI attached, not an independent route. Set up Merchant Center anyway for product surfaces — but only after the policy contradictions are fixed.

**AI Overview that describes Celeste L'Amour instead of L'amour Nails & Spa** — _unlikely_

Google documents that there is no markup, no file and no schema that makes a site eligible for AI Overviews — only being indexed and snippet-eligible. Halara's AI Overview is a near-verbatim paraphrase of its Wikipedia lead. Celeste has no Wikipedia article and no independent press, so there is no corroborated source for a model to ground on. Publishing a clear self-description on a real About page is the only on-site substitute, and it is a necessary condition, not a trigger. AI Overviews are also non-deterministic across sessions, so a single observation is an anecdote, not a metric.

**Brand knowledge panel** — _unlikely_

Google generates panels automatically when the Knowledge Graph is confident about an entity; they cannot be requested, purchased, or triggered by markup, and the 'claim' button only appears on a panel that already exists. Most single-brand Shopify stores never get one. Plan as if this will not happen; treat a clean branded result with a logo and sitelinks as the realistic ceiling.

**'Nearby places' map pack like Alo's** — _not-controllable_

That block is Google Business Profile output from verified physical retail. GBP explicitly excludes brands, organizations and other online-only businesses, and prohibits PO boxes and virtual offices. Attempting it with the Chicago unit address risks a suspension attached to the same Google account you need for Search Console and Merchant Center.

**People Also Ask questions about the brand** — _not-controllable_

PAA is demand-side and generated from query behaviour plus content extraction. FAQPage markup has never produced it, and FAQ rich results are fully deprecated. Publishing genuinely useful question-shaped pages is the only influence, and it is indirect.

**FAQ rich results** — _not-controllable_

Google removed the feature from Search in May 2026 and dropped the Search Console report, Rich Results Test support and API support through mid-2026. The existing FAQPage block earns nothing and currently carries false consumer-policy claims.

**Removing 'Did you mean: celeste l'amour' and the nail-salon hijack** — _possible_

There is no lever on the spelling-suggestion layer — it is driven by query logs and language models, not by your markup. It resolves only as a side effect of your brand becoming the dominant, higher-confidence entity for that two-token string, which is driven by branded search volume and off-site corroboration. Do not let anyone sell alternateName as the fix for this.

</details>

---

## The program

### Phase 1 — Instrument and take a baseline

**Goal:** Establish who currently holds your Search Console property, whether a manual action exists, and a dated before-snapshot so every later change is attributable.

**Duration:** Half a day of work, plus up to 48h for DNS propagation

**Why it sits here:** This comes first because it changes nothing and blocks nothing, but without it you can never prove the program worked, and you may be about to delete pages while a third party watches your Search Console. It runs in parallel with Phase 2 — do not let it gate the deletions, which are defensible on copyright grounds regardless of what Search Console says.

#### 1.1 Capture a dated baseline snapshot of the brand SERP and the site's current state

- **Where:** New folder C:\Users\keita\OneDrive\Desktop\celeste-brand-serp\baseline\2026-09-24\
- **How:** Logged-out Chrome, US location, google.com. Full-page screenshot of each of: celeste lamour / celeste l'amour / celestelamour / celestelamour.com / celeste lamour leggings / celeste lamour reviews / is celeste lamour legit / who owns celeste lamour / site:celestelamour.com / site:celestelamour.com/blogs. For each record: does the brand rank #1, exact title and snippet text, globe vs logo, sitelinks (or 'none'), AI Overview verbatim text and which entity it describes, PAA questions, what the Images block shows. Record the site: count as a screenshot only, never as a metric (the operator does not query the primary index). Repeat queries 1-4 on Bing. Save the baseline.json template from codeArtifacts alongside.
- **Needs:** None
- **Done when:** The folder exists with one screenshot per query and a populated baseline.json; re-running the same script in 30 days produces a folder that diffs cleanly against it.

#### 1.2 Verify your OWN Search Console property as a Domain property via DNS TXT

- **Where:** search.google.com/search-console > Add property > Domain > celestelamour.com; then Shopify Admin > Settings > Domains > celestelamour.com > DNS settings > Add custom record (TXT, name @)
- **How:** Use Domain, not URL-prefix: it covers www, non-www, http, https and all subdomains, and it cannot be silently de-verified by someone editing the theme. Add a NEW TXT record, do not edit an existing one or you will break email and Facebook verification. Wait up to 48h, then Verify. Use a Google account you personally own and intend to keep, not a staff or agency account.
- **Needs:** Shopify Admin (Settings > Domains) or the registrar if the domain is not Shopify-managed, plus a Google account
- **Done when:** The property shows as verified and the Performance report loads data.

#### 1.3 Audit who else is verified, and check Manual Actions

- **Where:** Search Console > Settings > Ownership verification and Users and permissions; Search Console > Security & Manual Actions > Manual actions
- **How:** I confirmed live that the homepage carries <meta name="google-site-verification" content="Fbovc5mBzSzsSQ3-bLHp57Pzv7HufA59yhZqwiNtvyY"> plus GA4 G-ZDY137ZMH2 and a facebook-domain-verification tag. That token proves someone generated one at some point; it does NOT prove a live property exists or who holds it. The Ownership verification screen is the only thing that answers it. If a third party is listed, remove them AND their verification method — removing only the meta tag does nothing if they also verified by DNS, file, GA or Tag Manager. Then read the whole Manual actions report and screenshot whatever label appears; do not go looking for one specific string (the current report uses 'Major spam problems' and 'Site abused with third-party spam', there is no longer a 'Pure spam' label). A manual action is frequently partial and its absence is not an all-clear, because most scaled-content enforcement is algorithmic.
- **Needs:** Verified Search Console property
- **Done when:** You have a screenshot of the Ownership verification list, the Users list, and the Manual actions report, and you can name every party with access.

#### 1.4 Export current /blogs/ performance, with an explicit fallback

- **Where:** Search Console > Performance > Pages, filter contains /blogs/, 16 months, export CSV
- **How:** Google does not backfill performance data for a property that was not previously verified, so this export will very likely be EMPTY. Do not let that block Phase 2. Fallback: use Shopify's own analytics (run-analytics-query / ShopifyQL) for landing-page sessions and attributed revenue per URL over the last 12 months, which you already have access to. If neither shows material traffic on a scraped URL, delete it.
- **Needs:** Search Console, plus Shopify analytics
- **Done when:** Either a CSV exists in the baseline folder, or a written note in decisions.md recording that no pre-verification data exists and the Shopify session data showed under N sessions per URL.

#### 1.5 Verify Bing Webmaster Tools by importing the Search Console property

- **Where:** bing.com/webmasters > Import from Google Search Console
- **How:** One click once GSC is verified; sitemap and settings carry over. This gives a second, independent index-count and impression series, and Bing's index feeds Copilot and several AI answer surfaces. Also enable IndexNow (Shopify has native support) so deletions are signalled immediately.
- **Needs:** A Microsoft account plus the verified GSC property
- **Done when:** Bing Webmaster Tools shows celestelamour.com verified and the sitemap submitted.

#### 1.6 Confirm the store is indexable at all, and that no second hostname is competing

- **Where:** Live HTTP checks plus a site: query on celestelamour.myshopify.com
- **How:** Check robots.txt for anything disallowing Googlebot, OAI-SearchBot or PerplexityBot, and grep the head for nosnippet / noindex / max-snippet directives left behind by an app. Separately confirm celestelamour.myshopify.com is not indexed and its canonicals point at the custom domain — a crawlable myshopify hostname duplicating the whole catalogue is a classic Shopify brand-SERP contaminant. Do NOT add Disallow rules for the paths you are about to delete: a blocked URL cannot be crawled, so Google never sees the 404 and the deindexing stalls indefinitely.
- **Needs:** None for reading; Shopify theme access if robots.txt.liquid needs editing
- **Done when:** robots.txt is confirmed clean, no nosnippet directives are present on the homepage, and a site: query on the myshopify hostname returns nothing.

---

### Phase 2 — Remove the liabilities

**Goal:** Get the scraped content, the competitor trademarks and the false consumer claims off the domain — because each of them is a legal exposure first and an SEO problem second.

**Duration:** 2-3 days

**Why it sits here:** This precedes all entity work for three reasons, and crawl budget is not one of them. First, liability: 45 verbatim copies from seven publishers is copyright infringement and a Shopify repeat-infringer risk that can terminate this store and every other store the same merchant operates; 'free exchanges' you do not offer is a deceptive-practice exposure judged against your own published refund policy. Second, Google assesses quality across a site, and the spam-to-commerce blog ratio is roughly 45:2. Third and most practically: if you publish new schema first and the SERP does not improve, you will not know whether the schema failed or the spam is still suppressing you. Remove the confound before you measure the fix.

#### 2.1 Archive every scraped article before deleting anything

- **Where:** C:\Users\keita\OneDrive\Desktop\celeste-brand-serp\evidence\
- **How:** Save raw HTML of all ~45 URLs plus screenshots of the byline conflict (the fabricated 'Victoria Lamar' byline above retained text reading 'Posted by Christine Sarikas'). Keep the CSV mapping each stolen article to its source publisher — each page still emits the victim's own rel=canonical, which is both how the inventory was built and machine-readable evidence. blogDelete has no undo, Google's reconsideration process asks for examples of what you removed, and counsel will want the copies. Confirmed victims: prepscholar.com (26), collegetransitions.com (7), collegeessayguy.com (5), collegeadvisor.com (3), ivycoach.com (2), shemmassianconsulting.com (1), crimsoneducation.org (1).
- **Needs:** None (public URLs)
- **Done when:** Every URL in the inventory CSV has a saved .html file on disk and the byline screenshots exist.

#### 2.2 Phrase-check the three 'keeper' articles before saving them

- **Where:** Any search engine, exact-phrase queries in quotes
- **How:** 'No foreign canonical' means the scrape was sloppier, not that the article is original. With 45 of 50 confirmed stolen, the prior is poor. Run three or four distinctive sentences from each keeper in quotes. Also note /blogs/verbs-list/fleece-shapewear-a-winter-fashion-revolution emits JSON-LD with author name '5K20RB-1R' — the myshopify subdomain presented as a human author, which is the same deceptive-authorship defect. If a keeper turns up elsewhere, it dies with the blog. If it survives, fix the author field before migrating it.
- **Needs:** None
- **Done when:** Each of the three keepers is either cleared in writing or added to the delete list.

#### 2.3 Move any surviving keepers to a new blog, one at a time

- **Where:** Shopify Admin > Content > Blog posts; or Admin GraphQL articleUpdate
- **How:** Create a blog with handle 'journal'. Move ONE article first and confirm the new URL resolves and the old one 404s before moving the rest — Shopify's ArticleUpdateInput exposes blogId but does not document cross-blog reassignment, and it also exposes redirectNewHandle which may handle part of the redirect. Then create the 1:1 301s manually at Online Store > Navigation > URL Redirects. Note that a blog-level handle change does NOT auto-create per-article redirects, so build these by hand.
- **Needs:** Shopify Admin, or the Admin API token (write_content confirmed present)
- **Done when:** Each keeper resolves at /blogs/journal/<slug> and its old /blogs/verbs-list/<slug> either 301s or 404s as intended.

#### 2.4 Delete the entire /blogs/verbs-list blog and let every URL 404

- **Where:** Shopify Admin > Content > Blog posts > Manage blogs > verbs-list > Delete blog; or blogDelete(id: "gid://shopify/Blog/89583812659")
- **How:** Delete the blog object, not article-by-article: it removes all remaining articles and their sitemap entries in one action. Shopify CANNOT serve 410 — deleted articles return 404 and URL Redirects are 301-only. That is fine; Google honours 404 for permanent removal and the difference from 410 is a day or two. Create NO redirects for the scraped URLs: a 301 from 'how to get into Stanford' to a leggings page is treated as a soft 404 and consolidates nothing. Also handle the second blog (handle 'the-comfort-of-body-shapers-why-you-need-them-468') and the 9 unpublished drafts in the same pass. Then find and uninstall whatever app or import created them, or they repopulate. Do NOT rely on the Search Console Removals tool — it hides URLs for about six months and does not deindex; the 404 is what deindexes.
- **Needs:** Shopify Admin, or the Admin API token
- **Done when:** curl on /blogs/verbs-list/hazel-eyes-color returns 404 (it returns 200 as of today), and sitemap_blogs_1.xml drops from 52 <loc> entries to the number of surviving keepers plus index.

#### 2.5 Sweep the rest of the domain for the same defect before declaring it clean

- **Where:** sitemap_products_1.xml and sitemap_pages_1.xml
- **How:** Only the blog sitemap was ever checked. Run the same leaked-canonical detection against product and page URLs. The blog CONTAINER handle itself was stolen ('verbs-list' canonicalises to blog.prepscholar.com/verbs-list), so assuming the contamination stops at one blog is premature.
- **Needs:** None
- **Done when:** A written result exists for every product and page URL: either no foreign canonical found, or a list of the ones that have one.

#### 2.6 Fix the visible false claims FIRST, then delete the FAQPage markup

- **Where:** Homepage FAQ section, /pages/about content, the homepage comparison table, the announcement bar, and the FAQPage JSON-LD (verified live today: 3 ld+json blocks, one of which is FAQPage)
- **How:** The liability lives in the visible copy, not the script tag — repairing only the JSON-LD leaves the deceptive claim in front of customers. Seven claims contradict the store's own legally-operative policies: 'complimentary over $125' (policy: free at $75+), 'You have 60 nights' (policy: 30 days), 'Returns and exchanges are free' and 'Exchanges are free either way' (policy: return-and-rebuy, no exchange programme exists), 'you do not need the original packaging' (policy requires original packaging), 'worn is fine' (policy requires unworn with tags), 'Orders placed before 2pm ship the same business day' (policy: 1-3 business days). Replace with the corrected copy in codeArtifacts. Then delete the whole FAQPage block — it earns zero SERP surface since the feature was removed from Search in May 2026, so there is no upside to trade against the risk. Before assuming it lives in sections/faq.liquid, grep the rendered head: on Shopify an SEO or FAQ app can inject it and re-add it on the next render.
- **Needs:** Shopify theme write. Live-theme writes are refused on this store, so duplicate the published theme, patch the copy, preview, publish. Query themes(roles:[MAIN]) first to confirm which theme is actually live — do not assume 145468096563.
- **Done when:** curl on the homepage returns zero occurrences of 'FAQPage', zero of 'free either way', and the shipping and return numbers on the homepage, /pages/about and the announcement bar all match /policies/shipping-policy and /policies/refund-policy exactly.

#### 2.7 Remove the two homepage links to competitor collections BEFORE touching the collections

- **Where:** Theme homepage sections and Online Store > Navigation
- **How:** /collections/halara-leggings and /collections/gymshark-demo-leggings-womens are linked from the homepage — the highest-authority internal links on the site, currently pointing at competitors. Repoint both to /collections/leggings and publish before renaming anything, or the homepage briefly links to 404s.
- **Needs:** Shopify Admin (theme + navigation)
- **Done when:** A fetch of the homepage returns zero occurrences of 'halara' or 'gymshark' in href attributes.

#### 2.8 Rename the competitor-trademark collections rather than deleting them — after checking ad spend

- **Where:** Shopify Admin > Products > Collections
- **How:** Do NOT blanket-delete: these hold real inventory (gymshark-demo-leggings-womens 170 products, -high-waisted 110, -seamless 79) and two are homepage-linked. First pull last-90-day sessions and revenue per collection and check active Meta ad destination URLs, email and SMS flows — deleting a live ad landing page produces disapprovals and burned spend within hours. Then rename the handle with the 'Create a URL redirect' box ticked so Shopify makes a clean 1:1 301. Urgent sub-item: the collection titled 'Halara UltraSculpt™ Leggings' uses a competitor's mark in VISIBLE text with a ™ symbol you may not own — rename the title today to a descriptor you can defend ('Sculpt Leggings' or 'Contour Leggings'), not to 'UltraSculpt Leggings', because UltraSculpt is the part most likely to be the protected mark. Before renaming to ultrasculpt-leggings, note that handle is already occupied by a live redirect to the homepage — delete that redirect row first or the save collides. Confirmed empirically: Shopify does not auto-create a redirect when you DELETE a collection, so any deletion needs its redirect built manually in advance.
- **Needs:** Shopify Admin (write_products), plus an IP attorney's view on the ™
- **Done when:** curl on each old handle returns 301 to the new one; a grep of collection handles and titles returns zero occurrences of halara, gymshark or ™.

#### 2.9 Sweep product-level trademark exposure, which collection renames do not touch

- **Where:** Product titles, descriptions, image alt text and filenames, metafields, PDP <title> tags, variant SKUs, and the existing URL redirect table
- **How:** A single PDP contains 2,340 occurrences of 'halara' — those cannot all be the ~50 offer SKUs, so most sit in metafields, image paths or embedded JSON. Audit where they actually live before touching anything. Do NOT mass-rewrite ~17,700 variant SKUs on a rollback-CSV alone: SKU is the join key for Merchant Center item identity (changing it deletes and recreates listings and loses their history), 3PL and supplier fulfilment mapping, review apps, inventory reconciliation and open unfulfilled orders. None of that is recoverable from a CSV, and Google treats SKU as an identifier, not a naming signal. Prioritise titles, handles, visible copy and alt text. Also audit the 9/11 rename's 301 table — old halara-* handles may still resolve, keeping the strings live and crawlable.
- **Needs:** Shopify Admin (write_products); legal review for the ™ question
- **Done when:** A written inventory exists of every remaining occurrence by field type, with an explicit keep-or-change decision per field, and no competitor mark appears in any PDP <title> or visible product copy.

#### 2.10 Get counsel on the copyright and trademark exposure

- **Where:** An IP attorney (this is not legal advice)
- **How:** Material points: verbatim reproduction from seven distinct copyright holders; removal of their attribution and substitution of a fabricated author, which in the US can raise separate 17 U.S.C. §1202 copyright-management-information claims; republishing PrepScholar's actual phone number under the Celeste brand as a false-association problem; competitor marks in URLs and one visible title. Ask specifically whether prompt voluntary takedown before any DMCA notice improves the position. Flag Shopify's own repeat-infringer policy: any rights holder can file directly with Shopify, which is obligated to terminate repeat infringers and reserves discretion to disable a store on a single egregious instance, including other stores the same merchant operates.
- **Needs:** External counsel
- **Done when:** Counsel has reviewed the evidence CSV and given a written position on takedown timing and the ™ usage.

---

### Phase 3 — Make the brand legible

**Goal:** Give Google and any AI retrieval layer something to actually read: a favicon, a snippet, a self-description, and real trust pages.

**Duration:** 3-5 days

**Why it sits here:** This follows the cleanup because these pages and signals are cheap to redo but pointless to publish onto a domain that still says it is about SAT prep and Gymshark. It precedes the schema phase because schema describes content — an Organization description and a MerchantReturnPolicy should mirror pages that actually exist and state the same facts.

#### 3.1 Ship a favicon

- **Where:** Shopify Admin > Online Store > Themes > Customize > Theme settings (Brand & sharing) > Favicon
- **How:** First grep the live theme's layout/theme.liquid for 'settings.favicon' or 'brand_favicon' to confirm the setting actually emits a tag — the theme is a third-party build, not stock Dawn, and if it has no favicon setting this becomes a theme-file edit via the duplicate-then-publish flow. Dawn-lineage themes emit image_url: width: 32, height: 32; Google's current spec wants a multiple of 48px square, so edit those params to 96 and 96. Upload a 96x96 or 144x144 square PNG of a monogram or single letter, not a full lockup — it renders at roughly 16-20px. Do NOT reference it via {{ 'favicon.png' | asset_url }}: that path is theme-scoped and versioned, so it changes every time you duplicate and republish, and Google wants a stable favicon URL. Use the theme setting, or host in Content > Files and reference with file_url (asset_url does NOT resolve Files uploads). Then request recrawl of the homepage in URL Inspection.
- **Needs:** Shopify Admin (theme settings) plus a square logo file
- **Done when:** curl on the homepage returns at least one rel="icon" tag (it returns zero today), the referenced asset returns HTTP 200 with an image content-type, and /favicon.ico or the declared icon is fetchable.

#### 3.2 Write the homepage title and meta description

- **Where:** Shopify Admin > Online Store > Preferences
- **How:** Verified live: zero name="description" tags, and og:description literally repeats the brand name. Use the exact strings in codeArtifacts. Type real characters, not HTML entities — Preferences fields are plain text and are escaped on output, so typing &rsquo; renders as the literal sequence. Do NOT paste a hardcoded <title> into theme.liquid: the theme already renders one from {{ page_title }} for every template, so a second one either duplicates the tag or applies the homepage title to all 354 PDPs. Do add a Liquid fallback for og:description and twitter:description in the head, which currently just echo the brand name.
- **Needs:** Shopify Admin
- **Done when:** curl on the homepage returns exactly one name="description" tag containing product category words, and og:description no longer equals the brand name.

#### 3.3 Build a real About page at /pages/about

- **Where:** Shopify Admin > Content > Pages
- **How:** Verified live today: /pages/about returns 301 to the homepage — there is no About page, contrary to one earlier reading that followed the redirect and described the homepage as one. Do NOT reuse /pages/celeste-lamour: it is an advertorial titled 'Fabric Engineer Exposes the Legging Flaw', and pointing Google at it as the brand's entity page would hurt. Open with the two-sentence canonical boilerplate from codeArtifacts, verbatim, as the literal first paragraph — that is the span a retrieval layer lifts. Then: what you make, price positioning, where it ships from, the legal entity, founding year, and full contact details. This is the on-site substitute for the Wikipedia article you cannot write. Separately decide whether /pages/celeste-lamour stays live at all: an advertorial with an unverified 'fabric engineer' ranking on your own brand name is its own exposure.
- **Needs:** Shopify Admin plus the owner facts in ownerInputs
- **Done when:** /pages/about returns 200 with the canonical paragraph as its first paragraph, has its own meta description, and is linked from the header and footer on every page.

#### 3.4 Build /pages/shipping, /pages/returns and /pages/faq, and rewrite /pages/contact

- **Where:** Shopify Admin > Content > Pages
- **How:** Verified live: /pages/faq, /pages/shipping and /pages/returns all return 404, while /policies/shipping-policy and /policies/refund-policy exist and are fully written. The policy URLs are bare Shopify templates with no H1 hierarchy and no internal links — poor sitelink candidates and poor retrieval targets. Build real pages with an H1, a rate table and links, and link 'Read the full policy' to the /policies/ URL at the bottom of each. Every number must match the policy pages exactly. On the FAQ page, phrase each H2 as the question and follow it with a self-contained 40-60 word answer, because retrieval lifts the answer out of context. Answer the exchange question plainly and unfavourably: there is no exchange programme. Never write 'Yes, we are 100% legit' — that phrasing is the signature of reputation spam.
- **Needs:** Shopify Admin plus the owner facts
- **Done when:** All four URLs return 200, each has a unique meta description, and a line-by-line comparison against the two policy pages shows zero contradictions.

#### 3.5 Fix the contact defects before they go into schema

- **Where:** /policies/contact-information, /policies/refund-policy, /policies/shipping-policy, /pages/contact
- **How:** Verified live today on the contact-information policy: 'Email: adminstrator@celestelamour.com' — misspelled, missing the second i, so mail there bounces. The refund and shipping policies instead direct customers to celestelamourvirtue@gmail.com, so the store publishes two different support addresses and one of them does not work. Pick one branded address (support@ or hello@), set it on all four surfaces, and use that single value everywhere. Also: the published phone 16468066060 is a New York area code on a Chicago address, which reads as inconsistent NAP; and 2605 S Indiana Ave unit 201 is already public as the returns address, so if that is a residence the exposure exists today and must be changed in the billing address, both policies and the schema. Safest schema default for a DTC operator is city/state/country with no street line — Google lists address as recommended, not required.
- **Needs:** Shopify Admin; a mailbox on the domain if you move off gmail (one Google Workspace seat, which also unblocks LinkedIn and Trustpilot later)
- **Done when:** A test email to the published support address is received, and all four surfaces show the same address and the same phone.

---

### Phase 4 — Wire the entity markup

**Goal:** Replace the six-empty-strings Organization stub with one linked entity graph, and make all 354 PDPs resolve to the same brand node.

**Duration:** 2-3 days

**Why it sits here:** After the cleanup and after the pages exist, because Google's rule is that markup must be a true representation of the page — the description, return policy and shipping service in this graph have to mirror pages that are live and correct. Publishing it earlier would just re-certify the falsehoods in machine-readable form.

#### 4.1 Check whether sameAs is theme SETTINGS before touching any code

- **Where:** Shopify Admin > Online Store > Themes > Customize > Theme settings > Social media
- **How:** Verified live: the Organization block emits sameAs as six empty strings. That is the diagnostic signature of a theme building the array from blank settings.social_instagram_link, social_tiktok_link, social_facebook_link, social_youtube_link, social_x_link and social_pinterest_link. Grep the theme for 'social_' to confirm. If so, the fix is the customizer — no code, no theme duplication, no token scope — and it populates the footer social links in the same action. Note the correction: six empty strings is VALID JSON-LD that Google ignores, not invalid markup, and there is no documented mechanism by which it reads as a negative assertion. Fix it for cleanliness, not because Google is being told something false.
- **Needs:** Shopify Admin
- **Done when:** You can state whether sameAs is settings-driven or hardcoded, with the grep result as evidence.

#### 4.2 Publish the Organization entity graph on the homepage only

- **Where:** The theme snippet emitting the homepage JSON-LD (verified: three ld+json blocks today — Organization, WebSite/SearchAction, FAQPage), guarded to the index template
- **How:** Use the validated @graph in codeArtifacts. It parses; I checked. Key decisions: OnlineStore rather than bare Organization (Google's recommended ecommerce subtype) and never LocalBusiness, which would be a misleading local claim for a returns address. One page only — Google says the homepage OR a single page describing the organization, not both, so do not duplicate the full block on /pages/about. @id wiring gives the brand one stable node that the PDPs reference. Fill every {{PLACEHOLDER}} before shipping; an absent property is fine, a wrong one is not. Delete the dead WebSite SearchAction block while you are in there (the sitelinks search box was removed globally in November 2024) and delete any orphan snippet like ecom_google_snippet.liquid that no file includes, so the next person greps once and finds one answer.
- **Needs:** Shopify theme write via duplicate-patch-publish; the owner facts
- **Done when:** Rich Results Test and validator.schema.org both pass on the live URL, and URL Inspection > Test Live URL > View tested page shows the Organization node with a populated logo, description and sameAs.

#### 4.3 Re-scan the head after deploy for competing schema from apps

- **Where:** curl the homepage and enumerate every ld+json block
- **How:** Shopify themes and apps commonly inject their own Organization and WebSite JSON-LD — Air Reviews, Judge.me, Avada, EComposer and SEO apps all do. They render after the theme and will re-add a competing Organization node with an empty sameAs, silently undoing this work. Any SEO app's schema module must be disabled.
- **Needs:** Shopify Admin
- **Done when:** The homepage contains exactly one Organization/OnlineStore node and its @id is https://celestelamour.com/#organization.

#### 4.4 Normalise brand naming and point every PDP at the shared brand node

- **Where:** PDP Product schema template across all 354 products
- **How:** Today the Organization name uses the curly apostrophe U+2019, the Product brand.name uses a straight U+0027, and the domain has none. Pick U+2019 as the single display form (it already matches og:site_name and the shop name) and carry the other two in alternateName. Then change brand from a bare string to {"@id": "https://celestelamour.com/#organization"} or the #brand node so all 354 PDPs resolve to one entity. Important correction: alternateName is hygiene, not the cure for 'Did you mean' — Google normalises punctuation in queries and entity names, and the suggestion comes from query logs, not your markup. Do not promise the owner it fixes the hijack.
- **Needs:** Shopify theme write
- **Done when:** A fetch of three random PDPs shows brand resolving to the #organization/#brand @id and the name rendered with U+2019 everywhere.

#### 4.5 Add itemCondition, an accurate return policy and real shipping rates to the PDP offers

- **Where:** PDP Product/Offer schema
- **How:** Use the validated PDP block in codeArtifacts. Google parses each URL independently, so a PDP referencing #returnpolicy will NOT resolve that node from the homepage — the policy must be written inline on the PDP. Do NOT hardcode shippingRate 0: the real ladder is Economy $4.99 and Standard $7.99 under $75, free Standard at $75+, Express $25 and Expedited $35 always, so a flat zero is a false price claim on 354 pages and a Merchant Center misrepresentation trigger. Express the real rate plus freeShippingThreshold. Do NOT hardcode priceValidUntil with a fixed date — it creates a day on which merchant-listing eligibility silently dies store-wide; render it dynamically or omit it, it is recommended not required. Do NOT add aggregateRating: the review counts are unbacked (37,118 in metafields against 0 published, a 6,412 wall, 90 masked five-stars) and marking up ratings with no visible reviews is a direct structured-data policy violation and the fastest route to a manual action. Set returnFees honestly — FreeReturn only if you genuinely pay for the label, otherwise ReturnShippingFees with the amount.
- **Needs:** Shopify theme write; the owner's answer on who pays return shipping
- **Done when:** Rich Results Test on three PDPs returns Merchant listing eligibility with no errors, and the shipping values in the markup match /policies/shipping-policy line for line.

#### 4.6 Fill the social settings and add visible footer links — confirmed profiles only

- **Where:** Theme settings > Social media, and the theme footer
- **How:** Only facebook.com/celestelamourr is confirmed (3,258 likes). Instagram, TikTok, Pinterest and YouTube returned HTTP 200 for guessed handles, but those platforms return 200 for nonexistent profiles behind login walls — that is not evidence. A sameAs pointing at a profile that does not exist or belongs to someone else is worse than omitting it. Leave a field blank rather than guess. For each confirmed profile: set its website field to exactly https://celestelamour.com with no UTM and no link-in-bio intermediary (a Linktree breaks the chain because Google follows the link and lands somewhere that is not the brand), match the display name character for character, use the same logo file as the favicon, and only then add the URL to sameAs. Also confirm you actually have admin rights on the Facebook page — a sameAs pointing at a page you cannot edit gives Google an anchor you cannot control.
- **Needs:** Shopify Admin; admin on each social profile; the owner's written confirmation of which accounts exist
- **Done when:** Zero social URLs currently appear anywhere in the homepage HTML; after this step, every URL in sameAs also appears as a crawlable footer link AND that profile's own bio links back to celestelamour.com.

---

### Phase 5 — Clean the structure

**Goal:** Give Google a single, non-duplicated hierarchy with distinct titles and anchor text — the only legitimate influence on sitelinks.

**Duration:** 1 week

**Why it sits here:** After the entity work because it is slower, lower-certainty and mostly benefits a feature (sitelinks) that only becomes plausible once the brand query resolves to you. It is also the phase where a careless deletion can break live ad landing pages, so it goes after the higher-certainty wins are banked.

#### 5.1 Collapse the duplicate collection clusters

- **Where:** Shopify Admin > Products > Collections and Online Store > Navigation > URL Redirects
- **How:** The clusters: (best-sellers | bestsellers | avada-best-sellers | shop-all), (all | all-product | optimize | empty), (leggings | leggings-similar-styles), (denim | denim-style), (work-commute | city-commute), (sport-wear | running-workout). Pick one canonical per cluster — best-sellers is the only collection on the store with an SEO title, description and body copy, so it wins its cluster. /collections/all is a Shopify system collection that cannot be deleted; serve it noindex,follow. Build every redirect manually BEFORE deleting, because Shopify serves a live resource in preference to a redirect entry and does not auto-create redirects on collection deletion. Also fix the existing two-hop chain (/collections/best-sellers-copy via black-friday-shapewear-sale) and repoint the homepage-dump redirects: verified live today, /collections/shapewear 301s to the homepage (a high-intent handle that should point at a real shapewear collection) while /collections/shopware is a plain 404 that does not exist at all.
- **Needs:** Shopify Admin
- **Done when:** Each retired handle returns a single-hop 301 to its canonical, the homepage no longer links two different best-seller URLs, and no redirect targets the bare homepage.

#### 5.2 Give the six target destinations real titles, H1s and descriptions

- **Where:** Shopify Admin > Collections > Search engine listing, plus the collection description field
- **How:** 58 of 60 sampled collections have no SEO title and no SEO description, so Google is composing from two-word H1s. Use the six titles in codeArtifacts. Keep anchor text short and IDENTICAL everywhere (header, footer, homepage tiles, breadcrumbs); put the descriptive phrase in the TITLE. Set expectations: the title is the strongest input you control, not the rendered string — Google rewrites sitelink labels freely.
- **Needs:** Shopify Admin
- **Done when:** Each of the six targets has a unique SEO title, a unique meta description and 120+ words of unique intro copy, verified by fetching each URL.

#### 5.3 Rebuild the header and footer so each target is linked once, with one anchor string

- **Where:** Shopify Admin > Content > Navigation
- **How:** The footer currently has one parent 'Leggings' plus two children 'Butt Lifting Leggings' and 'Yoga Leggings' all pointing at the identical /collections/leggings URL — three anchors, one destination, which is exactly what Google's anchor-text guidance rules out. Build the four-column footer in codeArtifacts. Before editing any menu, re-query menus { id handle title } and check which handle the PUBLISHED theme actually renders: earlier notes disagree about which gid is live, and one of them names the default main-menu, which Shopify does not allow you to delete. Do not rename a menu handle — themes select menus by handle, so renaming silently empties the header until someone reselects it in the theme editor, which you cannot patch on the published theme.
- **Needs:** Shopify Admin
- **Done when:** No URL appears twice in the footer under different anchor text, and every one of the six targets plus About, FAQ, Shipping and Returns is linked from every page.

#### 5.4 Noindex genuinely empty collections, with a manual allowlist

- **Where:** theme.liquid head, conditional on template
- **How:** Delete /collections/swim (0 products) outright. Noindex,follow the near-empty ones. Use noindex,follow so products are not orphaned while the page is dropped — but note the correction: a long-term noindex ends up behaving like noindex,nofollow, so make sure every product in a noindexed collection is also reachable from an indexed one. Do NOT apply a blanket 'under 8 products' rule unattended: it will silently noindex seasonal collections the moment inventory dips. Keep a manual allowlist.
- **Needs:** Shopify theme write
- **Done when:** Each intentionally-noindexed collection returns the directive on fetch, and a spot check confirms every product in them appears in at least one indexed collection.

#### 5.5 Add visible breadcrumbs plus matching BreadcrumbList to collections and PDPs

- **Where:** A breadcrumbs snippet rendered in the collection banner and main-product sections
- **How:** The PDP already emits a BreadcrumbList with no visible trail — find and delete it or the page carries two conflicting lists. Products sit in many collections, so without a forced primary the trail changes by referral path and Google sees unstable structure. Set a product metafield custom.primary_collection, but do not hand-assign 400 of them: set it in bulk via metafieldsSet keyed off category, or ship the snippet with the last-click fallback and metafield the top 50 products by sessions.
- **Needs:** Shopify theme write plus Admin API for the metafields
- **Done when:** A PDP fetched cold (no referring collection) renders the same visible trail and the same BreadcrumbList as the same PDP reached via a collection, and Rich Results Test shows one BreadcrumbList, not two.

---

### Phase 6 — Build corroboration off-site

**Goal:** Create the independent records that let Google resolve 'Celeste L'Amour' to an apparel company rather than a Bronx nail salon, and open the merchant surfaces.

**Duration:** 2-4 weeks to set up, months to compound

**Why it sits here:** Last because every one of these is fed partly from the website — Merchant Center's brand data comes from 'your website, Merchant Center account and publicly available sources', and a LinkedIn or Trustpilot profile pointing at a domain full of scraped content and false policies is corroboration working against you. Merchant Center specifically must not be connected earlier: submitting this catalogue while the trademark collections and policy contradictions are live invites a misrepresentation or IP suspension, which is far harder to reverse than a ranking problem and would land on the same Google account that owns Search Console.

#### 6.1 Connect Merchant Center through the Shopify Google & YouTube channel — only after Phase 2 is verified live

- **Where:** Shopify Admin > Sales channels > Google & YouTube, then merchants.google.com
- **How:** The app verifies and claims the domain by injecting a meta tag; it does NOT require Search Console (Merchant Center's documented verification methods are email, ecommerce platform, HTML tag or file, Tag Manager and Analytics — the earlier claim that it verifies through Search Console is wrong). Preconditions that are not optional: the policy contradictions resolved, the competitor marks gone from titles and visible copy, and no aggregateRating in the markup. Configure shipping and return policies in Merchant Center settings rather than relying on markup — where an account exists, Merchant Center and Search Console settings take precedence. Verify the channel is available on the current plan (the store lapsed from Plus to Basic).
- **Needs:** Shopify Admin plus a Google account that should permanently own this, not a personal or staff one
- **Done when:** The feed shows products approved (not just submitted) and the account carries no policy issues.

#### 6.2 Check quarterly for a claimable Brand Profile

- **Where:** Search your exact business name on Google; also Merchant Center > Brand
- **How:** The 'Manage this brand profile' box only appears if Google has already generated an eligible profile, access is limited in a staged rollout, and editing is restricted to super admins. Today the exact-name query returns a 'Did you mean' and a nail salon, so there is nothing to claim. This is the same entity gate as the knowledge panel with a UI attached, not a second independent route. If it appears, you control promotions, loyalty benefits, products, shipping and return details and social links.
- **Needs:** Merchant Center admin
- **Done when:** A dated note in decisions.md each quarter recording whether the box appeared.

#### 6.3 Grow branded search demand — the actual lever on the nail-salon confusion

- **Where:** Packaging inserts, email and SMS footers, ad copy, creator captions, the Facebook page bio, order confirmations and packing slips
- **How:** This is the biggest gap in every on-site analysis and the cheapest item on the list. Entity resolution for a two-token string is heavily driven by what people actually search and click for that exact string. Use the exact canonical brand string everywhere a customer sees it, and ask creators and ads to name it in full. Nothing in the markup flips a 'Did you mean' — sustained branded query volume plus corroborated off-site records is what does.
- **Needs:** Klaviyo, TxtCart, ad accounts, packaging supplier
- **Done when:** The exact canonical string appears in every email and SMS footer, every packing slip, and the Facebook page bio, and brand-query impressions in Search Console are being tracked monthly.

#### 6.4 Create the LinkedIn company page

- **Where:** linkedin.com/company/setup/new
- **How:** High value because it is identity-gated and carries structured firmographics — industry, founded year, HQ — which is exactly the fact set Google is missing. Requires a personal profile in good standing and a work email on the company domain; free Gmail addresses are rejected, so the Workspace mailbox from Phase 3 unblocks it. Industry: Retail Apparel and Fashion. Then add the URL to sameAs.
- **Needs:** A mailbox on celestelamour.com plus a personal LinkedIn account; the owner must create it (account creation and passwords are theirs)
- **Done when:** The page is live with logo, founded year, HQ, website and specialties filled, and its URL is in sameAs.

#### 6.5 Claim Trustpilot and start collecting real reviews

- **Where:** business.trustpilot.com, free plan
- **How:** Claim with the @celestelamour.com address so setup completes without a separate domain-verification round, then wire invitations to genuinely fulfilled orders only. Hard constraint: do NOT import or reference the Air Reviews numbers. Seeding from unbacked data is fabricated-review activity, gets the profile flagged, and is an FTC violation. Two payoffs: a domain-verified third-party record, and eventually a legitimate basis for aggregateRating.
- **Needs:** Domain mailbox plus Shopify order data
- **Done when:** The profile is domain-verified and the first invitations have gone to real orders.

#### 6.6 Pursue genuine editorial press — the only route to the Halara-style AI Overview

- **Where:** Outlets with named staff writers covering activewear and DTC, plus source-request platforms
- **How:** Halara's AI Overview traces to its Wikipedia lead, and that article exists because the company got covered. Two or three real editorial mentions by named humans do more than two hundred syndicated placements. Product seeding to editors plus a founder story is the path. This is months, and it is the only genuinely slow item here.
- **Needs:** Product samples, a press address on the domain, a founder willing to be named
- **Done when:** At least two independently-written articles in outlets with mastheads mention the brand by its exact name.

#### 6.7 Gate Wikidata behind a trigger condition instead of creating one now

- **Where:** wikidata.org — but not yet
- **How:** Wikidata's bar is genuinely lower than Wikipedia's (a clearly identifiable entity describable with serious, publicly available references), so do not dismiss it as equivalent — but a state registry filing establishes existence, not description, and self-created items on unfunded DTC apparel brands are routinely nominated for deletion, leaving a public brand-named deletion discussion. Trigger: create it only once the press condition above is met, disclose any COI, and cite the independent sources on the statements. Do not create a Wikipedia article at all — WP:NCORP requires significant independent coverage and a self-authored one will be deleted and flag COI against the brand name.
- **Needs:** None now
- **Done when:** A written trigger condition exists in decisions.md and nobody has created an item before it is met.

---

### Phase 7 — Measure and hold the line

**Goal:** Make the program falsifiable, and catch regressions.

**Duration:** Ongoing, checkpoints at +7, +30, +90, +180 days

**Why it sits here:** Last because it needs the baseline from Phase 1 and the changes from Phases 2-6 to compare against. Pre-committing the thresholds now is what stops this becoming an open-ended spend.

#### 7.1 Re-run the identical baseline capture at each checkpoint

- **Where:** celeste-brand-serp\baseline\<date>\ with identical filenames and key order
- **How:** Same machine, same network, &gl=us&hl=en, record the detected location. Track: favicon present in the SERP; whether the snippet is drawn from your meta description; sitelinks present or absent; whether the AI Overview describes you, the salon, or does not fire (all three are informative); brand-query impressions, clicks and average position in Search Console; indexed count in the Page Indexing report. Never report improvement from a site: count.
- **Needs:** Search Console; a browser
- **Done when:** Four dated folders exist and diff cleanly against the baseline.

#### 7.2 Hold the pre-committed thresholds

- **Where:** decisions.md
- **How:** Day 7: GSC Domain property verified, sitemap submitted, favicon returns 200 in the head, Rich Results Test clean on the homepage, zero FAQPage on the homepage. Day 30: indexed /blogs/ URLs down at least 80% in the Page Indexing report, favicon visible in the SERP, snippet drawn from the meta description. Day 90: brand-query impressions up versus the baseline 28 days; sitelinks present or absent — record which and accept absence as a real outcome. Day 180: AI Overview status recorded. If Day 90 shows no movement on any leading indicator, re-argue the hypothesis rather than extending the spend.
- **Needs:** Search Console
- **Done when:** Each checkpoint has a written pass/fail against the pre-committed threshold, not a narrative.

#### 7.3 Re-check the head and the redirect table monthly for regressions

- **Where:** curl the homepage and three PDPs; Online Store > Navigation > URL Redirects
- **How:** Apps re-inject Organization and FAQPage schema on update, theme republishes can reset the favicon setting, and an installed SEO app can silently re-add markup you deleted. A five-minute monthly grep for 'FAQPage', 'free either way', 'halara', 'gymshark' and a count of Organization nodes catches all of it.
- **Needs:** None for reading
- **Done when:** A monthly one-line log entry records the grep results.

---

## Access needed

| Account | Blocking? | Unlocks | How to grant |
|---|---|---|---|
| Google Search Console (new Domain property for celestelamour.com) | **YES** | Manual Actions report, Page Indexing (the only trustworthy index metric), brand-query impressions and clicks, URL Inspection and recrawl requests, sitemap submission, and it is one of only four account types Google accepts to verify a knowledge-panel claim later. It is also the only way to discover whether a third party already holds a verified property. | Either (a) create it yourself at search.google.com/search-console using a Google account you intend to own permanently, choose Domain (not URL-prefix), and add the TXT record in Shopify Admin > Settings > Domains > DNS settings; or (b) do that and then add mory.keita@virtulift.net at Settings > Users and permissions with the Full role (Restricted cannot submit sitemaps or use Removals); or (c) stay signed in to Search Console in Chrome and say so, and it can be driven read-only in your session. No password is ever needed. |
| Shopify Admin, owner-level UI login | **YES** | The steps the API cannot do: the DNS TXT record for Search Console (there is no DNS endpoint in the Admin API), the favicon upload, the six social-media theme settings, the homepage title and meta description in Online Store > Preferences, the Google & YouTube channel install, and publishing a duplicated theme. | Stay signed in to the Shopify admin in Chrome and confirm the session is live. Important: AdBlock360 strips CSP and breaks the Shopify theme editor in Chrome, Edge and Opera — turn its HTTPS Filtering off, or uninstall it and remove its root CA, before the admin UI will render correctly. |
| Shopify Admin API token — scope confirmation only | no | Bulk deletion of the scraped articles, collection renames, redirect creation, page creation, metafields and theme file patching, all scriptable. | Already on disk at C:\Users\keita\OneDrive\Desktop\Claude Code\halara-pipeline\.env and verified live against the store (write_content, write_products, write_themes, write_theme_code, write_online_store_pages, write_online_store_navigation, write_legal_policies all present; plan reads as Basic). Nothing to grant — but note SHOPIFY_SHOP already ends in .myshopify.com, and live-theme writes are refused so theme work goes through duplicate-patch-publish. |
| DNS / domain registrar for celestelamour.com | **YES** | The Search Console Domain-property TXT record, MX records if you add a mailbox on the domain, and a Pinterest domain claim later. | If the domain is Shopify-managed, this is covered by the Shopify admin login (Settings > Domains > DNS settings). If it is at an external registrar, you will need to add the TXT record there yourself. |
| Google account for Merchant Center | no | Product feed into free listings and Shopping surfaces, and the only claimable route to brand-profile-style treatment if Google ever generates one. | Sign in to merchants.google.com in Chrome with the account that should permanently own this (a brand account, not a personal one) and confirm whether one already exists and is in good standing. Do not connect it until Phase 2 is verified live — submitting this catalogue today risks a misrepresentation or IP suspension on the same Google account you need for Search Console. |
| Written confirmation of which social profiles exist and are yours | **YES** | The sameAs array, the footer social links, and the reciprocal link-back that turns a claim into corroboration. | Just type the real handles, or send a logged-in screenshot of each. Only facebook.com/celestelamourr is confirmed. Instagram, TikTok, Pinterest and YouTube returned HTTP 200 for guessed handles, but those platforms return 200 for nonexistent profiles behind login walls, so that proves nothing. Also confirm you have ADMIN rights on the Facebook page — a sameAs pointing at a page you cannot edit is an anchor you cannot control. |
| Microsoft account for Bing Webmaster Tools | no | A second, independent index and impression series, plus the index that feeds Copilot and several AI answer surfaces. One-click import from Search Console. | Sign in at bing.com/webmasters and use Import from Google Search Console once the GSC property is verified. |
| A mailbox on celestelamour.com (one Google Workspace seat, roughly $7/month) | no | A branded support address for Organization.contactPoint and the policy pages (replacing the misspelled adminstrator@ and the gmail address), plus LinkedIn company page creation and Trustpilot claiming without a second verification round. | Set it up yourself at workspace.google.com and add the MX records — payment details must not be handled on your behalf. Then hand over the mailbox. |
| Admin on the Facebook page, and on any other confirmed social profile | no | Setting each profile's website field to the bare domain and aligning the display name and bio, which is the reciprocal half of sameAs. | Confirm you hold admin, and either make the edits yourself from the checklist or stay signed in so they can be made in your session. |
| An IP attorney | no | A defensible position on the seven-publisher copyright exposure, the fabricated byline, the republished third-party phone number, and whether the ™ in the Halara UltraSculpt collection title and the UltraSculpt product line are marks you can use. | Engage counsel and hand them the evidence archive and the article-to-source CSV. This is the one item on the list that should not wait for the SEO work to finish. |
| Ownership answers for three tags already on your homepage | **YES** | Certainty about who can currently see your Search Console and analytics data. | Tell me, or find out: who generated google-site-verification token Fbovc5mBzSzsSQ3-bLHp57Pzv7HufA59yhZqwiNtvyY, who owns GA4 property G-ZDY137ZMH2, and who owns facebook-domain-verification cm84a1bvjy1usbbcjcxk1fejtgrd6f. All three are live on the homepage right now. Also audit Shopify Settings > Users and permissions and Settings > Apps for the same unknown party. |

---

## Facts only you can supply

- Founding year (and month if you have it) — the year the business started operating or the entity was registered, whichever you would defend publicly. Goes in Organization.foundingDate, the About page, and LinkedIn. Halara's AI Overview leads with 'Founded in 2020 and headquartered in Hong Kong' precisely because those facts are published and corroborated; you cannot get the equivalent without publishing the equivalent.
- Registered legal entity name, entity type and state of formation (e.g. 'VIRTULIFT LLC, Illinois'). Goes in Organization.legalName and on the About page as the primary legitimacy proof. The Shopify billing record shows VIRTULIFT LLC — confirm that is the registered name and that you want it published.
- The city and state you want published as headquarters, and a decision on whether to publish a street line. My recommendation is city/state/country only in the schema and on the page, because address is recommended not required by Google and a home address published in machine-readable form is permanent and scraped within days. Related: is 2605 S Indiana Ave unit 201, Chicago IL 60616 a residence? It is ALREADY public as the returns address in your refund policy, so if it is, that exposure exists today and needs changing in four places at once.
- One canonical support email address. Verified live: /policies/contact-information publishes 'adminstrator@celestelamour.com' which is misspelled and bounces, while the refund and shipping policies both send customers to celestelamourvirtue@gmail.com. Pick one branded address and it goes on all four surfaces plus the schema.
- Is the published phone +1 646 806 6060 a monitored line, and do you want to keep a New York area code on a Chicago address? An unmonitored number in contactPoint is worse than omitting it.
- Who pays for return shipping? Your refund policy says 'we'll send you a return shipping label'. If you deduct the label cost from the refund, returnFees must be ReturnShippingFees with an amount, not FreeReturn — otherwise the markup is a false claim on 354 product pages.
- Final confirmation of the three contested numbers, on the record: the free-shipping threshold ($75 per the announcement bar and shipping policy, versus $125 in the FAQ markup), the return window (30 days per the refund policy, versus 60 nights in the FAQ markup), and that exchanges are return-and-rebuy with no exchange programme. Nothing gets published until these are single values.
- Which social profiles genuinely exist and are yours, with the exact handles. Only facebook.com/celestelamourr is confirmed.
- Which discount ladder is live RIGHT NOW. Seven offer collections are still published including buy-2-get-1-free with 82 products, while the records say the BXGYs ended and the live ladder is flat automatics. A published offer page for an offer that does not apply is a false-offer page.
- The real published review count in Air Reviews. The metafields read 37,118 against 0 published, with a 6,412 wall and 90 masked five-stars. No /pages/reviews and no aggregateRating until this is a real number, and nothing gets seeded into Trustpilot from it.
- Do you own the 'UltraSculpt' mark, or does Halara? Your product titles use UltraSculpt with a ™ and you also have a collection literally titled 'Halara UltraSculpt™ Leggings', which suggests the mark originates with them. The ™ is currently in the <title> of every PDP in that line.
- The real size range. The FAQ claims XS through XL but the TxtCart knowledge-base records flag a missing XXL, which implies XXL exists.
- Which countries you actually ship to. The shipping policy says 'select international destinations' without naming them, while the refund policy grants an EU 14-day cooling-off period. If you sell into the EU, a US-only MerchantReturnPolicy is itself a partially false claim.
- Can you substantiate the claims already published as fact on the homepage and /pages/about: '78% recycled nylon in every Cloudform piece', 'tested to two hundred sessions', 'Reordered by 41% of customers within a year', 'Every colourway is tested under studio lighting before it goes into production', and 'Verified at checkout. Nothing incentivised'? The recycled-content claim is FTC Green Guides territory. None of these are in the proposed schema and none should be until they are documented.
- Where the ~45 scraped articles came from — an app, an agency, a previous owner, a bought theme — and whether the generator is still installed. Deleting without removing the source means they repopulate. Relatedly: is 'Victoria Lamar' a real person with access to this store?
- Has any of the seven publishers, or Gymshark or Halara, already contacted you — DMCA notice, cease-and-desist, Shopify abuse report? If anything is in flight, counsel leads and the sequencing changes.
- Is there any genuine independent press, podcast, trade coverage or retailer listing of the brand? This is the gating fact for whether a rich AI Overview or a Wikidata item is ever reachable. Paid placements and affiliate roundups do not count.

---

## Risks

- **A rights holder files a DMCA notice with Shopify over the scraped articles. Shopify is obligated to terminate repeat infringers and reserves discretion to disable a store on a single egregious instance, including other stores the same merchant operates.**
  - Likelihood: Low per publisher, but there are seven of them and the pages are indexed and findable; cumulative likelihood is meaningful and it is the fastest-acting risk on this list.
  - Mitigation: Delete today, not after the SEO analysis finishes. Archive the evidence first. Get counsel's view on whether prompt voluntary takedown before any notice improves the position.

- **Deleting or renaming a collection breaks a live Meta ad landing page, producing disapprovals and burned spend within hours.**
  - Likelihood: Medium — two of these collections are homepage-linked and the store runs paid Meta traffic.
  - Mitigation: Pull last-90-day sessions and revenue per collection from Shopify analytics and check every active ad destination URL, email and SMS flow BEFORE touching anything. Rename with the redirect box ticked rather than deleting. Build redirects manually in advance for anything you do delete, because Shopify does not auto-create them on collection deletion.

- **Connecting Merchant Center too early triggers a misrepresentation or intellectual-property suspension. Account-level suspensions are enforced with little or no warning period and are materially harder to reverse than a ranking problem.**
  - Likelihood: High if connected before the policy contradictions and trademark titles are fixed.
  - Mitigation: Hard-gate Merchant Center behind Phase 2 being verified live. Fix the $125/$75 and 60-night/30-day contradictions and remove competitor marks from visible titles first. Configure shipping and returns in Merchant Center settings, which take precedence over markup. Never add aggregateRating.

- **A third party holds a verified Search Console property and can see your data, or holds Shopify app/collaborator access you have forgotten about.**
  - Likelihood: Unknown but non-trivial — a google-site-verification token, a GA4 tag and a Facebook domain-verification tag are all live on the homepage and none of them is accounted for.
  - Mitigation: Verify your own Domain property first, then read Settings > Ownership verification (which lists every satisfied method and owner) and Users and permissions, and remove anyone unrecognised together with their verification method. Removing only the meta tag does nothing if they also verified by DNS, file, GA or Tag Manager. Audit Shopify Settings > Users and Settings > Apps at the same time.

- **A broken JSON-LD deploy takes down the page head. JSON-LD inside Liquid is comma-fragile and this graph is large.**
  - Likelihood: Medium.
  - Mitigation: Live-theme writes are refused on this store anyway, so the duplicate-patch-preview-publish flow is forced. Run Rich Results Test and validator.schema.org against the PREVIEW URL before publishing, then again against the live URL. Batch all five theme-touching actions into ONE duplicate-publish cycle: there is a 20-theme cap on this store.

- **An installed app re-injects Organization, WebSite or FAQPage schema after deploy, silently undoing the work.**
  - Likelihood: High on a Shopify store with review, SEO and page-builder apps installed.
  - Mitigation: Re-scan the rendered head after every deploy and count Organization nodes. Disable any SEO app's schema module. Add the grep to the monthly regression check.

- **Rewriting ~17,700 variant SKUs to strip competitor strings breaks Merchant Center item identity, 3PL fulfilment mapping, review-app keys, inventory reconciliation and open orders — none of which a rollback CSV restores.**
  - Likelihood: High if attempted as described in the original plan.
  - Mitigation: Do not touch SKUs. Google treats SKU as an identifier, not a naming signal. Audit where the 2,340 per-PDP occurrences actually live (metafields, image paths, embedded JSON) and fix titles, handles, visible copy and alt text instead.

- **Deleting ~45 URLs and 11 collections produces a traffic drop nobody can attribute, because no baseline was captured.**
  - Likelihood: Low that the spam traffic mattered; high that the ATTRIBUTION problem bites if a normal seasonal dip coincides.
  - Mitigation: Capture the Phase 1 baseline first, and use Shopify analytics for per-URL sessions if Search Console has no pre-verification history. Keep the URL inventory CSV as the permanent record.

- **A self-created Wikidata item is nominated for deletion, leaving a public brand-named deletion discussion that itself ranks.**
  - Likelihood: Medium-high while there are no independent sources to cite.
  - Mitigation: Do not create one until at least two genuinely independent editorial sources exist. Note the correction: Wikidata's bar is lower than Wikipedia's and is about describable existence, not significant coverage — so this is a timing decision, not a permanent no.

- **Publishing a street address in machine-readable form exposes a home address permanently; it is scraped within days and cannot be retracted.**
  - Likelihood: High if the Chicago unit address is residential.
  - Mitigation: Publish addressLocality, addressRegion and addressCountry only — address is recommended, not required. If a street line is needed for CAN-SPAM in email footers, use a registered agent or commercial mail-receiving address, and never use that address to attempt a Google Business Profile, which would be the violation.

- **The program is judged a failure because sitelinks or a knowledge panel did not appear.**
  - Likelihood: High if expectations are not set now.
  - Mitigation: Pre-commit the Day 7 / 30 / 90 / 180 thresholds in writing before starting. Measure the things you control (favicon live, snippet controlled, spam deindexed, markup valid, brand impressions rising) and record the algorithmic outcomes as observations, not targets.

---

## Do not bother

- Paying anyone for a knowledge panel. Panels are generated when Google's Knowledge Graph is confident about an entity; they cannot be requested, bought or triggered by markup, and the 'claim' button only appears on a panel that already exists. Every vendor selling one is selling a Wikidata item plus directory submissions.
- Creating a Google Business Profile. Google's eligibility guidelines require in-person customer contact and explicitly exclude brands, organizations and other online-only businesses; PO boxes and virtual offices are prohibited for verification. A suspension would attach to the same Google account you need for Search Console and Merchant Center. Alo's map pack comes from real retail stores and is structurally unreachable here.
- Bing Places, for the same physical-address reason. Bing WEBMASTER TOOLS is a different, free, available product and is worth ten minutes — do not confuse the two.
- Any llms.txt, ai.txt, 'AEO schema' or 'GEO markup' product. Google's documentation says it in plain words: there are no additional requirements to appear in AI Overviews, no new machine-readable files are needed, and there is no special schema.org structured data to add. Crawler-log studies show near-zero llms.txt fetches by the major AI bots. The only AI Overview controls that exist are suppressive.
- Adding or repairing FAQPage schema to win a rich result or a People Also Ask block. The feature was removed from Google Search in May 2026 and PAA has never been fed by markup. Keep the questions as visible page copy and delete the JSON-LD.
- Adding or fixing the WebSite SearchAction / sitelinks search box. Google removed the feature globally on 21 November 2024 and deleted the Search Console report and Rich Results Test highlight. Alo and Halara both still ship one and it does nothing for either of them.
- Adding aggregateRating or Review markup to get stars. The review counts are unbacked (37,118 in metafields against 0 published, a 6,412 wall, 90 masked five-stars). Marking up ratings with no visible published reviews is a direct structured-data policy violation and the fastest route to a manual action — the exact opposite of what this program needs.
- 301-redirecting the ~45 scraped articles to the homepage or to collections. There is no equity to preserve (it is someone else's copyrighted text) and Google treats a redirect to an irrelevant page as a soft 404, so it neither consolidates signals nor removes the URL cleanly. Two live examples of this pattern already exist on the store doing nothing. Let them 404.
- Chasing a 410 response. Shopify cannot serve one — deleted resources return 404 and URL Redirects are 301-only, with no mechanism anywhere in the admin, theme layer or Admin API. The difference is roughly a day or two of deindexing speed and the workarounds risk checkout.
- Leading with the Search Console Removals tool. It temporarily hides URLs for about six months and does not deindex anything; Google says explicitly you must make the removal permanent by other means. The 404 is the fix. Using it as cosmetic cover while 404s propagate is fine; treating it as the removal is not.
- Adding Disallow rules in robots.txt for the deleted paths. A blocked URL cannot be crawled, so Google never sees the 404 and the deindexing stalls indefinitely. This is the single most common way to turn a clean removal into a permanent one that never removes.
- Rewriting or 'spinning' the scraped articles to make them original. Google's scraping policy names this behaviour explicitly, and it would still leave 45 college-admissions pages on an activewear domain.
- Rewriting the homepage title to chase the brand query. Google rewrites both competitors' homepage titles to their bare brand names via the site names feature, and yours already resolves correctly from og:site_name. Note the scope though: this applies to the HOMEPAGE only — titles on the 354 PDPs and the collection pages are fully in play and are one of the levers Google actually names for sitelinks.
- Cramming more links into the homepage nav to unlock sitelinks. Halara's homepage raw HTML has 12 anchors and 9 unique internal paths and gets a full six-link block; Alo has 81 and gets the same six. Anchor density is not the mechanism.
- Creating more collections or sub-collections to give Google more to choose from. There are already 90 collections, seven of them near-identical catalogue dumps and seventeen with fewer than eight products. Pruning is the work.
- Writing a Wikipedia article for the brand. WP:NCORP requires significant coverage in independent, reliable, secondary sources. A self-authored article will be speed-deleted and will flag a conflict-of-interest edit against the brand name.
- Paid press-release distribution and 'get featured on 200 news sites' packages. They produce no editorially-independent reference, so they corroborate nothing for Google or Wikidata. Note the correction: the reason is worthlessness, not penalty risk to your domain — site reputation abuse is a policy about the HOST site, and the manual action lands on the syndicating publisher, not on you.
- Bulk directory and citation submission packages. Citation consistency is a LOCAL ranking factor for businesses with addresses and service areas. This brand has neither, and those directories are not entity sources for anyone.
- BBB accreditation bought for knowledge-graph reasons. Several hundred dollars a year for a profile Google does not treat as a meaningful entity source for a non-local ecommerce brand.
- Seeding Trustpilot from the Air Reviews numbers. That is fabricated-review activity: Trustpilot flags it, Google can penalise it, and in the US it is an FTC violation.
- Backlink campaigns, disavow files or any authority-building spend before the scraped blog is gone. Nothing in the evidence points to a link-based problem; the issue is content the site published itself.
- Trying to outrank or file feedback against L'amour Nails & Spa. It is a legitimate, older, review-backed local entity. The win condition is becoming the dominant entity for the full two-token brand string, not displacing an unrelated business.
- Upgrading the Shopify plan for any of this. The store is on Basic and pages, menus, redirects, metafields and theme edits are all Basic-tier. Only verify the Google & YouTube channel is available on the current plan before counting on Merchant Center.

---

## Claims the adversarial pass overturned

These were asserted by an audit agent and killed by a verifier. Preserved so they are not reintroduced.

- CORRECTED BY LIVE CHECK TODAY: /pages/about does NOT exist — it returns 301 to the homepage. One audit reported it as 'HTTP 200, a real About/brand page' because the fetch followed the redirect and described the homepage. There is no About page and building one is a Phase 3 step, not a box already ticked.
- CORRECTED BY LIVE CHECK TODAY: /collections/shopware is a plain 404 and does not exist. The homepage-dump redirect is /collections/shapewear -> / . These are different URLs and the distinction matters: 'shapewear' is a high-intent commercial handle that should be repointed at a live collection, not written off as dead scaffolding.
- 'Delete the scraped articles and return 410 Gone.' OVERTURNED: Shopify cannot serve 410 on demand anywhere — not in the admin, not in the theme layer, not in the Admin API. Deleted articles return 404 and URL Redirects are 301-only. A 404 deindexes on essentially the same timeline. The action is 'delete and let them 404'.
- 'Upload a square PNG at 512x512 and the theme emits it.' OVERTURNED on two counts: Dawn-lineage themes serve the favicon at 32x32 regardless of what you upload, which is below Google's stated target, so the image_url params must be edited to 96; and this is a third-party theme that may have no favicon setting at all, in which case the 'no-code, minutes' path silently does nothing. Grep layout/theme.liquid for settings.favicon before committing to the effort estimate.
- 'Reference the favicon via {{ \'favicon-96.png\' | asset_url }}.' OVERTURNED: asset_url produces a versioned, theme-scoped path that changes every time the theme is duplicated and republished — which is the prescribed deploy flow for every other change on this store. Google wants a stable favicon URL, and URL churn is the documented way to lose an already-granted favicon. Host in Content > Files and use file_url. Separately, asset_url does not resolve Files uploads at all, so the original snippet would have emitted 404s for both the favicon and og:image.
- 'sameAs as six empty strings is invalid markup.' OVERTURNED: it is valid JSON-LD and valid schema.org; Google simply ignores empty strings, and there is no documented mechanism by which it reads as a negative assertion that the brand has no profiles. The practical effect is identical to omitting the property. More usefully, six empty strings is the signature of a theme building the array from blank Theme settings > Social media fields — so the fix is likely the customizer, not a code edit, and it populates the footer links in the same action.
- 'Organization schema causes the knowledge panel' and 'the empty entity scaffolding is why there is no Knowledge Panel.' OVERTURNED: Google's own documentation says the markup helps it understand and disambiguate an organization and can influence which logo is shown in a panel — it shapes a panel that already exists. Panels are granted on entity notability and corroboration across the open web, and most single-brand Shopify stores never get one regardless of how complete their schema is.
- 'Organization.logo fixes the generic globe.' OVERTURNED: the result-header icon is the FAVICON, a separate feature with separate requirements. Organization.logo (min 112x112) feeds the knowledge panel and logo selection. You need both, but only the favicon produces the circle. Also downgraded from 'mechanical cause' to 'necessary precondition' — Google states a favicon is not guaranteed to appear even when every guideline is met.
- 'Google recommends a favicon of at least 8x8, larger than 48x48 preferred.' OUTDATED: the current spec requires a square that is a multiple of 48px (48, 96, 144, or an SVG at 1:1). 512x512 is not a multiple of 48, so the originally-specified master file violates the stated requirement. Serve 96x96 or 144x144; keep 512x512 for Organization.logo, which has its own 112x112 minimum.
- 'Submit the deleted URLs to the Removals tool to flush them from the index in hours.' OVERTURNED: Removals temporarily hides URLs from results for about six months and does not deindex; Google says explicitly that you must make the removal permanent by other means. The 404 is what deindexes. Removals is cosmetic cover, not the fix, and 'flushed in hours' is the most common misuse of the tool.
- 'If there is a manual action, nothing else will produce a brand SERP until it is revoked.' OVERTURNED on two counts: the overwhelming majority of scaled-content enforcement is algorithmic, so the absence of a manual action is not an all-clear; and manual actions are frequently partial, in which case the favicon, meta description, schema and social links all take effect normally. Check the report, but do not sequence the whole plan behind it.
- 'Look for a manual action labelled Thin content with little or no added value.' OUTDATED: the current Manual actions report uses 'Major spam problems' (the entry that references scaled content abuse) and 'Site abused with third-party spam'; there is no longer a 'Pure spam' label. Read the whole report and screenshot whatever appears rather than hunting one string.
- 'A reconsideration request filed too early burns the queue slot.' OVERTURNED as invented mechanics: there is no queue slot. Google processes requests in batches grouped by language and violation type, and the documented cost of a premature request is that it fails and you wait again. The underlying advice — fix everything before filing — stands.
- 'Merchant Center verifies your site through Search Console', used to make GSC verification a hard prerequisite. OVERTURNED: Merchant Center's documented verification methods are email, ecommerce platform, HTML tag or file, Google Tag Manager, and Google Analytics. Shopify's Google & YouTube channel auto-verifies and auto-claims by injecting a meta tag with no Search Console involvement. The two can proceed in parallel.
- 'The Merchant Center Brand Profile is a genuine, claimable route and the only concrete mechanism besides the favicon.' OVERTURNED: you claim one by clicking a 'Manage this brand profile' box that appears only if Google has already generated an eligible profile, access is limited in a staged rollout, and editing is restricted to super admins. For a brand whose exact-name query returns a 'Did you mean' and a nail salon, there is nothing to claim. It is the same algorithmic entity gate as the knowledge panel with a management UI attached — check quarterly, do not plan around it.
- 'transitTimeLabel' in the ShippingService block. OVERTURNED: not a property in Google's ShippingService/ShippingConditions spec. 'Ships in 1-3 business days' is handling time and belongs in ShippingService.handlingTime as a duration, not as a free-text label.
- A hasShippingService block declaring only the free $75+ tier. OVERTURNED: omitting the paid tiers asserts a simpler policy than reality (Economy $4.99 / Standard $7.99 under $75, Express $25, Expedited $35) — the same class of error the whole program exists to remove. The corrected graph emits five ShippingConditions.
- PDP shippingDetails with a flat shippingRate of 0 across all 354 products. OVERTURNED: that is a false price claim on every cart under $75 and a Merchant Center misrepresentation trigger, reproduced two sections after the same analysis condemned the FAQ's false claims. Use the real rate plus freeShippingThreshold.
- A hardcoded priceValidUntil date across all 354 products. OVERTURNED as risky: Google warns a product may stop showing as a rich result once the date is past, creating a day on which merchant-listing eligibility silently dies store-wide. Render it dynamically or omit it — it is recommended, not required.
- 'Place the Organization JSON-LD on the homepage AND on /pages/about (Google permits either).' OVERTURNED: Google's wording is the home page OR a single page describing the organization — one or the other. Duplicating the block gives Google two competing merchant-level declarations to reconcile.
- 'alternateName is how you tell Google the apostrophe variants are one entity' and 'the direct counter to the Did you mean.' OVERTURNED as folklore: Google's Organization documentation does not list alternateName among the properties it consumes, and Google normalises apostrophes and punctuation in both queries and entity names routinely. 'Did you mean' is generated from query logs and language models, not from your markup. Add alternateName as hygiene; the actual driver of the hijack is that the salon has real corroboration and the brand has none.
- 'Google rewrites both competitors' homepage titles to the bare brand name, so chasing a title tag is low-yield.' PARTLY OVERTURNED: the mechanism is the site names feature, which is distinct from general title rewriting and is scoped to the HOMEPAGE only. The conclusion survives for the homepage but does not transfer to the 354 PDPs and the collection pages, where titles are fully in play and are one of the inputs Google names for sitelinks.
- 'Duplicate collections split the internal-link signal Google uses to pick sitelinks' and 'thin collections dilute the candidate pool.' OVERTURNED as invented mechanics: Google has documented no dilution or candidate-pool scoring for sitelinks. Consolidating duplicates and noindexing empty pages is defensible on crawl-efficiency, UX and repetition grounds — Google does name 'avoid repetitions' — but do not promise a causal path to sitelinks that does not exist.
- 'A 301 from a scraped article to a leggings page passes the topical association forward.' OVERTURNED: redirects do not transfer topical contamination. The correct and documented reason not to do it is that Google treats a redirect to an irrelevant page as a soft 404, so it neither consolidates signals nor removes the URL cleanly.
- 'Every redirect must be one hop' treated as critical, and the existing two-hop chain as urgent. DOWNGRADED: Googlebot follows redirect chains (roughly up to ten hops per crawl attempt) and one two-hop chain is not material. Tidy it, but not in week one.
- 'The AI Overview hijack is Google reaching for the nearest confident entity match.' OVERTURNED as invented retrieval mechanics: Google has published nothing describing AI Overview entity selection that way. AI Overviews are also non-deterministic across sessions, locations and phrasings, so a single capture is an observation with a date and a query string, not a measurable site condition or a before/after metric.
- 'A Wikidata item will meet the same fate as a Wikipedia article', and 'a deletion leaves a conflict-of-interest flag on the creating account.' OVERTURNED: Wikidata's notability bar is materially lower and differently shaped — a clearly identifiable entity describable with serious, publicly available references, not significant independent coverage. And deletion does not apply an automatic COI flag; COI is a behavioural guideline enforced case-by-case. The 'not yet' verdict stands on source availability, not on account damage.
- 'No Google documentation lists Wikidata as an entity source, therefore it cannot seed the Knowledge Graph.' OVERTURNED as an argument from silence: Google does not document what feeds the Knowledge Graph in either direction, its own help states panel content draws on sources across the web including Wikipedia, and the Knowledge Graph descends from Freebase, which Google migrated into Wikidata. The defensible point is the operational one: Wikidata requires independent references to exist first, so it is not a shortcut.
- 'A gmail support address is a direct E-E-A-T negative' and per-page 'E-E-A-T rationale' framing. OVERTURNED as folklore: E-E-A-T is a concept in the quality-rater guidelines, not a score Google computes from your contact address. Move off gmail and fix the misspelled address for customer trust and deliverability — not because it moves a ranking dial.
- 'FAQPage markup is worth keeping for entity clarity.' OVERTURNED: there is no documented basis for FAQPage contributing to entity understanding. The real reasons to act are that it produces zero SERP surface and that it currently carries false consumer-policy claims.
- 'Delete the eleven competitor-trademark collections.' OVERTURNED as destructive: they hold real merchandised inventory (170, 110 and 79 products in the top three) and two are homepage-linked. Rename the handle with the redirect checkbox ticked. Also corrected: Shopify does NOT auto-create a redirect when you delete a collection, so any deletion needs its redirect built manually and in advance.
- 'Rename the Halara UltraSculpt collection title to UltraSculpt Leggings.' OVERTURNED: the ™ signals UltraSculpt as Halara's asserted mark, so stripping the house name and keeping the product mark does not cure the exposure. Rename to a descriptor you can defend and check the register before reusing 'UltraSculpt' anywhere — it is currently in the <title> of every PDP in that line.
- 'Rename the collection to ultrasculpt-leggings with the redirect box ticked.' OVERTURNED: that handle is already occupied by a live redirect to the homepage, so the save may collide and a stale contradictory redirect row would remain. Delete the redirect row first.
- 'The store already has a 301 dumping /collections/shopware to the homepage.' OVERTURNED by live check — see the first correction above.
- 'Delete the six dead menus including main-menu.' OVERTURNED: Shopify's default Main menu and Footer menu cannot be deleted; only menus you created can be. Empty main-menu and leave it unreferenced. Also: one source gave the same gid as both the live header and a dead menu to delete, and named a different gid in its action text — re-query menus before touching any of them.
- 'Rename the menu handle away from halara-inspired-menu.' OVERTURNED as risky: themes select menus by handle, so a rename silently empties the header until someone reselects it in the theme editor — which cannot be patched on the published theme. The handle is not crawlable, so this is cosmetic work with real downside.
- 'Confirm the sitemap regenerates at Online Store > Preferences.' OVERTURNED: Shopify's Preferences page exposes no sitemap control or regeneration status. Verify by fetching sitemap_blogs_1.xml directly and resubmit in Search Console.
- 'Changing the blog handle auto-creates redirects for its articles.' OVERTURNED: the auto-redirect checkbox is reliable for products, collections, pages and individual articles, not for a parent blog handle change. Build the article redirects manually.
- 'Export Search Console /blogs/ performance before deleting' as the gating mitigation. OVERTURNED as unsatisfiable: Google does not backfill performance data for a property that was not previously verified, so the export will very likely be empty and would deadlock the most urgent action. Use Shopify's own analytics for per-URL sessions instead, or accept the deletion on liability grounds.
- 'Paid PR distribution now exposes your domain to a site reputation abuse manual action.' OVERTURNED: that policy governs third-party content published on a HOST site to exploit the host's ranking signals; the action lands on the syndicating publisher, not on the brand whose release was syndicated. Skip paid PR because it produces no editorially-independent reference, not because it penalises you.
- 'Sitelinks come in blocks of six — engineer exactly six destinations.' OVERTURNED: the number is chosen per query, per device and per session, from zero to about six, and changes over time. Give Google six strong candidates; do not promise a count.
- 'Google-Extended must be unblocked for AI Overview eligibility.' OVERTURNED: Google-Extended governs Gemini app and Vertex AI training and grounding, not AI Overviews or AI Mode, which are governed by Googlebot plus snippet controls. The check that actually matters and was missing everywhere is for nosnippet, data-nosnippet, max-snippet and noindex directives left behind by an app.
- 'An unlinked page is not a sitelink candidate.' OVERTURNED: orphan pages reachable via the XML sitemap are crawled, indexed and can rank. Add the footer links for users and for the internal link graph Google does name — but the absolute claim is unsupported.
- 'Verbatim repetition of an identical string across hosts makes a RAG generator copy it extractively, while varied phrasing causes category drift.' OVERTURNED as a fabricated mechanism stated in engineering vocabulary. The defensible and sufficient version is that consistent FACTS across sources reduce the chance a model picks up a contradictory one. Byte-identity also carries a real unpriced cost: the same paragraph on 354 PDPs plus a sitewide footer is boilerplate bloat.
- 'Nothing needs to be granted on the Shopify side — the API token covers everything.' OVERTURNED, and it answered the wrong question: the Admin API has no DNS endpoint, so the Search Console TXT record needs owner-level admin UI; the favicon upload, the six social settings, the homepage meta description and the Google & YouTube install are all admin-UI actions; and live-theme writes are refused, so publishing needs the duplicate-and-publish flow.
- 'Live theme is 145468096563.' LIKELY STALE: the store reverted to a copy (145574625331) in September and later notes reference other theme IDs. Query themes(roles:[MAIN]) and confirm before any duplicate-patch-publish cycle, or you risk rolling back the discount-ladder work. There is also a 20-theme cap, so the duplicate step can fail outright.
- 'The homepage google-site-verification token means a third party holds a verified Search Console property and can see your data.' DOWNGRADED from documented to open question: the token is real and confirmed live, but a token string proves only that someone generated one. It does not prove verification succeeded, that the property still exists, or who holds it. Abandoned tokens from half-finished setups are the most common cause. The Ownership verification screen is the only thing that answers it.
- 'Removing the verification meta tag de-verifies whoever holds the property.' OVERTURNED: Search Console accepts multiple simultaneous verification methods per owner, and a GA4 tag is also present, so they may well be verified by another method. Become an owner yourself, then remove other owners and their verification methods.
- 'The Site reputation policy applies to the scraped blog.' CORRECT AS STATED IN ONE AUDIT AND WORTH PRESERVING: it does NOT apply — it covers third-party content published on a host to exploit the host's established ranking signals, and Celeste has none. The applicable policies are Scraping and Scaled content abuse. Citing site reputation abuse to Google would signal a misdiagnosis.
- 'Scaled content abuse has been Google's most aggressively enforced violation since 2024.' OVERTURNED: Google publishes no enforcement-volume breakdown by policy, so no violation can be ranked. The point survives without the superlative.
- 'Only 3 blog articles are genuinely original and should be migrated.' DOWNGRADED: 'no foreign canonical leaked' is evidence of a sloppier scrape, not of originality, and one keeper was found emitting JSON-LD with author name '5K20RB-1R' — the myshopify subdomain presented as a human author, the same deceptive-authorship defect. Phrase-check each keeper and fix the author field before migrating.

---

## Code and copy artifacts

```
========================================================================
CELESTE L'AMOUR — BRAND SERP PROGRAM: COMPLETE COPY-PASTE ARTIFACTS
Verified live against celestelamour.com on 2026-09-24.
Every ALL-CAPS or {{BRACED}} token is a fact only the owner has.
Do NOT ship with a placeholder in place: an absent property is fine,
a wrong one is not.
========================================================================


========================================================================
SECTION 0 — CURRENT STATE, MEASURED (so you can prove the delta)
========================================================================
$ curl -s https://celestelamour.com/ | grep -ci 'rel="icon"'        -> 0
$ curl -s -o /dev/null -w "%{http_code} %{size_download}" \
        https://celestelamour.com/favicon.ico                        -> 404 0
$ curl -s https://celestelamour.com/ | grep -ci 'name="description"' -> 0
$ curl -s https://celestelamour.com/ | grep -c 'FAQPage'             -> 1
$ curl -s https://celestelamour.com/blogs/verbs-list/hazel-eyes-color \
        -o /dev/null -w "%{http_code}"                               -> 200
$ curl -s https://celestelamour.com/collections/halara-leggings \
        -o /dev/null -w "%{http_code}"                               -> 200
$ curl -s https://celestelamour.com/pages/about \
        -o /dev/null -w "%{http_code} -> %{redirect_url}"
        -> 301 -> https://celestelamour.com/      (there is NO About page)
$ curl -s https://celestelamour.com/pages/faq      -> 404
$ curl -s https://celestelamour.com/pages/shipping -> 404
$ curl -s https://celestelamour.com/pages/returns  -> 404
$ curl -s https://celestelamour.com/collections/shapewear \
        -> 301 -> https://celestelamour.com/   (homepage dump = soft 404)
$ curl -s https://celestelamour.com/collections/shopware  -> 404 (does not exist)
$ curl -s https://celestelamour.com/sitemap_blogs_1.xml | grep -c "<loc>" -> 52

Live Organization JSON-LD, verbatim, today:
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Celeste L’Amour",
  "url": "https://celestelamour.com",
  "sameAs": ["","","","","",""]
}

Also live on the homepage and unaccounted for:
  <meta name="google-site-verification"
        content="Fbovc5mBzSzsSQ3-bLHp57Pzv7HufA59yhZqwiNtvyY">
  GA4 property G-ZDY137ZMH2
  <meta name="facebook-domain-verification"
        content="cm84a1bvjy1usbbcjcxk1fejtgrd6f">


========================================================================
SECTION 1 — THE CANONICAL BRAND BOILERPLATE
Pick it once. Never reword it. The value is consistency of FACTS
across sources, not byte-identity as a ranking trick — but keeping
the wording stable costs nothing and removes drift.
Use the curly apostrophe U+2019 in display text.
========================================================================

ONE SENTENCE (use as the homepage meta description, ~160 chars):
Celeste L'Amour is an online direct-to-consumer women's activewear brand
known for sculpting leggings and everyday essentials designed for comfort
and confidence.

TWO SENTENCES (About page first paragraph, Organization.description,
social bios, LinkedIn About):
Celeste L'Amour is an online direct-to-consumer women's activewear brand.
Founded in {{FOUNDING_YEAR}} and based in {{CITY}}, {{STATE}}, the company
is known for sculpting leggings and everyday essentials designed for
comfort, confidence and everyday wear.

ONE PARAGRAPH (press boilerplate, LinkedIn, Pinterest, YouTube):
Celeste L'Amour is an online direct-to-consumer women's activewear brand.
Founded in {{FOUNDING_YEAR}} and based in {{CITY}}, {{STATE}}, the company
is known for sculpting leggings and everyday essentials designed for
comfort, confidence and everyday wear. Its range spans leggings, pants,
shorts, dresses and denim, with most styles priced around $45. Celeste
L'Amour sells directly to customers in the United States at
celestelamour.com, ships within 1-3 business days, offers free standard
shipping on orders over $75, and accepts returns on unworn items with tags
within 30 days. The brand's tagline is "Made for the practice. Worn for the
rest of it."

WHY THIS SHAPE: [Name] is a [qualifier] [audience] [category] brand.
Founded in [year] and based in [place], the company is known for
[differentiator]. That is the frame Google's Halara AI Overview reproduces,
because it is the frame the Wikipedia lead uses. Do not open with the
tagline, a question, or the "Celeste means of the sky" etymology — that
paragraph is currently your SERP snippet and it contains no product words.


========================================================================
SECTION 2 — HOMEPAGE TITLE AND META DESCRIPTION
Shopify Admin > Online Store > Preferences.
Type the REAL characters. These fields are plain text and are escaped on
output, so typing &rsquo; or &amp; renders those literal sequences.
Do NOT paste a hardcoded <title> into theme.liquid — the theme already
renders one from {{ page_title }} for every template.
========================================================================

Homepage title (58 chars):
Celeste L'Amour | Sculpting Leggings & Everyday Activewear

Homepage meta description (159 chars):
Celeste L'Amour is an online direct-to-consumer women's activewear brand
known for sculpting leggings and everyday essentials designed for comfort
and confidence.

Optional, more commercial alternative (155 chars) — use this one if you
would rather lead with category and price than with the entity sentence:
Shop Celeste L'Amour sculpting leggings, joggers, dresses and denim.
Free US shipping over $75. 30-day returns on unworn items with tags.

Liquid fallback for the head, so og/twitter stop echoing the bare brand
name (they currently both read "Celeste L'Amour"):

{%- liquid
  assign brand_1s = "Celeste L'Amour is an online direct-to-consumer women's activewear brand known for sculpting leggings and everyday essentials designed for comfort and confidence."
  assign meta_desc = page_description | default: brand_1s
-%}
<meta name="description" content="{{ meta_desc | escape }}">
<meta property="og:site_name" content="Celeste L'Amour">
<meta property="og:title" content="{{ page_title | escape }}">
<meta property="og:description" content="{{ meta_desc | escape }}">
<meta property="og:url" content="{{ canonical_url }}">
<meta property="og:image" content="{{ 'og-celeste-1200x630.jpg' | file_url }}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{{ page_title | escape }}">
<meta name="twitter:description" content="{{ meta_desc | escape }}">
<meta name="twitter:image" content="{{ 'og-celeste-1200x630.jpg' | file_url }}">

NOTE ON file_url vs asset_url: asset_url resolves ONLY against the theme's
assets/ folder. A file uploaded to Content > Files is NOT an asset and must
use file_url, or the tag emits a 404. Pick one and be consistent.


========================================================================
SECTION 3 — FAVICON
========================================================================
PREFERRED (no code): Shopify Admin > Online Store > Themes > Customize >
Theme settings > Brand & sharing > Favicon. Upload a 96x96 or 144x144
square PNG (Google's current spec wants a multiple of 48px; 48 is the floor,
not the target). Use a monogram or single letter — it renders at ~16-20px,
so a full lockup is illegible.

FIRST, CONFIRM THE THEME EMITS IT. This is a third-party theme, not stock
Dawn, so the setting may not exist:
  grep -n "settings.favicon\|brand_favicon" layout/theme.liquid

If it emits at 32px (the Dawn default), raise it:
  FIND:    | image_url: width: 32, height: 32
  REPLACE: | image_url: width: 96, height: 96

If the theme has NO favicon setting, add this to <head> on a DUPLICATED
theme, hosting the file in Content > Files for a STABLE URL — do NOT use
asset_url, which is theme-scoped and versioned and therefore changes every
time you duplicate and republish, which is exactly how an already-granted
favicon gets lost:

<link rel="icon" type="image/png" sizes="96x96"
      href="{{ 'favicon-96.png' | file_url }}">
<link rel="icon" type="image/png" sizes="192x192"
      href="{{ 'favicon-192.png' | file_url }}">
<link rel="apple-touch-icon" sizes="180x180"
      href="{{ 'apple-touch-icon-180.png' | file_url }}">

Do not add a second rel="icon" if the theme already emits one.

VERIFY:
  curl -s https://celestelamour.com/ | grep -i 'rel="icon"'
  curl -sL -o /dev/null -w '%{http_code} %{content_type}\n' <the icon URL>
Then Search Console > URL Inspection > request indexing on the homepage.
Google's own caveat: a favicon is not guaranteed to appear even when every
guideline is met, and the globe can persist for weeks after the fix.


========================================================================
SECTION 4 — THE ENTITY GRAPH (replaces ALL THREE current ld+json blocks)
Homepage ONLY. Guard with {% if template == 'index' %} ... {% endif %}.
Google recommends this on the home page OR a single page describing the
organization — one or the other, not both. Do not duplicate on /pages/about.
This block was parsed and validated: 3 nodes, all @id references resolve.
Write the curly apostrophe as ’ so Liquid/HTML escaping cannot corrupt it.
========================================================================

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "OnlineStore",
      "@id": "https://celestelamour.com/#organization",
      "name": "Celeste L’Amour",
      "alternateName": ["Celeste L'Amour", "Celeste Lamour", "CelesteLamour", "Celeste L Amour"],
      "legalName": "{{LEGAL_ENTITY_NAME}}",
      "url": "https://celestelamour.com/",
      "logo": {
        "@type": "ImageObject",
        "@id": "https://celestelamour.com/#logo",
        "url": "{{LOGO_URL_512_SQUARE_PNG}}",
        "contentUrl": "{{LOGO_URL_512_SQUARE_PNG}}",
        "width": 512,
        "height": 512,
        "caption": "Celeste L’Amour"
      },
      "image": { "@id": "https://celestelamour.com/#logo" },
      "description": "Celeste L’Amour is an online direct-to-consumer women’s activewear brand. Founded in {{FOUNDING_YEAR}} and based in {{CITY}}, {{STATE}}, the company is known for sculpting leggings and everyday essentials designed for comfort, confidence and everyday wear.",
      "slogan": "Made for the practice. Worn for the rest of it.",
      "foundingDate": "{{FOUNDING_YEAR}}",
      "address": {
        "@type": "PostalAddress",
        "@id": "https://celestelamour.com/#address",
        "addressLocality": "{{CITY}}",
        "addressRegion": "{{STATE}}",
        "addressCountry": "US"
      },
      "contactPoint": [{
        "@type": "ContactPoint",
        "contactType": "customer support",
        "email": "{{SUPPORT_EMAIL}}",
        "telephone": "{{SUPPORT_PHONE_E164}}",
        "areaServed": "US",
        "availableLanguage": ["en"]
      }],
      "brand": {
        "@type": "Brand",
        "@id": "https://celestelamour.com/#brand",
        "name": "Celeste L’Amour",
        "logo": { "@id": "https://celestelamour.com/#logo" }
      },
      "sameAs": ["https://www.facebook.com/celestelamourr"],
      "hasMerchantReturnPolicy": {
        "@type": "MerchantReturnPolicy",
        "@id": "https://celestelamour.com/#returnpolicy",
        "applicableCountry": ["US"],
        "returnPolicyCountry": "US",
        "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
        "merchantReturnDays": 30,
        "returnMethod": "https://schema.org/ReturnByMail",
        "returnFees": "{{RETURN_FEES_ENUM}}",
        "refundType": "https://schema.org/FullRefund",
        "merchantReturnLink": "https://celestelamour.com/policies/refund-policy"
      },
      "hasShippingService": {
        "@type": "ShippingService",
        "@id": "https://celestelamour.com/#shipping-us",
        "name": "United States shipping",
        "handlingTime": {
          "@type": "ServicePeriod",
          "duration": { "@type": "QuantitativeValue", "minValue": 1, "maxValue": 3, "unitCode": "DAY" },
          "businessDays": [
            "https://schema.org/Monday","https://schema.org/Tuesday","https://schema.org/Wednesday",
            "https://schema.org/Thursday","https://schema.org/Friday"
          ]
        },
        "shippingConditions": [
          {
            "@type": "ShippingConditions",
            "name": "Free Standard Shipping",
            "shippingDestination": [{ "@type": "DefinedRegion", "addressCountry": "US" }],
            "orderValue": { "@type": "MonetaryAmount", "minValue": 75, "currency": "USD" },
            "shippingRate": { "@type": "MonetaryAmount", "value": 0, "currency": "USD" },
            "transitTime": { "@type": "ServicePeriod", "duration": { "@type": "QuantitativeValue", "minValue": 3, "maxValue": 5, "unitCode": "DAY" } }
          },
          {
            "@type": "ShippingConditions",
            "name": "Economy Shipping",
            "shippingDestination": [{ "@type": "DefinedRegion", "addressCountry": "US" }],
            "orderValue": { "@type": "MonetaryAmount", "minValue": 0, "maxValue": 74.99, "currency": "USD" },
            "shippingRate": { "@type": "MonetaryAmount", "value": 4.99, "currency": "USD" },
            "transitTime": { "@type": "ServicePeriod", "duration": { "@type": "QuantitativeValue", "minValue": 5, "maxValue": 8, "unitCode": "DAY" } }
          },
          {
            "@type": "ShippingConditions",
            "name": "Standard Shipping",
            "shippingDestination": [{ "@type": "DefinedRegion", "addressCountry": "US" }],
            "orderValue": { "@type": "MonetaryAmount", "minValue": 0, "maxValue": 74.99, "currency": "USD" },
            "shippingRate": { "@type": "MonetaryAmount", "value": 7.99, "currency": "USD" },
            "transitTime": { "@type": "ServicePeriod", "duration": { "@type": "QuantitativeValue", "minValue": 3, "maxValue": 5, "unitCode": "DAY" } }
          },
          {
            "@type": "ShippingConditions",
            "name": "Express Shipping",
            "shippingDestination": [{ "@type": "DefinedRegion", "addressCountry": "US" }],
            "shippingRate": { "@type": "MonetaryAmount", "value": 25, "currency": "USD" },
            "transitTime": { "@type": "ServicePeriod", "duration": { "@type": "QuantitativeValue", "minValue": 2, "maxValue": 2, "unitCode": "DAY" } }
          },
          {
            "@type": "ShippingConditions",
            "name": "Expedited Shipping",
            "shippingDestination": [{ "@type": "DefinedRegion", "addressCountry": "US" }],
            "shippingRate": { "@type": "MonetaryAmount", "value": 35, "currency": "USD" },
            "transitTime": { "@type": "ServicePeriod", "duration": { "@type": "QuantitativeValue", "minValue": 1, "maxValue": 1, "unitCode": "DAY" } }
          }
        ]
      }
    },
    {
      "@type": "WebSite",
      "@id": "https://celestelamour.com/#website",
      "url": "https://celestelamour.com/",
      "name": "Celeste L’Amour",
      "alternateName": "Celestelamour",
      "inLanguage": "en-US",
      "publisher": { "@id": "https://celestelamour.com/#organization" }
    },
    {
      "@type": "WebPage",
      "@id": "https://celestelamour.com/#webpage",
      "url": "https://celestelamour.com/",
      "name": "Celeste L’Amour | Sculpting Leggings & Everyday Activewear",
      "isPartOf": { "@id": "https://celestelamour.com/#website" },
      "about": { "@id": "https://celestelamour.com/#organization" },
      "primaryImageOfPage": { "@id": "https://celestelamour.com/#logo" },
      "inLanguage": "en-US"
    }
  ]
}
</script>

PLACEHOLDER VALUES:
  {{LEGAL_ENTITY_NAME}}      e.g. "VIRTULIFT LLC"  (confirm before publishing)
  {{LOGO_URL_512_SQUARE_PNG}} a stable CDN URL, min 112x112 per Google,
                              512x512 recommended. NOT the favicon — they
                              are two different features.
  {{FOUNDING_YEAR}}           "2023" or "2023-04". Omit the property entirely
                              rather than guess.
  {{CITY}} / {{STATE}}        e.g. "Chicago" / "IL". Street line deliberately
                              omitted — address is recommended, not required,
                              and publishing a residence is permanent.
  {{SUPPORT_EMAIL}}           ONE branded address. Not adminstrator@ (typo,
                              bounces) and not the gmail address.
  {{SUPPORT_PHONE_E164}}      "+1-312-555-0100" style. Omit if unmonitored.
  {{RETURN_FEES_ENUM}}        "https://schema.org/FreeReturn" ONLY if you
                              genuinely pay for the return label. Otherwise
                              "https://schema.org/ReturnShippingFees" plus a
                              returnShippingFeesAmount MonetaryAmount.

RULES:
 - sameAs has exactly one entry because exactly one profile is confirmed.
   Add others ONLY after logging in and confirming, and after that profile's
   own website field points back at https://celestelamour.com.
 - OnlineStore, never LocalBusiness. A returns address is not a storefront
   and a LocalBusiness claim is a misleading local result.
 - alternateName is hygiene. It does NOT fix "Did you mean: celeste l'amour".
 - Nothing here contains aggregateRating, and nothing should until real
   published reviews exist.


========================================================================
SECTION 5 — DELETE FROM THE HOMEPAGE
========================================================================
1) The entire FAQPage JSON-LD block. FAQ rich results were removed from
   Google Search in May 2026 and the Search Console report, Rich Results
   Test support and API support were dropped through mid-2026. Zero SERP
   upside remains, and the block currently asserts "Exchanges are free
   either way" plus a $125 threshold and a 60-night window that contradict
   your own refund and shipping policies.
   FIX THE VISIBLE COPY FIRST — the liability is on the page, not in the
   script tag. Deleting only the JSON-LD removes zero exposure.
   Before editing sections/faq.liquid, grep the rendered head: an SEO or
   FAQ app may be injecting it and will re-add it on the next render.

2) The WebSite SearchAction / sitelinks search box block. The feature was
   removed globally on 21 November 2024. Keep the WebSite node (it is in
   the graph above, for the site-name signal); drop the potentialAction.

3) Any orphan schema snippet no file includes (e.g. an EComposer
   ecom_google_snippet.liquid) so the next person greps once.


========================================================================
SECTION 6 — CORRECTED CUSTOMER-FACING COPY
Every string below matches /policies/shipping-policy and
/policies/refund-policy as published. Replace the false versions wherever
they appear: homepage FAQ section, /pages/about, the homepage comparison
table, the announcement bar.
========================================================================

REPLACEMENTS (false -> true):
  "shipping is complimentary over $125"
    -> "shipping is free on orders over $75"
  "Complimentary shipping over $125"
    -> "Free shipping over $75"
  "You have 60 nights."
    -> "You have 30 days from delivery."
  "60 nights, free returns and exchanges"
    -> "30-day returns, prepaid label"
  "Try at home window 60 nights / Free returns and exchanges"
    -> "30 days / Prepaid return label"
  "Returns and exchanges are free, you do not need the original packaging,
   and worn is fine."
    -> "Items must be unworn, with tags, in their original packaging."
  "Exchanges are free either way."
    -> DELETE THE SENTENCE. There is no exchange programme.
  "Orders placed before 2pm ship the same business day."
    -> "Orders are processed within 1-3 business days."
  "Delivery is typically two to five business days"
    -> "Standard delivery is 3-5 business days; Economy is 5-8."

CORRECTED FAQ COPY — visible HTML on a new /pages/faq, NOT JSON-LD:

Q: How long does delivery take?
A: Orders are processed within 1-3 business days. Standard shipping arrives
   in 3-5 business days and Economy in 5-8. Express is 2 business days and
   Expedited is 1. Standard shipping is free on orders over $75; under $75
   it is $4.99 Economy or $7.99 Standard.

Q: What if I don't like them?
A: You have 30 days from delivery. Items need to be unworn, with tags, in
   their original packaging. Email us and we'll start the return.

Q: Can I exchange for a different size?
A: We don't run exchanges. Return the item within 30 days for a full refund
   and place a new order in the size you want — it's faster than an
   exchange queue.

Q: I'm between sizes. Which way do I go?
A: Size down for a firmer hold, size up for a softer one. Cloudform relaxes
   slightly over the first two or three wears and then holds.

Q: Is Celeste L'Amour a legitimate company?
A: Yes. Celeste L'Amour is operated by {{LEGAL_ENTITY_NAME}}, registered in
   {{STATE}}, and has been selling direct to customers since
   {{FOUNDING_YEAR}}. You can reach a person at {{SUPPORT_EMAIL}} and we
   reply within one business day.
   (Never write "Yes, we are 100% legit" — that phrasing is the signature
   of reputation-management spam and reads as a negative signal.)


========================================================================
SECTION 7 — PDP PRODUCT SCHEMA ADDITIONS (all 354 products)
Validated JSON. Policies are written INLINE, not as an @id reference to the
homepage, because Google parses each URL independently and will NOT resolve
#returnpolicy from another page.
NO aggregateRating. NO hardcoded priceValidUntil. NO flat shippingRate 0.
========================================================================

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Product",
  "@id": "https://celestelamour.com/products/{{HANDLE}}#product",
  "name": "{{PRODUCT_TITLE}}",
  "description": "{{PLAIN_TEXT_DESCRIPTION}}",
  "image": ["{{IMAGE_URL_1}}"],
  "brand": { "@id": "https://celestelamour.com/#brand" },
  "offers": [
    {
      "@type": "Offer",
      "@id": "https://celestelamour.com/products/{{HANDLE}}?variant={{VARIANT_ID}}#offer",
      "name": "{{VARIANT_TITLE}}",
      "sku": "{{VARIANT_SKU}}",
      "url": "https://celestelamour.com/products/{{HANDLE}}?variant={{VARIANT_ID}}",
      "price": "{{PRICE}}",
      "priceCurrency": "USD",
      "availability": "https://schema.org/InStock",
      "itemCondition": "https://schema.org/NewCondition",
      "seller": { "@id": "https://celestelamour.com/#organization" },
      "hasMerchantReturnPolicy": {
        "@type": "MerchantReturnPolicy",
        "applicableCountry": ["US"],
        "returnPolicyCountry": "US",
        "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
        "merchantReturnDays": 30,
        "returnMethod": "https://schema.org/ReturnByMail",
        "returnFees": "{{RETURN_FEES_ENUM}}",
        "refundType": "https://schema.org/FullRefund",
        "merchantReturnLink": "https://celestelamour.com/policies/refund-policy"
      },
      "shippingDetails": [
        {
          "@type": "OfferShippingDetails",
          "shippingLabel": "Standard",
          "shippingRate": { "@type": "MonetaryAmount", "value": 7.99, "currency": "USD" },
          "shippingDestination": { "@type": "DefinedRegion", "addressCountry": "US" },
          "freeShippingThreshold": { "@type": "MonetaryAmount", "value": 75, "currency": "USD" },
          "deliveryTime": {
            "@type": "ShippingDeliveryTime",
            "handlingTime": { "@type": "QuantitativeValue", "minValue": 1, "maxValue": 3, "unitCode": "DAY" },
            "transitTime": { "@type": "QuantitativeValue", "minValue": 3, "maxValue": 5, "unitCode": "DAY" }
          }
        },
        {
          "@type": "OfferShippingDetails",
          "shippingLabel": "Economy",
          "shippingRate": { "@type": "MonetaryAmount", "value": 4.99, "currency": "USD" },
          "shippingDestination": { "@type": "DefinedRegion", "addressCountry": "US" },
          "freeShippingThreshold": { "@type": "MonetaryAmount", "value": 75, "currency": "USD" },
          "deliveryTime": {
            "@type": "ShippingDeliveryTime",
            "handlingTime": { "@type": "QuantitativeValue", "minValue": 1, "maxValue": 3, "unitCode": "DAY" },
            "transitTime": { "@type": "QuantitativeValue", "minValue": 5, "maxValue": 8, "unitCode": "DAY" }
          }
        }
      ]
    }
  ]
}
</script>

If you want priceValidUntil (recommended, not required), render it, never
hardcode it, or merchant-listing eligibility silently dies store-wide on a
date nobody diarised:
  "priceValidUntil": "{{ 'now' | date: '%s' | plus: 31536000 | date: '%Y-%m-%d' }}"

Also normalise brand.name across all PDPs from the straight apostrophe to
U+2019 so it is byte-identical to Organization.name, and prefer the @id
reference above to a bare string.


========================================================================
SECTION 8 — THE SIX SITELINK TARGET DESTINATIONS
Anchor = short and IDENTICAL in header, footer, homepage tiles, breadcrumbs.
Title  = the descriptive string Google uses as an input to the label.
Sitelinks are algorithmic. This improves the raw material; it does not
produce them, and Google rewrites labels freely.
========================================================================
1  /collections/leggings
   anchor : Leggings
   title  : Leggings for Women | High-Waisted, Pocket & Flare | Celeste L'Amour
   H1     : Leggings for Women

2  /collections/best-sellers          [canonical best-seller URL]
   anchor : Best Sellers
   title  : Best-Selling Women's Activewear | Celeste L'Amour
   H1     : Best Sellers

3  /collections/joggers
   anchor : Joggers & Pants
   title  : Women's Joggers & Pants | Soft Everyday Bottoms | Celeste L'Amour
   H1     : Women's Joggers & Pants

4  /collections/dresses-skirts
   anchor : Dresses
   title  : Women's Dresses & Skirts | Built-In Shorts & Stretch | Celeste L'Amour
   H1     : Women's Dresses & Skirts

5  /collections/new-arrivals
   anchor : New Arrivals
   title  : New Arrivals | Latest Women's Activewear | Celeste L'Amour
   H1     : New Arrivals

6  /collections/denim
   anchor : Denim
   title  : Women's Denim | Stretch Jeans, Flare & Wide Leg | Celeste L'Amour
   H1     : Women's Denim

Likely substitutes Google may pick instead — build them anyway, they are
trust pages: /pages/about ("About Us"), /collections/sales ("Sale").


========================================================================
SECTION 9 — FOOTER REBUILD
Current footer: Search, Your Privacy Choices, Leggings, Privacy Policy,
Terms of service — plus TWO child links ("Butt Lifting Leggings",
"Yoga Leggings") both pointing at the SAME /collections/leggings URL.
Three anchors, one destination, which is exactly what Google's anchor-text
guidance rules out.
========================================================================
SHOP                HELP                COMPANY           LEGAL
Leggings            Contact Us          About Us          Privacy Policy
Joggers & Pants     FAQ                 Journal           Terms of Service
Dresses             Shipping                              Refund Policy
Denim               Returns                               Shipping Policy
Shorts              Size Guide                            Your Privacy Choices
New Arrivals        Track Order
Best Sellers
Sale
+ a social row with ONLY confirmed profiles as real crawlable <a> links.

Anchors must match the header character for character. Before editing any
menu, re-query menus { id handle title } and confirm which handle the
PUBLISHED theme renders. Do NOT rename a menu handle — themes select menus
by handle and a rename silently empties the header. Shopify's default
"Main menu" and "Footer menu" cannot be deleted; empty them instead.


========================================================================
SECTION 10 — COLLECTION CLEANUP: REDIRECTS
Online Store > Navigation > URL Redirects. Import as CSV.
CRITICAL ORDERING: Shopify serves a live resource in preference to a
redirect, so a redirect whose source still resolves will save but never
fire. Create each redirect AFTER the source is renamed or deleted.
Shopify does NOT auto-create redirects when you DELETE a collection — only
when you rename a handle with the checkbox ticked.
Every redirect must be ONE HOP and must never target the bare homepage.
========================================================================
"Redirect from","Redirect to"
/collections/bestsellers,/collections/best-sellers
/collections/avada-best-sellers,/collections/best-sellers
/collections/shop-all,/collections/best-sellers
/collections/all-product,/collections/best-sellers
/collections/optimize,/collections/best-sellers
/collections/empty,/collections/best-sellers
/collections/leggings-similar-styles,/collections/leggings
/collections/denim-style,/collections/denim
/collections/city-commute,/collections/work-commute
/collections/running-workout,/collections/sport-wear

FIX THESE EXISTING BAD REDIRECTS (verified live):
  /collections/shapewear -> /          Repoint to a real shapewear
                                       collection. A deep-URL-to-homepage
                                       redirect is treated as a soft 404,
                                       and "shapewear" is a high-intent
                                       commercial handle you are wasting.
  /collections/ultrasculpt-leggings -> /   DELETE this redirect row BEFORE
                                       renaming any collection to that
                                       handle, or the save collides.
  /products/lightly-lined-bra -> /     Repoint or delete.
  /pages/404 -> /                      Delete.
  /collections/best-sellers-copy -> black-friday-shapewear-sale
                                     -> memorial-day-shapewear-sale
                                       Two-hop chain. Repoint the first to
                                       the final target. Low priority —
                                       Googlebot follows chains — but tidy.

NOT A PROBLEM: /collections/shopware returns a plain 404 and does not
exist. An earlier reading listed it as a homepage-dump redirect; it is not.

COMPETITOR-TRADEMARK COLLECTIONS — RENAME, DO NOT DELETE. These hold real
inventory (170 / 110 / 79 products in the top three) and two are homepage-
linked. Rename the handle with "Create a URL redirect" TICKED:
  gymshark-demo-leggings-womens                  -> leggings-women
  gymshark-demo-leggings-womens-discount-high-to-low -> delete (dup of above)
  gymshark-demo-high-waisted-leggings            -> high-waisted-leggings
  gymshark-demo-seamless-leggings                -> seamless-leggings
  gymshark-demo-squat-proof                      -> squat-proof-leggings
  gymshark-demo-ruched-bum                       -> scrunch-butt-leggings
  gymshark-demo-flared-leggings                  -> flare-leggings
  gymshark-demo-leggings-with-pockets            -> leggings-with-pockets
  gymshark-demo-tall-leggings                    -> tall-leggings
  gymshark-demo-petite-leggings                  -> petite-leggings
  halara-leggings                                -> sculpt-leggings
  halara-ultrasculpt-leggings                    -> contour-leggings
URGENT: the last one's visible TITLE is "Halara UltraSculpt(TM) Leggings".
Change the TITLE today. Do NOT rename it to "UltraSculpt Leggings" —
UltraSculpt is the part most likely to be someone else's protected mark.
Check the USPTO register before reusing that word anywhere.


========================================================================
SECTION 11 — SHOPIFY ADMIN GRAPHQL (token already on disk, verified)
Endpoint: https://${SHOPIFY_SHOP}/admin/api/2025-07/graphql.json
Header:   X-Shopify-Access-Token: ${SHOPIFY_ADMIN_TOKEN}
SHOPIFY_SHOP in the .env ALREADY ends in .myshopify.com — do not append it.
========================================================================

# Confirm which theme is actually published before ANY theme work.
# Do not assume 145468096563; the store reverted to a copy in September.
query { themes(first: 10, roles: [MAIN]) { nodes { id name role } } }

# Inventory the blogs and articles (READ-ONLY, run and archive first)
query { blogs(first: 20) { nodes { id handle title articlesCount } } }
query { blog(id: "gid://shopify/Blog/89583812659") {
  handle articles(first: 250) { nodes { id handle title isPublished } } } }

# Move a keeper to a new blog — ONE first, verify, then the rest
mutation { blogCreate(blog: {title: "Journal", handle: "journal"}) {
  blog { id handle } userErrors { field message } } }
mutation { articleUpdate(id: "gid://shopify/Article/<ID>",
  article: {blogId: "gid://shopify/Blog/<NEW_BLOG_ID>"}) {
  article { id handle } userErrors { field message } } }

# DESTRUCTIVE — archive raw HTML of all ~45 URLs first. No undo.
mutation { blogDelete(id: "gid://shopify/Blog/89583812659") {
  deletedBlogId userErrors { field message } } }

# Create a redirect (only AFTER the source 404s or is renamed)
mutation($r: UrlRedirectInput!) {
  urlRedirectCreate(urlRedirect: $r) {
    urlRedirect { id path target } userErrors { field message } } }
# variables: {"r":{"path":"/collections/bestsellers","target":"/collections/best-sellers"}}


========================================================================
SECTION 12 — NOINDEX SNIPPET (theme.liquid <head>)
Use noindex,FOLLOW so products are not orphaned while the page drops.
Do NOT run an unattended "under 8 products" rule — it will silently
noindex seasonal collections the moment inventory dips. Keep an allowlist.
========================================================================
{%- if template.name == 'collection' -%}
  {%- assign force_noindex = 'all,tc-ladder-leggings-core,buy-2-get-32-off,buy-1-get-1-free' | split: ',' -%}
  {%- if force_noindex contains collection.handle -%}
    <meta name="robots" content="noindex,follow">
  {%- endif -%}
{%- endif -%}

DELETE OUTRIGHT: /collections/swim (0 products — a hard-fail page).
DO NOT add Disallow rules in robots.txt.liquid for anything you delete.
A blocked URL cannot be crawled, so Google never sees the 404 and the
deindexing stalls indefinitely. This is the single most common way to
turn a clean removal into a permanent one that never removes.


========================================================================
SECTION 13 — BASELINE RECORD (save as baseline.json, re-run monthly)
========================================================================
{
  "captured_at": "2026-09-24",
  "method": "Chrome logged out, US location, google.com, &gl=us&hl=en",
  "queries_to_run": [
    "celeste lamour","celeste l'amour","celestelamour","celestelamour.com",
    "celeste lamour leggings","celeste lamour reviews","is celeste lamour legit",
    "who owns celeste lamour","site:celestelamour.com","site:celestelamour.com/blogs"
  ],
  "per_query": {
    "brand_site_position": null,
    "did_you_mean": "",
    "result_title": "",
    "result_snippet_verbatim": "",
    "favicon_shown": "globe | brand-logo | none",
    "sitelinks": [],
    "ai_overview_fired": false,
    "ai_overview_entity": "",
    "ai_overview_text_verbatim": "",
    "people_also_ask": []
  },
  "index_state": {
    "site_operator_count_SCREENSHOT_ONLY_NOT_A_METRIC": null,
    "gsc_page_indexing_indexed": null,
    "gsc_indexed_blogs_urls": null,
    "sitemap_blogs_loc_count": 52
  },
  "gsc": {
    "property_type": "NOT_VERIFIED",
    "other_verified_owners": [],
    "unknown_verification_tokens": ["Fbovc5mBzSzsSQ3-bLHp57Pzv7HufA59yhZqwiNtvyY"],
    "manual_action_label": "",
    "brand_query_impressions_28d": null
  },
  "onsite_measured_2026_09_24": {
    "homepage_meta_description_present": false,
    "favicon_link_rel_icon_present": false,
    "favicon_ico_status": 404,
    "organization_sameas_nonempty_count": 0,
    "organization_logo_present": false,
    "organization_description_present": false,
    "faqpage_schema_present": true,
    "pages_about_status": "301 -> /",
    "pages_faq_status": 404,
    "pages_shipping_status": 404,
    "pages_returns_status": 404,
    "scraped_blog_live": true
  }
}


========================================================================
SECTION 14 — VERIFICATION COMMANDS (run after every deploy)
========================================================================
# favicon now exists and is crawlable (currently 0)
curl -s https://celestelamour.com/ | grep -ci 'rel="icon"'

# meta description now exists (currently 0)
curl -s https://celestelamour.com/ | grep -ci 'name="description"'

# FAQPage is gone (currently 1)
curl -s https://celestelamour.com/ | grep -c 'FAQPage'

# no false exchange claim anywhere on the homepage
curl -s https://celestelamour.com/ | grep -ci 'free either way'

# exactly ONE Organization node, with the right @id (watch for app re-injection)
curl -s https://celestelamour.com/ | grep -o '"@id": *"https://celestelamour.com/#organization"' | wc -l

# sameAs no longer contains empty strings
curl -s https://celestelamour.com/ | grep -o '"sameAs":[^]]*]'

# no competitor marks in homepage hrefs
curl -s https://celestelamour.com/ | grep -oiE 'href="[^"]*(halara|gymshark)[^"]*"' | wc -l

# the scraped blog is gone (currently 200)
curl -s -o /dev/null -w "%{http_code}\n" \
  https://celestelamour.com/blogs/verbs-list/hazel-eyes-color

# blog sitemap shrank (currently 52)
curl -s https://celestelamour.com/sitemap_blogs_1.xml | grep -c "<loc>"

# the trust pages now exist (currently 301/404/404/404)
for u in /pages/about /pages/faq /pages/shipping /pages/returns; do
  printf "%-20s " "$u"
  curl -s -o /dev/null -w "%{http_code}\n" "https://celestelamour.com$u"
done

# renamed collections return a single-hop 301
curl -s -o /dev/null -w "%{http_code} -> %{redirect_url}\n" \
  https://celestelamour.com/collections/gymshark-demo-leggings-womens

Then: Rich Results Test and validator.schema.org on the homepage and three
PDPs, and Search Console > URL Inspection > Test Live URL > View tested
page > More info > Structured data to confirm Google actually parsed it.
```
