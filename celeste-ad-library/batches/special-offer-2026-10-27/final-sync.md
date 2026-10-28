# BOGO batch final sync verification

Verified October 27, 2026 at 11:56 PM ET (2026-10-28 03:56 UTC).

- Live tab: https://leggings-ad-library.vercel.app/#/foreplay-static-winners
- Source preview deployment: dpl_DNMY4iiTthBd56kKtwrYWsdvid7S
- Destination production deployment: dpl_8zRNBUwXdXSARsj2ftTVLDGzcFph
- Source snapshot: 2026-10-28T02:25:29.532040+00:00
- 128 total ads; 127 have generated drafts. The one older pending ad is outside this batch.
- All 30 new Special offer ads are generated and assigned Ad set BOGO.
- Live UI: BOGO filter returns 30 ads on three pages, with all 30 expected titles.
- The already-open tab refreshed to the new snapshot without a manual reload.
- All 120 live files (30 originals, 30 edits, and 60 display previews) returned successfully and matched local SHA-256 hashes.
- Deployment API verification matched 884 managed files and preserved all 10,660 unrelated production files.
- Source and downstream auto-sync check both returned unchanged after publication.
- Existing 15-minute automation remains ACTIVE; it requires the local computer and Codex scheduler to be available. The open Foreplay tab checks the receipt every minute.

## Repairs

- Upgraded Next.js 16.4.0 to 16.4.3 to resolve a security advisory that interrupted exports. Install audit reported zero vulnerabilities.
- Included package and build configuration changes in downstream sync fingerprints.
- Parallelized streaming file hashes without weakening preservation checks; added regression coverage for changed files.
- The production CLI deployment had not updated the requested domain. Sync now verifies uploaded contents, verifies domain/project ownership, and assigns the explicitly authorized alias only when no competing deployment has changed it.
- Owner explicitly approved disabling Git-triggered deployments for this Vercel project. API confirmed gitProviderOptions.createDeployments = disabled. The checked sync remains the publishing path.

## Checks

- Source copy adaptations: 10 tests passed.
- Source cross-ad copy variations: 7 tests passed.
- Source automatic sync: 6 tests passed.
- Destination automatic sync: 9 tests passed, including alias ownership and concurrent-deployment guards.
- Open-tab refresh regression suite passed.
- Library verification passed for all 128 ads and all cross-ad copy mappings.

Local detailed receipts and screenshot are in leggings-ad-library/.audit/; media and private runtime state remain excluded from Git.
