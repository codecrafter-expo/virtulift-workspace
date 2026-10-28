"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Image from "next/image";
import type { Ad, AdCopy, CopyVariation, LibraryData } from "./types";

const statusLabels = { review: "Generated · quality check pending", pending: "Generation pending", attention: "Correction needed" };
const LIKES_KEY = "celeste.foreplay.likes.v1";

function CopyButton({ text, label = "Copy primary text" }: { text: string; label?: string }) {
  const [message, setMessage] = useState("");
  async function copy() {
    try { await navigator.clipboard.writeText(text); setMessage("Copied"); }
    catch { setMessage("Select the text below to copy"); }
    setTimeout(() => setMessage(""), 2500);
  }
  return <span className="copy-action"><button onClick={copy} disabled={!text}>{label}</button><span role="status">{message}</span></span>;
}

function CopySection({ title, copy, adapted = false }: { title: string; copy: AdCopy; adapted?: boolean }) {
  return <section className="copy-section"><h3>{title}</h3>
    {(["primary", "headline", "description"] as const).map(field => <div className={`copy-field ${field}-field`} key={field}>
      {field !== "primary" && <b>{field === "headline" ? "Headline" : adapted ? "Description / credibility & social proof" : "Description"}</b>}
      <div className="copy-field-tools">{adapted && copy[field] && <CopyButton text={copy[field]} label={field === "primary" ? "Copy primary text" : `Copy ${field}`} />}</div>
      {copy[field] ? <pre>{copy[field]}</pre> : <p className="unavailable">{adapted ? "Not supplied for this selection" : "Not supplied by source"}</p>}
    </div>)}
  </section>;
}

function CopyVariations({ variations, focus }: { variations: CopyVariation[]; focus: string }) {
  return <details className="copy-variations"><summary>Ad Copy Variation <span>4 additional options</span></summary>
    <p>The Product + offer adaptation above is option 1. These four options give you five primary texts, headlines, and descriptions to choose from.</p>
    <p className="variation-focus">Matched to: {focus}.</p>
    {variations.map((v, i) => <section className="copy-variation" key={v.sourceAdId}>
      <h3>Variation {i + 2}</h3><p className="variation-source">Copy from <a href={`#${v.sourceAdId}`}>{v.sourceBrand} · {v.sourceAdId}</a></p>
      <CopySection title="Primary text" copy={v.copy} adapted />
    </section>)}
  </details>;
}

function Media({ src, alt, pending = false, blocked = false, onOpen }: { src: string | null; alt: string; pending?: boolean; blocked?: boolean; onOpen?: () => void }) {
  const [failed, setFailed] = useState(false);
  useEffect(() => setFailed(false), [src]);
  if (!src || failed) return <div className="placeholder"><span aria-hidden="true">{pending && !blocked ? "◌" : "□"}</span><strong>{failed ? "Image unavailable" : blocked ? "Generation blocked" : pending ? "Regeneration pending" : "Source image unavailable"}</strong><p>{failed ? "This image failed to load. Use its download link to open the saved file." : blocked ? "The generator rejected this recreation. No finished UltraSculpt image exists for this slot; reloading or waiting for sync will not complete it." : pending ? "The original is saved. Its Celeste version will appear after the next import of completed session assets." : "Use the original source link below to view this reference."}</p></div>;
  const image = <Image src={src} alt={alt} width={1200} height={1200} sizes="(max-width: 700px) 100vw, 610px" loading="lazy" onError={() => setFailed(true)} />;
  return onOpen ? <button className="image-link open-image" onClick={onOpen} aria-label={`View all details: ${alt}`} aria-haspopup="dialog">{image}</button> : <a className="image-link" href={src} target="_blank" rel="noreferrer" title="Open full-size image">{image}</a>;
}

