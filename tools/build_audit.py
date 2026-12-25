"""audit/ のうち、辞書の中身で変わる一覧（04〜06）を作り直す。 python3 tools/build_audit.py"""
import csv,json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=lambda n:json.load(open(f'{R}/data/{n}.json',encoding='utf-8'))
O=J('occupations');F=J('families');G=J('genres');fn={f['id']:f['name'] for f in F};fi={f['id']:i for i,f in enumerate(F)}
RL=dict(modern='現代実在',historical='歴史的実在',myth='神話・伝承',fiction='架空');K=sorted(O,key=lambda o:(fi[o['families'][0]],o['id']))
def W(n,head,rows):
    with open(f'{R}/audit/{n}','w',encoding='utf-8-sig',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(rows)
    print(n,len(rows))
W('04_補完した項目.csv',['職業名','読み','ファミリー','実在性','説明'],[[o['name'],o['reading'],fn[o['families'][0]],RL[o['reality']],o['desc']] for o in K if o['from'][0][0]=='atlas'])
W('05_ファミリー別・世界観別の件数.csv',['基本職業','全件']+[g['name'] for g in G],[[f['name'],f['counts']['all']]+[f['counts'][g['id']] for g in G] for f in F])
W('06_説明がない項目.csv',['職業名','ファミリー','実在性'],[[o['name'],fn[o['families'][0]],RL[o['reality']]] for o in K if not o['desc']])
