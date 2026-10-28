/* Same-origin export: keeps the complete review UI and its styles isolated. */
window.ForeplayWinners = {
  timer: null,
  version: null,
  resizeObserver: null,
  paint() {
    clearInterval(this.timer);
    this.resizeObserver?.disconnect();
    document.getElementById('app').innerHTML = `
      <style>#app:has(.foreplay-panel){max-width:none;width:100%;padding-left:12px;padding-right:12px}</style>
      <section class="foreplay-panel" aria-label="Foreplay Static Winners">
        <div class="foreplay-heading"><h1>Foreplay Static Winners</h1>
          <a href="/foreplay/" target="_blank" rel="noopener">Open full library ↗</a></div>
        <p class="muted">Scroll through every ad with its original reference, UltraSculpt edit and copy. Use Like ad to save your mentor’s picks.</p>
        <iframe class="foreplay-frame" src="/foreplay/" title="Foreplay Static Winners creative library" allow="clipboard-write"></iframe>
      </section>`;
    window.scrollTo({ top: 0 });
    this.version = null;
    const frame = document.querySelector('.foreplay-frame');
    // Let the containing page scroll naturally instead of trapping review in a second scrollbar.
    const fitFrame = () => {
      this.resizeObserver?.disconnect();
      const doc = frame.contentDocument;
      const main = doc?.querySelector('main');
      if (!main) return;
      doc.documentElement.style.overflow = 'hidden';
      frame.style.minHeight = '0';
      const resize = () => { frame.style.height = Math.ceil(main.getBoundingClientRect().height) + 'px'; };
      resize();
      this.resizeObserver = new ResizeObserver(resize);
      this.resizeObserver.observe(main);
    };
    frame.onload = fitFrame;
    fitFrame();
    const check = async () => {
      if (!frame.isConnected) { clearInterval(this.timer); this.resizeObserver?.disconnect(); return; }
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
