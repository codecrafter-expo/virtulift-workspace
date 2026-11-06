# Celeste VIP membership planning model

Created November 6, 2026. Local planning only; no store or campaign changes.

Open `Celeste-VIP-12-Month-Dashboard.html` in a browser for adjustable assumptions, interactive chart points, scenario presets, monthly drilldown, and CSV/assumption downloads. The file is self-contained and does not require a server or internet connection.

Open `Celeste-VIP-12-Month-Plan.xlsx` in Excel. Ten tabs: Dashboard, Month 1, Month 1 + 2, Month 1 + 2 + 3, Weekly Targets, Assumptions, Monthly Model, VIP Cohorts, Scenario Snapshots, Methodology. Excel opens on Weekly Targets. Blue inputs drive formulas and four charts. Scenario Snapshots are explicitly static reference scenarios. Excel and HTML edits are independent, not synchronized.

Base: 100 total new buyers per month, 80% VIP, 20% guest, $40 acquisition cost per buyer. VIP bundle mix 65/25/10 for 2/4/6 pairs. Guest conversion and guest repeat purchases default to zero and are editable. The guest pool is not an active-customer or subscriber count. Membership starts billing in the next month after a free enrollment month. Detailed definitions and exclusions are inside both artifacts.

Base results: $126,737.39 net revenue; $48,000 acquisition/ad spend; $27,865.40 operating profit before tax and setup; $26,365.40 after $1,500 setup; Month 12 MRR $3,820.39. Monthly and cumulative operating profit first become positive Month 2. Owner compensation defaults to zero. Cash funding floor $9,200 is only a modeled prelaunch/month-end minimum, not a sufficient timing-risk budget.

Churn 35/20/15/12% at consecutive renewals is a planning hypothesis, not a Celeste or verified market benchmark. Includes unrecovered payment failure. Delayed reorder eligibility accounts for larger upfront bundles. Returns, exchanges, shipping, fees, additional disputes, fixed overhead, and inventory cash purchases are explicit.

Sources: user-supplied Google conversation https://share.google/aimode/CJsKIS8rpCaYM6bqx (prices and original scenario); https://docs.recurly.com/recurly-subscriptions/docs/subscriber-retention (cohort methodology, not assumed churn rates).

Rebuild: `node build.js`, then `python build_workbook.py`. Requires Python xlsxwriter. Verify: `python verify_workbook.py` (openpyxl required). The independent formula evaluator checks the actual Excel formulas against the JavaScript model under both base and changed-input scenarios. `build.js` checks cohort, guest conversion, inventory and cash identities, plus target rollups. `verify_workbook.py` independently checks 3,282 monthly, launch-target and weekly outputs across base and changed assumptions, including every cached Excel formula.

Visual QA limitation: in-app localhost preview timed out; native Computer Use stopped because it could not confidently determine the browser URL. No browser-policy bypass was attempted. Financial formulas and JavaScript syntax were checked separately; rendered layout and browser interactions remain visually unverified.

Owner correction: $11 per legging covers product plus outbound shipping. All separate outbound shipping assumptions are now $0, including replacement shipments. Inbound return labels remain $6; the $6.95 guest shipping charge is still modeled as customer-paid revenue. Year-one profit increases $9,152.32 from removing duplicate outbound charges. Inventory cash timing still conservatively prepays the entire all-in unit amount.

Launch-target tabs are also available at the top of the HTML dashboard. Each includes acquisition pacing and budget, tier sales, customer and member bridges, paying members by signup cohort, revenue/refunds, every operating cost, profit after setup, and inventory cash. Transactions and expenses sum across months; MRR/member balances use the final month, opening balances use the first month. The period totals never add MRR as a run rate. Targets are planning expectations, not actuals or guarantees. Whole-person goal text rounds expected counts upward; financial tables retain fractions.

Weekly targets: the first three 30-day planning months each contain four 7-day weeks plus a 2-day closeout (15 periods total). Each revenue, acquisition and transaction flow is allocated at days/30; cumulative pacing uses month day-end/30. These are fractional expected rates, not integer order assignments or calendar billing dates. Membership fees are period revenue, not weekly MRR. The HTML shows matching week tables inside the existing launch-period tabs and exports weekly CSV. Excel Weekly Targets is formula driven; weekly-targets.csv and weekly-base.json are base snapshots. Counts and revenue reconcile to each source month under all four presets; visible rounded values can differ by a cent. Actual intramonth collections depend on signup anniversaries and are not forecast here. Net revenue is after refunds but before operating expenses.
