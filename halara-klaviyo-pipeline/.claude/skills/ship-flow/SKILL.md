---
name: ship-flow
description: Create a single Halara flow in Klaviyo (DRAFT) from its definition, after building its templates. Use when asked to create or ship a specific flow to Klaviyo. Never sets the flow live unless I explicitly say so.
---

# /ship-flow <flow_key>

Create one flow in Klaviyo as a DRAFT. Steps:

1. Confirm `KLAVIYO_API_KEY` is set in `.env`; if not, stop and tell me.
2. Build + push that flow's templates first: `python -m pipeline.cli build --flow <flow_key>`
3. Create the flow in DRAFT: `python -m pipeline.cli build --flow <flow_key> --create-flow`
4. Report the created flow ID and confirm it is in DRAFT (nothing sends).

Hard rule:
- **Do NOT set the flow live.** Only run `golive` if my message for THIS turn explicitly says
  "go live" or "set live". If it doesn't, leave it in Draft and remind me of the `golive` command.
