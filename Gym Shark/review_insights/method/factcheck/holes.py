import sys, re, random
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')
import final as F
hits=[x for x in F.r if F.match('holes', F.txt(x))]
print('holes', len(hits))
ARR=re.compile(r"arrived|received|came\s+(?:with|ripped|damaged|unsewn|defective)|out\s+of\s+the\s+(?:package|bag)|straight\s+(?:out|away)|when\s+i\s+(?:got|opened|received)|upon\s+arrival|on\s+arrival|haven't\s+(?:even\s+)?worn|before\s+i\s+could\s+(?:even\s+)?wear|brand\s+new|defective|faulty|tried\s+them\s+on")
FW=re.compile(r"(?:first|1st|second|2nd|one|1|two|2|three|3|few)\s+(?:time|wear|use|wash|workout|session)s?|worn\s+(?:them\s+)?(?:once|twice)|wore\s+(?:them\s+|it\s+)?(?:once|twice)|within\s+(?:a|one|1|two|2)\s+(?:week|day|hour)|after\s+(?:a|one|1|two|2)\s+(?:week|day)s?")
arr=[x for x in hits if ARR.search(F.txt(x))]; fw=[x for x in hits if FW.search(F.txt(x))]
print('arrival',len(arr),'first wears',len(fw),'overlap',len([x for x in arr if x in fw]))
random.seed(3)
print('=== ARRIVAL sample')
for x in random.sample(arr,20):
    t=F.txt(x); m=ARR.search(t); print(x['review_id'],x['stars'],'|',t[max(0,m.start()-110):m.end()+90])
print('=== FIRST WEARS sample')
for x in random.sample(fw,15):
    t=F.txt(x); m=FW.search(t); print(x['review_id'],x['stars'],'|',t[max(0,m.start()-110):m.end()+70])
