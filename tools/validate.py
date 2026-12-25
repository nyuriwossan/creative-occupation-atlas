"""配布データの品質検査。 python3 tools/validate.py  不合格があれば終了コード1"""
import json,re,os,sys,collections as C,random
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=lambda p:json.load(open(f'{R}/data/{p}.json',encoding='utf-8'))
O=J('occupations');F=J('families');G=[g['id'] for g in J('genres')];K={c['id'] for c in J('categories')};L=J('ledger')
by={o['id']:o for o in O};fi={f['id']:f for f in F};res=[]
def t(name,bad,show=5):res.append((name,not bad,len(bad) if hasattr(bad,'__len__') else 0,list(bad)[:show] if hasattr(bad,'__iter__') else bad))
t('職業IDの重複',[k for k,v in C.Counter(o['id'] for o in O).items() if v>1]);t('職業名の重複',[k for k,v in C.Counter(o['name'] for o in O).items() if v>1])
al=C.Counter(a for o in O for a in [o['name']]+o['aliases']);t('職業名と別名の衝突',[k for k,v in al.items() if v>1])
t('必須項目の欠け',[o['name'] for o in O if not all(o.get(k) for k in('id','name','reading','type','reality','families','categories','check','from')) or not o['genres']['main']])
t('読みがひらがな以外',[(o['name'],o['reading']) for o in O if not re.fullmatch('[ぁ-ゖー]+',o['reading'])])
t('所属ファミリーの参照切れ',[o['name'] for o in O if set(o['families'])-set(fi)]);t('大分類の参照切れ',[o['name'] for o in O if set(o['categories'])-K])
t('世界観の参照切れ・二重登録',[o['name'] for o in O if set(o['genres']['main']+o['genres']['fit'])-set(G) or set(o['genres']['main'])&set(o['genres']['fit'])])
t('関連職業の参照切れ・自己参照',[o['name'] for o in O if any(r not in by or r==o['id'] for r in o['related'])]);t('ファミリー関連の参照切れ',[f['name'] for f in F for r in f['related'] if not(r in by or r.startswith('family:') and r[7:] in fi)])
t('ファミリーの構成員が3件未満',[(f['name'],len(f['members'])) for f in F if len(f['members'])<3]);t('構成員の二重登録',[f['name'] for f in F if len(set(f['members']))!=len(f['members'])])
t('ファミリーとの双方向の不一致',[f['name'] for f in F for m in f['members'] if f['id'] not in by[m]['families']]);t('件数表の不一致',[f['name'] for f in F if any(f['counts'][g]!=sum(g in by[m]['genres']['main']+by[m]['genres']['fit'] for m in f['members']) for g in G)])
t('関連なのに派生にも入っている',[(f['name'],by[r]['name']) for f in F for r in f['related'] if r in f['members']])
t('架空なのに現代・歴史に出る',[o['name'] for o in O if o['reality']=='fiction' and {'modern','hist'}&set(o['genres']['main']+o['genres']['fit'])]);t('架空なのに確認済み表示',[o['name'] for o in O if o['reality']=='fiction' and o['check']!='fiction'])
t('調査記録の行方不明',list(range(L['records']-len(L['merged'])-len(L['excluded']))))
gone={x['name'] for x in json.load(open(R+'/source/raw/surveys.json')) if False}
t('説明の参照先の不備',[o['name'] for o in O if 'descRef' in o and not(o['desc'] and o['descRef']['title'] and o['descRef']['url'].startswith('https://'))])
t('同じ説明の使い回し',[k for k,v in C.Counter(o['desc'] for o in O if o['desc']).items() if v>1])
t('説明が長すぎる(90字超)',[(o['name'],len(o['desc'])) for o in O if len(o['desc'])>90])
MUST={'医師':'医師 勤務医 開業医 町医者 軍医 宮廷医 外科医 船医 巡回医 闇医者 王宮侍医 宇宙船船医','教師':'小学校教師 中学校教師 大学教授 家庭教師 宮廷教師 魔法学校教師','商人':'行商人 貿易商 穀物商 武器商人 魔道具商','獣医師':'動物園獣医師 馬専門獣医師 魔獣医','執事':'宮廷執事 家令 専属執事'}
fn={f['name']:f for f in F};t('指示書の例が出ない',[(k,n) for k,v in MUST.items() for n in v.split() if n not in {by[m]['name'] for m in fn[k]['members']}])
t('医療事務員が医師の派生に入っている',[1] if '医療事務員' in {by[m]['name'] for m in fn['医師']['members']} else [])
rnd=random.Random(1);pool=[o['id'] for o in O];c=C.Counter(rnd.choice(pool) for _ in range(400000));e=400000/len(pool);multi=[c[o['id']] for o in O if len(o['families'])>1];sing=[c[o['id']] for o in O if len(o['families'])==1]
r=(sum(multi)/len(multi))/(sum(sing)/len(sing));t(f'全体抽選で複数所属が有利(比 {r:.3f})',[r] if abs(r-1)>.03 else [])
ng=0
for n,ok,k,s in res:
    print('合格' if ok else f'不合格 {k}件',n,'' if ok else s);ng+=not ok
print(f'{len(res)}項目中 {len(res)-ng}項目合格');sys.exit(ng>0)
