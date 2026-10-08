import csv,sys,json
sys.stdout.reconfigure(encoding='utf-8')
R={r['review_id']:r for r in csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig'))}
cites=[
('2a fabric soft','1162420835'),('2a fabric soft','1147314686'),('2a comfort','1146290956'),('2a flattering','1200064100'),('2a fit tts','1164668272'),
('2a favourite','1180378573'),('2a multiple pairs','1197673143'),('2a waistband stays up','1158598137'),('2a squat-proof','1185097420'),
('2a bum lift','1203380854'),('2a bum lift','1148035936'),('2a colour love','1145101415'),
('2b comfort','1178498111'),('2b fit','1122828011'),('2b quality','1217687613'),('2b flattering','1172250301'),('2b repeat','1215528625'),('2b squat-proof','1129841324'),('2b waistband','1126112602'),
('3a runs small','1222494217'),('3a runs small','1219280415'),('3a see-through','1207476990'),('3a see-through','1209827661'),('3a rips (Adapt Camo)','1213339262'),
('3a thin/cheap','1167300464'),('3a new version worse','1201027921'),('3a waistband rolls','1207350398'),('3a unflattering (Power X)','1139260158'),('3a rise/band digs','1215499630'),
('3a scrunch aggressive/flat','1184713321'),('3a camel toe','1210904782'),
('3b see-through','1186280838'),('3b see-through','1144895091'),('3b thin cheap','1145688334'),('3b holes','1200392818'),('3b runs small/waistband digs','1112583603'),
('3b camel toe','1208065017'),('3b changed vs older','1228372397'),('3b waistband rolls','1150896057'),('3b pilling','1143259495'),
('3c TL2.0 loose / Cropped tight','1208310688'),('3c TL2.0 loose / Cropped tight','1121035079'),('3c TSL Short too long','1225544958'),('3c Sport Seamless see-through','1211489068'),
]
for lab,i in cites:
    r=R.get(i)
    if not r: print('MISSING',lab,i); continue
    t=(r['title']+' || '+r['text']).replace('\n',' ')
    print(f"[{lab}] {i} | {r['style_name']} | {r['segment']} | {r['stars']}* | size {r['sizing_1tight_2tts_3loose']} len {r['length_1short_2spot_3long']} sq {r['squat_proof_1to5']} h {r['height']} | {r['reviewed_product_name'][-40:]}\n    {t[:700]}\n")
