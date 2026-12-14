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

var REPO = 'codecrafter-expo/virtulift-workspace';
var WORKFLOW = 'instagram-publisher.yml';
var REF = 'main';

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

function token_() {
  var t = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!t) {
    throw new Error(
      'No GITHUB_TOKEN in Script Properties. Project Settings -> Script ' +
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

function api_(path, method, payload) {
  var opts = {
    method: method || 'get',
    headers: {
      Authorization: 'Bearer ' + token_(),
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

function checkPublisher_() {
  var data = api_('repos/' + REPO + '/actions/workflows/' + WORKFLOW +
                  '/runs?per_page=20');
  var runs = data.workflow_runs || [];

  var live = runs.filter(function (r) {
    return ['in_progress', 'queued', 'requested', 'waiting']
      .indexOf(r.status) !== -1;
  });
  if (live.length) {
    // Dispatching alongside a live run risks publishing the same reel twice.
    Logger.log('healthy - run %s is %s, standing down',
               String(live[0].id), live[0].status);
    return;
  }

  var done = runs.filter(function (r) { return r.status === 'completed'; });
  if (done.length) {
    done.sort(function (a, b) {
      return new Date(b.updated_at) - new Date(a.updated_at);
    });
    var newest = done[0];
    var ageMin = (Date.now() - new Date(newest.updated_at)) / 60000;
    var fromCron = runs.filter(function (r) {
      return r.event === 'schedule';
    }).length;
    if (ageMin <= STALE_MINUTES) {
      Logger.log('healthy - run %s finished %s min ago (%s); %s/%s recent ' +
                 'runs came from cron',
                 String(newest.id), String(Math.round(ageMin)),
                 newest.conclusion, String(fromCron), String(runs.length));
      return;
    }
    Logger.log('STALE - run %s finished %s min ago, over the %s min threshold',
               String(newest.id), String(Math.round(ageMin)),
               String(STALE_MINUTES));
    if (ageMin > HARD_STALE_MINUTES) {
      // Dispatches are being accepted but runs are not appearing, or runs are
      // appearing and dying. Either way this is past what lateness explains.
      alert_('hard-stale',
        'Celeste publisher: nothing has run for ' + Math.round(ageMin) + ' min',
        'The newest finished run (' + String(newest.id) + ') ended ' +
        Math.round(ageMin) + ' minutes ago, past the ' + HARD_STALE_MINUTES +
        '-minute alarm.\n\nThis trigger is still firing, so the problem is ' +
        'downstream: dispatches refused, runs failing, or the queue empty.\n\n' +
        'Check https://github.com/codecrafter-expo/virtulift-workspace/actions');
    }
  } else {
    Logger.log('no completed run on record - dispatching');
  }

  api_('repos/' + REPO + '/actions/workflows/' + WORKFLOW + '/dispatches',
       'post', { ref: REF });
  Logger.log('dispatched the publisher');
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

/** Run once by hand to install the trigger. Safe to re-run. */
function installTrigger() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'checkPublisher') {
      ScriptApp.deleteTrigger(t);
    }
  });
  ScriptApp.newTrigger('checkPublisher').timeBased()
           .everyMinutes(TRIGGER_MINUTES).create();
  Logger.log('installed: checkPublisher every %s minutes',
             String(TRIGGER_MINUTES));
  Logger.log('Triggers now on this project: %s',
             String(ScriptApp.getProjectTriggers().length));
  Logger.log('This file is not the source of truth -- the deployed trigger ' +
             'is. Confirm against the real run history before believing it.');
}

/** Run once by hand to prove the token works without dispatching anything. */
function testConnection() {
  var data = api_('repos/' + REPO + '/actions/workflows/' + WORKFLOW +
                  '/runs?per_page=5');
  var runs = data.workflow_runs || [];
  Logger.log('token works. %s recent runs; newest: %s %s/%s at %s',
             String(runs.length),
             runs.length ? runs[0].event : '-',
             runs.length ? runs[0].status : '-',
             runs.length ? runs[0].conclusion : '-',
             runs.length ? runs[0].updated_at : '-');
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
  api_('repos/' + REPO + '/actions/workflows/' + WORKFLOW + '/runs?per_page=1');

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
