"""Refresh only the two requested local mobile screenshots; no store traffic."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from qa_footer import ROOT, catalog, run, sync_playwright

with sync_playwright() as p:
    browser=p.chromium.launch(channel='msedge',headless=True)
    try:
        for width,height in [(393,852),(430,932)]:
            result=run(browser,catalog(),'page',width,height,ROOT/'sticky-footer/qa-after',ROOT/'after/assets')
            print(f'SIMULATED page {width}: {result["passed"]}',flush=True)
            assert result['passed']
    finally:
        browser.close()
