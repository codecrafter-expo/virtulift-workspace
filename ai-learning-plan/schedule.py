"""Turns prayer times + a day's study load into a timed schedule. All times are minutes after midnight."""
import datetime as dt, math
from prayer import times
from plan import *
one=dt.timedelta(1)
def up5(m): return -(-m//5)*5
def dn5(m): return m//5*5
def clock(m): m%=1440; return f"{(m//60-1)%12+1}:{m%60:02d} {'AM' if m<720 else 'PM'}"
def short(m): return clock(m)[:-3]
def pray(d):
    t=times(d); c=lambda h:math.ceil(round(h*60,3))
    return dict(Fajr=c(t['fajr']),Sunrise=math.floor(t['sunrise']*60),Dhuhr=c(t['dhuhr'])+2,Asr=c(t['asr']),Maghrib=c(t['maghrib']),Isha=c(t['isha']))
def kind(d):
    if d==START: return 'setup'
    if d in EID: return 'eid'
    if d.weekday()==6: return 'sunday'
    if LIGHT[0]<=d<=LIGHT[1]: return 'light'
    return 'full'
def ramadan(d): return RAMADAN[0]<=d<=RAMADAN[1]
def load(d): return sum(c for _,c in LES.get(d,[]))
TASK="Today's tasks"
def focus(d):
    """three morning focus blocks: (title, minutes)"""
    L=load(d)
    if not L: return [('Outreach',50),('Follow-ups',50),(TASK,50)] if d>=CLIENT_START else [('Build',55)]*3
    n=min(3,math.ceil(L/65)); b=[('Learn',max(40,up5(math.ceil(L/n))))]*n
    return b+[('Outreach' if d>=CLIENT_START else 'Build',50)]*(3-n)
def schedule(d):
    p=pray(d); k=kind(d); R=ramadan(d); fri=d.weekday()==4; S=[]
    F,Dh,A,M,I=(p[x] for x in('Fajr','Dhuhr','Asr','Maghrib','Isha'))
    add=lambda a,b,t,c,n='':S.append((a,b,t,c,n))
    brk=lambda a:(add(a,a+15,'Break','brk'),a+15)[1]
    late=d>=DST
    # before and after Fajr
    if k=='setup': add(F,F+15,'Fajr, then back to sleep','pray')
    elif R: add(F-60,F,'Wake and suhoor','life',f'Finish eating by {short(F-15)}')
    elif k=='eid': pass
    else: add(F-60,F,'Wake and gym','life','40 minutes of training' if k!='sunday' else 'Light session')
    fb=75 if late else 45
    if k=='eid': add(F,F+30,'Fajr','pray'); add(up5(p['Sunrise']+45),up5(p['Sunrise']+45)+120,'Eid prayer' if d==EID[0] else 'Eid prayer, if today is Eid','pray','Confirm the time with your mosque')
    elif k!='setup': add(F,F+fb,"Fajr and Qur'an" if R else 'Fajr, shower, breakfast','pray')
    t=up5(F+fb)
    lunch=60 if R else 75 if late else 45
    dh_t='Dhuhr and nap' if R else 'Dhuhr and lunch'; dl=lunch
    if fri: dh_t="Jumu'ah" if R else "Jumu'ah and lunch"; dl=105
    if k=='full':
        n=0
        for i,(name,m) in enumerate(focus(d)): add(t,t+m,name,name.lower()); t=brk(t+m); n+=1
        rem=Dh-t; work=TASK if d>=CLIENT_START else 'Build'; bn='Client work' if d>=D(2027,2,15) else work
        if rem>=75:
            a=dn5((rem-15)//2); add(t,t+a,bn,'build'); t=brk(t+a); n+=1
        add(t,Dh,bn,'build')
        add(Dh,Dh+dl,dh_t,'pray'); t=up5(Dh+dl); w=A-t
        if w>=75: a=dn5((w-15)//2); add(t,t+a,work,'build'); t=brk(t+a); n+=1; add(t,A,work,'build')
        else: add(t,A-15,'Community and admin','flex'); brk(A-15); n+=1
        add(A,A+15,'Asr','pray'); t=up5(A+15)
        res=60 if R else 0; work=min(M-t-res,115); need=6-n; assert need in(1,2),(d,need)
        fl=work-30-15*need
        if need==2: a=dn5(fl//2); add(t,t+a,'Flex: catch up','flex'); t=brk(t+a); add(t,t+fl-a,'Flex: catch up','flex'); t+=fl-a
        else: add(t,t+fl,'Flex: catch up','flex','Nothing to catch up on? Use it for your own business'); t+=fl
        t=brk(t); end=t+30
        if not R and M-end<20: end=M
        add(t,end,'Close the day','flex','Recall notes, tick off, set tomorrow'); t=end
        if R: add(t,M,'Light gym or walk, then iftar prep','life')
        elif t<M: add(t,M,'Free time','life','Family, errands, a walk')
    elif k=='light':
        for name in('Outreach','Outreach',TASK): add(t,t+45,name,'build' if name==TASK else 'outreach'); t=brk(t+45)
        add(t,Dh,"Rest and Qur'an",'life'); add(Dh,Dh+dl,dh_t,'pray'); add(Dh+dl,A,'Free time','life'); add(A,A+15,'Asr','pray'); add(A+15,M,"Qur'an, du'a, iftar prep",'life')
    elif k=='sunday':
        add(t,t+90,'Catch up','learn','Unfinished lessons first'); t=brk(t+90); add(t,t+60,'Catch up','build','Then unfinished builds'); t=brk(t+60)
        add(t,t+45,'Review and plan the week','flex'); t+=45; add(t,Dh,'Home reset','life','Food, laundry, gym kit')
        add(Dh,Dh+lunch,'Dhuhr and nap' if R else 'Dhuhr and lunch','pray'); add(Dh+lunch,A,'Family and rest','life'); add(A,A+15,'Asr','pray'); add(A+15,M,'Family and rest','life')
    elif k=='eid': add(Dh,Dh+15,'Dhuhr','pray'); add(A,A+15,'Asr','pray')
    elif k=='setup':
        add(600,Dh,'Setup, part 1','build','Book the call, make the notes template'); add(Dh,Dh+45,'Dhuhr and lunch','pray')
        add(Dh+45,A,'Setup, part 2','build','Print, pack, phone out of the bedroom'); add(A,A+15,'Asr','pray'); add(A+15,M,'Free time','life','Rest: tomorrow is a full day')
    # evening
    if R: add(M,M+45,'Maghrib, iftar and dinner','pray'); t=up5(M+45); add(t,t+10,'Meditate','eve'); add(t+10,t+25,'Journal','eve'); add(I,I+90,'Isha and Taraweeh','pray'); e=I+90
    else: add(M,M+15,'Maghrib','pray'); t=up5(M+15); add(t,t+15,'Meditate','eve'); add(t+15,t+35,'Journal','eve'); add(t+35,I,'Dinner and family','life'); add(I,I+15,'Isha','pray'); e=I+15
    nf=pray(d+one)['Fajr']-60
    lo=max(dn5(nf+1440-480-60*(d+one==DST)),up5(e+10)); S.append((lo,None,'Lights out','eve',f'Up at {clock(nf)}' if R else f'Or any time after Isha. Up at {clock(nf)}'))
    return S
def check():
    for d in days():
        S=schedule(d)
        for a,b in zip(S,S[1:]): assert a[1]<=b[0],(d,a,b)
        assert all(x[1] is None or x[1]>x[0] for x in S),(d,S)
        nb=sum(x[2]=='Break' for x in S)
        if kind(d)=='full': assert nb==6,(d,nb)
        if load(d): assert sum(x[1]-x[0] for x in S if x[3]=='learn')>=load(d),(d,load(d))
if __name__=='__main__':
    check(); print('schedule ok')
    for d in(D(2026,12,30),D(2027,1,1),D(2027,1,11),D(2027,2,10),D(2027,3,18)):
        print(d,load(d)); [print('  ',clock(a),b and clock(b),b and b-a,t,'|',n) for a,b,t,c,n in schedule(d)]
