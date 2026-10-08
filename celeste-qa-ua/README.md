# celeste-qa-ua

Keeps automated test browsers out of the store's Shopify Analytics. Requests to `celestelamour.com`
(and `5k20rb-1r.myshopify.com`) get `(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)`
appended to their `User-Agent` header, which Shopify files as a **bot** session and drops from every
session report.

Only the store's request header changes. The page's own `navigator.userAgent` stays as the device it
emulates (an iPhone test still renders as an iPhone), and requests to every other site go out untouched.

## Use it

Python (any script run with `C:\Python314\python.exe`; found through `celeste_qa_ua.pth` in the user
site-packages):

```python
import celeste_qa_ua  # noqa: F401
```

Node (found through the junction `C:\Users\keita\node_modules\celeste-qa-ua`):

```js
const { chromium } = require('playwright');
require('celeste-qa-ua').install(chromium);
```

Lighthouse opens its own tab, outside Playwright's routing, so pass it a tagged user agent too:
`'--emulatedUserAgent=' + require('celeste-qa-ua').tag(lighthouseDefaultUA)`.

## What was tested (2026-10-06, ShopifyQL `human_or_bot_session`)

| User agent shape | Shopify verdict |
|---|---|
| iPhone or desktop UA + token appended | bot |
| Token in the request header only | bot |
| Token in `navigator.userAgent` only | **human** |
| Plain HeadlessChrome, Playwright iPhone emulation, Lighthouse's default Moto G UA | **human** |

Through this module: sync and async `new_context`, `Browser.new_page`, `launch_persistent_context`,
and a script's own catch-all `route.continue_()` all came back **bot** (Python and Node).

## Not covered

The Claude desktop browser pane, Claude in Chrome, and the Playwright / Chrome DevTools MCP servers
browse with their own user agents. Their visits still count as human, so the Analytics page's
"Traffic & conversion (Bronx excluded)" section filters them out instead.
