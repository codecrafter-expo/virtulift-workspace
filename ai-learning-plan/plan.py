"""What happens on each day. Every printed view is generated from this file."""
import datetime as dt
from lessons import PF, CC, AI, FC, SC, pack, cost
D=dt.date
START=D(2026,12,29); CLIENT_DEADLINE=D(2027,1,28); SCALE_DEADLINE=D(2027,3,29)
CLIENT_START=D(2027,1,25); SCALE_START=D(2027,3,15)
RAMADAN=(D(2027,2,8),D(2027,3,8)); EID=(D(2027,3,9),D(2027,3,10)); LIGHT=(D(2027,3,1),D(2027,3,8)); DST=D(2027,3,14)
CALLS={**{d:'10:00 AM' for d in (D(2027,1,4),D(2027,1,18),D(2027,2,1),D(2027,2,15))},**{d:'6:00 PM' for d in (D(2027,1,11),D(2027,1,25),D(2027,2,8),D(2027,2,22))}}
CHILL={**{d:'10:30 AM' for d in (D(2027,1,2),D(2027,1,16),D(2027,1,30),D(2027,2,13),D(2027,2,27))},**{d:'2:00 PM' for d in (D(2027,1,9),D(2027,1,23),D(2027,2,6),D(2027,2,20))}}

# ---- lessons onto dates ----
def workdays(a,b):
    d=a; o=[]
    while d<=b:
        if d.weekday()!=6: o.append(d)
        d+=dt.timedelta(1)
    return o
LES={}; COURSE={}
def put(days,groups,course):
    assert len(days)==len(groups),(course,len(days),len(groups))
    for d,g in zip(days,groups): LES[d]=g; COURSE[d]=course
put(workdays(D(2026,12,30),D(2027,1,9)),pack(PF,10),'Build Your Portfolio')
put(workdays(D(2027,1,11),D(2027,1,21)),pack(CC,10),'Claude Code')
put([D(2027,1,22)],pack(AI,1),'The AI Partner Model')
def pick(L,a,b): return [(l,cost(l[2])) for l in L[a:b]]
put(workdays(D(2027,1,25),D(2027,1,29)),[pick(FC,0,5),pick(FC,5,11),pick(FC,11,13),pick(FC,13,15),pick(FC,15,17)],'Get Your First Clients')
sc=[]
for l in SC:
    if l[0].startswith('Module 6'): break
    c=cost(l[2])
    if c>120: sc+= [(l[0],f'{l[1]} (part {i} of 2)',l[2]/2,0) for i in (1,2)]
    else: sc.append(l)
put(workdays(SCALE_START,SCALE_DEADLINE),pack(sc,13),'Scale')

