# -*- coding: utf-8 -*-
"""Page 3: turn the seat into a firm, then into a product."""

STAGE = [
    ("Months 1&ndash;6", "Master discovery",
     "Real discovery calls, real ROI scoping, real deployments. Log every objection.",
     "You scope an engagement unaided"),
    ("Months 6&ndash;12", "Validate one offer",
     "Sell a fixed-scope <b>Claude Workflow Audit &amp; Deployment</b>, $5K&ndash;$15K, "
     "to two or three clients in <i>one</i> niche.",
     "Three deliveries, a written result each"),
    ("Months 12&ndash;18", "Productise",
     "Standardise into a retainer; a contract engineer wraps the proven workflow as "
     "software.",
     "Recurring revenue covers fixed costs"),
    ("Month 18+", "Scale what is proven",
     "Delivery outsourced. You keep diagnosis and selling, which never commoditise.",
     "The business earns without your hands"),
]


def build():
    out = []
    a = out.append
    a('<div class="page">')
    a('<div class="kicker">Page three &#183; Phases two and three &#183; '
      'Months six to eighteen</div>')
    a('<h1>Turn the Seat Into a Firm, Then Into a Product</h1>')
    a('<p class="sub">A salary is rented income: it stops the day you stop. These eighteen '
      'months exist so you walk out holding something that keeps paying &mdash; a method, '
      'one niche, clients who are yours, and a product with customers before it has a '
      'launch.</p>')
    a('<div class="rule"></div>')

    a('<div class="band">')
    a('<h2>The eighteen months, staged</h2>')
    a('<table><tr><th>Window</th><th>What you are doing</th>'
      '<th>Done looks like</th></tr>')
    for w, ph, doing, done in STAGE:
        a('<tr><td class="role"><span class="num">{}</span><br>{}</td><td>{}</td>'
          '<td>{}</td></tr>'.format(w, ph, doing, done))
    a('</table>')
    a('</div>')

    a('<div class="cols">')

    a('<h2>What you sell, and what you charge</h2>')
    a('<p>Never hours. A <b>fixed-fee diagnostic</b> first: two weeks, flat price, '
      'ending in a document naming the three processes worth automating and what each costs '
      'today. Most buyers take the build straight afterwards, because you quantified their '
      'problem in their own numbers.</p>')
    a('<p>Then a <b>fixed-fee build</b> at $10,000 to $50,000, then a <b>monthly '
      'retainer</b> to run and improve it. The retainer is the asset &mdash; the line that '
      'eventually replaces the salary, which is why the diagnostic is worth selling near '
      'cost.</p>')

    a('<h2>The two niches your history already fits</h2>')
    a('<p>Nobody hires a generalist for this. They hire whoever already speaks the '
      'industry&rsquo;s language, so the first meeting is about the problem and not its '
      'background. You have two of those; most competitors have neither.</p>')
    a('<h3>Boutique finance and asset-management operations</h3>')
    a('<p>Small funds, RIAs, family offices and fintechs drowning in reconciliation, '
      'reporting, diligence memos, compliance review and client correspondence. High value '
      'per hour saved, acute regulatory caution, almost no credible vendors. You spent two '
      'years inside that world &mdash; you know what a reconciliation break is and why '
      'their last vendor failed.</p>')
    a('<h3>Mid-market e-commerce and supply-chain operations</h3>')
    a('<p>Brands between five and a hundred million in revenue still doing catalogue '
      'work, supplier and inventory chaos, service volume, returns and marketing production '
      'by hand. You run one. You have felt those costs with your own money, so you can '
      'price the saving in the first conversation, not the third.</p>')
    a('<p>Pick <b>one</b> for the first year: two niches means two vocabularies and half '
      'the credibility in each.</p>')

    a('<h2>When service becomes software</h2>')
    a('<p>After the same workflow has shipped four or five times you are not guessing at '
      'a product: you know the inputs, the edge cases, the objections and the real return '
      '&mdash; the four things that kill software before launch. That is the moment to hire '
      'a contract developer, or wrap it yourself. A product built from five paid deliveries '
      'has customers on day one; one built from a hunch has a launch.</p>')

    a('<h2>The three assets you walk away with</h2>')
    a('<ol>')
    a('<li><b>A repeatable sales playbook</b> &mdash; how to run discovery, price on value '
      'instead of hourly labour, and turn one-off pilots into retainers.</li>')
    a('<li><b>Vendor-agnostic architecture judgement</b> &mdash; not tied to a tool that '
      'may be obsolete in three years; you can assess any new platform and deploy it '
      'safely.</li>')
    a('<li><b>A network of buyers and builders</b> &mdash; executives who hold budget, and '
      'engineers you can hire on contract when you launch.</li>')
    a('</ol>')

    a('</div>')
    a('<div class="rail"><b class="h">Before month six</b> &mdash; read the '
      'IP-assignment, moonlighting, non-compete and non-solicit clauses and settle any '
      'ambiguity in writing before you take an outside dollar. Never solicit your '
      'employer&rsquo;s clients, reuse their code or data, or build on their time or '
      'equipment. Where contract and plan conflict the contract wins; an employment lawyer '
      'removes the only risk here that could undo the plan.</div>')

    a('<div class="cols">')
    a('<h2>Why the bet still pays in 2031</h2>')
    a('<p>Every forecast in the brief lands in the same place: the scarce resource this '
      'decade is not model quality, which is commoditising, but <i>implementation '
      'capacity</i>. What never commoditises is the person who finds the expensive '
      'failure, stakes their name on the return, and delivers &mdash; because you know '
      'the business, you can build it, and you can be trusted with the client.</p>')

    a('</div>')
    a('<p class="pull"><b>What eighteen months actually buys:</b> a title '
      'that compounds, a salary that funds the build, a written method, one '
      'niche you own, paying clients, and a product with customers before it has a '
      'launch. A sequence, not a gamble, each step paid for by the one before it &mdash; '
      'the only thing missing is the name on the door.</p>')

    a('</div>')   # close .page
    return "\n".join(out)
