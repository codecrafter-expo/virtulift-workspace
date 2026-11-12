from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'tank-trio-20261111/after/assets'
OUT = HERE / 'after/assets'
OUT.mkdir(parents=True, exist_ok=True)
js = (BASE / 'sb-cart.js').read_text(encoding='utf-8')
# Draft-approved footer: one visible total, action-only checkout label.
checkout_line = "    el.go.textContent = (S.checkout || 'Checkout') + ' · ' + money(t.total);"
assert checkout_line in js
js = js.replace(checkout_line, "    el.go.textContent = 'Checkout Securely';")
# Reuse native cart-line comparison values; virtual free bra rows add no value.
total_selector = "    total: root.querySelector('[data-sb-total]'),"
assert total_selector in js
js = js.replace(total_selector, total_selector + "\n    compare: root.querySelector('[data-sb-compare]'),")
saved_line = "    el.saved.textContent = money(t.saved);"
assert saved_line in js
js = js.replace(saved_line, "    if (el.saved) el.saved.textContent = Number.isFinite(t.saved) && t.saved > 0 ? '\u2212' + money(t.saved) : money(0);")
# Shipping reassurance belongs to the scrolling items, not the pinned header.
won_start = js.index('    if (t.saved > 0) {', js.index('  function paint()'))
won_end = js.index('    if (!rows.length)', won_start)
js = js[:won_start] + js[won_end:]
js = js.replace("    won: root.querySelector('[data-sb-won]'),\n", '')
js = js.replace("    wonText: root.querySelector('[data-sb-won-text]'),\n", '')
items_line = '    var html = rows.map(lineHtml).join(\'\');'
assert items_line in js
js = js.replace(items_line, '''    var html = freeShip ? '<div class="sb-cart__shipping-unlocked" role="status">' +
      '<div class="sb-cart__shipping-unlocked-title"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M3 5h11v12H3V5Zm11 5h4l3 4v3h-7V10Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="7" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/><circle cx="18" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/></svg>' +
      '<span>You&#39;ve unlocked <strong>FREE SHIPPING!</strong></span></div>' +
      '<div class="sb-cart__shipping-track" aria-hidden="true"><span></span></div></div>' : '';
    html += rows.map(lineHtml).join('');''')
totals_line = "    var t = totals(rows);"
assert totals_line in js
js = js.replace(totals_line, totals_line + '''
    if (el.compare) {
      var showCompare = rows.length > 0 && Number.isFinite(t.compare) && Number.isFinite(t.total) && t.compare > t.total && t.saved > 0;
      el.compare.hidden = !showCompare;
      el.compare.textContent = showCompare ? money(t.compare) : '';
    }''')
js = js.replace('var TRIO = UP.trio || {};', 'var TRIO = UP.trio || {};\n  var BRA = UP.braPack || {};\n  var braPackId = "", braSize = "", braSource = "", braPending = "", braCheckoutBlocked = false;\n  var braModal = null, braModalReturn = null, braModalOverflow = "", braPanelInert = false;')
if 'var BRA =' not in js:
    raise RuntimeError('Missing config insertion boundary')
js = js.replace('  function pickUpsell(rows) {', '''  function pickUpsell(rows) {
    if (BRA.enabled === true && rows.some(function (r) { return String(r.item.product_id) === '8057659490355'; })) return pickBraPack(rows);''')
js = js.replace('  function upsellHtml(v) {', '  function upsellHtml(v) {\n    if (v.braPack) return braPackHtml(v);')
js = js.replace('  function lineHtml(r) {', '  function lineHtml(r) {\n    if (braInfo(r.item)) return braRowsHtml(r);')
js = js.replace('    var qty = item.quantity || 1;', '    var qty = item.quantity || 1;')
js = js.replace('    if (tankTrioLine(item)) cmp =', '    if (braInfo(item)) cmp = Number(item.final_price) === Number(BRA.price) ? Number(BRA.compare) : item.original_price;\n    if (tankTrioLine(item)) cmp =')
js = js.replace('    guardTankTrioCheckout(cart);', '    guardTankTrioCheckout(cart);\n    guardBraCheckout(cart);')
js = js.replace('verifyPendingTankTrio(c);', 'verifyPendingTankTrio(c); verifyPendingBra(c);')
js = js.replace("(cart.item_count || 0)", "((cart.item_count || 0) + (cart.items || []).reduce(function (n, i) { return n + (braInfo(i) ? 2 * i.quantity : 0); }, 0))")
js = js.replace("if (e.key === 'Escape' && root.classList.contains('is-open')) shut();", "if (!braModal && e.key === 'Escape' && root.classList.contains('is-open')) shut();")
js = js.replace("    if (e.key !== 'Tab') return;", "    if (braModal || e.key !== 'Tab') return;")
js = js.replace("    var rmSet = e.target.closest('[data-sb-remove-set]');", "    var braChart = e.target.closest('[data-sb-bra-chart]');\n    if (braChart) { openBraChart(braChart); return; }\n    var braAdd = e.target.closest('[data-sb-add-bra]');\n    if (braAdd) { addBraPack(braAdd); return; }\n    var rmSet = e.target.closest('[data-sb-remove-set]');")
js = js.replace("    if (!e.target.matches('[data-sb-trio-size]')) return;", "    if (e.target.matches('[data-sb-bra-pack]')) { braPackId = e.target.value; repaintBra('[data-sb-bra-pack]'); return; }\n    if (e.target.matches('[data-sb-bra-size]')) { braSize = e.target.value; repaintBra('[data-sb-bra-size]'); return; }\n    if (!e.target.matches('[data-sb-trio-size]')) return;")
js = js.replace("  el.go.addEventListener('click', function () {", "  el.go.addEventListener('click', function () {\n    if (braCheckoutBlocked || braPending) { fail(new Error('Please remove the unverified sports bra pack before checkout.')); return; }")
marker = '  /* ----------------------------------------------------------- open/shut */'
assert marker in js
js = js.replace(marker, (HERE / 'bra-functions.js').read_text(encoding='utf-8') + '\n' + marker)
return_start = js.index('  /* "Keep shopping" should return')
return_end = js.index('  if (el.close)', return_start)
js = js[:return_start] + (HERE / 'cart-return.js').read_text(encoding='utf-8') + '\n\n' + js[return_end:]
# V10 paid/free cart rows share one concise name; other products keep theirs.
v10_name = "      name: (prop(item, '_sb_name') || item.product_title || '')"
assert v10_name in js
js = js.replace(v10_name, "      name: String(item.product_id) === '8057659490355' ? 'UltraSculpt™ Leggings' : (prop(item, '_sb_name') || item.product_title || '')")
# Optional package protection is a real Shopify line, isolated from merchandise.
js = js.replace('  var BRA = UP.braPack || {};', '''  var BRA = UP.braPack || {};
  var PROTECTION = CFG.protection || {};
  var protectionFlight = null, protectionBusy = false, protectionUnverified = false, protectionChoice = null;''')