# ---- date | short label | today's win | build ; build ; build ----
RAW='''
2026-12-29|Set up|Everything is ready, so tomorrow starts without friction.|Book your AIS+ onboarding call (the one START HERE step still open) ; Make one notes template: key idea, why it matters, how I would use it ; Print this planner and check Fajr and Jumu'ah times with your mosque ; Pack the gym bag and put the phone charger outside the bedroom
2026-12-30|LLMs|You can explain how an LLM works, and when to pick open or closed source, without notes.|Run one real business task through Claude, GPT and Gemini. Record quality, speed and cost in a table ; Write 5 reusable prompts using role, task, context and format
2026-12-31|Data and JSON|You can read any JSON and say what each data type is.|Turn 10 messy order or email records into clean JSON by hand ; Do the same 10 with a prompt, then compare for errors
2027-01-01|APIs and RAG|You can explain what an API call sends and what comes back.|Make one call to a free public API and save the JSON reply ; Label the endpoint, method, headers and status code
2027-01-02|Tokens and context|You can explain why long context costs more and when RAG helps.|Load 5 real documents into a Claude project and ask 10 questions ; Mark each answer right, wrong or invented, and note why
2027-01-04|Agents|Agent Zero is finished.|Draw the same business problem twice: once as a workflow, once as an agent ; Write half a page on privacy, bias and human review that you could show a client
2027-01-05|Personal audit|You have a written list of 20 repeating tasks with minutes per week.|Go back through 2 weeks of calendar, inbox and store admin to find them ; Circle the tasks tied to leads, hiring or payroll
2027-01-06|Score and choose|You know the three tasks most worth automating, by score.|Score all 20 tasks for Impact, Confidence and Ease ; Write the top task as steps a stranger could follow
2027-01-07|Process map|You have the top task mapped from trigger to output.|Draw it: trigger, inputs, each step, the AI step, output ; List every data source it touches and who owns it
2027-01-08|Wireframe|You have a wireframe good enough to build from.|Wireframe your top task alongside the Live Wireframe video ; Write its one-page requirements doc
2027-01-09|Client opportunities|Build Your Portfolio is finished.|Fill in an Opportunity Map for one business you know well ; Practice the live blueprint: 10-minute timer, 3 recorded takes
2027-01-11|AI OS: context|Claude Code knows who you are and what you are working on.|Set up the AIS-OS repo from lesson 7 and finish its onboarding questions ; Write your own CLAUDE.md: priorities, voice, rules
2027-01-12|Connections|Two tools you use daily are connected and tested.|Connect tool 1 and tool 2, then test each with a real request ; Keep keys in .env, and check .env is in .gitignore
2027-01-13|Skills, subagents|One weekly task now runs as a skill.|Build the skill and run it 3 times, fixing it after each run ; Build one subagent for a job that floods your main chat
2027-01-14|Routines|One automation runs on a schedule without you.|Write a self-contained prompt and schedule it as a routine ; Use Run now, read the output and tighten the prompt
2027-01-15|Token control|You can see where your tokens go and have cut the waste.|Check /context, then trim CLAUDE.md and unused MCP servers ; Write your own WAT outline for next week's builds
2027-01-16|Agentic workflows|A research workflow produces a brief you would show someone.|Build the Firecrawl research workflow ; Use it on 3 local businesses you might contact later ; Turn one brief into slides
2027-01-18|GitHub, Trigger.dev|Your first task is deployed to the cloud.|Create a private repo and push your project ; Deploy the test task on Trigger.dev and confirm it ran
2027-01-19|Hosted builds|Portfolio piece 1 is live: the scheduled research agent.|Finish the research agent writing to Google Sheets each morning ; Start piece 2: the webhook report generator
2027-01-20|Lead qualifier|Portfolio piece 2 is live: the webhook report generator.|Finish piece 2 with logging and failure alerts ; Start piece 3: the AI lead qualifier app
2027-01-21|Login, payments|Portfolio piece 3 is live, and Claude Code is finished.|Put the lead qualifier online with login ; Run the security audit and fix what it finds ; Keep Stripe in test mode
2027-01-22|AI Partner Model|You can explain your audit, project and retainer offer in 60 seconds.|Write the offer on one page: problem, stage, outcome ; Set a monthly income target and work back to projects and retainers
2027-01-23|Package portfolio|Three builds are ready to show in a live conversation.|For each build write who it helps, the problem and the result in numbers ; Record a 2-minute walkthrough of each ; Test every demo link on your phone
2027-01-25|START: First Clients|You have started Get Your First Clients, 3 days early.|Write a low-risk first offer: one small, free or discounted project ; Record a Loom solving one specific problem for one real business
2027-01-26|Warm outreach|Your list of 50 warm contacts is written.|List 50 people: family, friends, past colleagues, mosque, suppliers ; Write your DM in the 4-part format and say it aloud 10 times
2027-01-27|Upwork profile|Your Upwork profile is live and leads with proof.|Send the first 10 warm messages ; Publish the profile with your 3 portfolio pieces
2027-01-28|Find jobs|You have sent 20 warm messages and shortlisted 10 good jobs.|Send 10 warm messages ; Save your job filters and shortlist 10 jobs ; Set up the Upwork proposal skill from the lesson
2027-01-29|First proposals|Get Your First Clients is finished, and 3 proposals are out.|Send 3 proposals, each with a short Loom ; Send 10 warm messages
2027-01-30|10 proposals|You have sent 10 proposals in total.|Send 7 more proposals ; Reply to every message received this week
2027-02-01|50 contacted|Everyone on your warm list has heard from you.|Send the last 20 warm messages ; Write the spec for piece 4: an applicant screener (hiring too slow)
2027-02-02|Build piece 4|The applicant screener works on 5 test applications.|Send 5 proposals and 5 follow-ups ; Build the screener's core flow
2027-02-03|Mini audits|Two people have been offered a free mini audit.|Offer 2 mini audits, one process each ; Deploy piece 4 with alerts
2027-02-04|Package piece 4|Portfolio piece 4 is ready to show.|Write its problem, demo and result in numbers ; Send 5 proposals and 5 follow-ups
2027-02-05|Follow-ups|No conversation is left waiting on you.|Follow up with everyone silent for 4 or more days ; Ask 3 friendly contacts who they know that owns a business
2027-02-06|Review numbers|You know which message gets replies.|Count sent, replies and calls, then rewrite the weakest message ; Shop and prep suhoor food for week 1
2027-02-08|Ramadan begins|You kept the new rhythm on day one.|10 outreach actions, then stop ; Test your energy: note your sharpest 2 hours
2027-02-09|Audit template|A one-page mini audit template is ready to reuse.|Template: one process, minutes lost, cost, one fix ; 10 outreach actions
2027-02-10|First mini audit|One real business has a finished mini audit.|Do the audit, for a contact or as practice on a business you know ; 10 outreach actions
2027-02-11|Proposals|You have sent 5 strong proposals.|Send 5 proposals with a Loom ; Send 5 follow-ups
2027-02-12|Follow-ups|Every open thread has a next step.|10 follow-ups ; Give one helpful answer in the AIS+ community
2027-02-13|Mock discovery call|You have heard yourself run a 20-minute discovery call.|Record a mock call with a friend or with Claude as the owner ; Write 5 better questions from the replay
2027-02-15|Agree project 1|One small project is agreed in writing.|Offer it to your warmest lead. No taker? Offer it free to a mosque, charity or friend's business ; Write scope, finish line and what they must supply
2027-02-16|Map it|They have confirmed your process map is right.|Map trigger, data, steps and output with them ; 10 outreach actions
2027-02-17|Build v1|The core flow works once, end to end.|Build version 1 ; 10 outreach actions
2027-02-18|Test v1|Version 1 passes 10 real examples.|Test 10 real cases and log each failure ; 10 outreach actions
2027-02-19|Fix list|The three worst failures are fixed.|Fix the top 3 failures ; 5 follow-ups
2027-02-20|Demo|They have seen it working and told you what to change.|Demo it live and write down their exact words ; Agree what done means
2027-02-22|Improve|Their top three changes are in.|Make the 3 changes ; 10 outreach actions
2027-02-23|Go live|The project is live with alerts.|Add error handling and alerts, then switch it on ; 10 outreach actions
2027-02-24|Measure|You have a before and after number.|Measure minutes saved or leads gained ; 10 outreach actions
2027-02-25|Case study|Your first case study is written.|One page: problem, build, result, quote ; 10 outreach actions
2027-02-26|Ask|You have asked for a testimonial and 2 referrals.|Ask for the testimonial and 2 referrals in one short message ; 5 follow-ups
2027-02-27|Update proof|Your case study leads your portfolio and Upwork profile.|Add the case study to your portfolio and Upwork ; Clear your desk: the last ten nights are expected to start tonight
2027-03-01|Light day|Your best 10 contacts have seen the case study.|10 follow-ups led by the case study
2027-03-02|Light day|You have sent 3 proposals.|3 proposals that open with your result
2027-03-03|Light day|One warm lead has a mini audit.|One mini audit
2027-03-04|Light day|You have sent 3 proposals.|3 proposals
2027-03-05|Light day|Every open thread has been answered.|Follow-ups only
2027-03-06|Light day|You know your February numbers.|Count messages, proposals, calls and projects
2027-03-08|Last fast (expected)|Your inbox is clear before Eid.|Reply to open messages, start nothing new ; Give Zakat al-Fitr before the Eid prayer
2027-03-09|Eid al-Fitr (expected)|Eid Mubarak. No work today.|
2027-03-10|Eid / family|Rest and family. If the moon is sighted a day later, today is Eid.|
2027-03-11|Restart|Your pipeline is moving again.|15 outreach actions ; Write a paid project proposal template with scope, price and timeline
2027-03-12|Follow-ups|Every February contact has a next step.|15 follow-ups ; Finish the proposal template
2027-03-13|Proposals|You have sent 5 proposals with your case study.|Send 5 proposals ; Clocks go forward tonight: set out tomorrow's prayer times
2027-03-15|START: Scale|You have started Scale, 14 days early.|15 outreach actions ; Paid project or proposal work
2027-03-16|Scale: agency model|You can describe the business you are building in one page.|Write the one-page business description ; 15 outreach actions
2027-03-17|Scale: mindset|Your dream outcome is written with a date and a number.|Write the outcome and pin it above your desk ; 15 outreach actions
2027-03-18|Scale: opportunity|You know which path you are on and which you are not.|Write a stop-doing list ; 15 outreach actions
2027-03-19|Scale: formation|Your business setup questions are written down.|List 5 questions for an accountant and 5 for a lawyer ; 10 follow-ups
2027-03-20|Scale: contracts|You have a draft client agreement to get reviewed.|Draft the agreement and mark what a lawyer must check ; 15 outreach actions
2027-03-22|Scale: niche|You have ranked 3 niches using your own evidence.|Rank 3 niches by replies, calls and results so far ; 15 outreach actions
2027-03-23|Scale: choose niche|You have picked a niche to test for 90 days.|Write one sentence: who you help, with what, and the result ; 15 outreach actions
2027-03-24|Scale: presence|Your LinkedIn says who you help and shows proof.|Rewrite the headline and About section ; 15 outreach actions
2027-03-25|Scale: pricing|You have a price sheet for audit, project and retainer.|Write the price sheet ; 15 outreach actions
2027-03-26|Scale: ROI|You can justify a price with an ROI sum.|Work out ROI for your case study ; 10 follow-ups
2027-03-27|Scale: retainers|You have a written retainer offer.|Write what is included, what is not, and the monthly price ; 15 outreach actions
2027-03-29|Day 90|You have reviewed 90 days and written the next 90.|Count builds, conversations, clients and income ; Write the next 90-day plan. Scale continues at Module 6, Outbound Systems
'''
DAY={}
for line in RAW.strip().splitlines():
    d,lab,win,b=line.split('|'); DAY[D.fromisoformat(d)]=dict(label=lab,win=win,build=[x.strip() for x in b.split(' ; ') if x.strip()])

