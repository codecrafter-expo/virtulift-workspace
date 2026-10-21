/* Harvest an account's reel list from a logged-in Instagram session.
 *
 * Run this in the user's own Chrome on https://www.instagram.com/<account>/reels/
 * (claude-in-chrome javascript_tool, or devtools console). Every anonymous
 * listing endpoint returns require_login, so this scroll harvest is the only
 * discovery path -- but it is also the only step that needs the session.
 *
 * Returns shortcodes + the view-count text painted on each tile (a number the
 * embed JSON does not carry), newest first. It deliberately returns NO media
 * URLs: signed CDN URLs are what DLP strips from tool output, and ig_scrape.py
 * re-derives them locally anyway.
 *
 * Save the result as data/<account>/shortcodes.json.
 */
(async () => {
  const seen = new Map();

  const sweep = () => {
    document.querySelectorAll('a[href*="/reel/"]').forEach((a) => {
      const m = (a.getAttribute('href') || '').match(/\/reel\/([A-Za-z0-9_-]{5,20})/);
      if (!m || seen.has(m[1])) return;
      // Tile overlay text is the play count, e.g. "3.3M" / "412K".
      const tile = (a.innerText || '').replace(/\s+/g, ' ').trim();
      seen.set(m[1], {
        shortcode: m[1],
        grid_rank: seen.size + 1,
        grid_views: tile.slice(0, 12) || null,
        post_kind: 'reel',
      });
    });
  };

  const target = 120;   // overshoot 100 so failures still leave 100 good ones
  let last = -1, stale = 0;
  for (let i = 0; i < 80 && seen.size < target; i++) {
    sweep();
    stale = seen.size === last ? stale + 1 : 0;
    if (stale >= 6) break;           // list exhausted
    last = seen.size;
    window.scrollTo(0, document.body.scrollHeight);
    await new Promise((r) => setTimeout(r, 1000));
  }
  sweep();

  return { account: location.pathname.split('/')[1], count: seen.size, items: [...seen.values()] };
})()
