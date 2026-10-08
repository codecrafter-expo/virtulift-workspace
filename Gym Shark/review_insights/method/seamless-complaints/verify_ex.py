import json, sys, csv
sys.stdout.reconfigure(encoding='utf-8')
h = json.load(open(r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints\final_hits.json'))
r = {x['review_id']: x for x in csv.DictReader(open(r'C:\Users\keita\OneDrive\Desktop\Gym Shark\review_insights\data\seamless_negative_1_3.csv', encoding='utf-8'))}
ex = {
 'see_through': ['1186280838','1144895091','1123116712','1211731593','1184724750','1196414429'],
 'thin_cheap': ['1145688334','1134235180','1224714508','1108237690','1185911090'],
 'holes': ['1200392818','1197659376','1186574724','1197755140','1102365927','1116792594'],
 'pilling': ['1143259495','1203895775','1214822225','1208684616','1223024963','1184724750'],
 'small_tight': ['1112583603','1109679862','1140733369','1215889716','1144053079','1120965210'],
 'big_loose': ['1185706119','1160266457','1137751759','1122346019','1222145995'],
 'camel_crotch': ['1208065017','1127394983','1105567636','1203550278','1217615807'],
 'waistband_roll': ['1150896057','1104126421','1219150339','1143400773','1129316836','1184493708'],
 'length': ['1224801120','1207351665','1158831389','1150900462','1215236006','1117894658'],
 'unflattering': ['1197350341','1199734350','1194126069','1103131517','1161622541'],
 'decline_inconsistent': ['1228372397','1107695517','1173191242','1161219960','1150995967'],
 'fabric_feel': ['1148122743','1198719188','1206928746','1223118187','1139841342'],
}
for k, ids in ex.items():
    for i in ids:
        x = r[i]
        print(k, i, i in h[k], x['style_name'][:22], x['reviewed_product_name'].split(' - ')[-1][:22], x['stars'], '|', (x['title']+' . '+x['text'])[:110].replace('\n',' '))