SUN={ # Sunday: what to check, plus the one thing to get ready
'2027-01-03':'Bookmark the 3 tools you use most, ready for the personal audit',
'2027-01-10':'Install or update Claude Code and choose your plan, ready for Monday',
'2027-01-17':'Create free GitHub, Trigger.dev and Vercel accounts, ready for Monday',
'2027-01-24':'Rehearse showing each of your 3 builds in under 3 minutes',
'2027-01-31':'Line up your remaining 20 warm contacts',
'2027-02-07':'Ramadan is expected tomorrow, so Taraweeh may start tonight. Prep suhoor',
'2027-02-14':'Choose who to offer project 1 to',
'2027-02-21':'Write out their feedback as 3 changes',
'2027-02-28':'Plan a light week around the last ten nights',
'2027-03-07':'Set aside Zakat al-Fitr and prepare for Eid',
'2027-03-14':'Clocks went forward today. Reset alarms to the new prayer times',
'2027-03-21':'Pull your outreach numbers, ready to choose a niche',
'2027-03-28':'Gather 90 days of numbers for tomorrow\'s review'}
for k,v in SUN.items(): DAY[D.fromisoformat(k)]=dict(label='Catch up, plan week',win='Nothing is carried into Monday, and the week is planned.',build=['Finish any lesson or build left over from this week',v])