type AdSelection = { versionIndex: number; cardIndex: number; cardVersionId: string };
type OpenAd = { ad: Ad; number: number; selection: AdSelection };
function AdArticle({ ad, number, liked, onLike, onOpen, initialSelection, expanded = false }: { ad: Ad; number: number; liked: boolean; onLike: () => void; onOpen?: (selection: AdSelection) => void; initialSelection?: AdSelection; expanded?: boolean }) {
  const [versionIndex, setVersionIndex] = useState(initialSelection?.versionIndex ?? Math.max(0, ad.versions.length - 1));
  const [cardIndex, setCardIndex] = useState(() => initialSelection?.cardIndex ?? (ad.cards.length ? Math.max(0, ad.cards.findIndex(c => c.generated)) : -1));
  const [cardVersionId, setCardVersionId] = useState(initialSelection?.cardVersionId ?? "");
  const open = onOpen ? () => onOpen({ versionIndex, cardIndex, cardVersionId }) : undefined;
  const version = ad.versions[versionIndex];
  const card = cardIndex >= 0 ? ad.cards[cardIndex] : undefined;
  const original = card ? card.original : ad.original;
  const generated = card ? card.versions.find(v => v.id === cardVersionId)?.image || card.generated : version?.image || null;
  const generatedCards = ad.cards.filter(c => c.generated).length;
  const emptyCopy: AdCopy = { primary: "", headline: "", description: "" };
  const selectedCardVersion = card?.versions.find(v => v.id === cardVersionId) || card?.versions[card.versions.length - 1];
  const adaptedCopy = card ? selectedCardVersion?.copy || card.copy || ad.adaptedCopy : version?.copy || ad.adaptedCopy;

  return <article id={expanded ? `expanded-${ad.id}` : ad.id} className={open ? "review-card" : "expanded-card"} onClick={open ? e => { if (!(e.target as HTMLElement).closest("button,a,input,select,textarea,summary,details") && !window.getSelection()?.toString()) open(); } : undefined}>
    <div className="article-top"><span className="eyebrow">{ad.format} <span> / {ad.id}</span></span><div className="article-actions"><span className={`status ${ad.status}`}>{statusLabels[ad.status]}</span><button className="like-ad" aria-pressed={liked} aria-label={`${liked ? "Unlike" : "Like"} ad ${ad.id}`} onClick={onLike}>{liked ? "★ Liked" : "☆ Like ad"}</button></div></div>
    <h2>{open ? <button className="open-ad" onClick={open} aria-haspopup="dialog">{String(number).padStart(2, "0")} · {ad.brand} · {ad.title}<span>View full ad ↗</span></button> : <>{String(number).padStart(2, "0")} · {ad.brand} · {ad.title}</>}</h2>
    <div className="ad-meta"><span><strong>{ad.days ?? "Unknown"}</strong> {ad.days == null ? "runtime" : "observed days"}</span><span>{ad.cards.length ? `Carousel · ${generatedCards}/${ad.cards.length} cards generated` : "Static image"}</span>{ad.rank && <span>Source rank {ad.rank}</span>}<a href={`#${ad.id}`} aria-label={`Link to ${ad.id}`}>#{ad.id}</a></div>
    <div className="ad-controls"><div className="version-row"><span>{ad.batch}</span>{ad.versions.length > 0 && <label>Celeste version <select value={versionIndex} onChange={e => { setVersionIndex(Number(e.target.value)); setCardIndex(-1); }}>{ad.versions.map((v, i) => <option value={i} key={v.id}>{v.label}</option>)}</select></label>}</div>
    {version?.archived && <p className="archive-note">Archived offer: this version preserves the October 10 FALLSALE copy. It is not the current offer.</p>}
    {ad.cards.length > 0 && <div className="carousel-nav" aria-label={`Carousel cards for ${ad.id}`}>{ad.versions.some(v => v.image) && <button aria-pressed={cardIndex === -1} onClick={() => setCardIndex(-1)}>Overview</button>}{ad.cards.map((c, i) => <button key={c.id} aria-pressed={cardIndex === i} onClick={() => { setCardIndex(i); setCardVersionId(""); }}>Card {i + 1}{c.generated ? " · generated" : " · pending"}</button>)}</div>}
    {card && card.versions.length > 1 && <label>Card version <select value={cardVersionId || card.versions[card.versions.length - 1].id} onChange={e => setCardVersionId(e.target.value)}>{card.versions.map(v => <option key={v.id} value={v.id}>{v.label}</option>)}</select></label>}
    </div><div className="pair media-pair">
      <figure><figcaption>Original reference {original && <a href={original} download>Download original</a>}</figcaption><Media onOpen={open} src={original} alt={`Original ${ad.brand} ad ${ad.id}${card ? `, card ${cardIndex + 1}` : ""}`} /></figure>
      <figure><figcaption>UltraSculpt edit {generated && <a href={generated} download>Download PNG</a>}</figcaption><Media onOpen={open} src={generated} alt={`Celeste UltraSculpt recreation of ${ad.id}${card ? `, card ${cardIndex + 1}` : ""}`} pending blocked={!generated && ad.status === "attention"} /></figure>
    </div>
    <div className="ad-context">{card && <div className="card-caption"><b>Original card {cardIndex + 1}</b><p>{card.headline || "Headline not supplied"}{card.description ? ` · ${card.description}` : ""}</p></div>}
    <p className={`review-note ${ad.status === "attention" ? "attention-note" : ""}`}>{ad.note}</p></div>
    <div className="pair copy-pair"><CopySection title="Original copy" copy={ad.originalCopy} /><CopySection title="Product + offer adaptation" copy={adaptedCopy || emptyCopy} adapted /></div>
    <CopyVariations key={card?.id || ad.id} variations={card?.copyVariations || ad.copyVariations} focus={card?.copyVariationFocus || ad.copyVariationFocus} />
    <details><summary>Edit prompt</summary><p>{version?.promptNote || "No generation prompt is saved for this selection yet."}</p>{version?.prompt && <pre>{version.prompt}</pre>}</details>
    <details><summary>Source and session details</summary><dl className="source-details"><dt>Session</dt><dd>{ad.session}</dd><dt>Source ID</dt><dd>{ad.sourceId || "Not supplied"}</dd><dt>Started</dt><dd>{ad.started || "Not supplied"}</dd><dt>Source status at capture</dt><dd>{ad.sourceLive === null ? "Not supplied" : ad.sourceLive ? "Active when captured" : "Inactive when captured"}</dd><dt>Draft notes</dt><dd>{version?.note || ad.note}</dd></dl></details>
    <p className="source-line">{ad.sourceUrl && <><a href={ad.sourceUrl} target="_blank" rel="noreferrer">Foreplay source ↗</a> · </>}{ad.days ?? "Unknown"} observed days; longevity is a proxy, not verified profitability.</p>
  </article>;
}

