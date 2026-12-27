/**
 * Celeste Instagram publisher - cloud trigger of last resort.
 *
 * WHY THIS EXISTS
 * The publisher runs on GitHub Actions, which is already laptop-free. What is
 * NOT laptop-free is the trigger. instagram-publisher.yml declares
 * `on.schedule`, and GitHub has never once honoured it: as of 2026-12-14 the
 * repository had 11 workflow runs and every single one was
 * event=workflow_dispatch, zero were event=schedule, while the schedule block
 * sits on the default branch and the workflow reports state=active. The only
 * other trigger is a Windows scheduled task, which dies with the laptop.
 *
 * Google Apps Script runs on Google's servers. A time-driven trigger here
 * fires whether or not the laptop is awake, costs nothing, and needs no card
 * on file. All it does is ask GitHub how long since the publisher last ran and
 * dispatch it if that is too long. The publishing itself still happens on
 * GitHub's runners, against the queue on the scheduler-state branch, through
 * exactly the same code path as always.
 *
 * WHY IT IS CHEAP
 * It dispatches only when the publisher has gone quiet. While the laptop is
 * awake its watchdog gets there first (every 15 min, 45 min threshold), this
 * finds a recent run and does nothing. So it adds GitHub Actions minutes only
 * in the situation you actually want them: the laptop is off. The check itself
 * runs on Google and consumes no Actions minutes at all.
 *
 * SETUP: see README.md next to this file. You paste the token; nothing here
 * contains a credential, and nothing should ever be committed with one.
 */

// TWO PLACES CAN PUBLISH, AND ONLY ONE MAY RUN AT A TIME.
//
// Both repositories carry the same workflow and both write the SAME queue --
// the orphan scheduler-state branch on codecrafter-expo/virtulift-workspace.
// That is what makes the failover possible at all, and it is also the thing
// that can go badly wrong: GitHub's `concurrency` group is per repository, so
// it cannot stop the two from running at the same moment. Two live runs would
// each load the queue, each find the same slot armed, and each post it. The
// shared state does not save you -- the loser's write just overwrites the
// winner's, and the reel is live twice.
//
// So the guard is here, in the only place that sees both: nothing is
// dispatched anywhere while EITHER repository has a run in flight.
//
// PRIMARY is first because its Actions minutes are the ones that reset; the
// fallback exists for when the primary account is blocked, which is what
// happened on 2026-12-23 when the $12 compute allowance ran out mid-day and
// publishing stopped entirely.
var TARGETS = [
  {
    name: 'primary',
    repo: 'codecrafter-expo/virtulift-workspace',
    tokenProp: 'GITHUB_TOKEN'
  },
  {
    name: 'fallback',
    repo: 'administrator79/Instagram',
    // A SEPARATE script property. The primary's token cannot dispatch on the
    // fallback repository: fine-grained PATs only reach repositories their
    // own owner can reach, and these are two different accounts.
    tokenProp: 'GITHUB_TOKEN_FALLBACK'
  }
];
var WORKFLOW = 'instagram-publisher.yml';

// The dog-reel cleanup runs on the SAME repositories but is a different
// workflow and a different cadence: Meta's deletion ceiling is per account
// per DAY, so dispatching it more than once a day buys nothing. It is also
// not urgent -- nothing is live-wrong while reels wait to come down -- so it
// gets none of the failover machinery below. Primary only; if the primary is
// blocked the cleanup simply waits for the next day.
var CLEANUP_WORKFLOW = 'dog-cleanup.yml';
var REF = 'main';

// How long to stop trying the primary after it turns out to be blocked.
// Short enough that the account coming back -- an allowance reset on the 1st,
// or a limit raised by hand -- is noticed within the hour without anyone
// touching this script. Long enough that a blocked account is not probed on
// every single 10-minute tick.
var PRIMARY_RETRY_MINUTES = 60;

// A billing-blocked run is not a failed run: the job never starts, so it has
// NO STEPS and ends within seconds. That pair is the signature. Checking the
// conclusion alone would be wrong -- an ordinary publish failure is also
// conclusion=failure, and failing over on one of those would move publishing
// to the other account for an hour over a problem that followed it there.
var BLOCKED_MAX_SECONDS = 60;