WEEKS=[ # Monday, goal, done by Sunday
('2026-12-28','Understand how LLMs, data, APIs and RAG work.',['Model comparison table','10 records as clean JSON','First API call saved']),
('2027-01-04','Finish Build Your Portfolio and know exactly what to automate.',['20 tasks scored','Process map and wireframe','One Opportunity Map']),
('2027-01-11','Run your own AI operating system in Claude Code.',['CLAUDE.md and context set up','One skill and one subagent','One scheduled routine']),
('2027-01-18','Finish Claude Code and AI Partner Model with 3 builds live.',['3 portfolio pieces online','One-page offer','3 recorded walkthroughs']),
('2027-01-25','Start and finish Get Your First Clients.',['50 warm contacts listed','Upwork profile live','10 proposals sent']),
('2027-02-01','Contact everyone on your list and finish a fourth build.',['50 contacts messaged','Portfolio piece 4 live','2 mini audits offered']),
('2027-02-08','Settle into Ramadan and complete one mini audit.',['Mini audit template','One audit done','One mock discovery call']),
('2027-02-15','Build one small project for a real organization.',['Scope agreed in writing','Version 1 tested','Live demo given']),
('2027-02-22','Put it live, measure it and write the case study.',['Project live with alerts','Before and after number','Case study written']),
('2027-03-01','Last ten nights: worship first, light work only.',['10 case study follow-ups','6 proposals','February numbers counted']),
('2027-03-08','Celebrate Eid, then reopen your pipeline.',['Eid with no work','Proposal template','5 proposals sent']),
('2027-03-15','Start Scale two weeks ahead of the deadline.',['One-page business description','Accountant and lawyer questions','Draft client agreement']),
('2027-03-22','Choose a niche, fix your presence and set your prices.',['90-day niche chosen','LinkedIn rewritten','Price sheet and retainer offer']),
('2027-03-29','Review 90 days and plan the next 90.',['90-day review','Next 90-day plan','Scale Module 6 started'])]
WEEKS=[(D.fromisoformat(a),b,c) for a,b,c in WEEKS]
def phase(d):
    if d==START: return 'Setup'
    if d<=D(2027,1,10): return 'Build Your Portfolio'
    if d<=D(2027,1,21): return 'Claude Code'
    if d<=D(2027,1,24): return 'AI Partner Model'
    if d<=D(2027,1,31): return 'Get Your First Clients'
    if d<SCALE_START: return 'Win your first client'
    return 'Scale'
def days():
    d=START
    while d<=SCALE_DEADLINE: yield d; d+=dt.timedelta(1)
