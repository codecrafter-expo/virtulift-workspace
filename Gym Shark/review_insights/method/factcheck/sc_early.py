import sys, re
sys.stdout.reconfigure(encoding='utf-8')
sys.argv.append('NOREPORT')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\scrunch-complaints')
from themes import *
rip = SCRE['dur_rip_only']
rr = [r for r in neg if rip.search(STRIP.sub(' ', txt(r)))]
early = re.compile(r"first (time|day|wear|workout)|one wear|once|twice|two wears|couple (of )?(times|wears)|after (\w+ ){0,2}(wear|wash)|within|less than|a few (times|wears)|10 minutes|one hour|put(ting)? them on|didn't even wear|haven't even worn|tried to put")
e=[r for r in rr if early.search(txt(r))]
print(len(e),len(rr))
for r in e:
    t=txt(r); m=early.search(t); m2=rip.search(STRIP.sub(' ',t))
    print(r['review_id'],r['stars'],r['style_name'][:16],'| E:',t[max(0,m.start()-70):m.end()+50],' || R:',m2.group(0))
print('--- crotch list check')
for r in rr:
    if SCRE['rip_crotch'].search(txt(r)):
        t=txt(r); m=SCRE['rip_crotch'].search(t); print(r['review_id'],r['style_name'][:16],'|',t[max(0,m.start()-80):m.end()+50])
print('--- rear list check')
for r in rr:
    if SCRE['rip_rear_scrunch'].search(txt(r)):
        t=txt(r); m=SCRE['rip_rear_scrunch'].search(t); print(r['review_id'],r['style_name'][:16],'|',t[max(0,m.start()-80):m.end()+50])
