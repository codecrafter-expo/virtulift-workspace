"""v4: the widget moves to its own copy page (product 7999863226419, handle ultrasculpt-high-rise-pocket-legging-packs)
and the delivery window follows the checkout's own rule, computed live. Applied to clx-pack.next.liquid."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch_v3 as P
P.E.clear(); edit = P.edit

edit("v4", "params: delivery rule",
"""    pk_promo_pct    default 20
{%- endcomment -%}""",
"""    pk_promo_pct    default 20
    pk_ship_min_days / pk_ship_max_days   Standard shipping transit, business days (default 3 / 5 - keep equal to
                    the Standard rate in Settings > Shipping and the bag's delivery_min_days / delivery_max_days)
    pk_ship_cutoff  store-time hour after which an order ships the next weekday (default 12)
    pk_ship_tz      store IANA time zone (default America/New_York)
{%- endcomment -%}""")

edit("v4", "Liquid delivery window = the checkout's rule (same as the bag)",
"""  comment
    Delivery window - the SAME maths as the live clx_trust_bar block ("Get it
    Oct 12-Oct 16"): 2 business days to dispatch + 3-7 in transit, weekends
    skipped, counted from tomorrow. Rendered in TC's MM/DD - MM/DD form.
  endcomment
  assign d_disp = 2
  assign d_lo = d_disp | plus: 3
  assign d_hi = d_disp | plus: 7
  assign d_now = 'now' | date: '%s' | plus: 0
  assign d_b = 0
  assign d_low_s = 0
  assign d_high_s = 0
  for i in (1..30)
    assign d_cur = i | times: 86400 | plus: d_now
    assign d_wd = d_cur | date: '%w' | plus: 0
    unless d_wd == 0 or d_wd == 6
      assign d_b = d_b | plus: 1
      if d_b == d_lo
        assign d_low_s = d_cur
      endif
      if d_b == d_hi
        assign d_high_s = d_cur
        break
      endif
    endunless
  endfor
-%}""",
"""  comment
    Delivery window - the SAME rule as Shopify's checkout estimate for Standard shipping and the bag's
    "Expected delivery" row (sections/hl-bag): the parcel ships today on a weekday before the 12:00 PM cutoff
    (store time), otherwise the next weekday; then 3-5 transit BUSINESS days, weekends skipped. This server
    render is only the first paint: the script recomputes it in the browser against the store's clock every
    minute, so a cached page never shows stale dates.
  endcomment
  assign d_min_days = pk_ship_min_days | default: 3
  assign d_max_days = pk_ship_max_days | default: 5
  assign d_cut = pk_ship_cutoff | default: 12
  assign d_ship = 'now' | date: '%s' | plus: 0
  assign d_hour = 'now' | date: '%H' | plus: 0
  assign d_wday = 'now' | date: '%u' | plus: 0
  if d_wday > 5 or d_hour >= d_cut
    for i in (1..7)
      assign d_ship = d_ship | plus: 86400
      assign d_w = d_ship | date: '%u' | plus: 0
      if d_w < 6
        break
      endif
    endfor
  endif
  assign d_low_s = d_ship
  assign d_left = d_min_days | plus: 0
  for i in (1..40)
    if d_left < 1
      break
    endif
    assign d_low_s = d_low_s | plus: 86400
    assign d_w = d_low_s | date: '%u' | plus: 0
    if d_w < 6
      assign d_left = d_left | minus: 1
    endif
  endfor
  assign d_high_s = d_ship
  assign d_left = d_max_days | plus: 0
  for i in (1..40)
    if d_left < 1
      break
    endif
    assign d_high_s = d_high_s | plus: 86400
    assign d_w = d_high_s | date: '%u' | plus: 0
    if d_w < 6
      assign d_left = d_left | minus: 1
    endif
  endfor
-%}""")

edit("v4", "delivery markup carries the rule for the live recompute",
"""          <pk-t>Arrives</pk-t> <pk-t class="clx-pk__ship-date">{{ d_low_s | date: '%m/%d' }} - {{ d_high_s | date: '%m/%d' }}</pk-t>""",
"""          <pk-t>Arrives</pk-t> <pk-t class="clx-pk__ship-date" data-pk-ship-date data-min="{{ d_min_days }}" data-max="{{ d_max_days }}" data-cutoff="{{ d_cut }}" data-tz="{{ pk_ship_tz | default: 'America/New_York' | escape }}">{{ d_low_s | date: '%m/%d' }} - {{ d_high_s | date: '%m/%d' }}</pk-t>""")

edit("v4", "live recompute of the delivery window (store clock, every minute)",
"""  var pq = parseInt(new URLSearchParams(location.search).get('pack'), 10);""",
"""  /* "Arrives MM/DD - MM/DD", always current: the checkout's rule (ships today on a weekday before the store-time
     cutoff, else the next weekday, then MIN-MAX transit business days, weekends skipped), computed in the browser
     against the STORE's clock and refreshed every minute and whenever the tab comes back - it rolls over at the
     noon cutoff and at midnight without a reload, and a cached page can never show yesterday's window. */
  (function () {
    var el = $('[data-pk-ship-date]'); if (!el) return;
    var MIN = parseInt(el.getAttribute('data-min'), 10) || 3, MAX = parseInt(el.getAttribute('data-max'), 10) || 5;
    var CUT = parseInt(el.getAttribute('data-cutoff'), 10) || 12, TZ = el.getAttribute('data-tz') || 'America/New_York';
    var storeNow = function () {
      try {
        var p = {};
        new Intl.DateTimeFormat('en-US', { timeZone: TZ, year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', hourCycle: 'h23' })
          .formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
        return { d: new Date(Date.UTC(+p.year, +p.month - 1, +p.day, 12)), h: +p.hour % 24 };
      } catch (e) {
        var n = new Date(); return { d: new Date(Date.UTC(n.getFullYear(), n.getMonth(), n.getDate(), 12)), h: n.getHours() };
      }
    };
    var weekday = function (d) { var w = d.getUTCDay(); return w >= 1 && w <= 5; };
    var next = function (d) { return new Date(d.getTime() + 864e5); };
    var addBiz = function (d, n) { while (n > 0) { d = next(d); if (weekday(d)) n--; } return d; };
    var mmdd = function (d) { return ('0' + (d.getUTCMonth() + 1)).slice(-2) + '/' + ('0' + d.getUTCDate()).slice(-2); };
    var paint = function () {
      var now = storeNow(), ship = now.d;
      if (!weekday(ship) || now.h >= CUT) { do { ship = next(ship); } while (!weekday(ship)); }
      var txt = mmdd(addBiz(ship, MIN)) + ' - ' + mmdd(addBiz(ship, MAX));
      if (el.textContent !== txt) el.textContent = txt;
    };
    paint();
    setInterval(paint, 60000);
    document.addEventListener('visibilitychange', function () { if (!document.hidden) paint(); });
  }());

  var pq = parseInt(new URLSearchParams(location.search).get('pack'), 10);""")

edit("v4", "the copy page shares UltraSculpt's curated packs + photos",
"""        {%- when 'ultrasculpt-everyday-legging-b2g1f-49-95' -%}""",
"""        {%- when 'ultrasculpt-everyday-legging-b2g1f-49-95', 'ultrasculpt-high-rise-pocket-legging-packs' -%}""")

if __name__ == "__main__":
    P.main()
