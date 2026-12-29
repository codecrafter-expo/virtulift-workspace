"""python render.py [1 2 3]  ->  1-daily, 2-weekly and 3-monthly PDFs (all by default). Fails if any page overflows."""
import html, pathlib, sys
from playwright.sync_api import sync_playwright
from schedule import *
import lessons
OUT=pathlib.Path(__file__).parent; e=html.escape
MON=lambda d:f'{d:%B} {d.day}'; mon=lambda d:f'{d:%b} {d.day}'
ln=lambda s:f'{int(round(s))//60}:{int(round(s))%60:02d}' if s>0 else 'read'
hrs=lambda m:f'{m//60} h {m%60:02d}' if m>=60 else f'{m} min'
dayno=lambda d:(d-START).days
BOX='<i class="bx"></i>'
CSS='''
@page{margin:0}*{box-sizing:border-box;margin:0}
:root{--g:#0f5c4a;--t:#eaf2ee;--l:#bbb;--m:#555}
body{font:9.5pt/1.32 "Segoe UI",Arial,sans-serif;color:#111;background:#fff}
.page{width:8.5in;height:11in;padding:.42in .5in .4in;display:flex;flex-direction:column;overflow:hidden;break-after:page}
.land{width:11in;height:8.5in;padding:.36in .42in .32in}
h1,h2,h3,.big{font-family:Bahnschrift,"Segoe UI",sans-serif;font-weight:600;line-height:1.08}
h1{font-size:23pt}h2{font-size:11.5pt;color:var(--g);margin-bottom:3pt}
.bx{display:inline-block;flex:none;width:9pt;height:9pt;border:1pt solid #111;border-radius:1.5pt}
.row{display:flex;justify-content:space-between;align-items:flex-end;gap:14pt}
.sub{color:var(--m);font-size:10pt;margin-top:2pt}
.pr{display:flex;gap:5pt}.pr div{text-align:center;font-size:8pt;color:var(--m)}.pr b{display:block;font-size:10.5pt;color:#111}
.bar{position:relative;height:5pt;background:#e4e4e4;margin:8pt 0 15pt}.bar>i{position:absolute;inset:0 auto 0 0;background:var(--g)}
.bar span{position:absolute;top:7pt;font-size:7.5pt;color:var(--m);transform:translateX(-50%);white-space:nowrap}.bar u{position:absolute;top:-2pt;height:9pt;width:1.2pt;background:#111}
.aim{display:grid;grid-template-columns:1.05fr 1.2fr 1.75fr;border-block:1pt solid #111;margin-bottom:9pt}
.aim div{padding:5pt 9pt 6pt 0}.aim div+div{border-left:.6pt solid var(--l);padding-left:9pt}
.aim small{display:block;color:var(--m);font-size:8pt}.aim .big{font-size:13.5pt}
.two{display:grid;grid-template-columns:3.35in minmax(0,1fr);gap:.28in}.rc{display:flex;flex-direction:column}.rc .lines{flex:1;height:auto;min-height:0;overflow:hidden}.rc .lines p{min-height:19pt}
table{border-collapse:collapse;width:100%}
.s td{padding:1.75pt 4pt;border-bottom:.5pt solid #ddd;vertical-align:top;font-size:9pt}.s td:first-child{width:.86in;white-space:nowrap;color:var(--m);font-variant-numeric:tabular-nums;font-size:8.4pt;padding-top:2.3pt}
.s td:last-child{text-align:right;color:var(--m);width:.42in;font-size:8pt}
.s small{display:block;color:var(--m);font-size:7.8pt;line-height:1.15}
.s .pray{background:var(--t)}.s .pray b{color:var(--g)}.s .brk td{color:var(--m);font-style:italic}.s .brk b{font-weight:400}
.ck{display:flex;gap:6pt;padding:2.6pt 0;border-bottom:.5pt solid #ddd;align-items:flex-start}.ck .bx{margin-top:2pt}.ck span{flex:1}.ck em{font-style:normal;color:var(--m);font-size:8.3pt;white-space:nowrap}
.blk{margin-bottom:9pt}.tot{color:var(--m);font-size:8.5pt;font-weight:400;font-family:"Segoe UI"}
.ft{flex:1;margin-top:9pt;min-height:1.05in;display:flex;flex-direction:column}.jr{flex:1;display:grid;grid-template-columns:1fr 1fr;column-gap:.28in}.jr p{border-bottom:.6pt solid var(--l);font-size:8.6pt;color:var(--m);padding-top:3pt;min-height:28pt}
.lines{display:flex;flex-direction:column;height:100%}.lines p{flex:1;border-bottom:.6pt solid var(--l);font-size:8.3pt;color:var(--m);display:flex;align-items:flex-end;padding-bottom:2pt;min-height:15pt}
/* week */
.land h1{font-size:19.5pt}.wk{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));grid-template-rows:minmax(0,1fr);flex:1;border:1pt solid #111;margin-top:9pt;min-height:0}
.wd{border-left:.6pt solid var(--l);padding:5pt 5pt 3pt;font-size:calc(7.7pt*var(--k,1));line-height:1.2;overflow:hidden}.wd:first-child{border:0}
.wd header{border-bottom:.8pt solid #111;padding-bottom:3pt;margin-bottom:4pt}.wd header b{font:600 12.5pt Bahnschrift}.wd header small{display:block;color:var(--m);font-size:7.6pt}
.wd h3{font-size:1.25em;margin-bottom:2pt}.wd .w{color:var(--g);font-weight:600;margin-bottom:5pt}
.wd .ck{padding:1.5pt 0;gap:3.5pt;border:0}.wd .ck .bx{width:6.5pt;height:6.5pt;border-width:.7pt;margin-top:1.8pt}.wd .ck em{font-size:.94em}
.wd .t{font-weight:600;margin:4pt 0 1pt}.sun{background:var(--t)}
.wf{display:grid;grid-template-columns:1.1fr 1fr 1.5fr;gap:.25in;margin-top:8pt;height:1.02in}
/* month */
.mo{flex:1;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));border:1pt solid #111;margin-top:3pt}
.dn{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));margin-top:9pt;font-size:8.5pt;color:var(--m)}
.c{border:.4pt solid var(--l);padding:4pt 5pt;font-size:8.2pt;line-height:1.22;overflow:hidden;display:flex;flex-direction:column}
.c b{font:600 13pt/1 Bahnschrift}.c .h{display:flex;justify-content:space-between;align-items:baseline;color:var(--m);font-size:7.4pt;margin-bottom:3pt}.c .h b{color:#111}
.c strong{font-size:9pt}.c p{color:var(--m)}.c .wn{color:#111;margin-top:3pt;font-size:7.7pt;line-height:1.18}.c .f{padding-top:2pt;margin-top:auto;font-size:7.2pt;color:var(--m);white-space:nowrap}.out{opacity:.45}
.key{background:var(--g);color:#fff}.key *{color:#fff!important}
/* roadmap */
.g{position:relative;margin:4pt 0 0 1.75in;height:3.95in;border-left:1pt solid #111}
.g .r{position:absolute;height:21pt;background:var(--g);color:#fff}.g .r.o{background:#cfe0d8}.g label{position:absolute;right:calc(100% + 8pt);width:1.7in;text-align:right;font-size:10.5pt;white-space:nowrap;line-height:21pt}
.g .v{position:absolute;top:-1pt;bottom:0;border-left:.5pt solid #ddd;font-size:7.8pt;color:var(--m);padding-left:3pt}.g .x{position:absolute;top:12pt;bottom:0;border-left:1.4pt dashed #111}.g .x span{position:absolute;bottom:-13pt;left:0;transform:translateX(-50%);white-space:nowrap;font-size:8.2pt;font-weight:600}
.ms{display:grid;grid-template-columns:repeat(4,1fr);gap:.2in;margin:26pt 0 13pt;border-block:1pt solid #111;padding:7pt 0}.ms .big{font-size:18pt}.ms p{font-size:9pt}
.th{display:grid;grid-template-columns:1fr 1fr 1fr;gap:.3in}.th p{margin-bottom:5pt;font-size:9.8pt}
.hb{display:grid;grid-template-columns:1.35in 1fr .55in;gap:6pt;align-items:center;font-size:9pt;margin-bottom:4pt}.hb i{display:block;height:9pt;background:var(--g)}
.inv{columns:3;column-gap:.32in;flex:1;column-fill:auto;margin-top:7pt;font-size:7.35pt;line-height:1.2;min-height:0}.inv h2{font-size:10pt;margin:7pt 0 2pt;color:#111;break-after:avoid;border-bottom:1pt solid #111}.inv h3{font:600 8pt "Segoe UI";color:var(--g);margin:4pt 0 1pt;break-after:avoid;display:flex;justify-content:space-between}
.inv p{display:flex;justify-content:space-between;gap:5pt;break-inside:avoid;padding:.4pt 0}.inv h2:first-child{margin-top:0}.i2{font-size:9pt;line-height:1.26}.i2 h2{font-size:12pt}.i2 h3{font-size:9.6pt;margin-top:6pt}.inv p.d{color:#888;text-decoration:line-through}
'''
def ck(t,r=''): return f'<div class="ck">{BOX}<span>{e(t)}</span>'+(f'<em>{r}</em>' if r else '')+'</div>'
def bar(d):
    pos=lambda x:max(0,(x-START).days)/90*100
    marks=''.join(f'<u style="left:{pos(x)}%"></u><span style="left:{pos(x)}%">{t}</span>' for x,t in((CLIENT_START,'First Clients, Jan 25'),(SCALE_START,'Scale, Mar 15')))
    return f'<div class="bar"><i style="width:{pos(d)}%"></i>{marks}</div>'
