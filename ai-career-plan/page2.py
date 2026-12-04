# -*- coding: utf-8 -*-
"""Page 2: land the architect seat, months 1-6."""

TARGETS = [
    ("AI Solutions Consultant / Solutions Architect",
     "Anthropic partner agencies, enterprise AI consultancies, B2B AI startups",
     "Discovery, ROI scoping and Claude/MCP delivery across many clients at once."),
    ("Product Solutions Specialist / Forward-Deployed PM",
     "Seed to Series B startups building on Claude: fintech, ops, legal, e-commerce",
     "You scope client deployments and feed the patterns into a product roadmap."),
    ("AI Workflow &amp; Transformation Lead",
     "Mid-market finance, healthcare and e-commerce companies in New York",
     "You own a rollout from inside and see a whole industry share one gap."),
]

PAY = [
    ("AI Solutions Consultant / Architect", "$140 &ndash; 200K", ""),
    ("Forward-Deployed Engineer / PM", "$150 &ndash; 225K+", ""),
    ("AI Engineer, Investment Technology", "$160 &ndash; 225K+", ""),
    ("AI Automation / No-code &mdash; bridge only", "$130 &ndash; 170K", "bridge"),
]


def build():
    out = []
    a = out.append
    a('<div class="page">')
    a('<div class="kicker">Page two &#183; Phase one &#183; Months one to six</div>')
    a('<h1>Take the Seat That Sells the Solution</h1>')
    a('<p class="sub">The job is not the destination. It is the cheapest, lowest-risk way '
      'to learn discovery, ROI scoping and enterprise delivery &mdash; on a New York salary '
      'and somebody else&rsquo;s clients.</p>')
    a('<div class="rule"></div>')

    a('<div class="band">')
    a('<h2>The three titles worth your applications</h2>')
    a('<table><tr><th>Target title</th><th>Where to look in New York</th>'
      '<th>How it feeds both the firm and the product</th></tr>')
    for t, w, h in TARGETS:
        a('<tr><td class="role">{}</td><td>{}</td><td>{}</td></tr>'.format(t, w, h))
    a('</table>')
    a('</div>')

    a('<div class="band">')
    a('<h2>What this city pays</h2>')
    a('<div class="pay4">')
    for t, b, cls in PAY:
        a('<div class="{}"><div class="t">{}</div>'
          '<div class="v {}">{}</div></div>'.format(
              cls, t, "bad" if cls else "", b))
    a('</div>')
    a('<p class="src">New York base, as compiled December 2026 and not re-verified against '
      'live postings here. Read three current listings before quoting a number out '
      'loud.</p>')
    a('</div>')

    a('<div class="cols">')

    a('<h2>Why the architect seat, not the builder seat</h2>')
    a('<p>A data-science job teaches modelling you can buy from an API. An implementation '
      'job teaches a platform that will be cheaper and simpler in a year. Neither teaches '
      'the scarce thing: walking into a company that has never shipped an AI system, '
      'surviving its data, its security review and its procurement cycle, and coming out '
      'with something in production that somebody renews.</p>')
    a('<p>The honest part is that you cannot charge consulting rates for that yet. Six '
      'months in the architect&rsquo;s chair makes you able, and pays six figures while '
      'you make the beginner mistakes on a firm big enough to absorb them.</p>')

    a('<h2>The Claude edge you already hold</h2>')
    a('<p><b>Finance already trusts it.</b> Financial firms, legal teams and mid-market '
      'operators lean on Claude for long-document analysis, complex reasoning and '
      'governance &mdash; the same room your desk years and MS Finance put you in. You '
      'already have the vocabulary.</p>')
    a('<p><b>MCP is the billable skill.</b> Companies are hiring people who can connect a '
      'model to their own systems &mdash; Drive, Slack, CRM, SQL, ERP &mdash; through the '
      'Model Context Protocol and turn it into repeatable team workflows without a large '
      'engineering team. Your three pilots are exactly this.</p>')
    a('<p><b>The ecosystem is wider than the lab.</b> Do not look only at '
      'Anthropic&rsquo;s own NYC roles. Partner agencies, consultancies and startups built '
      'on the Claude API all need people who can scope and deploy, not write model '
      'code.</p>')

    a('<h2>Who is hiring for this shape</h2>')
    a('<ul>')
    a('<li><b>Seed to Series C</b> &mdash; Sola, Jetson, Standard Template Labs, Trunk '
      'Tools, Legora, Fonzi AI, Savvy. Nobody stands between you and the client; equity is '
      'real and the title negotiable.</li>')
    a('<li><b>Labs and platforms</b> &mdash; Anthropic, OpenAI, Cohere, ElevenLabs. '
      'Hardest door, best training, and the name keeps working afterwards.</li>')
    a('<li><b>Fintech and the desks</b> &mdash; Ramp, Rippling, Palantir, and Neuberger '
      'Berman&rsquo;s own equities investment technology group. Use the alumni route, not '
      'the front door.</li>')
    a('<li><b>Integrators</b> &mdash; Deloitte, Capgemini. Less learning per month, widest '
      'view of how big companies buy.</li>')
    a('</ul>')

    a('<h2>Where the postings really are</h2>')
    a('<ul>')
    a('<li><b>Wellfound</b> and <b>YC Work at a Startup</b> &mdash; these titles used '
      'honestly, and a founder reads the application.</li>')
    a('<li><b>Built In NYC</b> &mdash; who is funded and hiring here this month.</li>')
    a('<li><b>LinkedIn</b>, only to find the hiring manager &mdash; then one sentence on '
      'their business and one link to a working pilot.</li>')
    a('<li><b>Desk alumni</b> &mdash; a network across funds and fintechs that already '
      'knows you ship.</li>')
    a('</ul>')

    a('<h2>Three moves that change the reply rate</h2>')
    a('<ol>')
    a('<li><b>Attach a number to every pilot.</b> &ldquo;Built an AI workflow&rdquo; is '
      'noise. &ldquo;Cut a six-hour weekly reconciliation to twenty minutes, in production '
      'since March&rdquo; is a hire.</li>')
    a('<li><b>Lead with the business you run.</b> Most candidates have never owned a '
      'P&amp;L. That is the client-facing credential and it cannot be studied for.</li>')
    a('<li><b>Demo, do not describe.</b> Screen-share a running Claude workflow in the '
      'first interview. One live system beats every answer to &ldquo;tell me about a '
      'time.&rdquo;</li>')
    a('</ol>')

    a('<div class="box"><h3>The only failure mode in this phase</h3>'
      '<p>A job that pays well and teaches nothing. If it keeps you configuring tools in '
      'a back room with no client contact, it is the wrong role at any salary. Ask: '
      '<i>how often will I be in front of the customer?</i> If rarely, keep '
      'looking.</p></div>')

    a('</div>')   # close .page

    a('</div>')
    return "\n".join(out)
