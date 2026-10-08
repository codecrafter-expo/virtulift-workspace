"""Verify orchestrator: STEP 0-5 across the targeted sections.

Renders each section RAW (authored + computed) and TOKEN at both viewports,
scores vs the original captured screenshots, saves side-by-side images + diff
heatmaps, and writes the three report files. Zero network egress to brand sites.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from playwright.async_api import async_playwright

from ..logging_setup import get_logger
from . import diffscore, report
from .config import VerifyConfig
from .loader import BlobFetcher, load_targets
from .models import SectionItem, SectionScore, ViewportScore
from .reconstruct import _safe, reconstruct
from .render import render_section


async def run_verify(cfg: VerifyConfig) -> dict[str, Any]:
    log = get_logger()
    report_dir = Path(cfg.report_dir)
    images_dir = report_dir / "images"

    items, fetcher = load_targets(cfg)

    scores: list[SectionScore] = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--font-render-hinting=none"],
        )
        for item in items:
            scores.append(await _score_section(browser, item, fetcher, cfg, images_dir))
            log.info("scored %s", item.key)
        await browser.close()

    summary = report.write_all(scores, cfg)
    log.info("gate_pass=%s raw_pass_pct=%s token_coverage=%s",
             summary["gate_pass"], summary["raw_pass_pct"], summary["token_coverage_pct"])
    return summary


async def _score_section(
    browser, item: SectionItem, fetcher: BlobFetcher, cfg: VerifyConfig, images_dir: Path
) -> SectionScore:
    log = get_logger()
    recon = reconstruct(item, fetcher, Path(cfg.report_dir))
    score = SectionScore(
        item=item,
        unmapped_value_count=recon.unmapped_value_count,
        missing_asset_count=recon.missing_asset_count,
        render_errors=list(recon.errors),
    )

    viewport_refs = {
        "mobile": (cfg.viewports["mobile"], item.screenshot_390_ref),
        "desktop": (cfg.viewports["desktop"], item.screenshot_1440_ref),
    }
    safe = _safe(item.key)

    for vp_name, (width, shot_ref) in viewport_refs.items():
        vp = ViewportScore(viewport=vp_name, width=width)
        original = fetcher.fetch(shot_ref)
        if original is None:
            vp.note = "original screenshot missing"  # capture-fidelity finding (e.g. mobile-hidden)
            score.viewports[vp_name] = vp
            continue

        orig_rel = f"images/{safe}_{vp_name}_original.png"
        diffscore.save_png(original, images_dir.parent / orig_rel)
        vp.original_img = orig_rel

        # RAW — pick the better of authored / computed.
        best: tuple[str, float, float, bytes, Any, Any] | None = None
        for layer, doc in (("authored", recon.raw_authored_doc), ("computed", recon.raw_computed_doc)):
            if not doc:
                continue
            png, err = await render_section(browser, doc, width=width, cfg=cfg)
            if png is None:
                score.render_errors.append(f"{vp_name}/{layer}: {err}")
                continue
            ssim, mae, a, b = diffscore.score_pair(original, png, cfg.ignore_aa_px)
            if best is None or ssim > best[1]:
                best = (layer, ssim, mae, png, a, b)
        if best:
            layer, ssim, mae, png, a, b = best
            vp.raw_ssim, vp.raw_mae, vp.raw_best_layer = round(ssim, 4), round(mae, 4), layer
            raw_rel = f"images/{safe}_{vp_name}_raw.png"
            diffscore.save_png(png, images_dir.parent / raw_rel)
            vp.raw_img = raw_rel
            diff_rel = f"images/{safe}_{vp_name}_diff.png"
            diffscore.write_heatmap(a, b, cfg.ignore_aa_px, images_dir.parent / diff_rel)
            vp.diff_img = diff_rel

        # TOKEN — computed layer with our-token substitution.
        if recon.token_doc:
            png, err = await render_section(browser, recon.token_doc, width=width, cfg=cfg)
            if png is None:
                score.render_errors.append(f"{vp_name}/token: {err}")
            else:
                ssim, mae, _a, _b = diffscore.score_pair(original, png, cfg.ignore_aa_px)
                vp.token_ssim, vp.token_mae = round(ssim, 4), round(mae, 4)
                tok_rel = f"images/{safe}_{vp_name}_token.png"
                diffscore.save_png(png, images_dir.parent / tok_rel)
                vp.token_img = tok_rel

        score.viewports[vp_name] = vp

    if score.render_errors:
        log.warning("%s render findings: %s", item.key, "; ".join(score.render_errors[:3]))
    return score