def longterm(d):
    n=lambda x:f'{(x-d).days}\u00a0day'+('s' if (x-d).days!=1 else '')
    if d<CLIENT_START: return f'Start Get Your First Clients on January 25. {n(CLIENT_START)} to go.'
    if d<SCALE_START: return f'Win your first client. Scale starts March 15, {n(SCALE_START)} away.' if d>CLIENT_START else 'You are starting the First Clients course today, 3 days early.'
    return f'Grow the business with Scale. {n(SCALE_DEADLINE)} left in this plan.' if d<SCALE_DEADLINE else 'Day 90. Choose what the next 90 days are for.'
def week(d):
    m=d-dt.timedelta(d.weekday()); return next((i,w) for i,w in enumerate(WEEKS) if w[0]==m)
def call(d):
    if d in CALLS: return f'AIS+ live Q&A, {CALLS[d]}'.replace(' AM','\u00a0AM').replace(' PM','\u00a0PM')+(' (overlaps your evening: watch the recording)' if 'PM' in CALLS[d] else '')
    if d in CHILL: return f'AIS+ community call, {CHILL[d]}'.replace(' AM','\u00a0AM').replace(' PM','\u00a0PM')
def day_page(d):
    p=pray(d); x=DAY[d]; L=LES.get(d,[]); S=schedule(d); k=kind(d)
    pr=''.join(f'<div>{n}<b>{short(p[n])}</b>{BOX}</div>' for n in('Fajr','Dhuhr','Asr','Maghrib','Isha'))
    rows=''.join(f'<tr class="{c}"><td>{short(a)}{"–"+short(b) if b else ""}</td><td><b>{e(t)}</b>{f"<small>{e(n)}</small>" if n else ""}</td><td>{hrs(b-a).replace(" min","m") if b and b-a<60 else (f"{(b-a)//60}h"+(f"{(b-a)%60:02d}" if (b-a)%60 else "") if b else "")}</td></tr>' for a,b,t,c,n in S)
    R=''
    if L:
        v=sum(max(0,l[2]) for l,_ in L)
        R+=f'<div class="blk"><h2>Learn: {COURSE[d]} <span class="tot">{round(v/60)} min of video, {hrs(load(d))} with notes</span></h2>'+''.join(ck(l[1],f'{ln(l[2])} → {c} min') for l,c in L)+'</div>'
    if x['build']:
        h='Get ready' if k in('setup','sunday') else "Today's tasks" if d>=CLIENT_START else 'Build'
        R+=f'<div class="blk"><h2>{h}</h2>'+''.join(ck(b) for b in x['build'])+'</div>'
    if k=='sunday':
        i,w=week(d); R+='<div class="blk"><h2>Check this week is done</h2>'+''.join(ck(b) for b in w[2])+'</div>'
        if i+1<len(WEEKS): R+=f'<div class="blk"><h2>Next week</h2><p style="margin-bottom:4pt">{e(WEEKS[i+1][1])}</p>'+ck('Read next week\'s daily pages' if d+dt.timedelta(1)<SCALE_DEADLINE else 'Read tomorrow\'s page, the last in this plan')+ck('Move anything unfinished onto a day')+'</div>'
    if k in('full','light'):
        R+='<div class="blk"><h2>Close the day</h2>'+''.join(ck(b) for b in((['Mark today\'s lessons complete in Skool','Write 3 key ideas from memory, notes closed'] if L else ['Log what you sent and who replied'] if d>=CLIENT_START else ['Save your notes and demo links in one place'])+['Choose tomorrow\'s first task']))+'</div>'
    if k=='full': R+='<div class="blk"><h2>Breaks <span class="tot">6 × 15 minutes, away from the screen</span></h2><div style="display:flex;gap:9pt;padding-top:2pt">'+BOX*6+'</div></div>'
    if call(d): R+=f'<div class="blk"><h2>Optional</h2>{ck(call(d))}</div>'
    if k=='eid': R+='<div class="blk"><h2>Today</h2>'+''.join(ck(b) for b in('Eid prayer','Call family','No outreach, no builds'))+'</div>'
    ph=phase(d); i,w=week(d); nl=max(2,round((len(S)*20.5-R.count('class="ck"')*21-R.count('<h2>')*27)/27))
    J=['What did I finish?','What did I learn, in one sentence?','What am I grateful for?','What moves to Sunday?']
    return f'''<section class="page"><div class="row"><div><h1>{d:%A}, {MON(d)}</h1><p class="sub">{"Day "+str(dayno(d))+" of 90" if d>START else "The day before Day 1"} · {e(ph)}{" · Ramadan (expected)" if ramadan(d) else ""}</p></div><div class="pr">{pr}</div></div>{bar(d)}
<div class="aim"><div><small>Long term</small>{e(longterm(d))}</div><div><small>This week</small>{e(w[1])}</div><div><small>{"Today" if k=="eid" else "Today is a win if"}</small><p class="big">{e(x["win"])}</p></div></div>
<div class="two"><table class="s">{rows}</table><div class="rc">{R}<div class="lines"><h2>Notes</h2>{"<p></p>"*nl}</div></div></div>
<div class="ft"><h2>Journal, after Maghrib</h2><div class="jr">{"".join(f"<p>{j}</p>" for j in J)}</div></div></section>'''
def week_page(i):
    m,goal,done=WEEKS[i]; ds=[m+dt.timedelta(j) for j in range(7)]; C=''
    for d in ds:
        if not START<=d<=SCALE_DEADLINE: C+=f'<div class="wd"><header><b>{d:%a} {mon(d) if d.day==1 else d.day}</b><small>&nbsp;</small></header></div>'; continue
        p=pray(d); x=DAY[d]; L=LES.get(d,[])
        C+=f'<div class="wd {"sun" if d.weekday()==6 else ""}"><header><b>{d:%a} {d.day}</b><small>{"Day "+str(dayno(d)) if d>START else "Setup"}</small><small>Fajr {short(p["Fajr"])}, Maghrib {short(p["Maghrib"])}</small></header><h3>{e(x["label"])}</h3><p class="w">{e(x["win"])}</p>'
        if L: C+=f'<p class="t">Learn, {hrs(load(d))}</p>'+''.join(ck(l[1],ln(l[2])) for l,_ in L)
        if x['build']: C+=f'<p class="t">{"Tasks" if d>=CLIENT_START or d.weekday()==6 or d==START else "Build"}</p>'+''.join(ck(b) for b in x['build'])
        if call(d): C+=f'<p class="t">Optional</p><p>{e(call(d).split(" (")[0])}</p>'
        C+='</div>'
    A=[a for d in ds for a in LES.get(d,[])]; v=sum(max(0,l[2]) for l,_ in A)/60; s=sum(c for _,c in A)
    T=f'<p class="big" style="font-size:17pt">{len(A)} lesson{"s" if len(A)!=1 else ""}</p><p>{hrs(round(v))} of video, {hrs(s)} with notes</p>' if A else f'<p class="big" style="font-size:17pt">No new lessons</p><p>{"Short days: worship first, light outreach" if i==9 else "Eid, then outreach and proposals" if i==10 else "Focus: outreach and client work"}</p>'
    last=[d for d in ds if START<=d<=SCALE_DEADLINE][-1]; a=ds[0] if ds[0]>=START else START
    return f'''<section class="page land"><div class="row"><div><p class="sub">Week {i+1} of {len(WEEKS)} · {mon(a)} to {mon(ds[6])} · {e(", then ".join(dict.fromkeys(phase(x) for x in ds if START<x<=SCALE_DEADLINE)))}{" · Ramadan (expected)" if ramadan(ds[2]) else " · Eid (expected)" if EID[0] in ds else ""}</p><h1>{e(goal)}</h1></div><p style="text-align:right;white-space:nowrap">{"First Clients starts Monday,<br>3 days before your deadline." if a==CLIENT_START else e(longterm(a)).replace(". ",".<br>",1)}</p></div>
<div class="wk">{C}</div><div class="wf"><div><h2>Done by Sunday</h2>{"".join(ck(b) for b in done)}</div><div><h2>Planned study</h2>{T}</div><div class="lines"><h2>Sunday review: what worked, what to carry forward</h2><p></p><p></p><p></p></div></div></section>'''
KEY={CLIENT_START:'',CLIENT_DEADLINE:'',SCALE_START:'',SCALE_DEADLINE:'',D(2027,1,9):'',D(2027,1,21):'',EID[0]:''}
def month_page(y,mo):
    a=D(y,mo,1); a-=dt.timedelta(a.weekday()); b=(D(y,mo,28)+dt.timedelta(5)).replace(day=1)-one; b+=dt.timedelta(6-b.weekday()); C=''; d=a
    n=((b-a).days+1)//7
    title={1:'January: finish the portfolio, Claude Code, and start First Clients',2:'February: outreach, Ramadan, and one real project',3:'March: Eid, then Scale'}[mo]
    while d<=b:
        inp=START<=d<=SCALE_DEADLINE
        if not inp: C+=f'<div class="c out"><div class="h"><b>{d.day}</b><span>{d:%b}</span></div></div>'
        else:
            p=pray(d); x=DAY[d]; L=LES.get(d,[]); note={CLIENT_DEADLINE:'Your 30-day deadline',SCALE_DEADLINE:'Your 90-day deadline',RAMADAN[0]:'Expected start, by moon'}.get(d)
            sub=note or (f'{len(L)} lesson{"s" if len(L)!=1 else ""}, {hrs(load(d))}' if L else '')
            C+=f'<div class="c {"key" if d in KEY else "sun" if d.weekday()==6 else ""} {"" if d.month==mo else "out" if mo!=1 or d.month!=12 else ""}"><div class="h"><b>{d.day if d.month==mo else mon(d)}</b><span>{"Day "+str(dayno(d)) if d>START else "Setup"}</span></div><strong>{e(x["label"].replace("START: ","Start "))}</strong><p>{e(sub)}</p><p class="wn">{e(x["win"]) if d.weekday()!=6 else e(x["build"][1])}</p><p class="f">Fajr {short(p["Fajr"])}, Maghrib {short(p["Maghrib"])}</p></div>'
        d+=one
    return f'<section class="page land"><div class="row"><h1>{title}</h1><p class="sub">Dark cells are milestones</p></div><div class="dn">{"".join(f"<span>{x}</span>" for x in("Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"))}</div><div class="mo" style="grid-template-rows:repeat({n},minmax(0,1fr))">{C}</div></section>'