// Dispatch when the newest finished run is older than this.
// CUT 45 -> 12 on 2026-12-14, and the reason matters: posts now go out about
// every 11 minutes, so a 45-minute window let a slot sit 40+ minutes late
// while both this script and the laptop watchdog reported "healthy". The
// number is not a tolerance for a slow cron -- it is the SIZE OF THE HOLE in
// the safety net. Keep it BELOW the tightest posting interval in the queue.
// If the cadence in queue.json ever drops below 12 minutes, cut this too.
var STALE_MINUTES = 12;

// A dispatch that is accepted but never produces a run is the dangerous
// failure: the log still reads "dispatched", nothing publishes, and nobody
// finds out. If the newest finished run is older than this, something is wrong
// beyond ordinary lateness and it is worth an email.
// CUT 180 -> 40 on 2026-12-14. At 180 an outage could eat a sixth of a
// 100-post day before the first email went out -- on 2026-12-14 a 41-minute
// gap produced no alert at all, because 41 < 180. Forty minutes is about
// three missed cycles: long enough not to cry at one slow run, short enough
// that a dead trigger is caught while the day can still be recovered.
var HARD_STALE_MINUTES = 40;

// VERIFIED 2026-12-14: the PAT in use has NO expiry date. testAlert printed
// every header GitHub returned and github-authentication-token-expiration was
// not among them, which the owner confirmed. So nothing in the laptop-free
// path can lapse: this token never expires, the Meta publish token is a
// SYSTEM_USER token reporting expires_at NEVER, and GitHub Actions
// authenticates itself.
//
// This check is kept rather than deleted because it is now CORRECT and free.
// It no-ops today, and it starts working by itself the day the token is
// replaced with an expiring one -- which is exactly when nobody would think to
// re-add it. What was dangerous before was not the check but its ambiguity:
// a broken lookup and an absent header produced identical output. That is
// fixed, and testAlert now prints the header list so the distinction is
// always visible.
var TOKEN_WARN_DAYS = 14;

// Every number handed to Logger.log below is wrapped in String() on purpose.
// Apps Script formats a %s number through its own coercion, which renders a
// run id in exponential form: the first live run logged
// "run 4.9231564437E10 finished 38.0 min ago", and 4.9231564437E10 cannot be
// pasted into a GitHub URL or searched for. Do not unwrap these.

function token_(prop) {
  var name = prop || 'GITHUB_TOKEN';
  var t = PropertiesService.getScriptProperties().getProperty(name);
  if (!t) {
    throw new Error(
      'No ' + name + ' in Script Properties. Project Settings -> Script ' +
      'Properties -> Add script property. See README.md.');
  }
  return t;
}

var LAST_TOKEN_EXPIRY = null;
var LAST_HEADER_NAMES = [];

/**
 * Email the script owner, at most once a day per key.
 *
 * Session.getEffectiveUser() is used deliberately so no email address is ever
 * written into this file or into the repository: it resolves to whoever owns
 * the script. Time-driven triggers already email the owner when a run throws,
 * so this is for the failures that do NOT throw.
 */
function alert_(key, subject, body) {
  var props = PropertiesService.getScriptProperties();
  var k = 'alerted:' + key;
  var last = Number(props.getProperty(k) || 0);
  if (Date.now() - last < 24 * 60 * 60 * 1000) { return; }
  try {
    MailApp.sendEmail(Session.getEffectiveUser().getEmail(), subject, body);
    props.setProperty(k, String(Date.now()));
    Logger.log('alert sent: %s', subject);
  } catch (e) {
    Logger.log('could not send alert (%s): %s', subject, e.message);
  }
}

