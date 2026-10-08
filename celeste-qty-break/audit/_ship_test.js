// the same arithmetic as the widget's paint(), with a fixed store clock
var weekday = function (d) { var w = d.getUTCDay(); return w >= 1 && w <= 5; };
var next = function (d) { return new Date(d.getTime() + 864e5); };
var addBiz = function (d, n) { while (n > 0) { d = next(d); if (weekday(d)) n--; } return d; };
var mmdd = function (d) { return ('0' + (d.getUTCMonth() + 1)).slice(-2) + '/' + ('0' + d.getUTCDate()).slice(-2); };
function win(y, m, dd, h) { var ship = new Date(Date.UTC(y, m - 1, dd, 12)); if (!weekday(ship) || h >= 12) { do { ship = next(ship); } while (!weekday(ship)); } return mmdd(addBiz(ship, 3)) + ' - ' + mmdd(addBiz(ship, 5)); }
[[2026,10,6,14,"10/12 - 10/14"],[2026,10,6,10,"10/09 - 10/13"],[2026,10,10,9,"10/15 - 10/19"],[2026,10,9,13,"10/15 - 10/19"],[2026,10,9,11,"10/14 - 10/16"],[2026,12,31,15,"01/06 - 01/08"]]
  .forEach(function (c) { var got = win(c[0], c[1], c[2], c[3]); console.log((got === c[4] ? "PASS " : "FAIL ") + c.slice(0,4).join("-") + "h -> " + got + " (expect " + c[4] + ")"); });
// and the store clock really is New York's
var p = {}; new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', hourCycle: 'h23' }).formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
console.log("store now:", p.month + "/" + p.day + "/" + p.year, p.hour + "h ->", win(+p.year, +p.month, +p.day, +p.hour));