def road():
    X=lambda d:(d-START).days/90*100
    R=[('Build Your Portfolio',D(2026,12,30),D(2027,1,9),''),('Claude Code',D(2027,1,11),D(2027,1,21),''),('AI Partner Model',D(2027,1,22),D(2027,1,24),''),('Get Your First Clients',CLIENT_START,D(2027,1,30),''),('Outreach and first project',D(2027,2,1),D(2027,3,13),''),('Scale',SCALE_START,SCALE_DEADLINE,''),('Ramadan (expected)',*RAMADAN,'o')]
    g=''.join(f'<div class="v" style="left:{X(x)}%">{mon(x)}</div>' for x in(START+one,D(2027,1,11),D(2027,2,8),D(2027,2,22),D(2027,3,8)))
    g+=''.join(f'<div class="r {c}" style="top:{20+i*36}pt;left:{X(a)}%;width:{X(b+one)-X(a) if b<SCALE_DEADLINE else 100-X(a)}%"></div><label style="top:{20+i*36}pt">{n}</label>' for i,(n,a,b,c) in enumerate(R))
    g+=f'<div class="x" style="left:{X(CLIENT_DEADLINE)}%"><span>Day 30 deadline, Jan 28</span></div><div class="x" style="left:100%"><span style="transform:translateX(-100%)">Day 90 deadline, Mar 29</span></div>'
    st=lambda L:sum(cost(l[2]) for l in L if not l[3]); by90=sum(load(d) for d in days() if d>=SCALE_START)
    H=[('Build Your Portfolio',st(PF)),('Claude Code',st(CC)),('AI Partner Model',st(AI)),('Get Your First Clients',st(FC)),('Scale, by Day 90',by90)]
    hb=''.join(f'<div class="hb"><span>{n}</span><i style="width:{m/max(x[1] for x in H)*100}%"></i><b>{m/60:.0f} h</b></div>' for n,m in H)
    pre=[d for d in days() if d<CLIENT_START]; fx=sum(b-a for d in pre for a,b,t,c,n in schedule(d) if b and t.startswith('Flex')); su=sum(b-a for d in pre for a,b,t,c,n in schedule(d) if b and t=='Catch up')
    return f'''<section class="page land"><h1>Your 90 days: both courses start before their deadlines</h1><p class="sub">December 30, 2026 to March 29, 2027</p><div style="height:8pt"></div><div class="g">{g}</div>
<div class="ms"><div><p class="big">Jan 9</p><p>Build Your Portfolio finished</p></div><div><p class="big">Jan 21</p><p>Claude Code finished, 3 builds live</p></div><div><p class="big">Jan 25</p><p>Get Your First Clients starts, 3 days early</p></div><div><p class="big">Mar 15</p><p>Scale starts, 14 days early</p></div></div>
<div class="th"><div><h2>Study time, with notes</h2>{hb}<p style="margin-top:6pt">Based on your ratio: an 8-minute video takes 30 minutes.</p></div>
<div><h2>If you fall behind</h2><p><b>1. Use Flex first.</b> There are {fx//60} hours of it before January 25.</p><p><b>2. Then Sunday.</b> Another {su//60} hours of catch-up over 4 Sundays.</p><p><b>3. Then cut.</b> Live Wireframe is a bonus (2 h 05). Stripe and the n8n frontend can wait (1 h 20).</p><p>Never cut sleep, prayer or the one win for the day.</p></div>
<div><h2>Check these with your mosque</h2><p><b>Fajr.</b> Times are for New York City at 15° (ISNA). Some timetables use 17.5°, about 12 minutes earlier.</p><p><b>Jumu'ah.</b> Fridays keep 1 h 45 free from Dhuhr.</p><p><b>Ramadan and Eid.</b> February 8 and March 9 are expected dates and may move by a day.</p></div></div></section>'''
def inventory(courses,title,cls=''):
    h=''
    for n,L in courses:
        v=sum(l[2] for l in L if l[2]>0); h+=f'<h2>{n}: {sum(l[2]>0 for l in L)} videos, {hrs(round(v/60))}</h2>'; s=None
        for l in L:
            if l[0]!=s: s=l[0]; h+=f'<h3><span>{e(s)}</span><span>{ln(sum(x[2] for x in L if x[0]==s and x[2]>0))}</span></h3>'
            h+=f'<p class="{"d" if l[3] else ""}"><span>{e(l[1])}</span><span>{ln(l[2])}</span></p>'
    return f'<section class="page land"><div class="row"><h1>{title}</h1><p class="sub">Minutes and seconds, read December 29, 2026.{"" if cls else " Struck through means done."}</p></div><div class="inv {cls}">{h}</div></section>'
