import sys, re
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')
import final as F
sys.stdout.reconfigure(encoding='utf-8')
r=F.r
H=[x for x in r if F.match('holes',F.txt(x))]
print('holes',len(H),len(r))
ARR=re.compile(r"arrived|received|came\s+(?:with|ripped|damaged|unsewn|defective)|out\s+of\s+the\s+(?:package|bag)|straight\s+(?:out|away)|when\s+i\s+(?:got|opened|received)|upon\s+arrival|on\s+arrival|haven't\s+(?:even\s+)?worn|before\s+i\s+could\s+(?:even\s+)?wear|brand\s+new|defective|faulty|tried\s+them\s+on")
FW=re.compile(r"(?:first|1st|second|2nd|one|1|two|2|three|3|few)\s+(?:time|wear|use|wash|workout|session)s?|worn\s+(?:them\s+)?(?:once|twice)|wore\s+(?:them\s+|it\s+)?(?:once|twice)|within\s+(?:a|one|1|two|2)\s+(?:week|day|hour)|after\s+(?:a|one|1|two|2)\s+(?:week|day)s?")
which=sys.argv[1]
pat=ARR if which=='arr' else FW
hits=[x for x in H if pat.search(F.txt(x))]
print(which,len(hits))
for x in hits:
    t=F.txt(x).replace('\n',' ')
    if len(t)>420:
        m=pat.search(t); s=max(0,m.start()-220); t='…'+t[s:s+420]
    print(x['review_id'],x['stars'],'|',t)