js = js.replace("    total: root.querySelector('[data-sb-total]'),", "    protection: root.querySelector('[data-sb-protection]'),\n    total: root.querySelector('[data-sb-total]'),")
js = js.replace('    var effective = item.final_price * qty;', '    if (protectionLine(item)) cmp = Number(item.final_price);\n    var effective = item.final_price * qty;')
assert 'if (protectionLine(item)) cmp' in js
js = js.replace("    if (MODE === 'cart') sum = cart.total_price;", "    if (MODE === 'cart' || protectionEnabled()) sum = cart.total_price;")
js = js.replace('    var rows = ordered((cart.items || []).map(read));\n    rowsNow = rows;\n    var t = totals(rows);', '''    var allRows = ordered((cart.items || []).map(read));
    var rows = allRows.filter(function (r) { return !protectionLine(r.item); });
    rowsNow = rows;
    var t = totals(allRows);
    guardProtectionCheckout(cart);
    renderProtection(cart);''')
js = js.replace('(cart.item_count || 0) + (cart.items || []).reduce', '(cart.item_count || 0) - protectionItems(cart).reduce(function (n, i) { return n + i.quantity; }, 0) + (cart.items || []).reduce')
js = js.replace('qualifiesForFreeShipping(rows, t.total)', 'qualifiesForFreeShipping(rows, t.total - protectionCharge(cart))')
js = js.replace('      .then(stripRiders)', '      .then(stripRiders)\n      .then(reconcileProtection)')
mutation_paint = '      .then(function (c) { verifyPendingTankTrio(c); verifyPendingBra(c); cart = c; CART_NOW = c; paint(); })'
assert js.count(mutation_paint) == 2
js = js.replace(mutation_paint, '      .then(reconcileProtection)\n' + mutation_paint)
js = js.replace('if (busy) return;', 'if (busy || protectionBusy) return;')
js = js.replace('if (busy || !cart) return;', 'if (busy || protectionBusy || !cart) return;')
js = js.replace('if (busy || braCheckoutBlocked) return Promise.resolve();', 'if (busy || protectionBusy || braCheckoutBlocked) return Promise.resolve();')
js = js.replace('busy = false;', 'busy = false; guardProtectionCheckout(cart); renderProtection(cart);')
# The declaration must not invoke render before cart/el initialization.
js = js.replace('var busy = false; guardProtectionCheckout(cart); renderProtection(cart);', 'var busy = false;')
js = js.replace("  el.go.addEventListener('click', function () {", '''  root.addEventListener('click', function (e) {
    var toggle = e.target.closest('[data-sb-protection-toggle]');
    if (toggle) { toggleProtection(); return; }
    var info = e.target.closest('[data-sb-protection-info]');
    if (info) {
      var details = root.querySelector('[data-sb-protection-details]');
      if (details) { details.hidden = !details.hidden; info.setAttribute('aria-expanded', String(!details.hidden)); }
    }
  });

  el.go.addEventListener('click', function () {
    if (protectionEnabled() && (!cart || busy || protectionBusy || protectionUnverified || (protectionItems(cart).length && !protectionValid(cart)))) {
      fail(new Error('Please wait while your bag is updated.')); return;
    }''')
js = js.replace(marker, (HERE / 'protection.js').read_text(encoding='utf-8') + '\n' + marker)
(OUT / 'sb-cart.js').write_text(js, encoding='utf-8')
css = (BASE / 'sb-cart.css').read_text(encoding='utf-8')
(OUT / 'sb-cart.css').write_text(css + '\n' + (HERE / 'bra-styles.css').read_text(encoding='utf-8') + '\n' + (HERE / 'sticky-footer.css').read_text(encoding='utf-8') + '\n' + (HERE / 'footer-presentation.css').read_text(encoding='utf-8') + '\n' + (HERE / 'protection.css').read_text(encoding='utf-8'), encoding='utf-8')
theme_js = (HERE / 'sticky-footer/before/assets__theme.js').read_bytes()
assert b'CELESTE:LAST-PRODUCT:START' not in theme_js
(OUT / 'theme.js').write_bytes(theme_js + b'\n' + (HERE / 'last-product-tracker.js').read_bytes())
print('Built sports bra cart assets:', OUT)
