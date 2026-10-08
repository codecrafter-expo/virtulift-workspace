# RUNBOOK - for the Claude session that runs this kit

You are generating Celeste L'Amour pack hero images in the user's ChatGPT, through the Claude in
Chrome extension. Work through `jobs.json` in order. `tracker.csv` is your progress record - update
it after every job so a stopped run can resume exactly where it left off.

**Default scope: phase 1 only** (24 jobs: 22 pack images + 2 Custom Pack tiles). Phase 2 (18 single
ghost leggings) runs only if the user asks for it.

## 0. Before you start

1. Kit root = the folder this file is in. Every path in `jobs.json` is relative to it.
   `file_upload` needs absolute paths: join kit root + the relative path.
2. Load the Chrome tools in one ToolSearch call:
   `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__find,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__file_upload,mcp__claude-in-chrome__browser_batch`
3. `tabs_context_mcp`, then open a NEW tab at `https://chatgpt.com/` - never reuse the user's own tabs.
   The user must already be signed in to ChatGPT. If not, stop and ask them to sign in: never type
   credentials yourself.
4. Inject the helpers: paste the whole of `helpers/chatgpt-helpers.js` into `javascript_tool`. It
   should return `installed v4`. Re-inject after every page load or new chat.

## 1. The two rules that matter most

- **One chat per batch, never mixed.** `jobs.json` groups jobs into chats (`US-3PACK`, `US-6PACK`,
  `SC-3PACK`, `SC-6PACK`, `CUSTOM`). Start a fresh ChatGPT conversation for each, and send that
  chat's setup message first. Long threads poison colour: the model starts copying the palette of
  earlier images instead of the attachment.
- **One image per message.** Every prompt already says "ONE single image". If ChatGPT returns a
  collage or several options, use the retry wording in section 4.

## 2. Each chat

1. New chat (`navigate` to `https://chatgpt.com/`), re-inject the helpers.
2. **Setup message:** upload every file in the chat's `setup_attach` (one `file_upload` call with all
   absolute paths), wait until the thumbnails show and the send button is enabled, then type
   `setup_prompt` (also in `prompts/<CHAT>__00-setup.txt`) and send. Wait for the reply "Ready".
3. Run the chat's jobs in order (section 3).

## 3. Each job

1. `__CL.mark()`
2. If `attach` is not empty: `file_upload` all of them to the composer's file input
   (`find` "file input for attaching" - re-find after any reconnect). Wait for the thumbnails.
   If `attach` is empty, send text only: those colours were attached earlier in this chat.
3. Click the composer, type `prompt` (identical to `prompts/<JOB>.txt`).
4. Click send **by ref** (`find` "send message button"). Coordinate clicks miss after the page reflows.
   Then confirm ChatGPT is generating (Stop button or a progress %) after every send: the Send click can fail silently and leave the prompt in the composer - if it did, click Send again.
5. `__CL.grab(1)` - then poll `__CL.status()` every ~30 s until `grab` is `done` (usually 1-3 min).
   It keeps waiting in-page even if your tool call times out; just query `status()` again.
6. **QC before saving** - screenshot or `zoom` the result and check:
   - exactly `expect_leggings` leggings, nothing else (no person, hanger, prop, text, logo, label)
   - colours in `colours_back_to_front` order, back-left to front-right
   - each colour matches its Celeste photo; Carbon is navy, not grey; the browns stay distinct
   - the garment is the Celeste legging (side pockets, smooth front, high waistband), NOT a True
     Classic shirt or chino
   - flat warm light grey background, nothing touching an edge, and lots of empty space top and bottom
     (about a quarter of the height each): the image is cropped later to the shape of the store's other
     product photos, and the site shows it in a 4:5 frame, so legs near any edge get cut
   If any check fails, retry (section 4) before saving. At most 2 retries per job; then mark the
   job `failed` in the tracker with a one-line reason and move on.
7. **Save:** `__CL.arm(0, '<file name from output>')`, then `left_click` a neutral spot (empty page
   margin). The file lands in the user's Downloads folder under that name. Do one job per arm+click.
8. Update `tracker.csv`: `status` = `done` (or `retried-done` / `failed`) and a short note.

## 4. Retry wording (name the defect; it works first time far more often than "try again")

- Collage / several images: `You returned several pictures in one. I need ONE single image: exactly [N] leggings in one cascade.`
- Wrong count: `That has [X] leggings. Make it again with exactly [N] leggings, nothing else.`
- Text or logo appeared: `Remove every letter, word, label and logo. The image must contain no text at all.`
- Copied a True Classic garment: `You drew a shirt/chino from the True Classic reference. The garment must be the Celeste legging from the style anchors; the True Classic photos are only for layout, background and light.`
- Colour drift: `Legging [k] must be [Colour] ([hex]) like its attached Celeste photo; yours is too [blue/purple/light/warm]. Keep everything else exactly the same and fix that colour.` If it drifts twice, re-attach that colour's photo with the retry.
- Background: `The background must be one flat warm light grey #DEDDDB from edge to edge: no gradient, vignette or floor line.`
- Layout: re-attach `refs/true-classic/tc-pants-3pack-cascade.jpg` and say `Copy the spacing of this pants pack: each legging about a quarter covered by the one in front.`

If two jobs in a row drift in colour, the chat is saturated: open a new chat, re-send the setup,
and continue from the next job.

## 5. Limits and recovery

- **Attachment quota (ChatGPT Plus): about 18 messages with attachments per day.** Phase 1 needs 19.
  If ChatGPT says "You're out of attachments for now... try again after HH:MM": an image already
  generating still completes, so harvest and save it first, then stop and record the resume time in
  the tracker. Text-only jobs (empty `attach`) don't use the quota.
- The extension drops roughly every 20 minutes: `tabs_context_mcp` reconnects and page state
  survives. Re-find refs after a reconnect.
- Clicking a generated image opens a fullscreen editor that unmounts the chat; press Escape.
- `browser_batch` calls time out after ~2 minutes of waiting; the in-page `grab` does not.

## 6. When the batch is finished

If you are Claude Code (you have a shell):
1. Move the downloaded files from the user's Downloads folder into `outputs/raw/`.
2. `python tools/fit_to_site.py` - crops each image to the exact shape of the store's product photos
   (2414:2800) by trimming plain background only, makes every final the same pixel size (downscaling
   only, never upscaling), and flags any image whose leggings would be cut by the site's 4:5 display
   frames or sit in the pack tile's Customize band. Regenerate anything it flags.
3. `python tools/contact_sheet.py` - writes `outputs/contact-sheet.png`: every final image with its
   colour swatches underneath, for a last side-by-side check.
4. Report: done / retried / failed per job, plus anything flagged.

If you are working in the Chrome side panel without a shell, stop after saving and tell the user the
files are in Downloads.

## 7. Never

- publish, upload or change anything on the Celeste store - this kit only creates images
- type passwords or sign in to anything
- reuse the user's existing ChatGPT conversations
- print or return image URLs (the signed query strings trip the transcript's DLP filter)