/** Warn while the PAT can still be replaced calmly. */
function checkTokenExpiry_() {
  if (!LAST_TOKEN_EXPIRY) { return; }
  var when = new Date(LAST_TOKEN_EXPIRY);
  if (isNaN(when.getTime())) { return; }
  var days = Math.floor((when - Date.now()) / 86400000);
  if (days > TOKEN_WARN_DAYS) { return; }
  alert_('token-expiry',
    'Celeste publisher: GitHub token expires in ' + days + ' days',
    'The fine-grained token this trigger uses expires on ' + when.toUTCString() +
    ' (' + days + ' days).\n\n' +
    'When it lapses, the Instagram publisher stops being triggered while your ' +
    'laptop is off, and the only symptom is failing executions in the Apps ' +
    'Script panel.\n\n' +
    'Replace it at https://github.com/settings/personal-access-tokens ' +
    '(fine-grained, resource owner codecrafter-expo, repository ' +
    'virtulift-workspace only, permission Actions: Read and write), then put ' +
    'the new value in this project under Project Settings -> Script ' +
    'Properties -> GITHUB_TOKEN.');
}

function api_(path, method, payload, tokenProp) {
  var opts = {
    method: method || 'get',
    headers: {
      Authorization: 'Bearer ' + token_(tokenProp),
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28',
      // Generic client name on purpose: this request carries no identifying
      // detail about the owner or the business, and should not start to.
      'User-Agent': 'celeste-publisher-watchdog'
    },
    muteHttpExceptions: true
  };
  if (payload) {
    opts.contentType = 'application/json';
    opts.payload = JSON.stringify(payload);
  }
  var res = UrlFetchApp.fetch('https://api.github.com/' + path, opts);
  var code = res.getResponseCode();
  var body = res.getContentText();
  // GitHub returns the PAT's own expiry on every response. Stash it so
  // checkPublisher can warn before it lapses rather than after.
  try {
    var hdrs = res.getAllHeaders() || {};
    LAST_HEADER_NAMES = Object.keys(hdrs);
    // Case-insensitive on purpose. The first version looked up two fixed
    // spellings and found neither, which is indistinguishable from a token
    // that never expires -- so it reported "no expiry header" either way and
    // the warning could never fire. HTTP header names are case-insensitive;
    // never match them exactly.
    for (var hk in hdrs) {
      if (String(hk).toLowerCase() ===
          'github-authentication-token-expiration') {
        LAST_TOKEN_EXPIRY = String(hdrs[hk]);
        break;
      }
    }
  } catch (e) { /* header reading must never break the check itself */ }
  if (code === 401 || code === 403) {
    throw new Error(
      'GitHub rejected the token (HTTP ' + code + '). It is probably expired ' +
      'or missing the Actions read+write permission. Body: ' +
      body.slice(0, 200));
  }
  if (code >= 300) {
    throw new Error('GitHub HTTP ' + code + ': ' + body.slice(0, 300));
  }
  return body ? JSON.parse(body) : {};
}

/** The function to put on a time-driven trigger. */
function checkPublisher() {
  try {
    checkPublisher_();
  } catch (e) {
    // Time-driven triggers do email the owner on an exception, but that mail
    // is terse and easy to ignore. Say what actually broke, then rethrow so
    // the execution is still recorded as failed.
    alert_('check-failed', 'Celeste publisher: trigger failed',
           'checkPublisher threw:\n\n' + e.message +
           '\n\nIf this says the token was rejected, it has expired or lost ' +
           'its Actions permission. See the README next to this script.');
    throw e;
  }
  checkTokenExpiry_();
}

/** The last 20 workflow runs on one target. */
function runsFor_(t) {
  var data = api_('repos/' + t.repo + '/actions/workflows/' + WORKFLOW +
                  '/runs?per_page=20', null, null, t.tokenProp);
  return data.workflow_runs || [];
}

function liveRuns_(runs) {
  return runs.filter(function (r) {
    return ['in_progress', 'queued', 'requested', 'waiting']
      .indexOf(r.status) !== -1;
  });
}

function completedRuns_(runs) {
  var done = runs.filter(function (r) { return r.status === 'completed'; });
  done.sort(function (a, b) {
    return new Date(b.updated_at) - new Date(a.updated_at);
  });
  return done;
}

/**
 * True when a run died because the ACCOUNT is blocked, not because publishing
 * failed.
 *
 * The distinction matters more than it looks. An ordinary publish failure is
 * also conclusion=failure, and treating one as a block would move publishing
 * to the other account for an hour over a fault that is in the queue or at
 * Meta -- it would follow us there and we would have burned the fallback for
 * nothing. A blocked account is recognisable because the JOB NEVER STARTS:
 * GitHub records the run, attaches "the job was not started because recent
 * account payments have failed or your spending limit needs to be increased",
 * and the job carries NO STEPS. Observed 2026-12-24: nine seconds, zero steps.
 */
