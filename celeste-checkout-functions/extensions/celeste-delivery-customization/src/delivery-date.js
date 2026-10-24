// The V3 product page uses 4/2 business days and a 14:00 cutoff.
// Use Shopify's trusted store clock; never freeze a calendar date in a rate name.
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'];
const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

export function arrivalDate(date, days, afterCutoff = false) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date || '')) return null;
  const d = new Date(date + 'T12:00:00Z');
  if (!Number.isFinite(d.getTime())) return null;
  let remaining = days + (afterCutoff ? 1 : 0);
  while (remaining > 0) {
    d.setUTCDate(d.getUTCDate() + 1);
    if (d.getUTCDay() !== 0 && d.getUTCDay() !== 6) remaining--;
  }
  return `${WEEKDAYS[d.getUTCDay()]}, ${MONTHS[d.getUTCMonth()]} ${d.getUTCDate()}`;
}

export function datedRateTitle(title, amount, clock) {
  const timings = {
    'Standard (3-5 Business Days)': [4, amount === 0 ? 'Free shipping' : 'Standard shipping'],
    'Expedited (2 Business Days)': [2, 'Express shipping'],
    'Priority (1 Business Day)': [1, 'Priority shipping'],
  };
  const timing = timings[title];
  if (!timing || !clock) return null;
  const date = arrivalDate(clock.date, timing[0], clock.afterCutoff);
  return date ? `${timing[1]} — Arrives ${date}` : null;
}
