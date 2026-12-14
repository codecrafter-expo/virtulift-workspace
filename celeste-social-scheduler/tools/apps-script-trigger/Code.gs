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
// 45 minutes: the cron is half-hourly, so 45 tolerates one slow or skipped
// cycle without stacking dispatches, and matches the laptop watchdog so the
// two never disagree about what "stale" means.
var STALE_MINUTES = 45;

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
  } else {
    Logger.log('no completed run on record - dispatching');
  }

  api_('repos/' + REPO + '/actions/workflows/' + WORKFLOW + '/dispatches',
       'post', { ref: REF });
  Logger.log('dispatched the publisher');
}

/** Run once by hand to install the half-hourly trigger. Safe to re-run. */
function installTrigger() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'checkPublisher') {
      ScriptApp.deleteTrigger(t);
    }
  });
  ScriptApp.newTrigger('checkPublisher').timeBased().everyMinutes(30).create();
  Logger.log('installed: checkPublisher every 30 minutes');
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