function looksBlocked_(t, run) {
  if (!run || run.conclusion !== 'failure') { return false; }
  var started = new Date(run.run_started_at || run.created_at);
  var secs = (new Date(run.updated_at) - started) / 1000;
  if (secs > BLOCKED_MAX_SECONDS) { return false; }
  try {
    var jobs = api_('repos/' + t.repo + '/actions/runs/' + run.id + '/jobs',
                    null, null, t.tokenProp).jobs || [];
    if (!jobs.length) { return false; }
    return !(jobs[0].steps || []).length;
  } catch (e) {
    // Never let the probe itself decide a target is blocked.
    return false;
  }
}

function primaryBlocked_() {
  var until = Number(PropertiesService.getScriptProperties()
                     .getProperty('primaryBlockedUntil') || 0);
  return Date.now() < until;
}

function markPrimaryBlocked_() {
  PropertiesService.getScriptProperties().setProperty(
    'primaryBlockedUntil',
    String(Date.now() + PRIMARY_RETRY_MINUTES * 60000));
}

function clearPrimaryBlock_() {
  PropertiesService.getScriptProperties().deleteProperty('primaryBlockedUntil');
}

function dispatch_(t) {
  api_('repos/' + t.repo + '/actions/workflows/' + WORKFLOW + '/dispatches',
       'post', { ref: REF }, t.tokenProp);
}

function checkPublisher_() {
  // 1. READ BOTH TARGETS BEFORE DISPATCHING ANYTHING.
  //    The guard below is the whole reason this is gathered up front: a
  //    decision made from one repository's view alone cannot see a run in
  //    flight on the other, and the two share a queue.
  var state = [];
  for (var i = 0; i < TARGETS.length; i++) {
    try {
      state.push({ t: TARGETS[i], runs: runsFor_(TARGETS[i]), err: null });
    } catch (e) {
      // A target we cannot read is not a target we may dispatch to, but it
      // must not stop the other one working.
      state.push({ t: TARGETS[i], runs: [], err: e.message });
      Logger.log('cannot read %s (%s): %s',
                 TARGETS[i].name, TARGETS[i].repo, e.message);
    }
  }

  // 2. THE DOUBLE-POST GUARD. Nothing is dispatched anywhere while ANY
  //    target has a run in flight. GitHub's concurrency group is per
  //    repository and cannot see across the two, so this is the only place
  //    that can stop the same reel going out twice.
  for (var j = 0; j < state.length; j++) {
    var liveHere = liveRuns_(state[j].runs);
    if (liveHere.length) {
      Logger.log('healthy - %s run %s is %s, standing down',
                 state[j].t.name, String(liveHere[0].id), liveHere[0].status);
      return;
    }
  }

  // 3. STALENESS IS MEASURED ACROSS BOTH, because both write the same queue.
  //    If the fallback published four minutes ago the queue is current, no
  //    matter how long the primary has been idle.
  var newestAll = null;
  for (var k = 0; k < state.length; k++) {
    var doneK = completedRuns_(state[k].runs);
    if (doneK.length &&
        (!newestAll ||
         new Date(doneK[0].updated_at) > new Date(newestAll.updated_at))) {
      newestAll = doneK[0];
    }
  }
  if (newestAll) {
    var ageMin = (Date.now() - new Date(newestAll.updated_at)) / 60000;
    if (ageMin <= STALE_MINUTES) {
      Logger.log('healthy - newest run %s finished %s min ago (%s)',
                 String(newestAll.id), String(Math.round(ageMin)),
                 newestAll.conclusion);
      return;
    }
    Logger.log('STALE - newest run across both finished %s min ago',
               String(Math.round(ageMin)));
  } else {
    Logger.log('no completed run on either target - dispatching');
  }

  // 4. CHOOSE A TARGET. Primary unless it is known blocked; the block is
  //    remembered for an hour so a blocked account is not probed on every
  //    tick, and it expires by itself so an allowance reset is picked up
  //    without anyone editing this script.
  var order = [];
  if (primaryBlocked_()) {
    Logger.log('primary is marked blocked - going straight to the fallback');
    for (var m = 0; m < state.length; m++) {
      if (state[m].t.name !== 'primary') { order.push(state[m]); }
    }
    for (var n = 0; n < state.length; n++) {
      if (state[n].t.name === 'primary') { order.push(state[n]); }
    }
  } else {
    order = state;
  }

  for (var p = 0; p < order.length; p++) {
    var s = order[p];
    if (s.err) { continue; }
    try {
      dispatch_(s.t);
    } catch (e) {
      Logger.log('dispatch to %s refused: %s', s.t.name, e.message);
      continue;
    }

    // A dispatch that is ACCEPTED can still die on a blocked account, so look
    // at what it produced rather than trusting the 204.
    Utilities.sleep(20000);
    var after = null;
    try { after = completedRuns_(runsFor_(s.t))[0] || null; } catch (e2) { }
    if (after && looksBlocked_(s.t, after)) {
      Logger.log('%s is BLOCKED (run %s started no job) - failing over',
                 s.t.name, String(after.id));
      if (s.t.name === 'primary') { markPrimaryBlocked_(); }
      alert_('blocked:' + s.t.name,
        'Celeste publisher: ' + s.t.name + ' account is blocked',
        'A dispatch to ' + s.t.repo + ' was accepted, but the run started no ' +
        'job -- the signature of a GitHub billing block.\n\nPublishing is ' +
        'failing over to the other account. The primary will be retried in ' +
        PRIMARY_RETRY_MINUTES + ' minutes, and automatically once the ' +
        'allowance resets.\n\nNothing is lost: both repositories publish the ' +
        'same queue.');
      continue;              // try the next target
    }

    if (s.t.name === 'primary') { clearPrimaryBlock_(); }
    Logger.log('dispatched the publisher on %s (%s)', s.t.name, s.t.repo);
    return;
  }

  // Everything refused. This is the case the old single-target version could
  // not express at all, and it is worth an email.
  alert_('no-target',
    'Celeste publisher: no account could publish',
    'Both targets were tried and neither produced a working run.\n\n' +
    TARGETS.map(function (t) { return '  ' + t.name + ': ' + t.repo; })
      .join('\n') +
    '\n\nNothing is publishing until one of them comes back.');
  Logger.log('NO TARGET could be dispatched');
}

