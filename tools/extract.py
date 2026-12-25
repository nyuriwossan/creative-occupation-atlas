"""3者の調査結果を、共通の形の1ファイルに写し取る（内容は変えない）。使い方: extract.py <Manus展開先> <Copilot展開先> <Grok基本職業.json> <Grok派生.json> <出力>"""
import json,sys
M,P,G1,G2,OUT=sys.argv[1:]
J=lambda p:json.load(open(p,encoding='utf-8'))
o=[]
def add(**k):o.append(k)
bn={b['id']:b['name'] for b in J(M+'/02_taxonomy_and_base_occupations.json')['base_occupations']}
for b in J(M+'/02_taxonomy_and_base_occupations.json')['base_occupations']:
    add(src='manus',id=b['id'],name=b['name'],reading=b['reading'],en=b['english'],desc=b['description'],reality='',type='基本職業',genres=b['genres'],bases=[])
for x in J(M+'/03_derived_occupation_dictionary.json')['occupations']:
    add(src='manus',id=x['id'],name=x['name'],reading=x['reading'],en=x['english'],desc=x['description'],reality=x['existence'],type=x['item_type'],genres=x['genres'],bases=[bn[i] for i in x['base_occupation_ids']],era=x['era_region'],skills=x['skills'],place=x['workplace'],org=x['organization'],pos=x['social_position'],rel=x['related_names'],story=x['story_use'])
for x in J(P+'/occupation_dictionary.json'):
    add(src='copilot',id=x['職業ID'],name=x['職業名'],reading='',en='',desc=x['仕事内容'],reality=x['実在性'],type=x['項目種別'],genres=x['対応ジャンル'],bases=x['基本職業'],story=x['物語への応用例'])
for x in J(G1)['basic_occupations']:
    add(src='grok',id=x['id'],name=x['name_ja'],reading='',en=x['name_en'],desc='',reality=x['reality'],type=x['type'],genres=[],bases=[])
for s in J(G2)['samples']:
    for i,x in enumerate(s['derived'],1):
        add(src='grok',id=f"P1-{s['basic_occupation']}-{i:02}",name=x['name'],reading='',en=x['name_en'],desc=x.get('work_summary',''),reality=x['reality'],type=x['type'],genres=x['genres'],bases=[s['basic_occupation']],era=x.get('era_region',''))
json.dump(o,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(o),'records')
