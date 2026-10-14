/* Same-origin export: keeps the complete review UI and its styles isolated. */
window.ForeplayWinners = {
  timer: null,
  version: null,
  paint() {
    clearInterval(this.timer);
    document.getElementById('app').innerHTML = `
      <section class="foreplay-panel" aria-label="Foreplay Static Winners">
        <div class="foreplay-heading"><h1>Foreplay Static Winners</h1>
          <a href="/foreplay/" target="_blank" rel="noopener">Open full library ↗</a></div>
        <p class="muted">Original references and UltraSculpt drafts. Existing review and generation status is shown on each ad.</p>
        <iframe class="foreplay-frame" src="/foreplay/" title="Foreplay Static Winners creative library" allow="clipboard-write"></iframe>
      </section>`;
    window.scrollTo({ top: 0 });
    this.version = null;
    const frame = document.querySelector('.foreplay-frame');
    const check = async () => {
      if (!frame.isConnected) { clearInterval(this.timer); return; }
      if (document.hidden) return;
      try {
        const response = await fetch('/data/foreplay-import.json', { cache: 'no-store' });
        if (!response.ok) return;
        const receipt = await response.json();
        const version = receipt.syncedAt;
        const current = frame.contentDocument?.querySelector('[data-library-version]')?.dataset.libraryVersion || this.version;
        if (current && version !== current) {
          // Keep an ad anchor while loading the new deployed snapshot.
          const hash = frame.contentWindow?.location.hash || '';
          frame.src = '/foreplay/?updated=' + encodeURIComponent(version) + hash;
        }
        this.version = version;
      } catch { /* Keep the usable library if a refresh check fails. */ }
    };
    check();
    this.timer = setInterval(check, 60000);
  }
};
