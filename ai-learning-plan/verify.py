"""Independent checks on the finished plan."""
import re, pypdf
from collections import Counter
from schedule import *
check()
# 1. every unfinished lesson before Scale is scheduled exactly once, in order
for L,n in((PF,'Build Your Portfolio'),(CC,'Claude Code'),(AI,'The AI Partner Model'),(FC,'Get Your First Clients')):
    got=[l[1] for d in days() if COURSE.get(d)==n for l,_ in LES[d]]; assert got==[l[1] for l in L if not l[3]],n
# 2. deadlines
assert (CLIENT_DEADLINE-START).days==30 and (SCALE_DEADLINE-START).days==90
assert min(d for d in LES if COURSE[d]=='Get Your First Clients')<=CLIENT_DEADLINE and min(d for d in LES if COURSE[d]=='Scale')<=SCALE_DEADLINE
assert max(d for d in LES if COURSE[d]=='Claude Code')<CLIENT_DEADLINE
assert not any(d.weekday()==6 for d in LES)
# 3. prayer times against a published New York table (al-habib.info, ISNA), minutes; Fajr excluded (17.5 vs 15 degrees)
T={D(2027,1,1):'07:19 12:03 14:22 16:40 18:02',D(2027,1,15):'07:18 12:09 14:35 16:54 18:14',D(2027,1,31):'07:07 12:13 14:51 17:13 18:31'}
for d,row in T.items():
    p=pray(d); ref=[int(x[:2])*60+int(x[3:]) for x in row.split()]; df=[p[k]-v for k,v in zip(('Sunrise','Dhuhr','Asr','Maghrib','Isha'),ref)]; print(d,'minutes vs published:',df); assert max(map(abs,df))<=3
# 4. sleep and study per day
one=dt.timedelta(1); sl=[]
for d in list(days())[:-1]:
    lo=schedule(d)[-1][0]; w=pray(d+one)['Fajr']-60; sl.append((w+1440-lo-60*(d+one==DST),d))
print('sleep available, shortest:',min(sl)[0]//60,'h',min(sl)[0]%60,'on',min(sl)[1],'| nights under 7h30:',sum(x<450 for x,_ in sl))
print('heaviest study days:',sorted(((load(d),str(d)) for d in LES),reverse=True)[:3])
# 5. the PDFs carry the right days
t=[p.extract_text() for p in pypdf.PdfReader('1-daily-planner.pdf').pages]
for d,x in zip(days(),t): assert f'{d:%A}, {d:%B} {d.day}' in x,(d,x[:60])
print('daily pages match dates:',len(t)); print('ALL CHECKS PASSED')
