# -*- coding: utf-8 -*-
"""Page 1: the whole eighteen-month plan on one page."""

FIT = [
    ("Industrial Engineering", "Process diagnosis",
     "You already map a messy operation and find the bottleneck that costs money. That is "
     "the first half of every engagement you will ever sell."),
    ("MS Finance &#183; Neuberger Berman", "Executive trust",
     "CFOs buy AI when somebody speaks payback period, margin and risk &mdash; not model "
     "names. Almost nobody competing for these seats can."),
    ("A store you run yourself", "Proof of execution",
     "Not theory: AI workflows shipped under your own money, with nobody to escalate to."),
]

PATHS = [
    ("1. AI Solutions Consultant / Architect",
     "Discovery, executive selling, ROI modelling, architecture, objections",
     "Very high", "ink",
     "Highest &mdash; you learn to sell $25K&ndash;$100K+ contracts; delivery outsources"),
    ("2. AI Product Manager, applied AI",
     "Customer research, prioritising high-value problems, managing builders",
     "High", "ink",
     "High &mdash; better if the end state is a product rather than a firm"),
    ("3. AI Transformation / BizOps Lead",
     "Internal process audits, change management, cross-department automation",
     "Med-high", "b",
     "Medium-high &mdash; a blueprint for fixing mid-market companies from inside"),
    ("4. No-Code Implementation Specialist",
     "Hands-on tool configuration in Make, n8n, Zapier and agent builders",
     "Low-med", "r",
     "Low &mdash; what most boards push, and the only path here with a shelf life"),
]

PHASES = [
    ("MONTHS 1 &ndash; 6", "Master discovery, on salary",
     "Land the architect seat in New York. Your three Claude workflows become live case "
     "studies in business metrics, and you learn ROI scoping on somebody else&rsquo;s "
     "risk."),
    ("MONTHS 6 &ndash; 12", "Validate one repeatable offer",
     "Nights and weekends, with a written IP carve-out: a fixed-scope Claude Workflow "
     "Audit &amp; Deployment at $5,000&ndash;$15,000, sold to two or three clients in one "
     "niche."),
    ("MONTHS 12 &ndash; 18", "Productise, then leave",
     "Once it has shipped three times and you hold six months of runway, standardise it "
     "into a retainer and bring in a contract engineer to wrap it as software. Leave on a "
     "number."),
]


def build():
    out = []
    a = out.append
    a('<div class="page">')
    a('<div class="kicker">Eighteen months &#183; New York City &#183; '
      'Service first, then software</div>')
    a('<h1>The Build Is Becoming Free. The Diagnosis Never Will Be.</h1>')
    a('<p class="sub">Everyone will tell you the valuable skill is wiring the tools. It '
      'is not: platforms turn over every twelve to eighteen months and the models now write '
      'the workflows. What holds its price for a decade is the person who can sit across '
      'from a CFO, name the process bleeding $400,000 a year, put a payback period on the '
      'fix and be trusted to deliver. Your r&eacute;sum&eacute; is already that '
      'specification.</p>')
    a('<div class="rule"></div>')

    a('<div class="grid3">')
    a('<div><div class="lbl">Where you start</div>'
      '<div class="big">$140&ndash;225K</div>'
      '<div class="small">New York base in the architect seat. Three Claude workflows '
      'already in production are the portfolio; most applicants bring a '
      'certificate.</div></div>')
    a('<div><div class="lbl">The horizon</div>'
      '<div class="big">18 months</div>'
      '<div class="small">Six to learn discovery on salary. Six to sell the same thing '
      'twice yourself. Six to turn it into software.</div></div>')
    a('<div><div class="lbl">What you own at the end</div>'
      '<div class="big">3 assets</div>'
      '<div class="small">A repeatable sales playbook, vendor-agnostic architecture '
      'judgement, a network of buyers and builders &mdash; none of it tied to a '
      'platform.</div></div>')
    a('</div>')

    a('<div class="box"><h3>The one move</h3>'
      '<p>Take the seat that <b>sells the solution</b>, not the seat that configures the '
      'tool. The implementation chair pays quickly, commoditises just as fast, and ends in '
      'hourly freelance delivery. The architect&rsquo;s chair beside it teaches discovery, '
      'ROI modelling, objection handling and contracts worth $25,000 to $100,000 &mdash; '
      'and delivery outsources later, while selling never does. You want client-facing '
      '<i>and</i> technical: this is the seat that fails without both.</p></div>')

    a('<h2>Why your r&eacute;sum&eacute; is the specification, not a compromise</h2>')
    a('<div class="trio">')
    for who, what, why in FIT:
        a('<div><div class="who">{}</div><div class="mid">{}</div>'
          '<div class="tx">{}</div></div>'.format(who, what, why))
    a('</div>')

    a('<h2>The four paths in front of you, ranked by what survives</h2>')
    a('<table><tr><th>Path</th><th>Core skill it builds</th>'
      '<th>5-yr durability</th><th>Long-term business leverage</th></tr>')
    for path, skill, dur, cls, lev in PATHS:
        a('<tr><td class="role">{}</td><td>{}</td>'
          '<td><span class="tag {}">{}</span></td><td>{}</td></tr>'.format(
              path, skill, cls, dur, lev))
    a('</table>')

    a('<h2>Eighteen months, three phases</h2>')
    a('<div class="phase">')
    for ph, wh, tx in PHASES:
        a('<div><div class="ph">{}</div><div class="wh">{}</div>'
          '<div class="tx">{}</div></div>'.format(ph, wh, tx))
    a('</div>')

    a('<p><b>Start this week.</b> Turn the three pilots into one-page case studies with a number on each, then send fifteen applications naming a process you would automate at <i>that</i> company.</p>')
    a('<p class="pull">You want the firm <i>and</i> the product, and consulting first is '
      'not the compromise &mdash; it is the only version that funds itself. Clients pay '
      '$10,000 to $50,000 up front to solve the painful thing, so by the fifth identical '
      'engagement you are packaging a product you have already sold five times.</p>')

    a('<div class="rail"><b class="h">The line that protects all of it</b> &mdash; build '
      'on the <b>method</b>, never the <b>material</b>. Read the IP-assignment, '
      'moonlighting and non-compete clauses before you sign, get the carve-out in writing, '
      'and build what is yours on your own hardware.</div>')

    a('<p class="src">Bands and employers come from the research briefs compiled for this '
      'plan (Forbes Advisor; McKinsey; Morgan Stanley, 2026): an opening range.</p>')
    a('</div>')
    return "\n".join(out)
