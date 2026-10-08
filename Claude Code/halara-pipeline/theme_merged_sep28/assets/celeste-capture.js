/* ============================================================================
   Celeste L'Amour - Capture Suite engine
   Email step (spin wheel or direct offer) -> phone step -> teaser pills.

   Recreates Halara's capture behaviour. Every rule below has a Halara
   counterpart noted in the comment, so the two can be compared later.

   Reads its whole configuration from the JSON in #clc-capture-config, so the
   same file drives the Shopify snippet and the standalone preview.

   DRY RUN: if config.dryRun is true (the default in the preview, and in the
   theme until Theme settings > Capture > "Send to Klaviyo" is switched on)
   nothing is sent anywhere - the payload is logged and the UI behaves exactly
   as it would live. There is no code path that silently subscribes anyone.
   ========================================================================== */
(function () {
  'use strict';

  var ROOT_ID = 'clc-capture';
  var CFG_ID = 'clc-capture-config';

  // ---------------------------------------------------------------- config
  var cfgEl = document.getElementById(CFG_ID);
  if (!cfgEl) return;

  var CFG;
  try {
    CFG = JSON.parse(cfgEl.textContent || '{}');
  } catch (e) {
    return; // malformed config: render nothing rather than half a popup
  }

  var root = document.getElementById(ROOT_ID);
  if (!root) return;

  /* Fill in anything the config omits. Without this, deleting one Liquid
     assign (so a value renders as null) threw at boot on the first
     CFG.wheel.enabled read and took the inline forms down with the popups. */
  function withDefaults(c) {
    c = c || {};
    c.klaviyo = c.klaviyo || {};
    c.triggers = c.triggers || {};
    c.teasers = c.teasers || {};
    c.sms = c.sms || {};
    c.wheel = c.wheel || {};
    c.direct = c.direct || {};
    c.copy = c.copy || {};
    /* 2025-01-15, not 2024-10-15. Proven against the live endpoint: the older
       revision rejects the whole request with
         400 "'subscriptions' is not a valid field for the resource 'profile'"
       and the subscriptions block is the only way to express SMS consent, so
       on the old revision the phone step could never have worked at all. */
    if (!c.klaviyo.revision) c.klaviyo.revision = '2025-01-15';
    if (c.maxWidth === undefined || c.maxWidth === null) c.maxWidth = 767;
    if (typeof c.triggers.mode !== 'string') c.triggers.mode = 'timer';
    if (typeof c.triggers.delayMs !== 'number') c.triggers.delayMs = 5000;
    if (typeof c.triggers.minPageViews !== 'number') c.triggers.minPageViews = 1;
    if (!Array.isArray(c.triggers.repopDays)) c.triggers.repopDays = [1, 7];
    if (!Array.isArray(c.wheel.prizes)) c.wheel.prizes = [];
    c.wheel.colors = c.wheel.colors || {};
    if (!Array.isArray(c.emailDomains)) c.emailDomains = [];
    if (!Array.isArray(c.excludePaths)) c.excludePaths = [];
    if (!Array.isArray(c.includePaths)) c.includePaths = [];
    if (!Array.isArray(c.sms.blockedRegions)) c.sms.blockedRegions = [];
    var copy = {
      emailError: "That email doesn't look right - check it and try again.",
      phoneError: 'Enter a valid mobile number for the country selected.',
      networkError: 'Something went wrong on our end. Please try again.',
      smsConsentRequired: 'Tick the box to agree to receive texts, or clear the number.',
      copied: 'Copied'
    };
    for (var k in copy) { if (!c.copy[k]) c.copy[k] = copy[k]; }
    // a wheel with no prizes is not a wheel
    if (c.wheel.enabled && !c.wheel.prizes.length) c.wheel.enabled = false;
    if (!c.direct.code) { c.direct.code = ''; c.direct.label = c.direct.label || 'your welcome offer'; }
    return c;
  }
  CFG = withDefaults(CFG);

  // ------------------------------------------------------------- utilities
  function $(sel, ctx) { return (ctx || root).querySelector(sel); }
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || root).querySelectorAll(sel)); }
  function on(el, ev, fn, opt) { if (el) el.addEventListener(ev, fn, opt); }

  function log() {
    if (!CFG.debug) return;
    var a = Array.prototype.slice.call(arguments);
    a.unshift('[celeste-capture]');
    // eslint-disable-next-line no-console
    console.log.apply(console, a);
  }

  /* localStorage is unavailable in private mode on some browsers and throws on
     access rather than returning null, so every read and write is guarded and
     the suite degrades to "show once per page load" instead of breaking. */
  /* Safari Private Browsing and blocked-cookie setups throw on write. The
     previous version swallowed the throw and read back null on the next line,
     so dismissing a teaser did nothing at all - the X looked broken. Mirror
     every write into memory and read through it, so the session at least
     behaves correctly even when nothing survives the page. */
  var mem = {};
  var Store = {
    get: function (k) {
      try {
        var v = window.localStorage.getItem(k);
        if (v !== null) return v;
      } catch (e) { /* fall through to memory */ }
      return Object.prototype.hasOwnProperty.call(mem, k) ? mem[k] : null;
    },
    set: function (k, v) {
      mem[k] = String(v);
      try { window.localStorage.setItem(k, String(v)); } catch (e) { /* memory only */ }
    },
    del: function (k) {
      delete mem[k];
      try { window.localStorage.removeItem(k); } catch (e) { /* no-op */ }
    },
    /* Halara stores a raw ms timestamp and compares the delta (their
       edmSubscriptionModal check is `now - stored > 12096e5`, i.e. 14 days).
       Same shape here so the windows are directly comparable. */
    stamp: function (k) { Store.set(k, Date.now()); },
    within: function (k, days) {
      var v = Number(Store.get(k) || 0);
      if (!v) return false;
      return (Date.now() - v) < days * 86400000;
    },
    bump: function (k) {
      var n = Number(Store.get(k) || 0) + 1;
      Store.set(k, n);
      return n;
    }
  };

  var K = {
    emailDone: 'clc_email_subscribed',
    smsDone: 'clc_sms_subscribed',
    emailClosed: 'clc_email_closed',
    emailCloseCount: 'clc_email_close_n',
    smsClosed: 'clc_sms_closed',
    teaserEmailOff: 'clc_teaser_email_off',
    teaserSmsOff: 'clc_teaser_sms_off',
    pv: 'clc_pv',
    prize: 'clc_prize',
    email: 'clc_email',
    firstPop: 'clc_first_pop',
    killed: 'clc_killed',
    smsKilled: 'clc_sms_killed',
    deadline: 'clc_prize_deadline',
    inBag: 'clc_prize_in_bag',
    firstSeen: 'clc_first_seen',
    moFailed: 'clc_sms_mo_failed'
  };

  // ----------------------------------------------------------- suppression

  /* Entry-channel suppression, lifted from Halara's h_c_sub_ab experiment.
     Their rule table is {edm:["luckywheel"], sms:["sms"], tiktok:[both]}:
     someone who arrived by clicking a marketing email is already a subscriber,
     so showing them a "get 15% off when you sign up" modal is pure friction
     and it cannibalises the discount. Classify on last touch, remember it for
     the tab, and withhold the matching surface.
     Note the classification is sticky per tab, not per visit, so a deep link
     followed by internal navigation stays classified. */
  var CHANNEL_KEY = 'clc_channel';
  function entryChannel() {
    var cached = null;
    try { cached = window.sessionStorage.getItem(CHANNEL_KEY); } catch (e) { /* no-op */ }
    if (cached) return cached;

    var qs = location.search.toLowerCase();
    var src = (qs.match(/[?&]utm_source=([^&]*)/) || [])[1] || '';
    var med = (qs.match(/[?&]utm_medium=([^&]*)/) || [])[1] || '';
    var ch = 'other';
    if (med === 'sms' || /sms|attentive|postscript/.test(src)) ch = 'sms';
    else if (/email|edm/.test(med) || /klaviyo|email|edm|newsletter/.test(src)) ch = 'email';
    else if (/tiktok/.test(src)) ch = 'tiktok';

    // only persist a real signal; 'other' must not pin the tab on a deep link
    if (ch !== 'other') {
      try { window.sessionStorage.setItem(CHANNEL_KEY, ch); } catch (e) { /* no-op */ }
    }
    return ch;
  }

  function channelBlocks(surface) {
    if (!CFG.triggers.channelSuppression) return false;
    var ch = entryChannel();
    if (ch === 'email' && surface === 'email') return true;
    if (ch === 'sms' && surface === 'sms') return true;
    if (ch === 'tiktok') return true;   // paid social: let the landing page work
    return false;
  }

  /* Reasons never to run.
     On bots: Halara's getCRAWLERS() is NOT a popup gate - it only picks which
     alerting bot id an error report is filed under. Their real protection is
     incidental, because every surface sits behind a network round-trip and a
     persisted counter that a stateless crawler never accumulates. We have no
     round-trip to hide behind, so the UA test below is doing real work: it is
     what keeps the modal out of Lighthouse runs and off rendered SERP
     snapshots. */
  function suppressed() {
    if (window.Shopify && window.Shopify.designMode) return 'theme-editor';
    /* Width gate. Klaviyo's own "Default Flyout" (UQjxHq) is a FULLSCREEN form
       that lands almost entirely on desktop - 20 desktop to 1 mobile in the
       hour after the mobile forms were retired, 561 to 3 over the week before.
       Desktop is therefore already served, and it is the store's main source
       of onsite email signups; mobile is the gap this suite exists to fill.
       Running ours only below maxWidth means the two never compete for the
       same visitor, and nothing about the Klaviyo account has to change.
       Set clc_max_width = 0 to run at every width. */
    /* ?clc_test=1 lifts the WIDTH gate only, so the suite can be demoed or QA'd
       on a desktop screen. It deliberately does not touch dry run, the path
       rules, the theme-editor check or the bot check - a test switch that
       silently disabled the safety rails would be worse than no switch. */
    var testMode = /[?&]clc_test=1/.test(location.search);
    if (!testMode && CFG.maxWidth && window.matchMedia &&
        !window.matchMedia('(max-width: ' + CFG.maxWidth + 'px)').matches) return 'wider-than-max-width';
    if (/[?&]no_popup=1/.test(location.search)) return 'query-opt-out';
    if (/bot|crawl|spider|slurp|lighthouse|headless|pagespeed|gtmetrix|preview/i.test(navigator.userAgent)) return 'bot';
    if (CFG.excludePaths && CFG.excludePaths.length) {
      for (var i = 0; i < CFG.excludePaths.length; i++) {
        if (CFG.excludePaths[i] && location.pathname.indexOf(CFG.excludePaths[i]) === 0) return 'excluded-path';
      }
    }
    /* Path allowlist. Halara only mounts the wheel on home, search, collection,
       product and bag; everywhere else it never exists. An empty list here
       means "every page", which is the softer default. */
    if (CFG.includePaths && CFG.includePaths.length) {
      var hit = false;
      for (var j = 0; j < CFG.includePaths.length; j++) {
        var rule = CFG.includePaths[j];
        if (rule === '/' ? location.pathname === '/' : location.pathname.indexOf(rule) === 0) { hit = true; break; }
      }
      if (!hit) return 'not-on-allowlisted-path';
    }
    return null;
  }

  /* Halara carves Miami / Florida out of the wheel entirely - a Florida
     Telephone Solicitation Act posture. The FTSA reaches telephonic sales
     calls and texts, so for us the carve-out belongs on the PHONE step, not on
     the email step. Keep this list in the config so legal can edit it without
     touching code, and fail OPEN (show the step) when we cannot tell where the
     visitor is, because the consent language is compliant on its own. */
  function smsRegionBlocked() {
    var rules = CFG.sms.blockedRegions || [];
    if (!rules.length) return false;
    var hay = '';
    try {
      hay = [
        document.cookie,
        (window.Shopify && Shopify.country) || '',
        (Intl.DateTimeFormat().resolvedOptions().timeZone) || ''
      ].join(' ');
    } catch (e) { return false; }
    for (var i = 0; i < rules.length; i++) {
      if (rules[i] && new RegExp(rules[i], 'i').test(hay)) return true;
    }
    return false;
  }

  /* Halara gates the SMS surface on its own page-view counter
     (get_smsSubscription_pv: bubble from view 2, modal at exactly view 2) and
     on a 24h close window (get_smsSubscription_closeTime) plus a permanent
     kill (get_smsSubscription_isActiveClose). We had none of it - the phone
     step was offered on the very first page view and again after every
     dismissal. */
  function smsGateOpen() {
    if (Store.get(K.smsDone)) return false;
    if (Store.get(K.smsKilled)) return false;     // reserved: no code writes this today
    var minPv = CFG.sms.minPageViews;
    if (typeof minPv !== 'number') minPv = 2;
    if (Number(Store.get(K.pv) || 0) < minPv) return false;
    var hrs = CFG.sms.closeHours;
    if (typeof hrs !== 'number') hrs = 24;
    if (Store.within(K.smsClosed, hrs / 24)) return false;
    return true;
  }

  var _smsAllowed = null;
  function smsAllowed() {
    if (_smsAllowed === null) {
      _smsAllowed = !!CFG.sms.enabled && !smsRegionBlocked() && !channelBlocks('sms');
      if (!_smsAllowed) log('sms step withheld', CFG.sms.enabled ? 'blocked region' : 'disabled in config');
    }
    return _smsAllowed;
  }

  // ------------------------------------------------------------- validation
  /* Deliberately permissive: one @, a dot in the domain, no spaces. Anything
     stricter rejects real addresses (new gTLDs, plus-addressing, unicode
     locals) and the only real check is the confirmation email anyway. */
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  function validEmail(v) { return EMAIL_RE.test(String(v || '').trim()); }

  /* Halara races a real deliverability endpoint (/email/validation/single)
     against an 800ms timeout and blocks undeliverable addresses before the
     draw. We have no such service, so this is the half we CAN do: catch a
     near-miss of one of the known domains. Damerau-Levenshtein at distance 1
     catches gmial.com, gmail.cm, gnail.com, hotmial.com - the typos that
     actually happen - without touching a legitimate unknown domain.
     It SUGGESTS; it never blocks. A visitor at a real but unusual domain
     must always be able to proceed. */
  function editDistance1(a, b) {
    if (a === b) return true;
    var la = a.length, lb = b.length;
    if (Math.abs(la - lb) > 1) return false;
    var i = 0, j = 0, edits = 0;
    while (i < la && j < lb) {
      if (a.charAt(i) === b.charAt(j)) { i++; j++; continue; }
      if (++edits > 1) return false;
      // transposition counts as one edit
      if (a.charAt(i + 1) === b.charAt(j) && a.charAt(i) === b.charAt(j + 1)) { i += 2; j += 2; continue; }
      if (la > lb) i++;
      else if (lb > la) j++;
      else { i++; j++; }
    }
    if (i < la || j < lb) edits++;
    return edits <= 1;
  }

  function domainTypo(addr) {
    var at = String(addr || '').lastIndexOf('@');
    if (at < 1) return null;
    var dom = addr.slice(at + 1).toLowerCase();
    var known = CFG.emailDomains || [];
    if (known.indexOf(dom) !== -1) return null;          // exact, leave alone
    for (var i = 0; i < known.length; i++) {
      if (editDistance1(dom, known[i])) return addr.slice(0, at + 1) + known[i];
    }
    return null;
  }

  function digits(v) { return String(v || '').replace(/\D+/g, ''); }

  /* E.164. For the NANP (+1) we can check properly: 10 digits, and neither the
     area code nor the exchange may start with 0 or 1. Everywhere else we only
     bound the length, because per-country rules are not worth shipping. */
  function normalisePhone(raw, dialCode) {
    var d = digits(raw);
    var cc = String(dialCode || '1').replace(/\D+/g, '');
    if (cc === '1') {
      if (d.length === 11 && d.charAt(0) === '1') d = d.slice(1);
      if (d.length !== 10) return null;
      if (!/^[2-9]\d{2}[2-9]\d{6}$/.test(d)) return null;
      return '+1' + d;
    }
    if (d.indexOf(cc) === 0 && d.length > cc.length + 5) d = d.slice(cc.length);
    /* Strip the national trunk prefix. Outside the NANP, people write their
       number with a leading 0 (UK 07911 123456, AU 0412 345 678) and that 0
       must NOT survive into E.164 - "+4407911123456" is not a routable
       number and Klaviyo rejects it. */
    if (d.charAt(0) === '0') d = d.replace(/^0+/, '');
    if (d.length < 6 || d.length > 15) return null;
    return '+' + cc + d;
  }

  // ------------------------------------------------------- Klaviyo transport
  /* One endpoint does both channels. Klaviyo's client subscriptions API takes
     a public company id (safe to ship in page source - it is the same key
     klaviyo.js already exposes) and answers 202 with an empty body.
     Docs shape verified against the account's own existing dual-channel form,
     which records method=KLAVIYO_FORM with both consents on one profile. */
  function klaviyoSubscribe(opts) {
    var attrs = {};
    if (opts.email) attrs.email = opts.email;
    if (opts.phone) attrs.phone_number = opts.phone;

    var subs = {};
    if (opts.email) subs.email = { marketing: { consent: 'SUBSCRIBED' } };
    /* Just `consent`. consented_at is accepted by the SERVER-side profiles
       API but is not part of the documented client subscriptions schema, and
       a rejected field here does not degrade - it 400s the whole request, so
       every phone submit would fail at go-live with a generic retry message
       and we would capture zero numbers. Klaviyo stamps the consent timestamp
       on receipt anyway, which is within a second of this call and is the
       timestamp their own forms record. */
    if (opts.phone) subs.sms = { marketing: { consent: 'SUBSCRIBED' } };
    if (opts.email || opts.phone) attrs.subscriptions = subs;

    if (opts.properties) attrs.properties = opts.properties;

    var body = {
      data: {
        type: 'subscription',
        attributes: {
          custom_source: opts.source || 'Celeste Capture',
          profile: { data: { type: 'profile', attributes: attrs } }
        },
        relationships: { list: { data: { type: 'list', id: CFG.klaviyo.listId } } }
      }
    };

    if (CFG.dryRun) {
      log('DRY RUN - would POST /client/subscriptions/', JSON.stringify(body, null, 2));
      return Promise.resolve({ dryRun: true });
    }

    var url = 'https://a.klaviyo.com/client/subscriptions/?company_id=' +
      encodeURIComponent(CFG.klaviyo.companyId);

    return fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        revision: CFG.klaviyo.revision || '2025-01-15'
      },
      body: JSON.stringify(body)
    }).then(function (res) {
      // 202 Accepted with no body is the success case.
      if (res.status === 202 || res.ok) return { ok: true };
      return res.text().then(function (t) {
        throw new Error('Klaviyo ' + res.status + ': ' + t.slice(0, 300));
      });
    });
  }

  /* Onsite tracking, if klaviyo.js is on the page (it is - the app embed is
     enabled). identify() ties the browsing session to the profile so the
     abandoned-browse and cart flows can reach the person we just captured. */
  function klaviyoIdentify(props) {
    if (CFG.dryRun) { log('DRY RUN - would identify', props); return; }
    try {
      var kl = window.klaviyo || (window._learnq = window._learnq || []);
      if (kl && typeof kl.identify === 'function') kl.identify(props);
      else if (kl && typeof kl.push === 'function') kl.push(['identify', props]);
    } catch (e) { /* tracking must never break the form */ }
  }

  function klaviyoTrack(name, props) {
    if (CFG.dryRun) { log('DRY RUN - would track', name, props); return; }
    try {
      var kl = window.klaviyo || (window._learnq = window._learnq || []);
      if (kl && typeof kl.track === 'function') kl.track(name, props);
      else if (kl && typeof kl.push === 'function') kl.push(['track', name, props]);
    } catch (e) { /* no-op */ }
  }

  // ============================================================ WHEEL CANVAS
  /* Halara renders their wheel with lucky-canvas (33 KB, plus image assets for
     the hub and pointer). We draw the same thing in ~80 lines with no
     dependency and no network cost, and we can render at devicePixelRatio so
     it stays crisp on phones. */
  function Wheel(canvas, prizes, colors) {
    this.c = canvas;
    this.prizes = prizes;
    this.colors = colors;
    this.angle = 0;
    this.spinning = false;
    this.images = {};
    /* Halara does not draw a wheel face at all. Their block config is
         imgs:[{src:"...187870250616.png?width=1000&height=1000", rotate:!0,
                width:"500px"/"365px"}]
       - a single 1000x1000 artwork PNG that rotates with the wheel - and the
       canvas wedges underneath are fully transparent: prizesBgColor is
       declared once in their bundle and read zero times, and every prize's
       fonts[].text is the empty string. The segment labels I originally read
       off their live wheel are painted into that artwork, not rendered.
       Their per-prize imgs are product photographs from the server.

       Ours draws wedges and labels procedurally, which is data-driven: edit
       the prize table and the wheel redraws, where theirs needs the PNG
       re-cut every time an offer changes. Set colors.faceImage (and
       optionally prize.img) to switch to their model instead. */
    this.preload();
    this.draw();
  }

  Wheel.prototype.preload = function () {
    var self = this;
    var urls = [];
    if (this.colors.faceImage) urls.push(this.colors.faceImage);
    this.prizes.forEach(function (p) { if (p.img) urls.push(p.img); });
    urls.forEach(function (u) {
      if (self.images[u]) return;
      var im = new Image();
      im.crossOrigin = 'anonymous';
      im.onload = function () { if (!self.spinning) self.draw(); };
      im.onerror = function () { delete self.images[u]; };   // fall back to vectors
      im.src = u;
      self.images[u] = im;
    });
  };

  Wheel.prototype.ready = function (url) {
    var im = url && this.images[url];
    return im && im.complete && im.naturalWidth > 0 ? im : null;
  };

  /* Measure the PARENT, not the canvas. The canvas carries the idle
     `rotate(-2.8deg)`, and getBoundingClientRect returns the axis-aligned box
     of the *transformed* element - for a 560px square that reads back as
     ~587px. Sizing the backing store from that number renders the wheel ~5%
     oversized and slightly soft. The parent .clc-wheel__disc is untransformed
     and is the real box. */
  /* 12 o'clock on mobile, 3 o'clock on desktop - matching where Halara pins
     #ninePattern-lucky-Pointer-up in each of its two templates:
       mobile  style="top: 5px; left: 50%; transform: translate(-50%,-50%)"
       desktop style="left: 465px; bottom: calc(50% - 40px)"   (the right edge) */
  function markerAngle() {
    var desktop = window.matchMedia && window.matchMedia('(min-width: 1025px)').matches;
    return desktop ? 0 : -Math.PI / 2;
  }

  Wheel.prototype.size = function () {
    var dpr = Math.min(window.devicePixelRatio || 1, 3);
    var host = this.c.parentElement || this.c;
    var css = host.getBoundingClientRect().width || this.c.clientWidth || 0;
    var next = Math.round(css * dpr);
    // Assigning .width clears the canvas even when the value is unchanged, so
    // only touch it when the size really moved.
    if (next > 0 && this.c.width !== next) {
      this.c.width = next;
      this.c.height = next;
    }
    return { dpr: dpr, css: css, ok: this.c.width > 0 };
  };

  Wheel.prototype.draw = function () {
    var s = this.size();
    // Nothing useful to draw into a zero-width box - happens on the first pass
    // while the modal is still hidden and the pane is mid-resize. Bail and let
    // the open() / ResizeObserver path redraw once there is a real box.
    if (!s.ok || !s.css) return;
    var ctx = this.c.getContext('2d');
    if (!ctx) return;
    var n = this.prizes.length;
    var r = this.c.width / 2;
    var step = (Math.PI * 2) / n;
    /* lucky-canvas consumes the block padding before it lays the prize ring
       out, leaving an untouched rim between the outer stroke and the wedges:
       23px on their 500px desktop wheel, 15px on the 365px mobile one - both
       about 9% of the radius. We drew wedges to within 2px of the rim, which
       is why ours read as a flat pie rather than a rimmed wheel. */
    var pad = Math.round(r * (s.css > 420 ? 0.092 : 0.082));
    var pr = r - pad;

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, this.c.width, this.c.height);
    ctx.translate(r, r);
    ctx.rotate(this.angle);

    /* Artwork model (Halara's): one rotating face image, no wedges drawn. */
    var face = this.ready(this.colors.faceImage);
    if (face) {
      ctx.drawImage(face, -r, -r, r * 2, r * 2);
    }

    for (var i = 0; i < n; i++) {
      var a0 = i * step - Math.PI / 2 - step / 2;
      var a1 = a0 + step;

      if (!face) {
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.arc(0, 0, pr, a0, a1);
        ctx.closePath();
        ctx.fillStyle = i % 2 ? this.colors.segB : this.colors.segA;
        ctx.fill();
        ctx.lineWidth = Math.max(1, 2 * s.dpr);
        ctx.strokeStyle = this.colors.rim;
        ctx.stroke();
      }

      /* Per-prize artwork, Halara's imgs:[{width:"50%", top:"7%"}] shape:
         centred on the wedge, half the wedge wide, 7% down from the rim. */
      var pimg = this.ready(this.prizes[i].img);
      if (pimg) {
        ctx.save();
        ctx.rotate(a0 + step / 2 + Math.PI / 2);
        var boxW = pr * 0.5;
        var boxH = boxW * (pimg.naturalHeight / pimg.naturalWidth || 1);
        ctx.drawImage(pimg, -boxW / 2, -pr + pr * 0.07, boxW, boxH);
        ctx.restore();
        continue;   // artwork replaces the text for this segment
      }

      // label, laid along the radius. Skipped when an artwork face is in
      // use, because the face already carries its own lettering.
      if (face) continue;
      ctx.save();
      ctx.rotate(a0 + step / 2);
      ctx.textAlign = 'right';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = i % 2 ? this.colors.inkB : this.colors.inkA;

      var p = this.prizes[i];
      var big = Math.round(pr * 0.155);
      var small = Math.round(pr * 0.072);
      ctx.font = '600 ' + big + 'px ' + this.colors.headFont;
      ctx.fillText(p.big || '', pr * 0.84, -small * 0.75);
      ctx.font = '500 ' + small + 'px ' + this.colors.bodyFont;
      ctx.fillText((p.small || '').toUpperCase(), pr * 0.84, small * 1.1);
      ctx.restore();
    }

    // outer rim
    if (!face) {
      ctx.beginPath();
      ctx.arc(0, 0, r - Math.max(2, pad * 0.35), 0, Math.PI * 2);
      ctx.lineWidth = Math.max(3, 7 * s.dpr);
      ctx.strokeStyle = this.colors.rim;
      ctx.stroke();
    }
  };

  /* Land the marker (fixed at 3 o'clock on desktop / 12 o'clock on mobile -
     both read as "index 0 is under the marker at angle 0") on `index`.
     easeOutQuart gives the long decelerating tail that makes the result feel
     earned rather than assigned. */
  Wheel.prototype.spinTo = function (index, done) {
    if (this.spinning) return;
    this.spinning = true;
    this.c.setAttribute('data-spinning', 'true');

    var n = this.prizes.length;
    var step = (Math.PI * 2) / n;
    var turns = 5;
    var from = this.angle % (Math.PI * 2);
    /* Where the marker sits decides where the winner has to stop. Segment i
       is drawn centred on i*step - PI/2, so with the marker at 12 o'clock the
       offset is zero; the desktop marker sits at 3 o'clock and needs +PI/2. */
    var marker = markerAngle();
    var target = turns * Math.PI * 2 + marker + Math.PI / 2 - index * step;
    /* lucky-canvas: u = (Math.random()*prizeDeg - prizeDeg/2) * stopRange,
       stopRange .8 - the pointer lands anywhere across the middle 80% of the
       wedge rather than dead centre every single time. */
    target += (Math.random() - 0.5) * step * 0.8;
    var delta = target - from;
    /* Halara's lucky-canvas config is verbatim
         {gutter:0, stopRange:.8, accelerationTime:2500, decelerationTime:2500}
       i.e. quad acceleration up to speed, then quad deceleration onto the
       target - 5000ms end to end with no constant phase once the result is
       already known. A single easeOutQuart started at full speed and only
       ever slowed down, which reads as a wheel being braked rather than
       spun. */
    var dur = 5000;
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduced) {
      /* Shortening the duration alone made it WORSE: five full revolutions in
         400ms is ~12 rotations per second. Go straight to the result. */
      turns = 0;
      target = marker + Math.PI / 2 - index * step;
      delta = target - from;
      dur = 1;
    }

    var t0 = null;
    var self = this;
    var settled = false;

    /* The prize must be delivered even if the animation never finishes.
       requestAnimationFrame is paused in a backgrounded tab and throttled hard
       under battery saver, so a visitor who switches tabs mid-spin would
       otherwise come back to a wheel frozen at 60% and no code. This timer is
       the guarantee: the reward path does not depend on the animation. */
    function settle() {
      if (settled) return;
      settled = true;
      clearTimeout(guard);
      self.spinning = false;
      self.angle = target;
      /* Park it. Removing the attribute handed the canvas back to the idle
         rock animation, which immediately swung the wheel off the winning
         segment - the marker no longer pointed at the prize just announced. */
      self.c.setAttribute('data-spinning', 'settled');
      self.draw();
      if (done) done();
    }
    var guard = setTimeout(settle, dur + 1500);

    function frame(ts) {
      if (settled) return;
      if (t0 === null) t0 = ts;
      var p = Math.min(1, (ts - t0) / dur);
      // easeInOutQuad = accelerationTime 2500 + decelerationTime 2500
      var e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
      self.angle = from + delta * e;
      self.draw();
      if (p < 1) requestAnimationFrame(frame);
      else settle();
    }
    requestAnimationFrame(frame);
  };

  // =============================================================== UI WIRING
  var scrim = $('.clc-cap__scrim');
  var wheelModal = $('[data-clc-modal="wheel"]');
  var smsModal = $('[data-clc-modal="sms"]');
  var teaserEmail = $('[data-clc-teaser="email"]');
  var teaserSms = $('[data-clc-teaser="sms"]');

  var openModal = null;
  var lastFocus = null;

  /* overflow:hidden on <html> does not stop iOS Safari rubber-banding the
     page behind a fixed overlay. Pinning the body at a negative offset does,
     and the offset has to be restored on close or the visitor is teleported
     to the top of the page every time they shut the popup. */
  var scrollY = 0;
  function lockScroll() {
    scrollY = window.scrollY || document.documentElement.scrollTop || 0;
    var b = document.body;
    b.style.position = 'fixed';
    b.style.top = -scrollY + 'px';
    b.style.left = '0';
    b.style.right = '0';
    b.style.width = '100%';
    b.style.overflow = 'hidden';
  }
  function unlockScroll() {
    var b = document.body;
    b.style.position = '';
    b.style.top = '';
    b.style.left = '';
    b.style.right = '';
    b.style.width = '';
    b.style.overflow = '';
    window.scrollTo(0, scrollY);
  }

  /* Mark every top-level sibling of our root inert while a modal is open.
     Guarded because `inert` is a 2023+ property; on an older engine the JS
     focus trap remains the only protection, which is what we had before. */
  var inerted = [];
  function setInert(on) {
    if (!('inert' in HTMLElement.prototype)) return;
    if (on) {
      if (inerted.length) return;
      Array.prototype.slice.call(document.body.children).forEach(function (el) {
        if (el === root || el.contains(root) || el.hasAttribute('inert')) return;
        el.inert = true;
        inerted.push(el);
      });
    } else {
      inerted.forEach(function (el) { el.inert = false; });
      inerted = [];
    }
  }

  /* One modal at a time, always. Halara solves the same collision by hiding
     Attentive's #attentive_overlay whenever one of their own modals opens; we
     only ever own one layer, so a single lock is enough. */
  function open(el) {
    if (!el || openModal === el) return;
    if (openModal) close(openModal, true);
    lastFocus = document.activeElement;
    openModal = el;
    el.setAttribute('data-open', 'true');
    el.removeAttribute('aria-hidden');
    if (scrim) scrim.setAttribute('data-open', 'true');
    lockScroll();

    /* Take the rest of the page out of the a11y tree and the tab order.
       aria-modal alone does not do this: VoiceOver and NVDA still walk into
       the header and product grid behind the dialog, and Tab still reaches
       them - the JS focus trap only covers Tab, not screen-reader swipe
       navigation. `inert` handles both. */
    setInert(true);

    /* The SMS dialog remembers whichever step it was left on. Reopening it
       after an abandoned MO attempt would drop the visitor straight onto
       "send the text" - instructions for a Messages window that is long
       gone - with the form nowhere in sight. Rewind on every open.

       The tab has to be rewound too, and NOT simply to the form's default:
       rewinding only the step left the dialog on whichever tab was last
       used, so one trip through the "Messages didn't open" escape hatch
       hid the MO tab for the rest of the session with nothing to explain
       why. smsDefaultTab carries the deliberate answer - see the escape
       hatch, which makes manual entry stick on a handset that has already
       proved it cannot honour the sms: scheme. */
    if (el === smsModal) { smsStep('form'); selectSmsTab(smsDefaultTab); }

    /* Resume the claim clock whenever the panel is on screen again. */
    if (el === wheelModal) {
      var savedPrize = null;
      try { savedPrize = JSON.parse(Store.get(K.prize) || 'null'); } catch (e2) { /* no-op */ }
      if (savedPrize) startCountdown(false, savedPrize);
    }

    /* Draw the wheel the moment it is actually on screen. Until now it has
       been inside a hidden modal, where the box can measure zero. */
    if (el === wheelModal && wheel && !wheel.spinning) {
      requestAnimationFrame(function () { wheel.draw(); });
    }
    var first = el.querySelector('input, button:not([disabled])');
    // do not steal focus into a text field on touch - it yanks the keyboard up
    var touch = window.matchMedia && window.matchMedia('(hover: none)').matches;
    if (first && !(touch && first.tagName === 'INPUT')) {
      try { first.focus({ preventScroll: true }); } catch (e) { first.focus(); }
    }
    log('open', el.getAttribute('data-clc-modal'));
  }

  function close(el, silent) {
    el = el || openModal;
    if (!el) return;
    el.setAttribute('data-open', 'false');
    el.setAttribute('aria-hidden', 'true');
    if (openModal === el) openModal = null;
    if (!openModal) {
      /* The interval is only a renderer for a deadline that lives in storage,
         so pausing it on close is right - but it has to come back when the
         panel does, or the clock freezes at whatever it last showed and
         expiry is never enforced while the popup is shut. resumeCountdown()
         is called from open(). */
      stopCountdown();
      setInert(false);
      if (scrim) scrim.setAttribute('data-open', 'false');
      unlockScroll();
      if (lastFocus && lastFocus.focus) { try { lastFocus.focus({ preventScroll: true }); } catch (e) { /* no-op */ } }
    }
    if (!silent) log('close', el.getAttribute('data-clc-modal'));
  }

  // focus trap
  on(document, 'keydown', function (e) {
    if (!openModal) return;
    if (e.key === 'Escape') { if (maskClosable(openModal)) dismiss(openModal); return; }
    if (e.key !== 'Tab') return;
    /* Halara's selector, which we were two entries short of - textarea was
       missing, and offsetParent!==null wrongly excludes anything inside a
       position:fixed ancestor, which is every control in these modals on
       some engines. checkVisibility is the accurate test where it exists. */
    var f = $$('a[href], button:not([disabled]), input:not([disabled]), textarea:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])', openModal)
      .filter(function (n) {
        if (n.hidden || n.closest('[hidden]')) return false;
        if (typeof n.checkVisibility === 'function') return n.checkVisibility({ checkVisibilityCSS: true });
        var r = n.getBoundingClientRect();
        return r.width > 0 && r.height > 0 && getComputedStyle(n).visibility !== 'hidden';
      });
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });

  /* A dismiss is a decision, so it is recorded; a programmatic close (moving
     from the email step to the phone step) is not. */
  var chainTimer = null;

  /* CORRECTION, verified against the bundles: neither surface has a
     "closed once, gone forever" rule, and treating the X that way was my
     invention. In Halara:
       - get_smsSubscription_isActiveClose is written ONLY inside the
         /phone/subscribe success handler (three call sites, all after the
         POST resolves and all skipped by the 40001 early return). A close
         writes get_smsSubscription_closeTime, a 24 HOUR window.
       - newLuckyWheel_isClickClose occurs exactly once in the wheel bundle,
         in the key-name declaration. Nothing writes it.
     A single mis-tap on the X was permanently removing the offer. The X now
     starts the same timed window as any other close; "done" is already
     covered by emailDone / smsDone, which only a completed signup sets.
     The `hard` argument is kept so the X remains distinguishable if a real
     never-again rule is ever wanted. */
  function dismiss(el, hard) {
    var which = el.getAttribute('data-clc-modal');
    if (which === 'rules') {
      close(el);
      if (rulesReturnTo) { var back = rulesReturnTo; rulesReturnTo = null; open(back); }
      return;
    }
    /* Cancel the queued phone step. Without this, closing the won panel and
       going back to shopping still threw the SMS modal up 2.6s later, on top
       of whatever the visitor had navigated to. */
    if (chainTimer) { clearTimeout(chainTimer); chainTimer = null; }
    /* fire() already recorded the impression. Re-stamping the clock here is
       right (the window should run from when they closed it, not from when it
       appeared) but bumping the counter again would burn two of the three
       allowed showings on one impression. */
    /* Only count this against the re-pop budget if they did NOT convert.
       Closing the won panel is the natural end of a successful flow, and
       recording it as a dismissal poisoned any later read of the counter. */
    if (which === 'wheel' && !Store.get(K.emailDone)) Store.stamp(K.emailClosed);
    if (which === 'sms') Store.stamp(K.smsClosed);
    close(el);
    refreshTeasers();
  }

  /* Activity Rules opens over whatever is already open and returns to it on
     close - it is a reference sheet, not a step. */
  var rulesModal = $('[data-clc-modal="rules"]');
  var rulesReturnTo = null;
  $$('[data-clc-rules-open]').forEach(function (a) {
    on(a, 'click', function (e) {
      e.preventDefault();
      rulesReturnTo = openModal;
      open(rulesModal);
    });
  });
  on(rulesModal, 'transitionend', function () { /* no-op, keeps the node live */ });

  /* Halara sets maskClosable:!1 on the mobile SMS modal - a backdrop tap
     does not dismiss it there. On a full-bleed phone sheet an accidental
     edge tap would otherwise throw away the step. Desktop keeps the tap. */
  function maskClosable(el) {
    if (el !== smsModal) return true;
    return !(window.matchMedia && window.matchMedia('(max-width: 1023px)').matches);
  }
  on(scrim, 'click', function () { if (openModal && maskClosable(openModal)) dismiss(openModal); });
  $$('[data-clc-close]').forEach(function (b) {
    on(b, 'click', function () {
      var m = b.closest('[data-clc-modal]');
      if (m) dismiss(m, true);          // the X is the explicit, final refusal
    });
  });

  // ------------------------------------------------------------- teasers
  function refreshTeasers() {
    var emailDone = !!Store.get(K.emailDone);
    var smsDone = !!Store.get(K.smsDone);

    /* Halara's bubble is the wheel's minimised state, not a standing offer:
       it appears only after the modal has been shown and closed. Ours used to
       render it from page load, which put a floating pill in front of a
       first-time visitor before anything had been offered. */
    /* A converted visitor keeps a pill, but it is now a way BACK to the code
       rather than an offer. Without this the won panel was restored into a
       modal nothing could reopen - the code was in the DOM and unreachable. */
    var hasPrize = !!Store.get(K.prize);
    var showEmail = CFG.teasers.email && !Store.get(K.teaserEmailOff) &&
      !!Store.get(K.firstPop) && (!emailDone || hasPrize);
    var emailPill = $('[data-clc-teaser="email"]');
    if (emailPill) {
      var lbl = emailPill.querySelector('[data-clc-teaser-label]');
      if (lbl && emailDone && hasPrize) lbl.textContent = CFG.copy.yourCode || 'YOUR CODE';
    }
    var showSms = CFG.teasers.sms && !Store.get(K.teaserSmsOff) && !smsDone && smsAllowed() && smsGateOpen();

    if (teaserEmail) {
      teaserEmail.hidden = !showEmail;
      teaserEmail.setAttribute('data-show', showEmail ? 'true' : 'false');
    }
    if (teaserSms) {
      teaserSms.hidden = !showSms;
      teaserSms.setAttribute('data-show', showSms ? 'true' : 'false');
    }
    scheduleRail();
  }

  /* ---- pill scroll-fold -------------------------------------------------
     Exact port of Halara's behaviour. Their scroll-idle hook takes 1000ms:
       on scroll -> scrolling = true, and a 1000ms timer resets it to false
     and the effect keyed on that boolean does:
       if (scrolling) { clearTimeout(t); expand=false; foldup=true; return }
       t = setTimeout(function(){ foldup=false; expand=true }, 1000)
       setTimeout(function(){ expand=false }, 1500)
     So: fold immediately on scroll; one second after scrolling stops, swap to
     the expand animation; half a second later drop the class and let the
     pill rest at its natural width. */
  var foldTimer = null;
  var expandTimer = null;
  var idleTimer = null;
  var isScrolling = false;

  function setFold(folded) {
    $$('[data-clc-teaser]').forEach(function (p) {
      p.classList.toggle('clc-teaser--foldup', folded);
      if (folded) p.classList.remove('clc-teaser--expand');
    });
  }
  function setExpand(on) {
    $$('[data-clc-teaser]').forEach(function (p) {
      p.classList.toggle('clc-teaser--expand', on);
      if (on) p.classList.remove('clc-teaser--foldup');
    });
  }

  function onScrollTick() {
    // a fresh scroll cancels any pending expand from the previous burst
    clearTimeout(foldTimer);
    clearTimeout(expandTimer);
    if (!isScrolling) { isScrolling = true; setFold(true); }
    clearTimeout(idleTimer);
    idleTimer = setTimeout(function () {
      isScrolling = false;
      clearTimeout(foldTimer);
      clearTimeout(expandTimer);
      foldTimer = setTimeout(function () { setFold(false); setExpand(true); }, 1000);
      expandTimer = setTimeout(function () { setExpand(false); }, 1500);
    }, 1000);
  }

  if (!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) {
    // Halara attaches only after load, so the fold never competes with first paint
    if (document.readyState === 'complete') window.addEventListener('scroll', onScrollTick, { passive: true });
    else window.addEventListener('load', function () {
      window.addEventListener('scroll', onScrollTick, { passive: true });
    });
  }

  /* ---- keep the rail clear of whatever the theme parks at the bottom ----
     On a PDP this theme shows `.pp-sticky-atc` at z-index 999, which sat
     directly on top of the email pill once the shopper scrolled - on the
     single most valuable page. Rather than hard-code a gap, measure what is
     actually anchored at the bottom and lift above it, which also covers the
     announcement/countdown bars and anything added later.
     The Shopify theme-preview bar is deliberately ignored: it does not exist
     for real shoppers and allowing for it would push the rail up in preview
     only, hiding the very collision we are trying to see. */
  var railTimer = null;
  function positionRail() {
    var rail = $('.clc-teasers');
    if (!rail) return;
    var vh = window.innerHeight || 0;
    var clearTo = 0;
    var nodes = document.body ? document.body.querySelectorAll('div,section,form,aside,footer') : [];
    Array.prototype.forEach.call(nodes, function (el) {
      if (el.closest('#clc-capture')) return;
      var id = el.id || '';
      if (/PBar|preview-bar|shopify-preview/i.test(id) || /preview-bar/i.test('' + el.className)) return;
      var cs = getComputedStyle(el);
      if (cs.position !== 'fixed' && cs.position !== 'sticky') return;
      if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') return;
      var r = el.getBoundingClientRect();
      if (r.height < 24 || r.width < 200) return;
      // only things sitting in the bottom strip of the viewport
      if (r.bottom < vh - 4 || r.top > vh - 8) return;
      var intrusion = vh - r.top;
      if (intrusion > clearTo && intrusion < vh * 0.4) clearTo = intrusion;
    });
    var base = window.matchMedia && window.matchMedia('(max-width: 1024px)').matches ? 12 : 16;
    rail.style.setProperty('--clc-rail-bottom', (clearTo ? clearTo + 12 : base) + 'px');
  }

  function scheduleRail() {
    clearTimeout(railTimer);
    railTimer = setTimeout(positionRail, 120);
  }

  on(window, 'resize', scheduleRail);
  on(window, 'scroll', scheduleRail, { passive: true });
  if (document.readyState === 'complete') scheduleRail();
  else on(window, 'load', scheduleRail);

  $$('[data-clc-teaser]').forEach(function (pill) {
    var which = pill.getAttribute('data-clc-teaser');
    on($('[data-clc-teaser-open]', pill), 'click', function () {
      open(which === 'sms' ? smsModal : wheelModal);
    });
    on($('[data-clc-teaser-x]', pill), 'click', function (e) {
      e.stopPropagation();
      Store.set(which === 'sms' ? K.teaserSmsOff : K.teaserEmailOff, '1');
      refreshTeasers();
    });
  });

  // ------------------------------------------------------- email suggestions
  var emailInput = $('[data-clc-email]');
  var suggestBox = $('[data-clc-suggest]');
  var DOMAINS = CFG.emailDomains || [];
  var sugIndex = -1;

  function renderSuggest(val) {
    if (!suggestBox) return;
    var at = val.indexOf('@');
    if (at < 1) { hideSuggest(); return; }
    var local = val.slice(0, at);
    var typed = val.slice(at + 1).toLowerCase();
    var matches = DOMAINS.filter(function (d) { return d.indexOf(typed) === 0 && d !== typed; }).slice(0, 6);
    if (!matches.length) { hideSuggest(); return; }
    /* Built as nodes, not innerHTML. The local part is whatever the visitor
       typed, so interpolating it into markup was a DOM-XSS sink: typing
       a"><img src=x onerror=...>@gm executed the payload. textContent and
       setAttribute cannot be escaped out of. */
    suggestBox.textContent = '';
    matches.forEach(function (d, i) {
      var value = local + '@' + d;
      var li = document.createElement('li');
      li.className = 'clc-suggest__item';
      li.setAttribute('role', 'option');
      li.id = 'clc-sug-' + i;
      li.setAttribute('aria-selected', 'false');
      li.setAttribute('data-v', value);
      li.textContent = value;
      suggestBox.appendChild(li);
    });
    suggestBox.hidden = false;
    if (emailInput) emailInput.setAttribute('aria-expanded', 'true');
    sugIndex = -1;
  }
  function hideSuggest() {
    if (!suggestBox) return;
    suggestBox.hidden = true;
    suggestBox.innerHTML = '';
    sugIndex = -1;
    if (emailInput) emailInput.setAttribute('aria-expanded', 'false');
  }
  function pickSuggest(i) {
    var items = $$('.clc-suggest__item', suggestBox);
    if (!items.length) return;
    sugIndex = (i + items.length) % items.length;
    items.forEach(function (el, n) { el.setAttribute('aria-selected', n === sugIndex ? 'true' : 'false'); });
    if (emailInput) emailInput.setAttribute('aria-activedescendant', items[sugIndex].id);
  }

  on(emailInput, 'input', function () { clearErr(emailErr, emailInput); renderSuggest(emailInput.value); });
  on(emailInput, 'blur', function () { setTimeout(hideSuggest, 160); });
  on(emailInput, 'keydown', function (e) {
    var items = $$('.clc-suggest__item', suggestBox);
    if (!items.length) return;
    if (e.key === 'ArrowDown') { e.preventDefault(); pickSuggest(sugIndex + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); pickSuggest(sugIndex - 1); }
    else if (e.key === 'Enter' && sugIndex >= 0) {
      e.preventDefault();
      emailInput.value = items[sugIndex].getAttribute('data-v');
      hideSuggest();
    } else if (e.key === 'Escape') {
      /* Escape dismisses the innermost thing only. Without stopPropagation
         the document-level handler below also fires and closes the whole
         modal, so one Escape on an open suggestion list threw the visitor
         out of the popup entirely. */
      e.stopPropagation();
      hideSuggest();
    }
  });
  on(suggestBox, 'mousedown', function (e) {
    var it = e.target.closest('.clc-suggest__item');
    if (!it) return;
    e.preventDefault();
    emailInput.value = it.getAttribute('data-v');
    hideSuggest();
    emailInput.focus();
  });

  /* Halara replaces the button label with a three-dot preloader and blocks
     pointer events while a request is in flight, on both GO! and ADD TO BAG.
     Disabling alone (what we had) gives no sign that anything is happening. */
  function busy(btn, on) {
    if (!btn) return;
    if (on) {
      if (!btn.getAttribute('data-clc-label')) {
        btn.setAttribute('data-clc-label', btn.innerHTML);
        btn.setAttribute('data-clc-name', (btn.textContent || '').trim());
      }
      btn.innerHTML = '<span class="clc-dots" aria-hidden="true"><span></span><span></span><span></span></span>';
      /* The dots are aria-hidden, so without this the accessible name computes
         to the empty string and a screen-reader user who just pressed GO!
         lands on an unnamed control. Name it for what it is doing. */
      btn.setAttribute('aria-label', (CFG.copy.sending || 'Sending') + ' - ' + (btn.getAttribute('data-clc-name') || ''));
      btn.setAttribute('aria-busy', 'true');
      /* aria-disabled, not disabled: disabling the element that currently has
         focus drops focus to <body>, which throws a keyboard user out of the
         dialog mid-submit. The submit handler already guards on aria-busy. */
      btn.setAttribute('aria-disabled', 'true');
      btn.style.pointerEvents = 'none';
    } else {
      var lbl = btn.getAttribute('data-clc-label');
      if (lbl !== null) btn.innerHTML = lbl;
      btn.removeAttribute('aria-label');
      btn.removeAttribute('aria-busy');
      btn.removeAttribute('aria-disabled');
      btn.disabled = false;
      btn.style.pointerEvents = '';
    }
  }

  function isBusy(btn) { return !!btn && btn.getAttribute('aria-busy') === 'true'; }

  // ------------------------------------------------------------ error helpers
  var emailErr = $('[data-clc-email-error]');
  var phoneErr = $('[data-clc-phone-error]');

  function showErr(el, field, msg) {
    if (el) {
      el.textContent = msg;
      el.setAttribute('data-show', 'true');
      // re-trigger the shake even when the same error repeats
      el.classList.remove('clc-error--shake');
      void el.offsetWidth;
      el.classList.add('clc-error--shake');
      setTimeout(function () { el.classList.remove('clc-error--shake'); }, 500);
    }
    if (field) field.setAttribute('aria-invalid', 'true');
  }
  function clearErr(el, field) {
    if (el) el.setAttribute('data-show', 'false');
    if (field) field.removeAttribute('aria-invalid');
  }

  // ================================================================ STEP 1
  var wheelCanvas = $('[data-clc-wheel-canvas]');
  var wheel = null;
  if (wheelCanvas && CFG.wheel.enabled && CFG.wheel.prizes.length) {
    wheel = new Wheel(wheelCanvas, CFG.wheel.prizes, CFG.wheel.colors);

    /* The canvas lives inside a modal that is hidden at load, so the first
       draw can land on a box that has no width yet. Watch the real box and
       redraw whenever it changes - this covers first paint, the pane
       resizing, device rotation and the modal opening, with one mechanism. */
    if (window.ResizeObserver) {
      var ro = new ResizeObserver(function () {
        if (wheel && !wheel.spinning) wheel.draw();
      });
      ro.observe(wheelCanvas.parentElement || wheelCanvas);
    } else {
      var rt;
      on(window, 'resize', function () {
        clearTimeout(rt);
        rt = setTimeout(function () { if (wheel && !wheel.spinning) wheel.draw(); }, 150);
      });
    }

    /* Webfont metrics change the label layout, so redraw once Jost/Karla land
       rather than baking in the fallback's measurements. */
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () { if (wheel && !wheel.spinning) wheel.draw(); });
    }
  }

  /* Which segment wins. Weighted, server-free, and - crucially - it can only
     ever select a prize that carries a real discount code, because the snippet
     refuses to render the wheel at all unless every prize has one. */
  /* `Number(w) || 1` turned a weight of 0 into 1, so a segment could never be
     made unwinnable - which is exactly what a decorative face needs. Halara's
     wheel shows six values and always lands on the top one; the others exist
     to make the wheel read as a wheel. Treat only a MISSING weight as 1. */
  function weightOf(p) {
    return (p.weight === undefined || p.weight === null) ? 1 : Number(p.weight) || 0;
  }

  function pickPrize() {
    var prizes = CFG.wheel.prizes;
    var total = prizes.reduce(function (s, p) { return s + weightOf(p); }, 0);
    if (total <= 0) return 0;                       // all zero: fall back to the first
    var r = Math.random() * total;
    for (var i = 0; i < prizes.length; i++) {
      r -= weightOf(prizes[i]);
      if (r <= 0) return i;
    }
    /* Land on the last WINNABLE segment, not the last segment - otherwise a
       float rounding miss could award a decorative one. */
    for (var j = prizes.length - 1; j >= 0; j--) if (weightOf(prizes[j]) > 0) return j;
    return 0;
  }

  var emailForm = $('[data-clc-email-form]');
  var emailBtn = $('[data-clc-email-submit]');

  on(emailForm, 'submit', function (e) {
    e.preventDefault();
    if (isBusy(emailBtn)) return;
    hideSuggest();
    var val = (emailInput.value || '').trim();
    if (!validEmail(val)) {
      showErr(emailErr, emailInput, CFG.copy.emailError);
      emailInput.focus();
      return;
    }
    var suggestion = domainTypo(val);
    if (suggestion && emailInput.getAttribute('data-clc-typo') !== suggestion) {
      emailInput.setAttribute('data-clc-typo', suggestion);
      showErr(emailErr, emailInput, (CFG.copy.emailTypo || 'Did you mean {suggestion}?').replace('{suggestion}', suggestion));
      return;   // one nudge only - submitting again goes through unchanged
    }
    clearErr(emailErr, emailInput);
    busy(emailBtn, true);

    /* Phone only, and only when there is a wheel to reveal: fold the headline
       block away and shrink the pane so the wheel rises into view while it
       spins. Halara gates this on document.body.clientWidth < 1025. */
    var wheelBody = $('.clc-wheel__body');
    if (wheel && wheelBody && window.matchMedia && window.matchMedia('(max-width: 1024px)').matches) {
      var box = $('[data-clc-collapse]');
      if (box) {
        box.style.height = box.scrollHeight + 'px';   // from a real height, or it cannot animate
        requestAnimationFrame(function () {
          wheelBody.classList.add('clc-wheel__body--submitting');
          box.style.height = '';
        });
      }
      setTimeout(function () { wheelBody.classList.add('clc-wheel__body--loading'); }, 1000);
    }

    var index = wheel ? pickPrize() : 0;
    var prize = CFG.wheel.enabled ? CFG.wheel.prizes[index] : CFG.direct;

    function finish() {
      /* Clear the in-flight state on the SUCCESS path too. It was only
         cleared in the catch, so after a successful submit the button kept
         its dots, aria-busy and aria-disabled - invisible while the form step
         is hidden, but wrong the moment the modal is reopened. */
      busy(emailBtn, false);
      /* A fresh win gets a fresh window - otherwise a second prize, won
         after the first expired, inherited the old already-passed deadline
         and was marked expired the moment it was granted. */
      Store.del(K.deadline);
      Store.del(K.inBag);
      Store.set(K.prize, JSON.stringify({ code: prize.code, label: prize.label, variantId: prize.variantId || null }));
      klaviyoIdentify({ $email: val });
      klaviyoTrack('Celeste Capture Signup', {
        channel: 'email',
        surface: CFG.wheel.enabled ? 'wheel' : 'offer',
        prize: prize.label,
        code: prize.code
      });
      showWon(prize);
    }

    klaviyoSubscribe({
      email: val,
      source: CFG.wheel.enabled ? 'Celeste Wheel Popup' : 'Celeste Offer Popup',
      properties: {
        'Capture Surface': CFG.wheel.enabled ? 'Wheel' : 'Offer',
        'Welcome Prize': prize.label,
        'Welcome Code': prize.code
      }
    }).then(function () {
      /* Record the subscription the moment the POST succeeds, NOT in finish().
         finish() only runs when the spin animation completes; a visitor who
         navigated away mid-spin was already a subscriber in Klaviyo but had no
         local flag, so the popup re-opened for them on the next page. */
      Store.set(K.emailDone, '1');
      Store.set(K.email, val);
      refreshTeasers();
      if (wheel) wheel.spinTo(index, finish);
      else finish();
    }).catch(function (err) {
      log('subscribe failed', err);
      busy(emailBtn, false);
      if (wheelBody) wheelBody.classList.remove('clc-wheel__body--submitting', 'clc-wheel__body--loading');
      showErr(emailErr, emailInput, CFG.copy.networkError);
    });
  });

  /* ---- prize countdown --------------------------------------------------
     Halara stamps a deadline the first time a gift is granted:
       r = new Date().getTime(); setItem(countDownTime, r + 36e5)
     i.e. one hour, and restores the stored value on every later view rather
     than restarting it. When it runs out the offer is over. */
  var countdownTimer = null;
  var countdownEl = $('[data-clc-countdown]');
  var clockEl = $('[data-clc-countdown-clock]');

  /* Whether a countdown is HONEST depends on what the prize is.
     Halara's is a free product they physically hold in the bag and take back,
     so "claim it within an hour" is a true statement about a real thing.
     Ours defaults to discount codes created with a 365-day window - putting a
     60-minute timer on one of those is a fabricated deadline, and the shopper
     can prove it by using the code tomorrow.
     So: product prizes get the countdown automatically. Coupon prizes get it
     only when claimMinutes is set AND you have given the Shopify code a
     matching expiry. See docs/GO-LIVE.md. */
  function countdownApplies(prize) {
    if (prize && prize.variantId) return true;
    return Number(CFG.wheel.claimMinutes || 0) > 0 && CFG.wheel.couponExpires === true;
  }

  function prizeDeadline(create) {
    var v = Number(Store.get(K.deadline) || 0);
    if (!v && create) {
      v = Date.now() + (Number(CFG.wheel.claimMinutes) || 60) * 60000;
      Store.set(K.deadline, v);
    }
    return v;
  }

  function stopCountdown() {
    if (countdownTimer) { clearInterval(countdownTimer); countdownTimer = null; }
  }

  function startCountdown(create, prize) {
    if (!countdownEl || !clockEl) return;
    if (!countdownApplies(prize)) { countdownEl.hidden = true; stopCountdown(); return; }
    var end = prizeDeadline(create);
    if (!end) { stopCountdown(); countdownEl.hidden = true; return; }
    stopCountdown();
    function tick() {
      var left = end - Date.now();
      if (left <= 0) {
        stopCountdown();
        countdownEl.hidden = true;
        onPrizeExpired();
        return;
      }
      var total = Math.ceil(left / 1000);       // ceil: never show 0:00 while live
      var h = Math.floor(total / 3600);
      var m = Math.floor((total % 3600) / 60);
      var sec = total % 60;
      var two = function (n) { return (n < 10 ? '0' : '') + n; };
      clockEl.textContent = h > 0 ? (h + ':' + two(m) + ':' + two(sec)) : (m + ':' + two(sec));
      countdownEl.hidden = false;
    }
    tick();
    countdownTimer = setInterval(tick, 1000);
  }

  function onPrizeExpired() {
    /* The code itself is a real Shopify discount with its own validity, so we
       do not pretend it stopped working - we stop advertising it, drop the
       prize from storage and let the pill go back to being an offer. */
    Store.del(K.prize);
    Store.del(K.deadline);
    Store.del(K.inBag);
    var addBtn = $('[data-clc-add-bag]');
    if (addBtn) addBtn.hidden = true;
    /* CHECK MY BAG pointed at a prize we just deleted. Both go. */
    var checkBtn = $('[data-clc-check-bag]');
    if (checkBtn) checkBtn.hidden = true;
    refreshTeasers();
    log('prize window closed');
  }

  /* ---- free-product prizes (Halara's ruleType "SPU") --------------------
     Theirs: POST {host}/cart/change-goods {resourceId, type:5, quantity:1}.
     Shopify's equivalent is /cart/add.js. A prize opts in by carrying a
     variantId; everything else stays a coupon. */
  function cartUrl(path) {
    /* Root-prefixed, like every cart call in the theme
       (assets/gs-cart-drawer.js: this.root = (dataset.root || '/')...).
       On /fr the bare '/cart/add.js' 404s or writes the wrong locale's cart. */
    var root = (window.Shopify && window.Shopify.routes && window.Shopify.routes.root) || '/';
    return root.replace(/\/?$/, '/') + path;
  }

  var granting = false;

  function grantProduct(variantId, btn) {
    /* DRY RUN must mean DRY RUN. Every Klaviyo call is gated; the cart write
       was not, so a storefront staged with dryRun:true was still adding real
       lines to real carts. */
    if (CFG.dryRun) {
      log('DRY RUN - would POST ' + cartUrl('cart/add.js'), { id: variantId, quantity: 1 });
      Store.set(K.inBag, '1');
      syncBagButtons();
      return Promise.resolve({ dryRun: true });
    }
    if (granting) return Promise.resolve();      // no second gift from a double tap
    granting = true;
    busy(btn, true);

    var id = Number(variantId);
    if (!id || !isFinite(id)) {
      granting = false;
      busy(btn, false);
      grantFailed(CFG.copy.giftUnavailable);
      log('prize variantId is not a numeric variant id:', variantId);
      return Promise.resolve();
    }

    return fetch(cartUrl('cart/add.js'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ items: [{ id: id, quantity: 1 }] })
    }).then(function (r) {
      return r.json().then(function (body) { return { ok: r.ok, status: r.status, body: body }; });
    }).then(function (res) {
      if (!res.ok) {
        /* Shopify answers 422 with {description:"The product 'X' is sold out."}
           and 404 with its own description. Throwing that away and showing
           "something went wrong" tells the visitor nothing and tells the
           merchant nothing either. */
        var why = (res.body && (res.body.description || res.body.message)) || ('cart/add ' + res.status);
        throw new Error(why);
      }

      /* THE GIFT MUST ACTUALLY BE FREE.
         Halara's /cart/change-goods {type:5} is their own endpoint and it
         knows type 5 means free gift. Shopify's /cart/add.js has no such
         concept - it adds the variant at its listed price. Without a gifting
         mechanism behind it (a $0 variant, an automatic discount, or a
         Shopify Function that zeroes the line) the panel says "YOU'VE WON A
         FREE GIFT" while charging full retail for it.
         So: verify, and if it is not free, take it straight back out and
         fail loudly rather than quietly overcharging someone. */
      var item = (res.body && res.body.items && res.body.items[0]) || res.body;
      var price = item && (item.final_line_price !== undefined ? item.final_line_price : item.line_price);
      if (price === undefined || price === null) {
        log('cart/add gave no line price; cannot confirm the gift is free', res.body);
      } else if (Number(price) > 0) {
        log('REFUSING a paid "free gift": variant ' + id + ' added at ' + price + ' (minor units). Removing it.');
        return fetch(cartUrl('cart/change.js'), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({ id: String(item.key || id), quantity: 0 })
        }).catch(function () { /* best effort */ }).then(function () {
          throw new Error('__not_free__');
        });
      }

      Store.set(K.inBag, '1');
      /* Anchor the claim window to the first SUCCESSFUL grant - the hour is
         the life of a real gift in a real bag, which is exactly what Halara
         stamps it against. */
      if (!Store.get(K.deadline)) { Store.stamp(K.deadline); Store.set(K.deadline, Date.now() + (Number(CFG.wheel.claimMinutes) || 60) * 60000); }
      granting = false;
      busy(btn, false);
      syncBagButtons();
      notifyCart();
      klaviyoTrack('Celeste Capture Prize Added', { variantId: String(id) });
    }).catch(function (e) {
      granting = false;
      busy(btn, false);
      var msg = String(e && e.message);
      grantFailed(msg === '__not_free__' ? CFG.copy.giftNotFree : (msg || CFG.copy.networkError));
      log('cart add failed', e);
    });
  }

  /* On failure the visitor must still see a way to act. Previously the grant
     path never called syncBagButtons(), so a sold-out gift left the won panel
     with no bag button at all and the error written into an element that
     lives inside the hidden form step. */
  function grantFailed(message) {
    Store.del(K.inBag);
    var add = $('[data-clc-add-bag]');
    if (add) add.hidden = false;              // let them retry
    var check = $('[data-clc-check-bag]');
    if (check) check.hidden = true;
    showErr($('[data-clc-won-error]'), null, message || CFG.copy.networkError);
  }

  /* Tell the theme its cart changed. cart:refresh is only ever DISPATCHED in
     this theme, never listened for; the drawer and the header count listen on
     the documented Shopify pub/sub channel. Fire both plus a section refetch
     so the badge is right whichever the theme is using. */
  function notifyCart() {
    try {
      if (window.Shopify && window.Shopify.PubSub && window.Shopify.PubSub.publish) {
        window.Shopify.PubSub.publish('cartUpdate', { source: 'celeste-capture' });
      }
      document.dispatchEvent(new CustomEvent('cart:refresh', { bubbles: true }));
      document.dispatchEvent(new CustomEvent('cart:build', { bubbles: true }));
      document.documentElement.dispatchEvent(new CustomEvent('cart:updated', { bubbles: true }));
    } catch (e) { /* never let a notification break the grant */ }
  }

  /* CHECK MY BAG once it is in the bag, ADD TO BAG until then - Halara
     toggles exactly these two with their sizeChartNoneIm utility class. */
  /* K.inBag is our own belief about the cart and the shopper can contradict
     it by removing the line. Reconcile against the real cart so a manual
     removal does not strand them on CHECK MY BAG with no way to re-add, and
     so we never add a second copy of a gift that is already there. */
  function reconcileBag() {
    var prize = null;
    try { prize = JSON.parse(Store.get(K.prize) || 'null'); } catch (e) { return Promise.resolve(); }
    if (!prize || !prize.variantId || CFG.dryRun) return Promise.resolve();
    return fetch(cartUrl('cart.js'), { headers: { Accept: 'application/json' } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (cart) {
        if (!cart || !cart.items) return;
        var present = cart.items.some(function (it) { return String(it.variant_id) === String(prize.variantId); });
        if (present) Store.set(K.inBag, '1');
        else Store.del(K.inBag);
        syncBagButtons();
      })
      .catch(function () { /* offline: keep the optimistic flag */ });
  }

  function syncBagButtons() {
    var check = $('[data-clc-check-bag]');
    var add = $('[data-clc-add-bag]');
    var prize = null;
    try { prize = JSON.parse(Store.get(K.prize) || 'null'); } catch (e) { /* no-op */ }
    var isProduct = !!(prize && prize.variantId);
    var inBag = !!Store.get(K.inBag);
    if (check) check.hidden = !(isProduct && inBag);
    if (add) add.hidden = !(isProduct && !inBag);
  }

  on($('[data-clc-add-bag]'), 'click', function () {
    var prize = null;
    try { prize = JSON.parse(Store.get(K.prize) || 'null'); } catch (e) { /* no-op */ }
    if (prize && prize.variantId) grantProduct(prize.variantId, this);
  });

  // ------------------------------------------------------------ won state
  function showWon(prize) {
    var stepForm = $('[data-clc-step="form"]');
    var stepWon = $('[data-clc-step="won"]');
    if (stepForm) stepForm.hidden = true;
    if (stepWon) {
      stepWon.hidden = false;
      var pv = $('[data-clc-prize-label]', stepWon);
      var cv = $('[data-clc-prize-code]', stepWon);
      if (pv) pv.textContent = prize.label;

      /* The coupon-ticket face. Driven from the prize rather than hard-coded
         in Liquid so the panel cannot drift from whatever the wheel landed
         on - the whole class of bug this suite keeps hitting. */
      var big = $('[data-clc-prize-big]', stepWon);
      var unit = $('[data-clc-prize-unit]', stepWon);
      if (big) big.textContent = prize.big || '';
      if (unit) unit.textContent = prize.small || '';
      Array.prototype.forEach.call(stepWon.querySelectorAll('[data-clc-pitch-code]'),
        function (el) { el.textContent = prize.code || ''; });

      /* revealCode:false is the safer posture, and the reason is structural.
         Halara's draw is server-side - POST /wheel/actActivityWheel returns a
         displayPosition and the client only animates to it - so their codes
         never sit in the page. Ours is client-side, which means the whole
         prize table, top tier included, is readable in view-source: anyone
         can skip the form and use the best code. With revealCode off the
         popup names the prize and the Klaviyo welcome email carries the code,
         which closes that hole and still converts. */
      var codeBox = $('[data-clc-code-box]', stepWon);
      var inbox = $('[data-clc-code-inbox]', stepWon);
      if (CFG.wheel.revealCode === false) {
        if (codeBox) codeBox.hidden = true;
        if (inbox) inbox.hidden = false;
      } else {
        if (codeBox) codeBox.hidden = false;
        if (inbox) inbox.hidden = true;
        if (cv) cv.textContent = prize.code;
      }
    }
    /* Start the one-hour claim window, and auto-grant a free-product prize
       the way Halara does - the gift lands in the bag on the win, which is
       what makes CHECK MY BAG the resting state rather than ADD TO BAG. */
    startCountdown(true, prize);
    if (prize.variantId) reconcileBag().then(function () {
      if (!Store.get(K.inBag)) grantProduct(prize.variantId, $('[data-clc-add-bag]'));
      else syncBagButtons();
    });
    else syncBagButtons();

    refreshTeasers();

    /* Halara's two-step: the email modal closes and the SMS modal opens right
       behind it, with the email already attached to the visitor (they carry it
       in an attentive_email cookie). We keep it in memory on the same page
       instead, which is the same handoff without the cookie. */
    /* The chain rides the momentum of a completed email step, so it is
       exempt from the page-view gate - but not from the kill flag. */
    if (smsAllowed() && !Store.get(K.smsDone) && !Store.get(K.smsKilled) && CFG.sms.chainAfterEmail) {
      window.__clcCapturedEmail = (emailInput.value || '').trim();
      Store.set(K.email, window.__clcCapturedEmail);
      chainTimer = setTimeout(function () {
        chainTimer = null;
        // re-check: the visitor may have dismissed in the meantime
        if (openModal !== wheelModal) return;
        close(wheelModal, true);
        open(smsModal);
      }, CFG.sms.chainDelayMs || 2600);
    }
  }

  $$('[data-clc-copy-code]').forEach(function (b) {
    on(b, 'click', function () {
      var code = ($('[data-clc-prize-code]') || {}).textContent || '';
      /* Remember the original once and keep a single timer, otherwise a
         double-click left the button permanently reading "Copied". */
      if (!b.getAttribute('data-clc-label')) b.setAttribute('data-clc-label', b.textContent);
      var done = function () {
        clearTimeout(b._clcT);
        b.textContent = CFG.copy.copied;
        b._clcT = setTimeout(function () { b.textContent = b.getAttribute('data-clc-label'); }, 1800);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(code.trim()).then(done).catch(done);
      } else { done(); }
    });
  });

  // ================================================================ STEP 2

  /* ---- "Send via SMS" tab: user-initiated (MO) opt-in -------------------
     The visitor's own handset sends the opt-in text, which is the cleanest
     consent record there is - the carrier log is the proof. Halara ships this
     as the FIRST tab and manual entry as the second.

     Exact port of their two helpers (chunk-4243.js):
       r = function(e){ var n=navigator.userAgent||"", t=/iphone|ipad|ipod/i.test(n),
                        s=e?.to||e?.phone||"", r=e?.content?encodeURIComponent(e.content):"START";
                        return "sms:"+s+(r?(t?"&":"?")+"body="+r:"") }
       o = function(e){ if(/iphone|ipad|ipod/i.test(ua)){window.location.href=e;return}
                        window.open(e,"_self") }
     The iOS "&body=" is not a typo on their side or mine: iOS Messages wants
     `sms:NUMBER&body=TEXT` while Android wants `sms:NUMBER?body=TEXT`. Using
     the wrong separator drops the prefilled body silently.

     Klaviyo equivalent: texting a keyword to the account's sending number is a
     supported opt-in path, so this needs no backend - just the number and the
     keyword, both static config. Until sms.sendToNumber is filled in, the tab
     hides itself and the modal opens straight on manual entry. */
  /* Exact port of Halara's capability test (chunk-4243.js):
       t = navigator.userAgent || "", s = navigator.platform || "",
       r = navigator.maxTouchPoints || 0,
       i = /iPad/i.test(t) || ("MacIntel" === s && r > 1),
       o = /(Windows NT|Macintosh|Linux x86_64)/.test(t) && !i,
       a = /(iphone|android|ipad|ipod|mobile)/i.test(t),
       supported = !o && (a || r > 1)
     The iPad clause is load-bearing: iPadOS reports platform "MacIntel" and a
     Macintosh UA, so without it every modern iPad is misread as a desktop and
     loses the tab. And note the shape - support requires NOT-desktop, it is
     not enough to merely have touch. An earlier version here read
     `!(desktopOS && !touch)`, which showed the tab on any touchscreen Windows
     laptop, where tapping it opens nothing. */
  function smsSchemeSupported() {
    var ua = navigator.userAgent || '';
    var platform = navigator.platform || '';
    var touchPoints = navigator.maxTouchPoints || 0;
    var isIPad = /iPad/i.test(ua) || (platform === 'MacIntel' && touchPoints > 1);
    var isDesktop = /(Windows NT|Macintosh|Linux x86_64)/.test(ua) && !isIPad;
    var isMobileUA = /(iphone|android|ipad|ipod|mobile)/i.test(ua);
    return !isDesktop && (isMobileUA || touchPoints > 1);
  }

  function smsDeepLink() {
    var ua = navigator.userAgent || '';
    var isIOS = /iphone|ipad|ipod/i.test(ua);
    var to = (CFG.sms.sendToNumber || '').replace(/[^\d+]/g, '');
    var body = encodeURIComponent(CFG.sms.keyword || 'START');
    return 'sms:' + to + (isIOS ? '&' : '?') + 'body=' + body;
  }

  function openSmsApp(link) {
    if (/iphone|ipad|ipod/i.test(navigator.userAgent || '')) { window.location.href = link; return; }
    window.open(link, '_self');
  }

  var smsTabs = $$('[data-clc-sms-tab]');
  var smsPanels = $$('[data-clc-sms-panel]');
  /* Which tab a fresh open lands on. Halara opens on MO; we fall back to
     manual entry when MO is unavailable or has already failed here. */
  var smsDefaultTab = 'sms';

  /* The SMS dialog has three mutually exclusive steps - "form", "mo" and
     "done" - and every one of them used to be toggled by hand, two .hidden
     writes at a time. That is how the third step would have been missed on
     one path and left stuck on another; drive them all from one place. */
  function smsStep(which) {
    $$('[data-clc-sms-step]').forEach(function (el) {
      el.hidden = el.getAttribute('data-clc-sms-step') !== which;
    });
  }

  function selectSmsTab(which) {
    smsTabs.forEach(function (t) {
      var on = t.getAttribute('data-clc-sms-tab') === which;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.setAttribute('tabindex', on ? '0' : '-1');
    });
    smsPanels.forEach(function (p) {
      p.hidden = p.getAttribute('data-clc-sms-panel') !== which;
    });
  }

  smsTabs.forEach(function (t) {
    on(t, 'click', function () { selectSmsTab(t.getAttribute('data-clc-sms-tab')); });
    // roving tabindex, per the WAI-ARIA tabs pattern
    on(t, 'keydown', function (e) {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      e.preventDefault();
      /* Only cycle through tabs that are actually present. With the MO tab
         hidden (no sending number configured, or a device that cannot honour
         the sms: scheme), ArrowRight used to select it anyway - which hid the
         phone form and left a keyboard visitor with an empty dialog. */
      var visible = smsTabs.filter(function (x) { return !x.hidden; });
      if (visible.length < 2) return;
      var i = visible.indexOf(t);
      var next = visible[(i + (e.key === 'ArrowRight' ? 1 : visible.length - 1)) % visible.length];
      selectSmsTab(next.getAttribute('data-clc-sms-tab'));
      next.focus();
    });
  });

  /* Decide the opening tab once, at wiring time.
     Two reasons to hide the MO tab rather than show a dead one:
       - sms.sendToNumber is not configured yet (Celeste's Klaviyo sending
         number was not resolvable from the API - it is a go-live gate), so
         the deep link would open Messages addressed to nobody;
       - the device cannot honour the sms: scheme at all (desktop, no touch),
         which is Halara's own K("manual") fallback.
     In either case the modal opens straight on manual entry and the tab strip
     collapses to a single label. */
  (function initSmsTabs() {
    if (!smsTabs.length) return;
    var moTab = smsTabs.filter(function (t) { return t.getAttribute('data-clc-sms-tab') === 'sms'; })[0];
    /* BOTH values are required. A number with no registered keyword is the
       worst case: Messages opens, the visitor sends the word, Klaviyo is not
       listening for it, nothing happens - and they believe they subscribed.
       The keyword has to exist under Klaviyo > Settings > SMS > Keyword
       responses > "Subscribe keywords" AND be named in clc_sms_keyword;
       missing either one keeps this tab hidden rather than dead.

       Verified 2026-09-26: JOIN is registered there and Active. Note that
       STOP/HELP/START/YES are COMPLIANCE keywords listed in the section
       ABOVE it and are not substitutes - START only resubscribes a number
       that previously opted out, and YES is the double-opt-in reply. None of
       this is reachable from the API at any revision, so the only way to
       re-check it is to open that settings page. */
    var hasNumber = !!(CFG.sms.sendToNumber || '').replace(/[^\d]/g, '');
    var hasKeyword = !!(CFG.sms.keyword || '').trim();
    if (!moTab) return;
    if (!hasNumber || !hasKeyword || !smsSchemeSupported()) {
      moTab.hidden = true;
      smsDefaultTab = 'manual';
      log('MO tab hidden:',
        !hasNumber ? 'sms.sendToNumber not configured'
        : !hasKeyword ? 'sms.keyword not configured - add a Subscribe keyword in Klaviyo first'
        : 'sms: scheme unsupported on this device');
    } else if (Store.get(K.moFailed)) {
      /* This handset already told us the sms: link goes nowhere. The tab
         stays available - the visitor may have simply changed their mind -
         but it is no longer what we open on. */
      smsDefaultTab = 'manual';
      log('MO tab present but not default: sms: scheme failed here before');
    }
    selectSmsTab(smsDefaultTab);
  })();

  on($('[data-clc-sms-send]'), 'click', function () {
    if (!smsSchemeSupported()) {
      // Halara logs "sms scheme not supported" here and drops to manual
      log('sms scheme not supported - falling back to manual entry');
      selectSmsTab('manual');
      return;
    }
    /* The subscription is recorded by Klaviyo when the inbound text lands, not
       by us. We cannot observe that from the page, so we mark the intent and
       show the "check your messages" state; the profile appears in Klaviyo on
       receipt. Deliberately NOT written to smsDone - that flag suppresses the
       teaser, and a visitor who opened Messages and never hit send should keep
       the offer available. */
    /* An intent event, NOT a signup: the visitor has only opened their
       Messages app. Klaviyo records the real subscription when the inbound
       text lands. Reporting a signup here would inflate the capture rate with
       people who read the prefilled body and backed out. */
    klaviyoTrack('Celeste Capture SMS Intent', { surface: 'sms-popup-mo' });
    openSmsApp(smsDeepLink());
    /* Show the instruction panel, NOT the success panel. The handset has been
       handed a draft; nothing is subscribed until they send it and then reply
       YES to the double opt-in. Saying "you're on the list" here would be a
       claim we cannot see the truth of. */
    smsStep('mo');
  });

  /* Escape hatch from the MO step. If the sms: link opened nothing - a
     misconfigured handset, a locked-down browser, a device that passed the
     capability test but has no SMS app - the visitor is looking at
     instructions about a Messages window that never appeared. Put them back
     on the form with manual entry selected rather than leaving them stranded. */
  on($('[data-clc-sms-manual]'), 'click', function () {
    /* Taking this route is the only evidence we ever get that the sms: link
       did nothing on this handset - there is no error to catch, the browser
       simply ignores an unhandled scheme. Remember it so later opens do not
       keep steering them at a button that does not work. */
    Store.set(K.moFailed, '1');
    smsDefaultTab = 'manual';
    smsStep('form');
    selectSmsTab('manual');
    var input = $('[data-clc-phone]');
    if (input) { try { input.focus({ preventScroll: true }); } catch (e) { input.focus(); } }
  });

  var phoneInput = $('[data-clc-phone]');
  var phoneForm = $('[data-clc-phone-form]');
  var phoneBtn = $('[data-clc-phone-submit]');
  var dialSelect = $('[data-clc-dial]');
  var dialLabel = $('[data-clc-dial-label]');
  var dialFlag = $('[data-clc-dial-flag]');

  function currentDial() {
    if (!dialSelect) return '1';
    return (dialSelect.value || '1').replace(/\D+/g, '');
  }

  on(dialSelect, 'change', function () {
    var opt = dialSelect.options[dialSelect.selectedIndex];
    if (dialLabel) dialLabel.textContent = '+' + currentDial();
    if (dialFlag && opt) dialFlag.textContent = opt.getAttribute('data-iso') || '';
    // a country change invalidates whatever was typed under the old rules
    clearErr(phoneErr, phoneInput);
  });

  on(phoneInput, 'input', function () { clearErr(phoneErr, phoneInput); });

  on(phoneForm, 'submit', function (e) {
    e.preventDefault();
    if (isBusy(phoneBtn)) return;
    var e164 = normalisePhone(phoneInput.value, currentDial());
    if (!e164) {
      showErr(phoneErr, phoneInput, CFG.copy.phoneError);
      phoneInput.focus();
      return;
    }
    clearErr(phoneErr, phoneInput);
    busy(phoneBtn, true);

    /* The window global only exists on the page where step 1 ran. A visitor
       who signed up on the home page, browsed to a PDP and tapped the SMS
       pill there produced a phone-only profile with no email - an orphan that
       never joins the welcome series. Read the persisted value. */
    var email = window.__clcCapturedEmail || Store.get(K.email) || null;

    klaviyoSubscribe({
      email: email,          // links the number to the profile captured in step 1
      phone: e164,
      source: 'Celeste SMS Popup',
      properties: { 'Capture Surface': 'SMS Popup' }
    }).then(function () {
      /* Double opt-in is ACTIVE on this account, so this profile is NOT
         subscribed yet - Klaviyo has only sent "reply YES to consent". The
         success panel says so; claiming the code is on its way would strand
         everyone who does not know to reply. */
      Store.set(K.smsDone, '1');
      klaviyoIdentify({ $phone_number: e164 });
      klaviyoTrack('Celeste Capture Signup', { channel: 'sms', surface: 'sms-popup' });
      busy(phoneBtn, false);
      smsStep('done');
      refreshTeasers();
    }).catch(function (err) {
      log('sms subscribe failed', err);
      busy(phoneBtn, false);
      showErr(phoneErr, phoneInput, CFG.copy.networkError);
    });
  });

  on($('[data-clc-sms-decline]'), 'click', function () { dismiss(smsModal); });

  // ====================================================== INLINE FORMS
  /* The footer / section capture. Halara's equivalent is their "Let's Stay In
     Touch" footer block, which exists as two separate JSX trees (a mobile
     swiper and a desktop block) posting to {personalHost}/subscribe. Here it
     is one form, progressively disclosed: the phone field only appears once a
     valid email is in the box, so the first impression is still a single
     field. Asking for both up front measurably suppresses the email too.

     These live OUTSIDE #clc-capture (they are rendered by a section, anywhere
     on the page), so they are queried from the document, not from root. */
  function bindInline(form) {
    var email = form.querySelector('[data-clc-inline-email]');
    /* Belt and braces: these forms have no action and no named inputs, so a
       native submit would navigate to the current URL and drop the visitor's
       work. If the engine is live this never fires, but a section re-render
       in the theme editor can hand us a fresh form mid-flight. */
    form.setAttribute('novalidate', '');
    form.addEventListener('submit', function (e) { e.preventDefault(); }, true);
    var phoneWrap = form.querySelector('[data-clc-inline-phone-wrap]');
    var phone = form.querySelector('[data-clc-inline-phone]');
    var dial = form.querySelector('[data-clc-inline-dial]');
    var err = form.querySelector('[data-clc-inline-error]');
    var done = form.querySelector('[data-clc-inline-done]');
    var btn = form.querySelector('[data-clc-inline-submit]');
    var isoLabel = form.querySelector('[data-clc-inline-iso]');
    var dialLabelEl = form.querySelector('[data-clc-inline-dial-label]');
    if (!email || !btn) return;

    /* The inline selector had no change handler at all: picking "United
       Kingdom +44" left the prefix reading "US +1" while +44 was what got
       submitted, so people re-typed their country code and produced a
       double-prefixed number. */
    if (dial) {
      on(dial, 'change', function () {
        var opt = dial.options[dial.selectedIndex];
        if (dialLabelEl) dialLabelEl.textContent = '+' + (dial.value || '1').replace(/\D+/g, '');
        if (isoLabel && opt) isoLabel.textContent = opt.getAttribute('data-iso') || '';
        clearErr(err, phone);
      });
    }

    if (phoneWrap) {
      on(email, 'input', function () {
        clearErr(err, email);
        // reveal, never re-hide: a field that vanishes mid-typing is worse
        // than one that stays.
        if (validEmail(email.value)) phoneWrap.hidden = false;
      });
    }

    on(form, 'submit', function (e) {
      e.preventDefault();
      var addr = (email.value || '').trim();
      if (!validEmail(addr)) {
        showErr(err, email, CFG.copy.emailError);
        email.focus();
        return;
      }
      var e164 = null;
      if (phone && (phone.value || '').trim()) {
        e164 = normalisePhone(phone.value, dial ? (dial.value || '1') : '1');
        if (!e164) {
          showErr(err, phone, CFG.copy.phoneError);
          phone.focus();
          return;
        }
        // a typed number without the consent box ticked is not consent
        var consent = form.querySelector('[data-clc-inline-consent]');
        if (consent && !consent.checked) {
          showErr(err, phone, CFG.copy.smsConsentRequired);
          consent.focus();
          return;
        }
      }
      clearErr(err, email);
      if (btn.disabled) return;              // in-flight already
      btn.disabled = true;
      btn.setAttribute('aria-busy', 'true');

      klaviyoSubscribe({
        email: addr,
        phone: e164,
        source: form.getAttribute('data-clc-source') || 'Celeste Inline Signup',
        properties: { 'Capture Surface': form.getAttribute('data-clc-source') || 'Inline' }
      }).then(function () {
        Store.set(K.emailDone, '1');
        if (e164) Store.set(K.smsDone, '1');
        klaviyoIdentify(e164 ? { $email: addr, $phone_number: e164 } : { $email: addr });
        klaviyoTrack('Celeste Capture Signup', {
          channel: e164 ? 'email+sms' : 'email',
          surface: 'inline'
        });
        var fields = form.querySelector('[data-clc-inline-fields]');
        if (fields) fields.hidden = true;
        if (done) done.hidden = false;
        refreshTeasers();
      }).catch(function (e2) {
        log('inline subscribe failed', e2);
        btn.disabled = false;
        btn.removeAttribute('aria-busy');
        showErr(err, email, CFG.copy.networkError);
      });
    });
  }

  // =========================================================== TRIGGERS
  /* Halara runs two variants off an h_l2_ab cookie: "1" is a 5s timer, "2" is
     a scroll-intent counter (three downward bursts, 100ms throttle). We ship
     both plus exit-intent, selectable, and the default matches their timer. */
  var fired = false;

  /* Escalating re-pop, the way Halara does it: a visitor who closes without
     signing up is not gone, they are early. Their site-group table allows a
     second auto-open after 1-3 days and a last one after 7, then stops.
     repopDays is that table - [1, 7] means close #1 waits a day, close #2
     waits a week, close #3 is final. An empty array means never re-pop. */
  function eligible() {
    if (fired) return false;
    if (openModal) return false;
    if (Store.get(K.emailDone)) return false;
    if (Store.get(K.killed)) return false;        // reserved: no code writes this today
    if (channelBlocks('email')) return false;
    if (Number(Store.get(K.pv) || 0) < (CFG.triggers.minPageViews || 1)) return false;

    /* Halara's US table does not terminate: after the 1-day and 7-day
       re-pops it keeps offering on a 7-day cadence. repopRecurDays is that
       tail; set it to 0 to stop after the listed schedule instead. */
    var closes = Number(Store.get(K.emailCloseCount) || 0);
    if (closes > 0) {
      var sched = CFG.triggers.repopDays || [];
      var wait;
      if (closes <= sched.length) wait = sched[closes - 1];
      else wait = CFG.triggers.repopRecurDays;
      if (!wait) return false;                        // schedule exhausted
      if (Store.within(K.emailClosed, wait)) return false;
    }
    return true;
  }

  /* Belt and braces for the width gate. Klaviyo renders its forms async and
     its targeting can change from their dashboard without anyone touching
     this theme, so a width rule alone cannot guarantee we are alone on the
     page. If one of their overlays is actually on screen at the moment we
     would open, we stand down - two popups stacked is worse than none, and
     theirs wins anyway at z-index 90000.

     Deliberately checked at FIRE time, not at load: at load their form
     usually has not rendered yet, so a load-time check reads clear and then
     they appear on top of us a second later. */
  function klaviyoFormOnScreen() {
    var nodes = document.querySelectorAll('.klaviyo-form, [class*="klaviyo-form"]');
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      var r = el.getBoundingClientRect();
      if (r.width < 120 || r.height < 120) continue;          // trackers, not overlays
      var cs = window.getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') continue;
      return true;
    }
    return false;
  }

  function fire(why) {
    if (!eligible()) return;
    /* Before the impression is stamped, not after: a visitor who never saw us
       because Klaviyo was covering the screen must still be eligible on the
       next page, or we would silently burn their one shot. */
    if (klaviyoFormOnScreen()) { log('stood down: a Klaviyo form is on screen'); return; }
    fired = true;
    /* Persist the impression BEFORE opening. Halara writes
       newLuckyWheel_isFirstPop / popUp_time / popUp_number at the moment of
       display, not on close. We only recorded dismissals, so a visitor who
       ignored the popup - scrolled past it, navigated away, closed the tab -
       left no trace at all and got it again on every single page load. */
    Store.stamp(K.emailClosed);
    Store.bump(K.emailCloseCount);
    Store.set(K.firstPop, '1');
    log('trigger', why);
    open(wheelModal);
  }

  function armTimer() {
    setTimeout(function () { fire('timer'); }, CFG.triggers.delayMs);
  }

  /* Exact port of Halara's h_l2_ab variant "2" scroll-intent counter.
     Their minified original, for reference:
       var r=0,i=0,s=100,c=40,l=null,
           u=function(){r>=3&&(a(!0),_())},
           d=function(e){var t=Date.now();e.deltaY>0&&t-i>=s&&(r+=1,i=t,u())},
           p=function(e){...["PageDown","ArrowDown"," ","Spacebar","End"].includes(e.key)&&t-i>=s&&(r+=1,i=t,u())},
           f=touchstart -> l=clientY,
           h=touchend   -> l-a>c && t-i>=s && (r+=1,i=t,u())
     Three things this fixes over the previous version:
       1. touchstart/touchend were MISSING, so on a phone - where there is no
          wheel event - the scroll variant could never fire at all.
       2. the key list was short two entries ("Spacebar" is the legacy name
          some browsers still send, "End" was absent).
       3. the 100 ms throttle and its clock were applied only to wheel events;
          keys incremented the counter unthrottled and never advanced the
          clock, so three fast taps fired instantly and the three input types
          did not share a cadence. `last` is now one clock for all three. */
  function armScroll() {
    var bursts = 0;
    var last = 0;
    var GAP = 100;     // Halara's s
    var SWIPE = 40;    // Halara's c - minimum upward swipe in px
    var touchY = null; // Halara's l

    function hit(why) {
      bursts += 1;
      if (bursts >= 3) { cleanup(); fire(why); }
    }
    function onWheelEvt(e) {
      var t = Date.now();
      if (e.deltaY > 0 && t - last >= GAP) { last = t; hit('scroll-intent'); }
    }
    function onKey(e) {
      var t = Date.now();
      if (['PageDown', 'ArrowDown', ' ', 'Spacebar', 'End'].indexOf(e.key) !== -1 && t - last >= GAP) {
        last = t;
        hit('key-intent');
      }
    }
    function onTouchStart(e) {
      if (e.touches && e.touches.length > 0) touchY = e.touches[0].clientY;
    }
    function onTouchEnd(e) {
      var t = Date.now();
      if (touchY !== null) {
        var endY = (e.changedTouches && e.changedTouches[0] && e.changedTouches[0].clientY);
        if (endY === undefined || endY === null) endY = touchY;
        // finger moves UP the screen when the page scrolls down
        if (touchY - endY > SWIPE && t - last >= GAP) { last = t; hit('swipe-intent'); }
      }
      touchY = null;
    }
    function cleanup() {
      window.removeEventListener('wheel', onWheelEvt);
      window.removeEventListener('keydown', onKey);
      window.removeEventListener('touchstart', onTouchStart);
      window.removeEventListener('touchend', onTouchEnd);
    }
    window.addEventListener('wheel', onWheelEvt, { passive: true });
    window.addEventListener('keydown', onKey);
    window.addEventListener('touchstart', onTouchStart, { passive: true });
    window.addEventListener('touchend', onTouchEnd, { passive: true });
  }

  /* NOTE: exit-intent is NOT a Halara behaviour - no mouseout/clientY handler
     exists anywhere in their bundles. It is ours, and it now ships DISABLED
     so the default configuration fires exactly where Halara fires. Turn it on
     deliberately if you want to test it as an addition. */
  function armExit() {
    // desktop only: there is no cursor to leave the viewport on touch
    if (window.matchMedia && window.matchMedia('(hover: none)').matches) return;
    function leave(e) {
      if (e.clientY > 0) return;
      document.removeEventListener('mouseout', leave);
      fire('exit-intent');
    }
    document.addEventListener('mouseout', leave);
  }

  // ================================================================== BOOT
  /* Inline forms bind first, and unconditionally. They are not popups:
     a visitor on an excluded path, on a bot UA, or inside the theme
     editor should still be able to use the footer form. They are
     queried from the document because a section renders them outside
     #clc-capture. */
  Array.prototype.slice.call(document.querySelectorAll('[data-clc-inline-form]')).forEach(bindInline);

  var why = suppressed();
  if (why) {
    log('suppressed:', why);
    if (teaserEmail) teaserEmail.hidden = true;
    if (teaserSms) teaserSms.hidden = true;
    return;
  }

  if (!Store.get(K.firstSeen)) Store.stamp(K.firstSeen);
  Store.bump(K.pv);   // Halara's get_smsSubscription_pv equivalent

  // restore a prize won earlier in the session so the teaser shows the code
  try {
    var saved = JSON.parse(Store.get(K.prize) || 'null');
    /* An expired claim window means the won panel should not come back. */
    var dl = Number(Store.get(K.deadline) || 0);
    if (saved && dl && Date.now() >= dl) { onPrizeExpired(); saved = null; }
    if (saved && (saved.code || saved.variantId)) {
      var cv2 = $('[data-clc-prize-code]');
      var pv2 = $('[data-clc-prize-label]');
      if (cv2) cv2.textContent = saved.code;
      if (pv2) pv2.textContent = saved.label;
      var sf = $('[data-clc-step="form"]');
      var sw = $('[data-clc-step="won"]');
      if (sf && sw) { sf.hidden = true; sw.hidden = false; }
      startCountdown(false, saved);   // restore the stored deadline, never restart it
      syncBagButtons();
      reconcileBag();
    }
  } catch (e) { /* no-op */ }

  refreshTeasers();

  /* Halara's trigger hook short-circuits for anyone who has seen the wheel
     before: `if (localStorage.getItem("newLuckyWheel_isFirstPop")) { show(); return }`
     - the A/B delay is a first-impression device only. A returning visitor
     who is still eligible gets it straight away. */
  var mode = CFG.triggers.mode || 'timer';
  if (Store.get(K.firstPop)) {
    fire('returning-visitor');
  } else {
    if (mode === 'timer' || mode === 'both') armTimer();
    if (mode === 'scroll' || mode === 'both') armScroll();
    if (CFG.triggers.exitIntent) armExit();
  }

  // expose a tiny handle so QA can drive it without touching internals
  window.CelesteCapture = {
    openEmail: function () { open(wheelModal); },
    openSms: function () { open(smsModal); },
    close: function () { if (openModal) close(openModal); },
    reset: function () {
      Object.keys(K).forEach(function (k) { Store.del(K[k]); });
      // the channel pin lives in sessionStorage; leaving it made "Reset"
      // look broken for anyone who had arrived via a ?utm_source=klaviyo link
      try { window.sessionStorage.removeItem(CHANNEL_KEY); } catch (e) { /* no-op */ }
      log('state cleared - reload to see a first-visit run');
    },
    state: function () {
      var o = {};
      Object.keys(K).forEach(function (k) { o[K[k]] = Store.get(K[k]); });
      return o;
    },
    config: CFG
  };

  log('ready', { mode: mode, dryRun: CFG.dryRun, pv: Store.get(K.pv) });
})();