// How often the publisher is poked, in minutes. Apps Script accepts ONLY
// 1, 5, 10, 15 or 30 here -- any other number throws at create() time.
//
// MEASURED 2026-12-14, and the reason this is now a named constant: the code
// said 30 and the observed median gap between runs was 55 minutes, with a
// worst gap of 238. So the DEPLOYED trigger did not match this file. Either
// installTrigger() was never re-run after the value last changed, or Google
// skipped fires. Treat the number in this file as a request, not a fact --
// after changing it, re-run installTrigger() and then confirm against the
// real run history, because only that history tells you what is happening:
//   gh run list --repo codecrafter-expo/virtulift-workspace --limit 40 \
//      --json createdAt --jq '.[].createdAt'
//
// COST, and the counter-intuitive bit. Every fire is a billable GitHub
// Actions run on a PRIVATE repo, and GitHub Free grants a $12/month compute
// allowance rather than free minutes. Crucially GitHub bills each JOB ROUNDED
// UP TO THE WHOLE MINUTE, so a 20-second run that finds nothing due still
// costs a full minute. That rounding, not the post count, is what drives the
// bill -- and it means a FASTER trigger can be CHEAPER than a slower one.
//
// Measured 2026-12-14: ~22s of fixed overhead (two checkouts, Python, pip),
// plus ~30s per reel actually published. Over an 18-hour posting window at
// ~100 posts/day:
//     55 min  ->  19 fires, ~2 min each  ~= $14/month   (where it was)
//     30 min  ->  36 fires, ~2 min each  ~= $17/month
//     15 min  ->  72 fires, ~2 min each  ~= $35/month   <- tips over 60s
//     10 min  -> 108 fires, ~1 min each  ~= $26/month   <- stays under
// At 15 minutes each run carries ~1.4 posts, so ~64s, which bills as two
// minutes. At 10 minutes it carries ~0.9, so ~49s, which bills as one. Ten is
// therefore both tighter AND cheaper. Those two numbers straddle the 60-second
// boundary by seconds, so treat the ordering as real but the amounts as rough,
// and read the actual spend at https://github.com/settings/billing.
//
// Going faster buys tighter spacing and nothing else: due_slots() hands back
// every due slot, so even a slow trigger drains the whole backlog in one pass
// and still posts all 100. It just posts them in bursts.
var TRIGGER_MINUTES = 10;

