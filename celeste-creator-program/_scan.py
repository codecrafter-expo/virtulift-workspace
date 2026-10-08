import io, json
import trybe
from message_template import to_code

# 89 DM threads read from /backend/api/channels 2026-10-01. "*" = awaitingBrandReply
# (the creator spoke last). No "*" => the brand spoke last, so we have definitely talked.
CH = """*Kayli H.|*Heather Manahan|*Elisabeth Ross|*Anagricel Santana|Cherie Courson|Mariah Stark|*Evanjalees Dennison|*Ashlee Kamara|*Bethany Blume|Hannah Vasconcelos|Lisa Gollahon|Gabrielle Henry|Bella janee|BrieAnne Savage|Yuleidy Matos Rivera|Esmeralda Guzman|Shwetha Kumar|Yesenia Perez|Jennifer Reuk|Dorina Radanovics|Ayan Adan|Ammie toney|Arcy Lovelace|Juliana Kester|Kate Allan|Brianne Bohrer|Marilyn Ramos|Nayara Karlsson|Nathalie Larsson|Christi|Sarah Meister|Robin Williams|Jennifer Carter|Victoria Rose|Sedef Firat|Elizabeth Daugherty|Ms LJ Hall|Daviona Watson|Kayla Tyson|Mariya Karbanova|Cherise Balala|Madyson Bergendahl|Karola Galindo|*Leah Torres|*Ine Marrero|*Jami Martin|*Nicole Nardo|Katie Davis|Ashly Eikeness|Natasha Gutzwiller|Jenna Artzer|Stacey Ammon|Yasmin Valdivia|Jayanne calloo|Kathleen Soriano|Larissa Merlan|*Brenda rivera|Kimberly Keefe|*Trisha Breese Martin|Angeline Alonso|Abby Reese|Alexa Luckenbach|Hilary Alysse Becerra|Vaepopua Uhatafe|Laura Nunez|Kayla Gillespie|Jenny Keffer|Jenni Rose Dicecco|Jeannette Wright|Fallon scott|Megan Louviere|Tawna Smith|Kristina Vittas|Emma Marie Porter|Kenzie jensen|Yahaira velez|Shirley Barahona|Kia Layton|LaReese Felix|Samantha Zager|Debbie Hill|J F|Connor Matter|Sarah Arold|Brandi Cooper|Jennifer Harding|Gabbi Feasel|MISHKA LINTON VERNON|Arizandy Anne"""

threads = {}
for raw in CH.split("|"):
    raw = raw.strip()
    awaiting = raw.startswith("*")
    threads[raw.lstrip("*")] = awaiting

roster = [c["name"] for c in trybe.get_all("/creators")]
sent = set(io.open("_sent_codes.txt", encoding="utf-8").read().split())

everyone = {}
for n in roster:  everyone[n] = everyone.get(n, {"roster": False, "thread": None})
for n in roster:  everyone[n]["roster"] = True
for n, a in threads.items():
    everyone.setdefault(n, {"roster": False, "thread": None})["thread"] = a

rows = []
for n, v in everyone.items():
    code = to_code(n)
    if v["thread"] is False:            # brand spoke last -> conversation happened
        state = "conversed"
    elif v["thread"] is True:           # creator spoke last
        state = "conversed" if code in sent else "awaiting-first-reply"
    else:
        state = "conversed" if code in sent else "no-thread"
    rows.append({"name": n, "code": code, "state": state,
                 "has_thread": v["thread"] is not None, "on_roster": v["roster"]})

json.dump(rows, io.open("_scan.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
from collections import Counter
print("roster:", len(roster), "| DM threads:", len(threads), "| union:", len(rows))
print(Counter(r["state"] for r in rows))
print("\nNEEDS A MESSAGE (never heard from us):")
for r in rows:
    if r["state"] != "conversed":
        print(f"  {r['state']:22} {r['name'][:26]:28} {r['code']}")