function AdDialog({ item, liked, onLike, onClose }: { item: OpenAd; liked: boolean; onLike: () => void; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current!;
    const previous = document.body.style.overflow;
    const focus = document.activeElement as HTMLElement | null;
    document.body.style.overflow = "hidden";
    const show = () => { if (!dialog.open) dialog.showModal(); };
    const ready = (event: MessageEvent) => { if (event.origin === window.location.origin && event.source === window.parent && event.data?.type === "celeste-ad-dialog-ready") show(); };
    window.addEventListener("message", ready);
    if (window.parent === window) show();
    else window.parent.postMessage({ type: "celeste-ad-dialog", open: true }, window.location.origin);
    return () => {
      dialog.close();
      window.removeEventListener("message", ready);
      document.body.style.overflow = previous;
      window.parent.postMessage({ type: "celeste-ad-dialog", open: false }, window.location.origin);
      focus?.focus({ preventScroll: true });
    };
  }, []);
  return <dialog ref={ref} className="ad-dialog" aria-labelledby="ad-dialog-title" onCancel={e => { e.preventDefault(); onClose(); }} onClick={e => { if (e.target === e.currentTarget) onClose(); }}>
    <div className="dialog-toolbar"><h2 id="ad-dialog-title">Ad details · {item.ad.id}</h2><button autoFocus onClick={onClose} aria-label="Close ad details">Close ✕</button></div>
    <AdArticle ad={item.ad} number={item.number} liked={liked} onLike={onLike} initialSelection={item.selection} expanded />
  </dialog>;
}

