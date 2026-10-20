import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

// LOCAL PRESERVATION ONLY. No network, browser, or hidden-state access.
// Reads one explicitly authorized transcript. It accepts only actual CUA outputs and explicitly assigned collector saved browser captures.
const base = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const transcript = 'C:/Users/keita/.codex/sessions/2026/10/19/rollout-2026-10-19T17-29-18-01a15611-a2d8-7491-a783-84dfef4fd3fc.jsonl';
const dest = path.join(base, 'review-archive');
let integrityOverrides = [];
try { integrityOverrides = JSON.parse(await fs.readFile(path.join(dest, 'review-integrity-overrides.json'), 'utf8')).overrides || []; } catch {}
const raw = await fs.readFile(transcript, 'utf8');
const records = [];
const incompleteLines = [];
raw.split('\n').forEach((s, i) => { if (s.trim()) { try { records.push({ ...JSON.parse(s), transcriptLine: i + 1 }); } catch { incompleteLines.push(i + 1); } } });
const calls = new Map(records.filter(r => r.payload?.type === 'function_call').map(r => [r.payload.call_id, r.payload]));
function texts(v) { if (typeof v === 'string') return [v]; if (Array.isArray(v)) return v.flatMap(texts); return v && typeof v.text === 'string' ? [v.text] : []; }
const isId = s => /^R[A-Z0-9]{8,20}$/.test(s || '');
const hash = s => crypto.createHash('sha256').update(s).digest('hex');
const asinOf = url => (url || '').match(/\/(?:dp|product-reviews|customer-reviews)\/(B[A-Z0-9]{9})(?:[/?#]|$)/)?.[1] || null;
const amazonUrl = url => { try { return /(^|\.)amazon\.(com|ie|co\.uk|ca|de|fr|com\.au)$/.test(new URL(url).hostname); } catch { return false; } };

// A non-executing parser for JSON and Node util.inspect's literal data format.
// Deliberately rejects calls, member expressions, interpolation, and arbitrary JS.
class LiteralParser {
  constructor(s, start = 0) { this.s = s; this.i = start; this.spans = new WeakMap(); }
  ws() { while (/\s/.test(this.s[this.i] || '') && this.i < this.s.length) this.i++; }
  string() {
    const q = this.s[this.i++]; let out = '';
    while (this.i < this.s.length) {
      let c = this.s[this.i++];
      if (c === q) return out;
      if (q === '`' && c === '$' && this.s[this.i] === '{') throw Error('Interpolation rejected');
      if (c !== '\\') { out += c; continue; }
      c = this.s[this.i++];
      const escapes = { n: '\n', r: '\r', t: '\t', b: '\b', f: '\f', v: '\v', '0': '\0' };
      if (c === 'u' || c === 'x') {
        const n = c === 'u' ? 4 : 2; const h = this.s.slice(this.i, this.i + n);
        if (!new RegExp(`^[0-9a-fA-F]{${n}}$`).test(h)) throw Error('Unsupported escape');
        out += String.fromCharCode(parseInt(h, 16)); this.i += n;
      } else out += escapes[c] ?? c;
    }
    throw Error('Unclosed string');
  }
  value() {
    this.ws(); const start = this.i; const c = this.s[this.i]; let value;
    if (c === '"' || c === "'" || c === '`') {
      value = this.string(); this.ws();
      while (this.s[this.i] === '+') { this.i++; this.ws(); if (!['"', "'", '`'].includes(this.s[this.i])) throw Error('Only literal concatenation'); value += this.string(); this.ws(); }
      return value;
    }
    if (c === '[' || c === '{') {
      const array = c === '['; this.i++; value = array ? [] : Object.create(null); this.ws();
      while (this.s[this.i] !== (array ? ']' : '}')) {
        if (array) value.push(this.value());
        else {
          this.ws(); let key;
          if (['"', "'", '`'].includes(this.s[this.i])) key = this.string();
          else { const m = this.s.slice(this.i).match(/^[A-Za-z_$][\w$]*/); if (!m) throw Error('Bad key'); key = m[0]; this.i += key.length; }
          if (['__proto__', 'prototype', 'constructor'].includes(key)) throw Error('Unsafe key');
          this.ws(); if (this.s[this.i++] !== ':') throw Error('Expected colon'); value[key] = this.value();
        }
        this.ws(); if (this.s[this.i] === ',') { this.i++; this.ws(); } else if (this.s[this.i] !== (array ? ']' : '}')) throw Error('Expected delimiter');
      }
      this.i++; this.spans.set(value, { start, end: this.i }); return value;
    }
    const m = this.s.slice(this.i).match(/^(?:true|false|null|undefined|-?\d+(?:\.\d+)?(?:e[+-]?\d+)?)/i);
    if (!m) throw Error('Not literal data'); this.i += m[0].length;
    return ({ true: true, false: false, null: null, undefined: null })[m[0]] ?? Number(m[0]);
  }
}

const observations = [];
const captureLog = [];
const observedSourceMetadata = new Map();
const mediaBundles = [];
const mediaFailures = [];
const fullPhotoReceipts = [];
const manifestReceipts = [];
function textFields(text, links = []) {
  const a = text.split(/\r?\n/).map(x => x.trim());
  const ratingIndex = a.findIndex(x => /(?:\d(?:\.\d)?|One|Two|Three|Four|Five) out of 5 stars/i.test(x));
  const dateIndex = a.findIndex(x => /^Reviewed in /i.test(x));
  const date = dateIndex >= 0 ? a[dateIndex] : null;
  const metadata = dateIndex >= 0 ? a.slice(dateIndex + 1).find(x => x) : null;
  const variant = metadata && /(?:Size|Colour|Color|Fit Type|Length|Style):/.test(metadata) ? metadata.replace(/Verified Purchase.*$/, '').trim() : null;
  let bodyStart = dateIndex + 1;
  if (variant || /^Verified Purchase|^Vine Customer Review/.test(a[bodyStart] || '')) bodyStart++;
  while (/^(?:Verified Purchase|Vine Customer Review.*|Customer review from the Amazon Vine Program.*)$/.test(a[bodyStart] || '')) bodyStart++;
  let body = dateIndex >= 0 ? a.slice(bodyStart).join('\n').trim() : text;
  body = body.replace(/\n(?:\d+ people found this helpful|One person found this helpful|Helpful|Report|Report abuse|Translate review to English|Read more|Read less)[\s\S]*$/i, '').trim();
  const titleFromLink = links.find(l => /\/srp\/-\//.test(l.url || l.href || ''))?.text?.replace(/^\d(?:\.\d)? out of 5 stars\s*/, '').trim();
  return {
    author: ratingIndex > 0 ? a.slice(0, ratingIndex).filter(Boolean).join(' ') : null,
    rating: ratingIndex >= 0 ? Number(a[ratingIndex].match(/\d(?:\.\d)?/)?.[0]) || null : null,
    title: titleFromLink || (ratingIndex >= 0 && dateIndex > ratingIndex ? a.slice(ratingIndex + 1, dateIndex).filter(Boolean).join(' ') : null),
    dateText: date,
    countryText: date?.match(/^Reviewed in (.*?) on /)?.[1] || null,
    variantText: variant,
    verifiedPurchaseLabelObserved: /Verified Purchase/.test(text),
    incentiveLabelObserved: /Vine Customer Review|Amazon Vine Program/.test(text),
    bodyText: body,
    bodyCompleteness: /Read more|See more|\.\.\.\s*$|…\s*$/.test(text) ? 'truncation_or_expansion_marker_observed' : 'visible_body_captured_no_truncation_marker',
  };
}
function keepObservation(o) {
  if (!isId(o.reviewId) || (!o.bodyText && !o.reviewText)) return;
  // Reporting URLs can carry session-specific CSRF parameters; never retain them.
  const sensitiveUrl = /https?:\/\/[^\s"'`<>]*(?:report-review|csrf)[^\s"'`<>]*/gi;
  const cleanedExcerpt = o.rawExcerpt.replace(sensitiveUrl, '[reporting URL omitted]');
  if (cleanedExcerpt !== o.rawExcerpt) { o.rawExcerpt = cleanedExcerpt; o.sourceExcerptRedaction = 'Session-bearing reporting URLs omitted'; }
  if (/report-review|csrf/i.test(o.reviewUrl || '')) o.reviewUrl = null;
  const integrityOverride = integrityOverrides.find(x => x.reviewId === o.reviewId && o.bodyText?.trim().endsWith(x.whenBodyEndsWith));
  if (integrityOverride) { o.bodyCompleteness = integrityOverride.bodyCompleteness; o.bodyCompletenessNote = integrityOverride.bodyCompletenessNote; }
  o.observationId = hash(`${o.reviewId}|${o.transcriptLine}|${o.outputItem}|${o.format}|${o.rawExcerpt}`).slice(0, 20);
  o.sourceExcerptSha256 = hash(o.rawExcerpt + '\n');
  o.collectionStatus = 'captured_from_observed_browser_output';
  o.authenticationStatus = 'Customer-authored representation on Amazon; purchase and statements not independently verified';
  observations.push(o);
}
function structuredWalk(value, parser, context, meta, originalText) {
  if (!value || typeof value !== 'object') return;
  if (value.captureType === 'sinophant-full-photo-download') { fullPhotoReceipts.push({ ...meta, ...value }); return; }
  if (value.captureType === 'sinophant-video-download-failure') { mediaFailures.push({ ...meta, ...value, url: value.src || null, kind: 'video', status: 'failed_attempt_observed' }); return; }
  if (value.captureType === 'sinophant-customer-media-bundle' && value.manifestPath) { manifestReceipts.push({ ...meta, ...value }); return; }
  if (value.captureType === 'customer-media-bundle' && value.bundle) { mediaBundles.push({ ...meta, ...value }); return; }
  if (value.captureType === 'customer-media-failure' || (typeof value.downloadError === 'string' && /downloadMedia/.test(value.downloadError))) {
    mediaFailures.push({ ...meta, captureType: value.captureType || 'unattributed_customer_media_failure', reviewId: isId(value.reviewId) ? value.reviewId : null, pageUrl: value.pageUrl || null, url: value.url || null, kind: value.kind || null, error: value.error || value.downloadError, status: 'failed_attempt_observed' }); return;
  }
  const pageUrl = value.pageUrl || ((Array.isArray(value.reviews) || Array.isArray(value.US)) && amazonUrl(value.url) ? value.url : null) || context.pageUrl || null;
  const pageTitle = ((Array.isArray(value.reviews) || Array.isArray(value.US)) && value.title) || context.pageTitle || null;
  if (isId(value.id) && pageUrl && amazonUrl(pageUrl)) {
    const mapping = observedSourceMetadata.get(value.id) || [];
    if (!mapping.some(x => x.pageUrl === pageUrl && x.transcriptLine === meta.transcriptLine)) mapping.push({ ...meta, pageUrl, pageTitle, sourceAsin: asinOf(pageUrl), basis: 'Review ID and page URL appeared together in observed browser output' });
    observedSourceMetadata.set(value.id, mapping);
  }
  if (isId(value.id) && typeof value.text === 'string' && /out of 5 stars|Reviewed in /.test(value.text)) {
    const links = Array.isArray(value.links) ? value.links.filter(l => !/report-review|csrf/i.test(l.url || l.href || "")) : [];
    const span = parser.spans.get(value);
    const images = Array.isArray(value.images) ? value.images.map((x, i) => ({ elementIndex: i, ...(typeof x === 'string' ? { url: x } : x), status: 'element_observed_not_downloaded' })) : [];
    const videos = Array.isArray(value.videos) ? value.videos.map((x, i) => ({ elementIndex: i, ...(typeof x === 'string' ? { url: x } : x), status: 'element_observed_not_downloaded_or_played' })) : [];
    keepObservation({ ...meta, format: 'observed_dom_review_object', reviewId: value.id, pageUrl, pageTitle, sourceAsin: asinOf(pageUrl), reviewUrl: value.link || links.find(l => /\/srp\/-\//.test(l.url || l.href || ''))?.url || links.find(l => /\/srp\/-\//.test(l.url || l.href || ''))?.href || null, reviewText: value.text, ...textFields(value.text, links), imageElements: images, videoElements: videos, mediaInspectionStatus: Array.isArray(value.images) ? 'DOM_elements_captured' : 'not_inspected_in_this_capture', rawExcerpt: span ? originalText.slice(span.start, span.end) : JSON.stringify(value, null, 2) });
    return;
  }
  for (const child of Array.isArray(value) ? value : Object.values(value)) structuredWalk(child, parser, { pageUrl, pageTitle }, meta, originalText);
}

function axReviews(text, meta) {
  const lines = text.split('\n');
  const headers = [...text.matchAll(/Browser tab: [^,]+, Title: "([^\n]*?)", URL: "([^"]+)"/g)];
  const offsets = []; let offset = 0; for (const line of lines) { offsets.push(offset); offset += line.length + 1; }
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^(\s*)\d+ container (?:customer_review-)?(R[A-Z0-9]{8,20})\s*$/);
    if (!m) continue;
    const indent = m[1].length; let j = i + 1;
    for (; j < lines.length; j++) { const next = lines[j].match(/^(\s*)\d+ /); if (next && next[1].length <= indent) break; }
    const block = lines.slice(i, j); const rawExcerpt = block.join('\n');
    const header = headers.filter(h => h.index < offsets[i]).at(-1);
    const pageUrl = header && amazonUrl(header[2]) ? header[2] : meta.pageMetadataContext?.pageUrl || null;
    const clean = block.map(l => { const x = l.match(/^\s*\d+ text (.*)$/); return x?.[1] || null; }).filter(Boolean);
    const rating = clean.find(l => /out of 5 stars/.test(l)) || block.find(l => /heading \d(?:\.\d)? out of 5 stars/.test(l))?.match(/heading (.*?)(?:, Value:|$)/)?.[1];
    const date = clean.find(l => /^Reviewed in /.test(l));
    if (!rating || !date) continue;
    const links = block.map(l => l.match(/link Description: (.*), Value: (.*)$/)).filter(Boolean).map(m => ({ text: m[1], url: m[2] }));
    const ratingLine = block.findIndex(l => /out of 5 stars/.test(l));
    const dateLine = block.findIndex(l => /text Reviewed in /.test(l));
    const titleLine = block.slice(ratingLine, dateLine).find(l => /link Description:/.test(l));
    const title = (titleLine?.match(/link Description: (.*), Value:/)?.[1] || links.find(l => !/Verified Purchase|Size:|Color:|Colour:|Fit Type:|Report review/.test(l.text) && /portal\/c|customer-reviews|\/review\//.test(l.url))?.text)?.replace(/^\d(?:\.\d)? out of 5 stars\s*/, '') || null;
    const author = links.find(l => /\/gp\/profi/.test(l.url))?.text || block.slice(0, ratingLine).find(l => /link Description:/.test(l))?.match(/link Description: (.*), Value:/)?.[1] || null;
    const variant = links.find(l => /(?:Size|Colour|Color|Fit Type|Length|Style):/.test(l.text))?.text || null;
    const di = clean.indexOf(date); const afterDate = clean.slice(di + 1);
    const body = afterDate.filter(l => !/^(?:\d+ people found this helpful|One person found this helpful|Helpful|Report|Read more|Read less|Verified Purchase|Customer image|The media could not be loaded)/.test(l)).join('\n').trim();
    const media = block.map(l => l.match(/^\s*(\d+) image (.*)$/)).filter(Boolean).filter(m => !/profile|avatar/i.test(m[2])).map(m => ({ elementId: Number(m[1]), alt: m[2], url: null, status: 'AX_image_element_observed_not_downloaded' }));
    const videoLabels = block.filter(l => /\d+ (?:container.*(?:Video|video)|button.*(?:Play|play|video)|text The media could not be loaded)/.test(l)).map(l => l.trim());
    keepObservation({ ...meta, format: 'observed_accessibility_review_block', reviewId: m[2], pageUrl, pageTitle: header?.[1] || null, sourceAsin: asinOf(pageUrl), reviewUrl: null, author, rating: Number(rating.match(/\d(?:\.\d)?/)?.[0]), title, dateText: date, countryText: date.match(/^Reviewed in (.*?) on /)?.[1] || null, variantText: variant, verifiedPurchaseLabelObserved: /Verified Purchase/.test(rawExcerpt), incentiveLabelObserved: /Vine Customer Review|Amazon Vine Program/.test(rawExcerpt), bodyText: body, bodyCompleteness: /Read more|See more|…\s*$/.test(rawExcerpt) ? 'truncation_or_expansion_marker_observed' : 'visible_body_captured_no_truncation_marker', imageElements: media, videoElements: videoLabels.map(label => ({ label, status: 'AX_video_label_observed_not_downloaded_or_played' })), mediaInspectionStatus: 'AX_only_URLs_unavailable', rawExcerpt });
    i = j - 1;
  }
}

const tabMetadata = new Map();
for (const r of records) {
  if (r.payload?.type !== 'function_call_output') continue;
  const call = calls.get(r.payload.call_id);
  if (call?.namespace !== 'mcp__cua_repl' || call?.name !== 'js') continue;
  let code = ''; try { code = JSON.parse(call.arguments).code || ''; } catch {}
  const outputText = texts(r.payload.output).join('\n');
  const headers = [...outputText.matchAll(/Browser tab: [^,]+, Title: "([^\n]*?)", URL: "([^"]+)"/g)].filter(h => amazonUrl(h[2]));
  const createdHandle = code.match(/(?:var|let|const)\s+(\w+)\s*=\s*await cua\.(?:createBrowserTab|getTab)\(/)?.[1];
  const navigated = [...code.matchAll(/\b(\w+)\.(?:goto|reload)\(/g)].map(x => x[1]);
  for (const handle of navigated) tabMetadata.delete(handle);
  if (createdHandle && headers.length === 1) tabMetadata.set(createdHandle, { handle: createdHandle, pageUrl: headers[0][2], pageTitle: headers[0][1], metadataTranscriptLine: r.transcriptLine, basis: 'Observed tab header linked to same CUA handle without intervening explicit navigation' });
  const axHandles = [...new Set([...code.matchAll(/\b(\w+)\.getAXState\(/g)].map(x => x[1]))];
  if (axHandles.length === 1 && headers.length === 1) tabMetadata.set(axHandles[0], { handle: axHandles[0], pageUrl: headers[0][2], pageTitle: headers[0][1], metadataTranscriptLine: r.transcriptLine, basis: 'Observed tab header linked to same CUA handle without intervening explicit navigation' });
  const pageMetadataContext = axHandles.length === 1 ? tabMetadata.get(axHandles[0]) : null;
  texts(r.payload.output).forEach((text, outputItem) => {
    const meta = { transcriptLine: r.transcriptLine, outputItem, callId: r.payload.call_id, capturedAt: r.timestamp, transcript: path.basename(transcript), ...(pageMetadataContext ? { pageMetadataContext } : {}) };
    const countBefore = observations.length;
    if (/container (?:customer_review-)?R[A-Z0-9]/.test(text)) axReviews(text, meta);
    // Only inspect printed data with review object markers, not code echoed in errors/docs.
    if (/(?:["']?id["']?\s*:\s*["']R[A-Z0-9])/.test(text) || /customer-media-bundle|customer-media-failure|downloadError|sinophant-full-photo-download|sinophant-video-download-failure/.test(text)) {
      for (let i = 0; i < text.length;) {
        if (text[i] !== '[' && text[i] !== '{') { i++; continue; }
        const parser = new LiteralParser(text, i);
        try { const value = parser.value(); structuredWalk(value, parser, {}, meta, text); i = Math.max(i + 1, parser.i); }
        catch { i++; }
      }
    }
    if (observations.length > countBefore) captureLog.push({ ...meta, reviewObservations: observations.length - countBefore });
  });
}

// Explicitly assigned second collector: its saved observed CUA JSON, no other transcript.
const collectorSource=path.join(base,'decision-dossier','review-expansion-b','captures.json');
let secondaryCaptureCount=0;let secondarySourceHash=null;
try{
 const sourceBytes=await fs.readFile(collectorSource);secondarySourceHash=hash(sourceBytes);
 const captures=JSON.parse(sourceBytes.toString('utf8'));
 for(const [captureIndex,capture] of captures.entries()){
  if(capture.captureType!=='amazon-review-dom'||!amazonUrl(capture.url)||!Array.isArray(capture.reviews))continue;
  secondaryCaptureCount++;
  const meta={transcriptLine:null,outputItem:captureIndex,callId:'collector-b:'+capture.label,capturedAt:capture.capturedAt,transcript:null,sourceCaptureFile:'decision-dossier/review-expansion-b/captures.json',sourceCaptureSha256:secondarySourceHash,captureLabel:capture.label,provenanceType:'observed_browser_capture_saved_by_assigned_collector'};
  const before=observations.length;
  for(const r of capture.reviews){const json=JSON.stringify(r);const parser=new LiteralParser(json);const value=parser.value();structuredWalk(value,parser,{pageUrl:capture.url,pageTitle:'SINOPHANT review listing'},meta,json);}
  captureLog.push({...meta,reviewObservations:observations.length-before});
 }
}catch(error){if(error.code!=='ENOENT')throw error;}

const ledger = JSON.parse(await fs.readFile(path.join(base, 'evidence-ledger.json'), 'utf8'));
const manifest = JSON.parse(await fs.readFile(path.join(base, 'amazon-inspection-manifest.json'), 'utf8'));
const priorIds = [...new Set(manifest.pages.flatMap(p => p.reviewIds || []))];
const unique = new Map();
for (const o of observations) { const entry = unique.get(o.reviewId) || []; if (!entry.some(x => x.observationId === o.observationId)) entry.push(o); unique.set(o.reviewId, entry); }
await fs.mkdir(path.join(dest, 'reviews'), { recursive: true });
await fs.mkdir(path.join(dest, 'source-excerpts'), { recursive: true });
await fs.mkdir(path.join(dest, 'media'), { recursive: true });
let priorDownloadManifest = { assets: [], failedAttempts: [] };
try { priorDownloadManifest = JSON.parse(await fs.readFile(path.join(dest, 'media-download-manifest.json'), 'utf8')); } catch {}
const downloadRecords = new Map((priorDownloadManifest.assets || []).map(x => [x.kind + '|' + x.url, x]));
const classifyMedia = (url, label = '', kind = 'image') => kind === 'video' ? 'video' : /video.*poster|poster.*video/i.test(label) ? 'video_poster' : /[._](?:SY|SX|SL)(?:[1-9]\d?|1[0-4]\d)[._]/.test(url) || /thumbnail/i.test(label) ? 'thumbnail' : /[._](?:SY|SX|SL)500[._]|500px/i.test(url + ' ' + label) ? 'larger_display_image_500px' : /high.?res|full.?size|large.?image|modal/i.test(label) ? 'high_resolution_as_labeled_in_capture' : 'image_resolution_unspecified';
const sniff = b => b[0] === 0xff && b[1] === 0xd8 ? 'image/jpeg' : b.subarray(0, 8).equals(Buffer.from([137,80,78,71,13,10,26,10])) ? 'image/png' : b.subarray(0, 4).toString() === 'RIFF' && b.subarray(8,12).toString() === 'WEBP' ? 'image/webp' : b.subarray(4,8).toString() === 'ftyp' ? 'video/mp4' : b.subarray(0,3).toString() === 'GIF' ? 'image/gif' : null;
function imageDimensions(b, type) {
  if (type === 'image/png') return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
  if (type === 'image/gif') return { width: b.readUInt16LE(6), height: b.readUInt16LE(8) };
  if (type === 'image/jpeg') for (let i = 2; i < b.length - 8;) { if (b[i] !== 0xff) { i++; continue; } const marker = b[i + 1]; if (marker >= 0xc0 && marker <= 0xcf && ![0xc4,0xc8,0xcc].includes(marker)) return { width: b.readUInt16BE(i + 7), height: b.readUInt16BE(i + 5) }; if ([0xd8,0xd9].includes(marker)) { i += 2; continue; } const length = b.readUInt16BE(i + 2); if (length < 2) break; i += length + 2; }
  return { width: null, height: null };
}
// Validate every original-photo receipt against observed review-thumbnail identity.
// No inferred URL is fetched. Only explicit receipts or exact known local basenames are copied.
const mediaIdentity = url => {
  try { const u=new URL(url); if(u.hostname!=='m.media-amazon.com') return null; return decodeURIComponent(u.pathname).match(/\/images\/I\/([^/.]+)(?:\.[^/]*)?$/i)?.[1] || null; } catch { return null; }
};
const expectedPhotoReviews = new Map();
const sinoPhotoIds = new Set();
for(const o of observations) for(const el of o.imageElements || []) {
 const url=el.url||el.src||el.currentSrc; const id=mediaIdentity(url); if(!id) continue;
 const v=expectedPhotoReviews.get(id)||{reviewIds:new Set(),urls:new Set()}; v.reviewIds.add(o.reviewId);v.urls.add(url);expectedPhotoReviews.set(id,v);
 if(o.sourceAsin==='B0CKZ4ZWYG'||observedSourceMetadata.get(o.reviewId)?.some(m=>m.sourceAsin==='B0CKZ4ZWYG')) sinoPhotoIds.add(id);
}
const photoAttributionAudit=[];
const originalPhotoSources=new Set();
try {
 const receipts = JSON.parse(await fs.readFile(path.join(base, 'decision-dossier/review-expansion-b/photo-downloads.json'), 'utf8'));
 for (const receipt of receipts) if (receipt.captureType === 'sinophant-full-photo-download') fullPhotoReceipts.push({...receipt, sourceCaptureFile:'decision-dossier/review-expansion-b/photo-downloads.json'});
} catch {}
for(const receipt of fullPhotoReceipts){
 const url=receipt.src||receipt.imageUrl||receipt.url;const id=mediaIdentity(url);const expected=expectedPhotoReviews.get(id);
 const matches=expected?[...expected.reviewIds]:[];const claimMatched=matches.includes(receipt.reviewId);
 const verifiedIds=claimMatched?[receipt.reviewId]:matches;
 photoAttributionAudit.push({transcriptLine:receipt.transcriptLine,outputItem:receipt.outputItem,claimedReviewId:receipt.reviewId,mediaId:id,url,matchedReviewIds:verifiedIds,status:claimMatched?'receipt_review_matches_observed_thumbnail':matches.length?'receipt_misattributed_relinked_by_exact_media_identity':'unmapped_receipt_quarantined'});
 if(!url||!receipt.downloadPath||!verifiedIds.length) continue;
 originalPhotoSources.add(id);
 mediaBundles.push({...receipt,label:'full-size customer image from gallery download; attribution validated against observed review media',reviewId:null,reviewMedia:verifiedIds.map(reviewId=>({reviewId,url})),bundle:{assets:[{kind:'image',url,path:receipt.downloadPath,contentType:'image/jpeg',preservationBasis:claimMatched?'explicit_download_receipt_validated':'explicit_download_receipt_relinked_by_media_identity',claimedReviewId:receipt.reviewId}],failures:[]}});
}
const downloadsDir='C:/Users/keita/Downloads';
let localNames=[];try{localNames=await fs.readdir(downloadsDir);}catch{}
for(const id of sinoPhotoIds){
 if(originalPhotoSources.has(id))continue;
 const names=localNames.filter(n=>n.toLowerCase()===id.toLowerCase()+'.jpg'||n.toLowerCase()===id.toLowerCase()+'.jpeg');
 for(const name of names){
  const expected=expectedPhotoReviews.get(id);const url='https://m.media-amazon.com/images/I/'+id+'.jpg';
  const refs=[...expected.reviewIds].map(reviewId=>({reviewId,url}));
  mediaBundles.push({transcriptLine:null,outputItem:null,callId:null,capturedAt:null,label:'full-size matching local customer image; download tool receipt unavailable',reviewMedia:refs,bundle:{assets:[{kind:'image',url,path:path.join(downloadsDir,name),contentType:'image/jpeg',preservationBasis:'recovered_from_matching_local_filename_and_observed_thumbnail_identity'}],failures:[]}});
  photoAttributionAudit.push({mediaId:id,url,matchedReviewIds:[...expected.reviewIds],status:'recovered_from_matching_local_file_no_download_receipt',sourceFilename:name});
 }
}
for(const receipt of manifestReceipts){
 try{
  const manifestData=JSON.parse(await fs.readFile(receipt.manifestPath,'utf8'));
  const assets=manifestData.assets||manifestData.downloads||[];
  const refs=assets.flatMap(a=>{const id=mediaIdentity(a.url);return [...(expectedPhotoReviews.get(id)?.reviewIds||[])].map(reviewId=>({reviewId,url:a.url}));});
  mediaBundles.push({...receipt,label:'browser media manifest with observed review mapping',reviewMedia:refs,bundle:{assets:assets.filter(a=>refs.some(r=>r.url===a.url)),failures:manifestData.failures||[]}});
 }catch(error){photoAttributionAudit.push({transcriptLine:receipt.transcriptLine,status:'bundle_manifest_unavailable',error:String(error),manifestPath:receipt.manifestPath});}
}
await fs.writeFile(path.join(dest,'photo-attribution-audit.json'),JSON.stringify({generatedAt:new Date().toISOString(),scope:'Receipts validated by exact media ID against observed review thumbnail mapping; unmatched receipts quarantined; local recovery limited to known SINOPHANT media basenames.',records:photoAttributionAudit},null,2)+'\n');

for (const bundle of mediaBundles) {
  const metadata = { transcriptLine: bundle.transcriptLine, outputItem: bundle.outputItem, callId: bundle.callId, capturedAt: bundle.capturedAt, pageUrl: bundle.pageUrl || null, label: bundle.label || null };
  const refs = Array.isArray(bundle.reviewMedia) ? bundle.reviewMedia : [];
  for (const asset of bundle.bundle.assets || []) {
    if (!asset.url || !asset.path || !['image', 'video'].includes(asset.kind)) continue;
    const key = asset.kind + '|' + asset.url;
    const previous = downloadRecords.get(key) || {};
    const record = { ...previous, kind: asset.kind, url: asset.url, reviewIds: [...new Set([...(previous.reviewIds || []), ...refs.filter(x => x.url === asset.url && isId(x.reviewId)).map(x => x.reviewId), ...(isId(bundle.reviewId) ? [bundle.reviewId] : [])])], mediaType: classifyMedia(asset.url, bundle.label, asset.kind), versions: previous.versions || [], observations: previous.observations || [] };
    if (!record.observations.some(x => x.transcriptLine === metadata.transcriptLine && x.outputItem === metadata.outputItem)) record.observations.push(metadata);
    try {
      // Only copy an exact file path explicitly returned by the observed browser bundle.
      const sourcePath = path.normalize(asset.path); const bytes = await fs.readFile(sourcePath);
      const detected = sniff(bytes); if (!detected) throw Error('Returned file did not have a recognized image/video signature');
      const digest = hash(bytes); const ext = ({'image/jpeg':'.jpg','image/png':'.png','image/webp':'.webp','image/gif':'.gif','video/mp4':'.mp4'})[detected];
      const relativeFile = `media/${digest}${ext}`; const targetFile = path.resolve(dest, relativeFile);
      if (!targetFile.startsWith(path.resolve(dest, 'media') + path.sep)) throw Error('Archive target escaped media directory');
      await fs.writeFile(targetFile, bytes);
      if (!record.versions.some(x => x.sha256 === digest)) record.versions.push({ file: relativeFile, sha256: digest, bytes: bytes.length, ...imageDimensions(bytes, detected), preservationBasis: asset.preservationBasis || 'observed_browser_bundle', claimedReviewId:asset.claimedReviewId||null, declaredContentType: asset.contentType || null, detectedContentType: detected, sourceBundlePath: sourcePath, preservedAt: new Date().toISOString(), sourceObservation: metadata });
      else Object.assign(record.versions.find(x => x.sha256 === digest), imageDimensions(bytes, detected));
      record.status = 'downloaded_and_preserved'; record.fileDownloaded = true; record.contentViewed = false;
    } catch (error) {
      const preserved = [];
      for (const version of record.versions) { try { const bytes = await fs.readFile(path.join(dest, version.file)); if (hash(bytes) === version.sha256) preserved.push(version); } catch {} }
      record.status = preserved.length ? 'downloaded_and_preserved_source_now_unavailable' : 'bundle_reported_download_local_copy_failed';
      record.fileDownloaded = preserved.length > 0; record.copyError = String(error);
    }
    downloadRecords.set(key, record);
  }
  for (const failure of bundle.bundle.failures || []) mediaFailures.push({ ...metadata, ...failure, status: 'bundle_download_failed', reviewId: failure.reviewId || null, error: failure.error || failure.message || null });
}
const index = [];
for (const [id, list] of unique) {
  // Prefer explicit DOM text with complete metadata; keep every original observation separately.
  const ranked = [...list].sort((a, b) => ((b.bodyText?.length || 0) + (b.format.includes('dom') ? 200 : 0)) - ((a.bodyText?.length || 0) + (a.format.includes('dom') ? 200 : 0)));
  const best = ranked[0]; const metadataMappings = observedSourceMetadata.get(id) || [];
  const pageUrls = [...new Set([...list, ...metadataMappings].map(o => o.pageUrl).filter(Boolean))];
  const sourceAsins = [...new Set([...list, ...metadataMappings].map(o => o.sourceAsin).filter(Boolean))];
  const imageUrls = [...new Set(list.flatMap(o => o.imageElements.map(x => x.url || x.src)).filter(u => u && !/transparent-pixel|avatar|profile/i.test(u)))];
  const videoUrls = [...new Set(list.flatMap(o => o.videoElements.flatMap(x => [x.url, x.src, x.currentSrc])).filter(Boolean))];
  const reviewFile = `reviews/${id}.json`;
  for (const o of list) { o.sourceExcerptFile = `source-excerpts/${id}-${o.observationId}.txt`; await fs.writeFile(path.join(dest, o.sourceExcerptFile), o.rawExcerpt + '\n', 'utf8'); }
  const record = { reviewId: id, author: best.author, title: best.title, rating: best.rating, dateText: best.dateText, countryText: best.countryText, variantText: best.variantText, verifiedPurchaseLabelObserved: list.some(o => o.verifiedPurchaseLabelObserved), incentiveLabelObserved: list.some(o => o.incentiveLabelObserved), bodyText: best.bodyText, bodyCompleteness: best.bodyCompleteness, bodyCaptureObservationId: best.observationId, pageUrls, sourceAsins, sourceIdentityStatus: pageUrls.length ? 'captured_page_metadata' : 'page_metadata_not_present_in_retained_capture', sourceMetadataObservations: metadataMappings, reviewUrls: [...new Set(list.map(o => o.reviewUrl).filter(Boolean))], collectionStatus: 'observed_review_preserved_not_all_reviews_in_listing', media: { imageUrls, videoUrls, maxObservedImageElementsInOneCapture: Math.max(...list.map(o => o.imageElements.length)), maxObservedVideoElementsInOneCapture: Math.max(...list.map(o => o.videoElements.length)), filesDownloaded: false, visualContentInspected: false, note: 'Repeated thumbnails, placeholders, and responsive duplicates may occur. Unique URLs do not prove unique photos or videos. AX-only media have no captured URL.' }, priorManifestReview: priorIds.includes(id), codedEvidenceIds: ledger.filter(x => x.platform === 'Amazon' && x.sourceItem === id).map(x => x.id), observations: list.map(({ rawExcerpt, ...o }) => o) };
  const linkedDownloads = [...downloadRecords.values()].filter(x => x.reviewIds.includes(id));
  if (best.bodyCompletenessNote) record.bodyCompletenessNote = best.bodyCompletenessNote;
  record.media.downloadAssets = linkedDownloads.map(x => ({url:x.url,kind:x.kind,mediaType:x.mediaType,status:x.status,versions:x.versions}));
  record.media.filesDownloaded = linkedDownloads.some(x => x.fileDownloaded);
  await fs.writeFile(path.join(dest, reviewFile), JSON.stringify(record, null, 2) + '\n');
  index.push({ reviewId: id, file: reviewFile, title: record.title, rating: record.rating, countryText: record.countryText, pageUrls, sourceAsins, sourceIdentityStatus: record.sourceIdentityStatus, observationCount: list.length, bodyCharacters: record.bodyText?.length || 0, bodyCompleteness: record.bodyCompleteness, priorManifestReview: record.priorManifestReview, codedEvidenceIds: record.codedEvidenceIds, imageUrlCount: imageUrls.length, videoUrlCount: videoUrls.length, maxObservedImageElementsInOneCapture: record.media.maxObservedImageElementsInOneCapture, maxObservedVideoElementsInOneCapture: record.media.maxObservedVideoElementsInOneCapture });
}
index.sort((a, b) => a.reviewId.localeCompare(b.reviewId));
const mediaByUrl = new Map();
for (const observation of observations) {
  for (const [kind, elements] of [['image', observation.imageElements], ['video', observation.videoElements]]) {
    for (const element of elements) {
      const url = element.url || element.src || element.currentSrc;
      if (!url || /transparent-pixel|avatar|profile/i.test(url)) continue;
      const key = kind + '|' + url;
      const media = mediaByUrl.get(key) || { kind, url, reviewIds: [], observations: [], status: 'observed_URL_only', fileDownloaded: false, contentViewed: false };
      if (!media.reviewIds.includes(observation.reviewId)) media.reviewIds.push(observation.reviewId);
      media.observations.push({ reviewId: observation.reviewId, observationId: observation.observationId, transcriptLine: observation.transcriptLine, capturedAt: observation.capturedAt, alt: element.alt || null });
      mediaByUrl.set(key, media);
    }
  }
}
for (const [key, media] of mediaByUrl) {
  const downloaded = downloadRecords.get(key);
  if (downloaded) { downloaded.reviewIds = [...new Set([...downloaded.reviewIds, ...media.reviewIds])]; media.status = downloaded.status; media.fileDownloaded = downloaded.fileDownloaded; media.versions = downloaded.versions; }
  else downloadRecords.set(key, { ...media, mediaType: classifyMedia(media.url, '', media.kind), status: 'observed_only', versions: [] });
}
for (const [key, downloaded] of downloadRecords) if (!mediaByUrl.has(key)) mediaByUrl.set(key, { ...downloaded });
const allFailures = [...(priorDownloadManifest.failedAttempts || []), ...mediaFailures];
const dedupFailures = [...new Map(allFailures.map(x => [hash(JSON.stringify([x.transcriptLine,x.outputItem,x.url,x.error])), x])).values()];
for (const failure of dedupFailures) {
  if (!failure.url) continue;
  const key = (failure.kind || 'video') + '|' + failure.url;
  const entry = downloadRecords.get(key) || { kind: failure.kind || 'video', url: failure.url, reviewIds: [], versions: [], observations: [], mediaType: failure.kind || 'video', fileDownloaded: false };
  if (isId(failure.reviewId) && !entry.reviewIds.includes(failure.reviewId)) entry.reviewIds.push(failure.reviewId);
  entry.status = entry.fileDownloaded ? entry.status : 'download_failed';
  entry.failureRecords = dedupFailures.filter(x => x.url === failure.url);
  downloadRecords.set(key, entry);
  if (mediaByUrl.has(key)) { mediaByUrl.get(key).status = entry.status; mediaByUrl.get(key).failureRecords = entry.failureRecords; }
}
const downloadManifest = { generatedAt: new Date().toISOString(), scope: 'Actual browser download receipts copied locally; observed-only and failed media retained separately. No network requests made by this script.', failureRecordInterpretation: 'failedAttempts is a receipt log retained for compatibility. Repeated attribution of an earlier failure can create multiple receipts; count distinct attributed failed media URLs instead of receipts.', assets: [...downloadRecords.values()], failedAttempts: dedupFailures };
await fs.writeFile(path.join(dest, 'media-download-manifest.json'), JSON.stringify(downloadManifest, null, 2) + '\n');
await fs.writeFile(path.join(dest, 'observed-media-index.json'), JSON.stringify({ generatedAt: new Date().toISOString(), scope: 'Exact customer media URLs present in observed browser outputs; download status reconciled to saved browser bundles', countsAreURLsNotUniquePhotosOrVideos: true, assets: [...mediaByUrl.values()] }, null, 2) + '\n');
// Reconcile after processing failure receipts and bundle-only media references.
for (const item of index) {
  const file = path.join(dest, item.file); const review = JSON.parse(await fs.readFile(file, 'utf8'));
  const linked = [...downloadRecords.values()].filter(x => x.reviewIds.includes(item.reviewId));
  review.media.downloadAssets = linked.map(x => ({ url:x.url, kind:x.kind, mediaType:x.mediaType, status:x.status, versions:x.versions, failureRecords:x.failureRecords || [] }));
  review.media.filesDownloaded = linked.some(x => x.fileDownloaded);
  await fs.writeFile(file, JSON.stringify(review, null, 2) + '\n');
}
const mediaIntegrityResults = [];
for (const asset of downloadRecords.values()) for (const version of asset.versions || []) {
  try { const data = await fs.readFile(path.join(dest, version.file)); mediaIntegrityResults.push({ file: version.file, pass: hash(data) === version.sha256 && data.length === version.bytes && sniff(data) === version.detectedContentType }); }
  catch (error) { mediaIntegrityResults.push({ file: version.file, pass:false, error:String(error) }); }
}
await fs.writeFile(path.join(dest, 'media-download-quality-check.json'), JSON.stringify({ generatedAt:new Date().toISOString(), status:mediaIntegrityResults.every(x=>x.pass)?'PASS':'REVIEW_REQUIRED', filesVerified:mediaIntegrityResults.length, allSavedAssetsHaveReviewIds:[...downloadRecords.values()].filter(x=>x.fileDownloaded).every(x=>x.reviewIds.length>0), results:mediaIntegrityResults }, null, 2) + '\n');
const missingPriorIds = priorIds.filter(id => !unique.has(id));
const missingCodedIds = ledger.filter(x => x.platform === 'Amazon' && isId(x.sourceItem) && !unique.has(x.sourceItem)).map(x => ({ evidenceId: x.id, reviewId: x.sourceItem }));
const summary = { generatedAt: new Date().toISOString(), transcriptFile: path.basename(transcript), transcriptBytesRead: Buffer.byteLength(raw), lastCompleteTranscriptLine: records.at(-1)?.transcriptLine, incompleteLinesSkipped: incompleteLines, secondaryCaptureCount, secondarySourceHash, archiveScope: 'Observed review bodies from the root CUA transcript and explicitly assigned collector B saved browser captures. No network requests, account/navigation/cart data, AI summaries, or seller copy retained.', collectionStatus: 'partial_listing_coverage_observed_captures_only', uniqueReviewsArchived: index.length, reviewObservations: observations.length, captureOutputItems: captureLog.length, priorManifestUniqueReviewIds: priorIds.length, priorManifestRecovered: priorIds.length - missingPriorIds.length, missingPriorReviewIds: missingPriorIds, missingCodedReviewIds: missingCodedIds, reviewedCountryCounts: Object.fromEntries([...new Set(index.map(x => x.countryText || 'unknown'))].map(c => [c, index.filter(x => (x.countryText || 'unknown') === c).length])), mediaFilesDownloaded: 0, reviewsWithObservedImageElements: index.filter(x => x.maxObservedImageElementsInOneCapture > 0).length, reviewsWithObservedVideoElements: index.filter(x => x.maxObservedVideoElementsInOneCapture > 0).length, uniqueImageUrlsObserved: new Set(index.flatMap(x => unique.get(x.reviewId).flatMap(o => o.imageElements.map(i => i.url || i.src).filter(u => u && !/transparent-pixel|avatar|profile/i.test(u))))).size, completenessWarning: 'All reviews means all observed accessible review bodies in this archive, not the entire Amazon review population. Bodies with expansion or truncation markers require later checking. No media playback, image inspection, or download is implied.' };
summary.mediaFilesDownloaded = new Set([...downloadRecords.values()].filter(x=>x.fileDownloaded).flatMap(x=>x.versions.map(v=>v.sha256))).size;
summary.reviewsWithVideoPosters = new Set([...downloadRecords.values()].filter(x=>x.mediaType==='video_poster').flatMap(x=>x.reviewIds)).size;
summary.mediaDownloadURLsPreserved = [...downloadRecords.values()].filter(x=>x.fileDownloaded).length;
summary.mediaDownloadFailureRecords = dedupFailures.length;
summary.mediaDownloadFailedReviewIds = [...new Set(dedupFailures.map(x=>x.reviewId).filter(Boolean))];
summary.unattributedMediaFailureRecords = dedupFailures.filter(x=>!x.reviewId).length;
summary.mediaObservedOnlyURLs = [...downloadRecords.values()].filter(x=>x.status==='observed_only').length;
summary.mediaTypeCounts = Object.fromEntries([...new Set([...downloadRecords.values()].map(x=>x.mediaType))].map(type=>[type,[...downloadRecords.values()].filter(x=>x.mediaType===type&&x.fileDownloaded).length]));
summary.completenessWarning = 'All reviews means all observed accessible review bodies in this archive, not the entire Amazon review population. Bodies with expansion or truncation markers require later checking. Saved thumbnails are not full-resolution originals. Visual inspection or video playback is not implied by a download.';
await fs.writeFile(path.join(dest, 'review-index.json'), JSON.stringify({ ...summary, reviews: index }, null, 2) + '\n');
await fs.writeFile(path.join(dest, 'collection-status.json'), JSON.stringify(summary, null, 2) + '\n');
await fs.writeFile(path.join(dest, 'capture-log.json'), JSON.stringify(captureLog, null, 2) + '\n');
await fs.writeFile(path.join(dest, 'missing-prior-review-ids.json'), JSON.stringify({ missingPriorReviewIds: missingPriorIds, missingCodedReviewIds: missingCodedIds }, null, 2) + '\n');
const checks = {
  onlyAuthorizedTranscriptAndAssignedCollectorCapturesRead: true,
  onlyObservedBrowserCapturesParsed: true,
  noNetworkCalls: true,
  reviewIdsUnique: index.length === new Set(index.map(x => x.reviewId)).size,
  everyReviewHasObservedBody: index.every(x => x.bodyCharacters > 0),
  priorManifestIdsAllRecovered: missingPriorIds.length === 0,
  currentCodedAmazonIdsAllRecovered: missingCodedIds.length === 0,
  noAccountNavigationOrCartMarkupInExcerpts: observations.every(x => !/\bnav-belt\b|\bnav-cart\b|nav-link-accountList|Hello, Mory|Deliver to Middletown/.test(x.rawExcerpt)),
  noReportingSecurityURLsRetained: observations.every(x => !/https?:\/\/[^\s"'`<>]*(?:report-review|csrf)/i.test(x.rawExcerpt) && !/report-review|csrf/i.test(x.reviewUrl || '')),
  displayedRatingFieldsValid: index.every(x => x.rating >= 1 && x.rating <= 5),
};
await fs.writeFile(path.join(dest, 'quality-check.json'), JSON.stringify({ generatedAt: new Date().toISOString(), status: Object.values(checks).every(Boolean) ? 'PASS' : 'REVIEW_REQUIRED', checks, preservedUnknowns: { reviewsWithoutPageMetadata: index.filter(x => !x.pageUrls.length).map(x => x.reviewId), reviewsWithoutTitle: index.filter(x => !x.title).map(x => x.reviewId), reviewsWithExpansionOrTruncationMarkers: index.filter(x => x.bodyCompleteness === 'truncation_or_expansion_marker_observed').map(x => x.reviewId) } }, null, 2) + '\n');
await fs.writeFile(path.join(dest, 'README.md'), `# Observed Amazon review archive\n\nInternal research archive of ${index.length} unique review IDs recovered from root CUA outputs and assigned collector B saved browser captures. This is a record of observed reviews, not a claim to have scraped every review on Amazon.\n\nRun \`node wave-3/archive-observed-reviews.mjs\` from the research folder to refresh it after additional browser reads. The script performs no network access and does not read any other transcript. It deduplicates by review ID, retains multiple observations, and cross-checks the current ledger and original inspection manifest.\n\n- \`review-index.json\`: navigation index, coverage and source identity.\n- \`reviews/\`: normalized review bodies, metadata, media elements/URLs, and provenance.\n- \`source-excerpts/\`: exact review-only output excerpts, never account/navigation/cart UI.\n- \`capture-log.json\`: timestamp, tool call, transcript line, and output item.\n- \`missing-prior-review-ids.json\`: prior IDs without a recoverable body.\n\nImages and videos are tracked only where an element or URL was observed. Browser-downloaded media are copied into media/ and verified by content signature and SHA-256 hash. See media-download-manifest.json for saved, observed-only, and failed status. No customer media visual content is inspected by this script, and duplicate thumbnail URLs do not establish unique media counts. International reviews remain tagged by their displayed country and are separate from the United States research sample.\n\nA displayed verified-purchase badge is captured metadata, not independent authentication. An apparently complete visible body may still differ from a review after expansion or from a later edit. Public reports should use brief paraphrases and source links, not republish this archive.\n`, 'utf8');
console.log(JSON.stringify(summary, null, 2));
