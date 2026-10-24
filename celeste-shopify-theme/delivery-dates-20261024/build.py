from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
source = ROOT / 'before/sections/clx-square-pdp.liquid'
text = source.read_text(encoding='utf-8')
start = text.index('  function addBusinessDays(from, n) {', text.index('<script data-clx-ship-js>'))
end = text.index('\n\n  function init(root)', start)
replacement = '''  // Match checkout's Shopify store clock, independent of the buyer's timezone.
  var STORE_TIME_ZONE = 'America/New_York';
  var storeClock = new Intl.DateTimeFormat('en-US', {
    timeZone: STORE_TIME_ZONE, year: 'numeric', month: '2-digit',
    day: '2-digit', hour: '2-digit', hourCycle: 'h23'
  });
  function addBusinessDays(from, n) {
    var parts = {};
    storeClock.formatToParts(from).forEach(function (part) { parts[part.type] = part.value; });
    var d = new Date(Date.UTC(Number(parts.year), Number(parts.month) - 1, Number(parts.day), 12));
    if (Number(parts.hour) >= CUTOFF_HOUR) n += 1;
    var added = 0;
    while (added < n) {
      d.setUTCDate(d.getUTCDate() + 1);
      var wd = d.getUTCDay();
      if (wd !== 0 && wd !== 6) added++;
    }
    return d;
  }
  function longDate(d) { return MONTHS[d.getUTCMonth()] + ' ' + d.getUTCDate(); }
  function shortDate(d) { return DAYS[d.getUTCDay()].slice(0, 3) + ', ' + longDate(d); }'''
updated = text[:start] + replacement + text[end:]
assert updated.count('setInterval(paint, 10 * 60 * 1000);') == 1
updated = updated.replace('setInterval(paint, 10 * 60 * 1000);', '''var lastStoreHour = storeClock.format(new Date());
    setInterval(function () {
      var currentStoreHour = storeClock.format(new Date());
      if (currentStoreHour !== lastStoreHour) { lastStoreHour = currentStoreHour; paint(); }
    }, 1000);
    document.addEventListener('visibilitychange', function () { if (!document.hidden) paint(); });''')
dest = ROOT / 'after/sections/clx-square-pdp.liquid'
dest.parent.mkdir(parents=True, exist_ok=True)
# The existing section is already above Shopify's 256 KB write limit. Extract
# three unchanged scripts into snippets and pass every referenced local.
large_scripts = [m.group() for m in re.finditer(r'<script[^>]*>[\s\S]*?</script>', updated)
                 if len(m.group()) > 18000]
assert len(large_scripts) == 3
snippets = [
    ('clx-pdp-pair-script', 'section: section, selected_product: selected_product'),
    ('clx-pdp-variant-script', 'section: section, mf_promo_text: mf_promo_text, mf_promo_url: mf_promo_url, pp_atc_text: pp_atc_text, pp_sold_out_text: pp_sold_out_text'),
    ('clx-pdp-shoplook-script', 'section: section'),
]
expanded = updated
for block, (name, args) in zip(large_scripts, snippets):
    target = ROOT / f'after/snippets/{name}.liquid'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(block, encoding='utf-8', newline='\n')
    marker = "{% render '" + name + "', " + args + " %}"
    assert updated.count(block) == 1
    updated = updated.replace(block, marker)
reconstructed = updated
for block, (name, args) in zip(large_scripts, snippets):
    reconstructed = reconstructed.replace("{% render '" + name + "', " + args + " %}", block)
assert reconstructed == expanded, 'Extraction must preserve script contents exactly'
dest.write_text(updated, encoding='utf-8', newline='\n')
assert dest.stat().st_size < 256 * 1024
# Rollback also stays below the write limit; snippets remain behavior-identical.
rollback = text
for block, (name, args) in zip(large_scripts, snippets):
    assert block in rollback
    rollback = rollback.replace(block, "{% render '" + name + "', " + args + " %}")
rollback_path = ROOT / 'rollback/sections/clx-square-pdp.liquid'
rollback_path.parent.mkdir(parents=True, exist_ok=True)
rollback_path.write_text(rollback, encoding='utf-8', newline='\n')
assert rollback_path.stat().st_size < 256 * 1024
print('Built timezone-only section patch:', dest)
print('Section bytes:', dest.stat().st_size)