JS='''()=>[...document.querySelectorAll('.page,.wd,.c,.inv,.rc,.rc .lines')].map((x,i)=>[x.scrollHeight-x.clientHeight,x.scrollWidth-x.clientWidth,x.className,(x.querySelector('h1,b')||{}).textContent]).filter(x=>x[0]>1||x[1]>1)'''
FIT='''()=>document.querySelectorAll('.wk').forEach(w=>{const c=[...w.querySelectorAll('.wd')],ok=()=>c.every(x=>x.lastElementChild.getBoundingClientRect().bottom<=x.getBoundingClientRect().bottom-10&&x.scrollWidth<=x.clientWidth)&&[...w.querySelectorAll('.ck em')].every(m=>m.getBoundingClientRect().right<=m.closest('.wd').getBoundingClientRect().right-6);for(let k=1.04;k<=1.42;k+=.02){w.style.setProperty('--k',k);if(!ok()){w.style.setProperty('--k',k-.02);break}}})'''
def main():
    check()
    jobs={'1-daily-planner':(''.join(map(day_page,days())),False,91),'2-weekly-calendar':(''.join(map(week_page,range(len(WEEKS)))),True,len(WEEKS)),'3-monthly-and-90-day-map':(road()+''.join(month_page(2027,m) for m in(1,2,3))+inventory((('Build Your Portfolio',PF),('Claude Code',CC),('The AI Partner Model',AI),('Get Your First Clients',FC)),'Every video before your first client')+inventory((('Scale',SC),),'Every video in Scale','i2'),True,6)}
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome')
        for n,(body,land,want) in jobs.items():
            if len(sys.argv)>1 and n[0] not in sys.argv[1:]: continue
            pg=b.new_page(); pg.set_content(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>{n}</title><style>{CSS}</style>{body}'); pg.emulate_media(media='print')
            pg.evaluate(FIT); bad=pg.evaluate(JS); print(n,'overflow:',bad or 'none')
            pg.pdf(path=str(OUT/f'{n}.pdf'),width='11in' if land else '8.5in',height='8.5in' if land else '11in',print_background=True)
            import pypdf; c=len(pypdf.PdfReader(str(OUT/f'{n}.pdf')).pages); print('   pages',c,'expected',want); 
        b.close()
if __name__=='__main__': main()
