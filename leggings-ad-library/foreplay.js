/* Same-origin export: keeps the complete review UI and its styles isolated. */
window.ForeplayWinners = {
  paint() {
    document.getElementById('app').innerHTML = `
      <section class="foreplay-panel" aria-label="Foreplay Static Winners">
        <div class="foreplay-heading"><h1>Foreplay Static Winners</h1>
          <a href="/foreplay/" target="_blank" rel="noopener">Open full library ↗</a></div>
        <p class="muted">Original references and UltraSculpt drafts. Existing review and generation status is shown on each ad.</p>
        <iframe class="foreplay-frame" src="/foreplay/" title="Foreplay Static Winners creative library" allow="clipboard-write"></iframe>
      </section>`;
    window.scrollTo({ top: 0 });
  }
};