export default function Library({ data }: { data: LibraryData }) {
  const [query, setQuery] = useState("");
  const [format, setFormat] = useState("all");
  const [brand, setBrand] = useState("all");
  const [batch, setBatch] = useState("all");
  const [adSet, setAdSet] = useState("all");
  const [status, setStatus] = useState("all");
  const [sort, setSort] = useState("session");
  const [openedAd, setOpenedAd] = useState<OpenAd | null>(null);
  const [compact, setCompact] = useState(true);
  const [likedIds, setLikedIds] = useState<string[]>([]);
  const [likedOnly, setLikedOnly] = useState(false);
  const [likesReady, setLikesReady] = useState(false);
  const [likesError, setLikesError] = useState("");
  const [pendingAnchor, setPendingAnchor] = useState("");
  const formats = [...new Set(data.ads.map(a => a.format))].sort();
  const brands = [...new Set(data.ads.map(a => a.brand))].sort();
  const batches = [...new Set(data.ads.map(a => a.batch))];
  const adSets = [...new Set(data.ads.map(a => a.adSet).filter((s): s is string => !!s))].sort();
  const generatedCount = data.ads.filter(a => a.versions.some(v => v.image) || a.cards.some(c => c.generated)).length;
  useEffect(() => {
    function loadLikes() {
      try {
        const saved: unknown = JSON.parse(localStorage.getItem(LIKES_KEY) || "[]");
        if (!Array.isArray(saved)) throw new Error("Invalid saved shortlist");
        const knownIds = new Set(data.ads.map(a => a.id));
        setLikedIds([...new Set(saved.filter((id): id is string => typeof id === "string" && knownIds.has(id)))]);
        setLikesError("");
      } catch { setLikesError("Saved likes could not be loaded. Download your shortlist before closing this tab."); }
      setLikesReady(true);
    }
    function onStorage(event: StorageEvent) { if (event.key === LIKES_KEY || event.key === null) loadLikes(); }
    loadLikes(); window.addEventListener("storage", onStorage);
    return () => window.removeEventListener("storage", onStorage);
  }, [data.ads]);
  function toggleLike(id: string) {
    const next = likedIds.includes(id) ? likedIds.filter(value => value !== id) : [...likedIds, id];
    setLikedIds(next);
    try { localStorage.setItem(LIKES_KEY, JSON.stringify(next)); setLikesError(""); }
    catch { setLikesError("Your browser could not save these likes. Download your shortlist before closing this tab."); }
  }
  const filtered = useMemo(() => {
    const q = query.trim().toLocaleLowerCase();
    const result = data.ads.filter(a => (!likedOnly || likedIds.includes(a.id)) && (format === "all" || a.format === format) && (brand === "all" || a.brand === brand) && (batch === "all" || a.batch === batch) && (adSet === "all" || (adSet === "unassigned" ? !a.adSet : a.adSet === adSet)) && (status === "all" || a.status === status) && (!q || [a.id, a.brand, a.title, a.format, a.adSet, a.originalCopy.primary, a.originalCopy.headline, ...a.versions.map(v => `${v.copy.primary} ${v.copy.headline}`)].join(" ").toLocaleLowerCase().includes(q)));
    if (sort === "longest") result.sort((a, b) => (b.days ?? -1) - (a.days ?? -1));
    if (sort === "shortest") result.sort((a, b) => (a.days ?? Infinity) - (b.days ?? Infinity));
    if (sort === "brand") result.sort((a, b) => a.brand.localeCompare(b.brand));
    return result;
  }, [data.ads, query, format, brand, batch, adSet, status, sort, likedOnly, likedIds]);

  useEffect(() => {
    function jump() {
      let id = decodeURIComponent(window.location.hash.slice(1));
      if (/^ad-\d+$/.test(id)) id = `fb-${id.slice(3).padStart(2, "0")}`;
      const index = data.ads.findIndex(a => a.id === id);
      if (index < 0) return;
      setQuery(""); setFormat("all"); setBrand("all"); setBatch("all"); setAdSet("all"); setStatus("all"); setSort("session");
      setLikedOnly(false); setPendingAnchor(id);
    }
    jump(); window.addEventListener("hashchange", jump);
    return () => window.removeEventListener("hashchange", jump);
  }, [data.ads]);
  useEffect(() => {
    if (!pendingAnchor) return;
    const el = document.getElementById(pendingAnchor);
    if (el) { el.scrollIntoView({ block: "start" }); setPendingAnchor(""); }
  }, [filtered, pendingAnchor]);

  function reset() { setQuery(""); setFormat("all"); setBrand("all"); setBatch("all"); setAdSet("all"); setStatus("all"); setSort("session"); setLikedOnly(false); }
  function exportCopy(ads = filtered, shortlist = false) {
    const text = ads.map(a => `# ${a.id} · ${a.brand}\n\nFormat: ${a.format}\nObserved runtime: ${a.days ?? "Unknown"} days\nStatus: ${statusLabels[a.status]}\nSource: ${a.sourceUrl}\n\n## Original copy\n\n${a.originalCopy.primary || "Not supplied"}\n\nHeadline: ${a.originalCopy.headline || "Not supplied"}\nDescription: ${a.originalCopy.description || "Not supplied"}\n\n${`## Product + offer adaptation\n\n${a.adaptedCopy.primary}\n\nHeadline: ${a.adaptedCopy.headline}\nDescription: ${a.adaptedCopy.description}`}\n\n${[a, ...a.cards].map(item => `## Ad Copy Variation — ${item.id}\n\n${item.copyVariations.map((v, i) => `### Variation ${i + 2} · Source ${v.sourceAdId}\n\n${v.copy.primary}\n\nHeadline: ${v.copy.headline}\nDescription: ${v.copy.description}`).join("\n\n")}`).join("\n\n")}\n\n${a.versions.map(v => `## ${v.label}\n\n${v.copy.primary || "Companion copy not supplied"}\n\nHeadline: ${v.copy.headline || "Not supplied"}\nDescription: ${v.copy.description || "Not supplied"}\n\n${v.note}`).join("\n\n")}\n\n---`).join("\n\n");
    const blob = new Blob([`# Celeste creative review library\n\n${data.notice}\nSnapshot: ${data.syncedAt}\n\n${text}`], {type: "text/markdown;charset=utf-8"});
    const url = URL.createObjectURL(blob); const a = document.createElement("a"); a.href = url; a.download = shortlist ? "celeste-liked-ads.md" : "celeste-ad-copy.md"; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  return <><main className={compact ? "compact-library" : ""} data-library-version={data.syncedAt}>
    <a className="skip-link" href="#results">Skip to ads</a>
    <header><div className="masthead"><a href="#" onClick={reset} className="wordmark">CELESTE L’AMOUR</a><span>CREATIVE LIBRARY <span className="preview-tag">PREVIEW</span></span></div>
      <p className="eyebrow mt-8">Originals → Celeste recreations</p><h1>Your ads, side by side.</h1>
      <p className="intro">Original layouts beside the generated UltraSculpt edits. Source copy, observed runtime, and every saved version — together in one review library.</p>
      <nav aria-label="Library actions"><button onClick={() => exportCopy()}>↓ Download copy document</button><a href="#session-notes">Session notes</a><span className="snapshot">Snapshot {new Intl.DateTimeFormat("en-US", {month:"short",day:"numeric",hour:"numeric",minute:"2-digit",timeZone:"America/New_York"}).format(new Date(data.syncedAt))} ET</span></nav>
    </header>
    <section className="stats" aria-label="Library overview"><div><strong>{data.ads.length}</strong><span>Original ads</span></div><div><strong>{generatedCount}</strong><span>With generated drafts</span></div><div><strong>{data.ads.length - generatedCount}</strong><span>Awaiting first image</span></div><div><strong>{formats.length}</strong><span>Creative formats</span></div></section>
    <div className="review-banner"><b>Internal creative review</b><p>{data.notice} Archived offer versions are labeled separately.</p><p>Quality checks are handled by Codex. “Quality check pending” does not require action from you. Your approval is needed before an ad is published or launched.</p></div>
    <section className="review-tools" aria-label="Mentor review shortlist">
      <label className="layout-choice">View<select value={compact ? "five" : "single"} onChange={e => setCompact(e.target.value === "five")}><option value="five">5 ads per row</option><option value="single">1 ad per row · larger details</option></select></label>
      <div className="review-tool-buttons"><button aria-pressed={!likedOnly} onClick={() => setLikedOnly(false)}>All ads</button><button aria-pressed={likedOnly} disabled={!likesReady} onClick={() => { reset(); setLikedOnly(true); }}>Liked ads ({likedIds.length})</button><button disabled={!likedIds.length} onClick={() => exportCopy(data.ads.filter(a => likedIds.includes(a.id)), true)}>↓ Download liked ads</button></div>
      <p>Click ☆ Like ad to save a pick. Likes stay saved in this browser on this computer, including after you close the tab.</p>
      {likesError && <p className="likes-error" role="alert">{likesError}</p>}
    </section>
    <section className="filters" aria-label="Search and filter ads"><label className="search-label"><span>Search the library</span><input type="search" placeholder="Search brand, ad ID, format or copy…" value={query} onChange={e => {setQuery(e.target.value);}} /></label>
      <div className="filter-grid">
        <label>Format<select value={format} onChange={e => {setFormat(e.target.value);}}><option value="all">All formats</option>{formats.map(f => <option key={f}>{f}</option>)}</select></label>
        <label>Brand<select value={brand} onChange={e => {setBrand(e.target.value);}}><option value="all">All brands</option>{brands.map(b => <option key={b}>{b}</option>)}</select></label>
        <label>Session batch<select value={batch} onChange={e => {setBatch(e.target.value);}}><option value="all">All batches</option>{batches.map(b => <option key={b}>{b}</option>)}</select></label>
        <label>Ad set<select value={adSet} onChange={e => {setAdSet(e.target.value);}}><option value="all">All ad sets</option>{adSets.map(s => <option key={s}>{s}</option>)}<option value="unassigned">Unassigned</option></select></label>
        <label>Status<select value={status} onChange={e => {setStatus(e.target.value);}}><option value="all">All statuses</option>{Object.entries(statusLabels).map(([v, l]) => <option value={v} key={v}>{l}</option>)}</select></label>
        <label>Sort by<select value={sort} onChange={e => {setSort(e.target.value);}}><option value="session">Session order</option><option value="longest">Longest runtime</option><option value="shortest">Shortest runtime</option><option value="brand">Brand A–Z</option></select></label>
      </div>
    </section>
    <div id="results" className="results-bar"><p role="status">{filtered.length ? `${filtered.length} ads · Scroll to review every ad` : "No matching ads"}</p><button className="text-button" onClick={reset}>Reset filters</button></div>
    <div className="ad-grid">{filtered.map((ad, i) => <AdArticle key={ad.id} ad={ad} number={i + 1} liked={likedIds.includes(ad.id)} onLike={() => toggleLike(ad.id)} onOpen={selection => setOpenedAd({ ad, number: i + 1, selection })} />)}</div>
    {!filtered.length && <div className="empty-state"><h2>{likedOnly && !likedIds.length ? "Your shortlist is empty." : "No ads match these filters."}</h2><p>{likedOnly && !likedIds.length ? "Choose Like ad on any creative, then return here to review your picks." : "Try a different brand, format, or search term."}</p><button onClick={reset}>Show all ads</button></div>}
    <footer id="session-notes"><h2>From your regeneration sessions</h2><p>The automatic sync checks saved Codex regeneration outputs every 15 minutes while the local computer and Codex scheduler are available. New images, revisions, and saved copy are checked and built before a fresh preview is deployed. The snapshot time above shows the data included in this version.</p><p>Revisions are grouped under their original ad. Only saved, attributable assets are imported; images that have not finished generating remain pending. An open page needs a reload to show a newer deployment.</p><p><b>Runtime means observed ad longevity in days.</b> These static ads have no video playback duration. Source activity is a recorded snapshot, not a live campaign check.</p><details><summary>Selection gaps from the source sessions</summary><ul>{data.shortfalls.map(s => <li key={s.name}>{s.name}: {s.selected}/{s.requested} references — {s.reason}.</li>)}</ul></details><p className="footer-credit">CELESTE L’AMOUR · CREATIVE REVIEW · NO CAMPAIGNS PUBLISHED</p></footer>
  </main>{openedAd && <AdDialog item={openedAd} liked={likedIds.includes(openedAd.ad.id)} onLike={() => toggleLike(openedAd.ad.id)} onClose={() => setOpenedAd(null)} />}</>;
}
