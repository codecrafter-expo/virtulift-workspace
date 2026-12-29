"""Every lesson in the five AIS+ courses with its video length in seconds (read 2026-12-29).
Negative seconds = text-only lesson, minutes of reading. Last field: 1 = already completed."""
# (section, title, seconds, done)
def sec(name, rows): return [(name,)+r for r in rows]
PF=sec('Why you need a portfolio',[('It All Starts with Your Portfolio',473,1),("Why You Don't Need a Niche Yet",474,1),('What Businesses Are Happy to Pay For',670,1),('Your Path to a Client-Ready Portfolio',508,1),('What a Client-Ready Portfolio Looks Like',483,1)])+\
sec('Agent Zero: AI foundations',[('Welcome to Agent Zero',200,1)])+\
sec('Large language models',[('Introduction to Artificial Intelligence',732,1),('Understanding LLMs',570,0),('Popular LLMs',650,0),('Open Source vs. Closed Source Models',710,0),('Prompt Engineering for LLMs',610,0),('Module Summary: LLMs',-10,0)])+\
sec('Data foundations',[('What is Data?',555,0),('Data Types',686,0),('What is JSON?',658,0),('Data Processing',451,0),('Module Summary: Data Foundations',-10,0)])+\
sec('APIs & HTTP requests',[('APIs & HTTP Requests Overview',636,0)])+\
sec('RAG & vector databases',[('What is RAG?',420,0),('What are Vector Databases?',487,0),('Vector Embeddings',427,0),('Vector Dimensions',765,0),('Real World Applications',616,0),('Tokenization & Text Processing',738,0),('OpenAI Tokenizer',169,0),('Context Windows',398,0),('Module Summary: RAG & Vector Databases',-10,0)])+\
sec('ChatGPT to autonomous agents',[('What is Modern AI?',422,0),('Understanding AI Workflows',659,0),('Understanding AI Agents',727,0),('AI Voice Agents',281,0),('Ethical AI',673,0)])+\
sec('10 Hours to 10 Seconds: intro',[('10 Hours to 10 Seconds V2 (read)',-5,0),('Course Overview',432,0),('The AI Bubble? (video in the linked post)',839,0)])+\
sec('Phase 1: Find your personal leverage',[('The Time Lens: Reclaiming Your Calendar',363,0),('The Personal Audit',409,0),('The Income Lens: Your Growth Flywheel',336,0),('The Step-by-Step Test (Delegation-Ready Filter)',582,0),('Scoring with ICE (Personal)',683,0),('End of Phase 1',86,0)])+\
sec('Phase 2: Mapping the steps',[('Intro to Process Mapping',676,0),('Identifying Workflow Triggers',457,0),('Data Sources and Transformation',618,0),('Integrating AI',652,0),('Wireframing (video in the linked post)',606,0),('Intro to Context Engineering',792,0),('Bonus: Live Wireframe (video in the linked post)',2033,0)])+\
sec('Phase 3: Finding opportunities for clients',[('Intro to Phase 3',157,0),('The Time Lens for Businesses',318,0),('The Income Lens for Businesses',219,0),('The SOP Audit: Inventory vs. Creation',302,0),('Scoring Before Mapping (The Business ICE)',179,0),('The Live Blueprint: Mapping in the Room',346,0),('Should You Charge for the Opportunity Map?',885,0),('Congratulations! You Made It',51,0)])
CC=sec('Phase 1: AI operating system',[('Claude Code: Time to Build (read)',-5,0),('1. Introduction',118,1),('2. Mindset',251,0),('3. Installing Claude Code',378,0),('4. Prompting',328,0),('5. Tokens + Models',298,0),('6. CLAUDE.md and the .claude Folder',716,0),('7. Context',1047,0),('8. Connections',925,0),('9. APIs and .env',1053,0),('10. Capabilities',163,0),('11. Skills',1341,0),('12. Subagents',1671,0),('13. Cadence',151,0),('14. Routines + Deploying',2311,0),('15. Token Management',1769,0)])+\
sec('Phase 2: Mastering Claude Code',[('1.1 Phase Two Intro',84,0),('1.2 Understanding Agentic Workflows',247,0),('1.3 The WAT Framework',374,0),('1.4 First Agentic Workflow',599,0),('1.5 Introduction to MCP Servers',229,0),('1.6 Research Workflow: Firecrawl MCP',461,0),('1.7 Skills',334,0),('1.8 Skills in Action',357,0),('1.9 Slide Deck Generator',351,0),('1.10 Token Management',405,0),('1.11 Personal Challenge + Final Tips',254,0),('1.12 Phase Two Recap',98,0)])+\
sec('Phase 3: Hosting & deployment',[('1.1 Welcome & Recap',283,0),('1.2 The Agentic Gap',303,0),('1.3 GitHub',982,0),('1.4 Trigger.dev',769,0),('1.5 Secrets Management',560,0),('1.6 Masterclass: Scheduled Research Agent',1126,0),('1.7 Masterclass: Webhook Report Generator',968,0),('1.8 Error Handling',348,0),('1.9 Your Challenge',135,0),('1.10 Wrap Up',152,0)])+\
sec('Phase 4: Building frontends',[('1.1 Intro: Building Frontends',96,0),('1.2 The Mental Model to Building Apps',241,0),('1.3 Frontend Tips',268,0),('1.4 Build My First AI Lead Qualifier App',1343,0),('1.5 Authentication & Security Audit',728,0),('1.6 Integrate Stripe Payments',622,0),('1.7 Build a Frontend for Your n8n Workflow',635,0),('1.8 Wrap Up',86,0)])
AI=sec('The AI Partner Model',[('The Biggest Wealth Event of Your Life',348,0),('Get Paid Big as an AI Transformation Partner',335,0),('The Three Ways AI Creates Profit',652,0),("You Don't Need Tech Skills. You Need Clear Thinking",321,0),('Earn Consistently Without Chasing Clients',251,0),('How to Go from Zero to $10,000 a Month',354,0)])
FC=sec('How to get your first client',[('Why Your First Client Is the Hardest',485,0),('The Only 4 Ways to Get Clients',456,0),('Cold vs Warm Outreach',468,0),('The Retainer Trajectory',540,0),('Your Action Plan',415,0)])+\
sec('Warm outreach',[('The Fastest Path to Your First Client',445,0),('Creating Your Outreach List',384,0),('What to Say in Your DMs',310,0),('How to Get People on a Discovery Call',334,0),('Use Mini Audits to Build Trust',399,0),('Use the Rule of 100 to Book Your First Call',466,0)])+\
sec('Upwork',[('Why Upwork Makes It Easier to Get Clients',330,0),('Optimizing Your Upwork Profile',661,0),('How to Find High-ROI Jobs to Bid On',737,0),('Job Proposals: A Proven Framework',614,0),('Build Trust with a Loom Video',393,0),('Submit Your First 10 Proposals',271,0)])
SC=sec('One Person AI Automation Agency',[('What Is a One Person AI Agency?',165,0),('Phase 2 of AI Agencies',3574,0)])+\
sec('Module 0: Mindset',[('Your Dream Outcome',600,0),('The Transition Curve',410,0),('Accountability & Discipline',436,0),('Designing Habits & Weekly Planning',409,0),('Reps > Outcomes',310,0),('My Systems',708,0)])+\
sec('Module 1: The AI opportunity',[('The Automation Landscape',665,0),('The Blue Ocean',682,0),('Different Paths',440,0)])+\
sec('Module 2: Business formation',[('What Is an LLC?',568,0),('Banking & Taxes',669,0),('Contracts & Legal Protection',1126,0),('Invoicing & Getting Paid',584,0),('My Tech Stack',817,0),('My Secret for 10x Productivity',87,0)])+\
sec('Module 3: Niche selection',[('Why Niching Down Matters',510,0),('Market Research Methods',571,0),('A Good Niche',543,0),('Choosing Your Niche',535,0)])+\
sec('Module 4: Online presence',[('Your Presence Matters',692,0),('Business Branding',739,0),('Your Website & Portfolio',575,0),('Optimizing LinkedIn',778,0)])+\
sec('Module 5: Packaging & pricing',[('Why Pricing Is Everything',429,0),('Pricing Models Explained',736,0),('The ROI Formula',598,0),('Packaging & Anchoring',509,0),('Retainers & Maintenance',544,0),('Avoiding Pricing Pitfalls',578,0),('Advanced Pricing & Retainers',2512,0)])+\
sec('Module 6: Outbound systems',[('Outreach Foundations',418,0),('Setting Objectives',371,0),('Cold Outreach Systems',749,0),('Crafting & Sending Messages',809,0),('Case Study: $500k with Cold Email',2204,0),('Conversations & Converting',676,0),('Fiverr & Upwork',517,0)])+\
sec('Module 7: Discovery & sales',[('The Role of Discovery',1143,0),('L.R.P Discovery Framework',2476,0),('Discovery Breakdown Example',385,0),('Scoping Out Projects',761,0),('From Call to Proposal',682,0),('Building Your Sales Rhythm',793,0)])+\
sec('Module 8: Client onboarding',[('Partnership Kickoff',547,0),('Client Portal Setup',497,0),('Collecting Data',796,0),('n8n Licenses for Hosting',420,0),('Testing & QA',494,0),('Delivering n8n Projects',1308,0)])+\
sec('Module 9: Sustainable lead flow',[('7 Lead Engines',1244,0),('The Relationship Engine',838,0),('The Event Engine',912,0),('Finding Constraints and Hiring',1385,0)])+\
sec('Subs to Sales',[('Why Content Matters',1132,0),('Identifying Your ICP',696,0),('YouTube Strategy and Positioning',1220,0),('Creating Thumbnails',653,0),('YouTube Conversion Process',996,0),('YouTube Tech & Tool Stack',1207,0),('Content Monetization',1227,0),('Ideation',401,0),('Systems to Achieve Your Goals',708,0)])
def cost(s): # minutes of watch + notes at the user's 8 -> 30 ratio
    return -s if s<0 else max(5,round(s/60*3.75/5)*5)
def pack(ls,n):
    import functools
    ls=[l for l in ls if not l[3]]; c=[cost(l[2]) for l in ls]; P=[0]
    for x in c:P.append(P[-1]+x)
    @functools.lru_cache(None)
    def f(i,k):
        if k==0: return (0,()) if i==len(c) else (1e18,())
        return min(((P[j]-P[i])**2+f(j,k-1)[0],((i,j),)+f(j,k-1)[1]) for j in range(i+1,len(c)+1)) if i<len(c) else (1e18,())
    return [[(l,cost(l[2])) for l in ls[a:b]] for a,b in f(0,n)[1]]
