/* Same-origin export: keeps the complete review UI and its styles isolated. */
window.ForeplayWinners = {
  timer: null,
  version: null,
  resizeObserver: null,
  modalHandler: null,
  modalOpen: false,
  restoreModal: null,
  paint() {
    this.restoreModal?.();
    if (this.modalHandler) window.removeEventListener('message', this.modalHandler);
    clearInterval(this.timer);
    this.resizeObserver?.disconnect();
    document.getElementById('app').innerHTML = `
      <style>#app:has(.foreplay-panel){max-width:none;width:100%;padding-left:12px;padding-right:12px}.foreplay-frame.ad-modal-frame{position:fixed;inset:12px;width:calc(100% - 24px);height:calc(100dvh - 24px)!important;z-index:10000;border:0;border-radius:16px;box-shadow:0 0 0 100vmax #141823aa}</style>
      <section class="foreplay-panel" aria-label="Foreplay Static Winners">
        <div class="foreplay-heading"><h1>Foreplay Static Winners</h1>
          <a href="/foreplay/" target="_blank" rel="noopener">Open full library ↗</a></div>
        <p class="muted">Scroll through every ad with its original reference, UltraSculpt edit and copy. Use Like ad to save your mentor’s picks.</p>
        <iframe class="foreplay-frame" src="/foreplay/" title="Foreplay Static Winners creative library" allow="clipboard-write"></iframe>
      </section>`;
    window.scrollTo({ top: 0 });
    this.version = null;
    const frame = document.querySelector('.foreplay-frame');
    let resizeFrame = () => {};
    let previousOverflow = '';
    let previousHeight = '';
    let placeholder = null;
    this.modalOpen = false;
    this.restoreModal = () => {
      if (!this.modalOpen) return;
      this.modalOpen = false;
      frame.classList.remove('ad-modal-frame');
      frame.style.height = previousHeight;
      placeholder?.remove(); placeholder = null;
      document.body.style.overflow = previousOverflow;
      resizeFrame();
    };
    this.modalHandler = event => {
      if (event.origin !== window.location.origin || event.source !== frame.contentWindow || event.data?.type !== 'celeste-ad-dialog') return;
      if (event.data.open === true && !this.modalOpen) {
        this.modalOpen = true;
        previousOverflow = document.body.style.overflow;
        previousHeight = frame.style.height;
        // Retain the page height and scroll position while the frame fills the viewport.
        placeholder = document.createElement('div');
        placeholder.style.height = frame.getBoundingClientRect().height + 'px';
        frame.before(placeholder);
        document.body.style.overflow = 'hidden';
        frame.classList.add('ad-modal-frame');
        frame.contentWindow.postMessage({ type: 'celeste-ad-dialog-ready' }, window.location.origin);
      } else if (event.data.open === false) this.restoreModal();
    };
    window.addEventListener('message', this.modalHandler);
    // Let the containing page scroll naturally instead of trapping review in a second scrollbar.
    const fitFrame = () => {
      this.resizeObserver?.disconnect();
      const doc = frame.contentDocument;
      const main = doc?.querySelector('main');
      if (!main) return;
      doc.documentElement.style.overflow = 'hidden';
      frame.style.minHeight = '0';
      const resize = () => { if (!this.modalOpen) frame.style.height = Math.ceil(main.getBoundingClientRect().height) + 'px'; };
      resizeFrame = resize;
      resize();
      this.resizeObserver = new ResizeObserver(resize);
      this.resizeObserver.observe(main);
    };
    frame.onload = fitFrame;
    fitFrame();
    const check = async () => {
      if (!frame.isConnected) { clearInterval(this.timer); this.resizeObserver?.disconnect(); this.restoreModal?.(); window.removeEventListener('message', this.modalHandler); return; }
      if (document.hidden || this.modalOpen) return;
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