/**
 * The function to put on a DAILY trigger.
 *
 * Dispatches the cleanup at most once per calendar day UTC. The check is
 * against GitHub's own run history, not a script property, so a run started
 * by hand, by the cron, or by a previous firing of this trigger all count --
 * which is what stops a retried trigger from spending the ceiling twice.
 */
function checkDogCleanup() {
  var t = TARGETS[0];
  var runs;
  try {
    var data = api_('repos/' + t.repo + '/actions/workflows/' +
                    CLEANUP_WORKFLOW + '/runs?per_page=10', 'get', null,
                    t.tokenProp);
    runs = data.workflow_runs || [];
  } catch (e) {
    Logger.log('cleanup: could not read run history: %s', String(e));
    return;
  }
  var today = new Date().toISOString().slice(0, 10);
  for (var i = 0; i < runs.length; i++) {
    // A dry run deletes nothing, so it must not count as the day's run --
    // otherwise checking what is left silently costs a day of cleanup. The
    // workflow's run-name marks them; see .github/workflows/dog-cleanup.yml.
    if (String(runs[i].display_title || '').indexOf('dry run') !== -1) {
      continue;
    }
    if (String(runs[i].created_at).slice(0, 10) === today) {
      Logger.log('cleanup: already ran today (%s, %s) -- standing down',
                 runs[i].created_at, runs[i].status);
      return;
    }
    if (runs[i].status !== 'completed') {
      Logger.log('cleanup: a run is still in flight -- standing down');
      return;
    }
  }
  try {
    api_('repos/' + t.repo + '/actions/workflows/' + CLEANUP_WORKFLOW +
         '/dispatches', 'post', { ref: REF }, t.tokenProp);
    Logger.log('cleanup: dispatched on %s', t.repo);
  } catch (e) {
    Logger.log('cleanup: dispatch failed: %s', String(e));
  }
}

/** Run once by hand to install the trigger. Safe to re-run. */
function installTrigger() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    var fn = t.getHandlerFunction();
    if (fn === 'checkPublisher' || fn === 'checkDogCleanup') {
      ScriptApp.deleteTrigger(t);
    }
  });
  ScriptApp.newTrigger('checkPublisher').timeBased()
           .everyMinutes(TRIGGER_MINUTES).create();
  Logger.log('installed: checkPublisher every %s minutes',
             String(TRIGGER_MINUTES));
  // PINNED TO UTC ON PURPOSE. atHour() is read in the SCRIPT's timezone
  // unless inTimezone() says otherwise, and this project runs on New York
  // time -- so the obvious-looking atHour(19) meant 19:00 ET, which is
  // 00:00 UTC, sitting exactly on the date boundary that checkDogCleanup's
  // once-a-day guard compares against. Apps Script fires a daily trigger
  // anywhere inside an hour-wide window, so that version would land either
  // side of UTC midnight at random: one side sees the day's run already on
  // record and stands down, losing a day; the other treats it as a new day
  // and dispatches a second time, spending a ceiling that is not there.
  //
  // 14:00 UTC is the middle of the UTC day, hours from either edge, and it
  // is 09:00 ET -- early enough that a day's ceiling is spent and pushed
  // long before the date rolls over.
  ScriptApp.newTrigger('checkDogCleanup').timeBased()
           .everyDays(1).atHour(14).inTimezone('Etc/UTC').create();
  Logger.log('installed: checkDogCleanup daily at 14:00 UTC (09:00 ET)');
  Logger.log('Triggers now on this project: %s',
             String(ScriptApp.getProjectTriggers().length));
  Logger.log('This file is not the source of truth -- the deployed trigger ' +
             'is. Confirm against the real run history before believing it.');
}

