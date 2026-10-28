"""Read-only search for 20 additional audience candidates."""
import json
from concurrent.futures import ThreadPoolExecutor
from research import get, OUT

queries=['Running','Jogging','Hiking','Outdoor recreation','Weight training','Strength training','Aerobics','Dance','Barre','Gymshark','Under Armour','Reebok','Puma','New Balance','Nike','Adidas','Spanx','Shapewear','Gap','Target','Kohl','TJ Maxx','Marshalls','Nordstrom','Macy','Amazon Fashion','Online shopping','Travel','Camping','Cycling','Zumba']
with ThreadPoolExecutor(max_workers=4) as pool:
    results=dict(zip(queries,pool.map(lambda q:get('search',{'type':'adinterest','q':q,'limit':12,'locale':'en_US'}),queries)))
(OUT/'additional-interest-search.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
for q,r in results.items():
    print(q,json.dumps([(i['id'],i['name']) for i in r.get('data',[])][:6]),r.get('error',''))