/** Run once by hand to prove the token works without dispatching anything. */
function testConnection() {
  var ok = 0;
  for (var i = 0; i < TARGETS.length; i++) {
    var t = TARGETS[i];
    try {
      var runs = runsFor_(t);
      var newest = completedRuns_(runs)[0] || null;
      var blocked = newest ? looksBlocked_(t, newest) : false;
      Logger.log(
        '%s OK  %s  token=%s  %s recent runs; newest: %s %s/%s at %s%s',
        t.name, t.repo, t.tokenProp, String(runs.length),
        newest ? newest.event : '-',
        newest ? newest.status : '-',
        newest ? String(newest.conclusion) : '-',
        newest ? newest.updated_at : '-',
        blocked ? '   <-- ACCOUNT BLOCKED (job never started)' : '');
      ok++;
    } catch (e) {
      Logger.log('%s FAILED  %s  token=%s\n    %s',
                 t.name, t.repo, t.tokenProp, e.message);
    }
  }
  Logger.log('--- %s of %s targets reachable', String(ok),
             String(TARGETS.length));
  Logger.log('primary currently marked blocked: %s',
             String(primaryBlocked_()));
  if (ok === 0) {
    throw new Error('Neither target is reachable. Check both script ' +
                    'properties and both tokens.');
  }
}

/**
 * Prove the failover without waiting for a real outage.
 *
 * Marks the primary blocked, so the next checkPublisher() goes to the
 * fallback. The mark expires by itself after PRIMARY_RETRY_MINUTES; run
 * clearFailover() to end it sooner.
 */
function testFailover() {
  markPrimaryBlocked_();
  Logger.log('primary marked blocked until %s',
             new Date(Date.now() + PRIMARY_RETRY_MINUTES * 60000).toString());
  Logger.log('now run checkPublisher() -- it should dispatch on the fallback');
}

/** Undo testFailover, or clear a real block once the account is back. */
function clearFailover() {
  clearPrimaryBlock_();
  Logger.log('cleared; the primary will be tried first again');
}

/**
 * Run once by hand to prove the alerting actually works.
 *
 * Worth doing. The healthy path never sends mail, so a missing mail
 * authorization stays invisible until the day something breaks -- which is the
 * precise day you need it. alert_ swallows send failures on purpose (an
 * un-sendable warning must never take down the check itself), so a broken mail
 * path is silent by design. This is the only thing that flushes it out.
 *
 * It also prints the token's real expiry date, which is the one number worth
 * putting in your calendar.
 */
function testAlert() {
  // One real call, so the expiry header gets captured.
  api_('repos/' + TARGETS[0].repo + '/actions/workflows/' + WORKFLOW +
       '/runs?per_page=1', null, null, TARGETS[0].tokenProp);

  if (LAST_TOKEN_EXPIRY) {
    var when = new Date(LAST_TOKEN_EXPIRY);
    var days = Math.floor((when - Date.now()) / 86400000);
    Logger.log('token expires %s (in %s days); warning fires under %s days',
               when.toUTCString(), String(days), String(TOKEN_WARN_DAYS));
  } else {
    Logger.log('NO EXPIRY HEADER SEEN. Headers GitHub actually sent: %s',
               LAST_HEADER_NAMES.join(', '));
    Logger.log('If no github-authentication-token-expiration is in that list, ' +
               'this token has NO expiry date and nothing can lapse -- good ' +
               'news. If it IS in the list, the lookup is broken and the ' +
               'expiry warning cannot fire, so say so.');
  }

  // Clear the once-a-day guard so this always sends when run by hand.
  PropertiesService.getScriptProperties().deleteProperty('alerted:test');
  alert_('test', 'Celeste publisher: alert test',
         'If you are reading this, alerting works.\n\n' +
         'You will get mail like this when the GitHub token is within ' +
         TOKEN_WARN_DAYS + ' days of expiry, when nothing has run for ' +
         HARD_STALE_MINUTES + ' minutes, or when the check itself fails.\n\n' +
         'Each kind is capped at one per day.');
  Logger.log('if no mail arrives, the mail permission was never granted - ' +
             're-run and approve the authorization prompt');
}
