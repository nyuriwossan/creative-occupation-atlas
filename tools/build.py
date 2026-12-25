"""原稿(source/)から配布データ(data/)を作る。 python3 tools/build.py"""
import json,re,os,sys,collections as C,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parse import parse,ROOT
VERSION='1.0.0';SCHEMA=1
CATS=[l.split('|') for l in '''med|医療・保健|病気やけがを診て、治し、防ぐ仕事
welfare|福祉・介護・保育|暮らしと育ちを支える仕事
edu|教育・学術|教え、調べ、知を伝える仕事
law|法律・司法|法にもとづいて裁き、守る仕事
gov|行政・政治・外交|国や町を動かす仕事
mil|軍事|戦い、備える仕事
safe|治安・警備・救助|人と街の安全を守る仕事
trade|商業・販売|品物を仕入れ、売る仕事
fin|金融・会計|お金を預かり、数え、動かす仕事
office|経営・事務|組織を営み、支える仕事
food|飲食・宿泊・観光|食と旅でもてなす仕事
agri|農林水産・採取|土地と海から恵みを得る仕事
animal|動物・自然環境|生き物と自然に向き合う仕事
build|建築・土木・設備|住まいと街をつくる仕事
craft|製造・工芸・修理|ものを作り、直す仕事
trans|運輸・通信・物流|人と荷と知らせを運ぶ仕事
it|情報・デジタル|情報の仕組みを作り、守る仕事
sci|科学・技術|しくみを解き、使えるようにする仕事
art|芸術・創作|作品を生み出す仕事
media|出版・報道・映像|伝え、広める仕事
ent|芸能・興行|人前で演じ、楽しませる仕事
sport|競技・武芸・勝負|技と勝負に生きる仕事
life|美容・家事・暮らし|身だしなみと日々の暮らしを整える仕事
rel|宗教・儀礼・葬送・占い|祈り、弔い、占う仕事
magic|魔法・術|術や異能をあつかう仕事
status|身分・地位・宮仕え|仕事というより、立場で決まる役どころ
adv|冒険・探索・裏稼業|危険や秘密とともにある仕事'''.split('\n')]
GEN=[('modern','現代'),('hist','歴史'),('wafu','和風'),('chuka','中華風'),('fantasy','ファンタジー'),('wafu_f','和風ファンタジー'),('chuka_f','中華風ファンタジー'),('darkfantasy','ダークファンタジー'),('urban','現代異能・伝奇'),('myth','神話・伝承'),('sf','SF・宇宙'),('near','近未来'),('steam','スチームパンク'),('cyber','サイバーパンク'),('wastes','ポストアポカリプス')]
GID=[g for g,_ in GEN]
# 収録区分 → (実在性, その世界観が本来の舞台, 置き換えても成り立つ世界観, 文化圏)
OLD=['wafu','chuka','fantasy','wafu_f','chuka_f','darkfantasy']
RULE={
'U':('modern',['modern'],['hist']+OLD+['urban','sf','near','steam','cyber','wastes'],''),
'UH':('historical',['hist'],OLD+['steam','sf','wastes'],''),
'G':('historical',['hist'],OLD+['steam','sf'],''),
'E':('modern',['modern'],['hist','fantasy','darkfantasy','urban','sf','near','steam','cyber','wastes'],''),
'EH':('historical',['hist'],['fantasy','darkfantasy','steam'],'west'),
'I':('modern',['modern'],['hist','urban','near','steam','cyber'],''),
'I-':('historical',['hist'],['steam'],''),
'M':('modern',['modern'],['urban','near','cyber'],''),
'MS':('modern',['modern'],['sf','near'],''),
'J':('historical',['hist','wafu'],['wafu_f'],'japan'),
'J+':('modern',['modern','wafu'],['hist','wafu_f','urban'],'japan'),
'W':('historical',['hist'],['fantasy','darkfantasy','steam'],'west'),
'C':('historical',['hist','chuka'],['chuka_f'],'china'),
'A':('historical',['hist'],['fantasy'],'other'),
'Y':('myth',['myth'],['fantasy','darkfantasy'],''),
}
SG={'現代':'modern','現代実在':'modern','歴史':'hist','和風':'wafu','ファンタジー':'fantasy','一般ファンタジー':'fantasy','SF・宇宙':'sf','SF・宇宙文明':'sf','SF':'sf','宇宙':'sf','近未来':'near','神話・伝承':'myth','ダークファンタジー':'darkfantasy','和風ファンタジー':'wafu_f','サイバーパンク':'cyber','現代異能・伝奇':'urban','現代異能':'urban','ポストアポカリプス':'wastes','スチームパンク':'steam','中華風ファンタジー':'chuka_f'}
XFIT={'fantasy':['darkfantasy'],'darkfantasy':['fantasy'],'near':['cyber'],'cyber':['near'],'myth':['fantasy']}
rd=lambda p:[l.rstrip('\n') for l in open(ROOT+'/source/'+p,encoding='utf-8') if l.strip() and not l.startswith('#')]
RAW=json.load(open(ROOT+'/source/raw/surveys.json',encoding='utf-8'))
by=C.defaultdict(list)
for r in RAW:by[r['name']].append(r)
HIST=set(' '.join(rd('historical.txt')).split())
DET={(a:=l.split('|'))[0]:a[1:] for l in rd('details.txt')}
READ=dict(l.split(' ',1) for l in rd('readings.txt'))
REF={(a:=l.split('|'))[0]:a[1:] for l in rd('desc_refs.txt')}  # 説明の内容を確かめた資料
OFF=set(' '.join(rd('official.txt')).split())
GOV={(a:=l.split())[0]:a[1].split(',') for l in rd('genre_override.txt')}
EXC=dict(l.split('|',1) for l in rd('excluded.txt'))
ALSO={(a:=l.split(':',1))[0]:[] for l in rd('also.txt')}
for l in rd('also.txt'):
    a,b=l.split(':',1);ALSO[a]+=b.split()
hira=lambda s:''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in s)
clean=lambda s:re.sub(r'[・\s（）()＝=]','',hira(s))
try:
    from sudachipy import dictionary,tokenizer
    _t=dictionary.Dictionary().create();auto=lambda s:clean(''.join(x.reading_form() for x in _t.tokenize(re.sub(r'（.*?）','',s),tokenizer.Tokenizer.SplitMode.C) if x.part_of_speech()[0] not in('補助記号','空白')))
except ImportError: auto=None
cache_p=ROOT+'/source/readings_auto.json';cache=json.load(open(cache_p)) if os.path.exists(cache_p) else {}
# 定型文の検出：語を伏せたときに同じ形になる「物語への応用例」と、同じ値が並ぶ欄は採用しない
def tpl(r):
    s=r.get('story','')
    for k in sorted([x for x in [r['name'],r.get('place',''),r.get('org',''),r.get('pos','')]+r.get('skills',[])+r['bases'] if x],key=len,reverse=True):s=s.replace(k,'◯')
    return s
TC=C.Counter(tpl(r) for r in RAW if r.get('story'))
VC={k:C.Counter(str(r.get(k)) for r in RAW if r['src']=='manus' and r.get(k)) for k in('place','org','pos','skills')}
LIM={'place':1e9,'org':25,'pos':25,'skills':10}
fams=parse();ids_p=ROOT+'/source/ids.json';IDS=json.load(open(ids_p)) if os.path.exists(ids_p) else {}
canon={};occ={};errs=[];stat=C.Counter();fixlog=[]
for f in fams:
    for it in f['items']:
        n=it['name'];c=it['cls']
        if n in occ:errs.append(('重複定義',n));continue
        if c=='U' and n in HIST:c='UH'
        if c=='E' and n in HIST:c='EH'
        names=[n]+it['alias'];recs=[r for x in names for r in by.get(x,[])]
        for x in names:
            if x in canon:errs.append(('別名の衝突',x,canon[x],n))
            canon[x]=n
        if c=='X':
            reality,cul='fiction','';main=list(it['g'])
            if not main:
                if n in GOV:main=GOV[n]
                else:
                    main=[]
                    for r in recs:
                        for g in r['genres']:
                            q=SG.get(g)
                            if q and q not in main and q not in('modern','hist'):main.append(q)
                    if any('その他架空' in r['genres'] for r in recs) and not main:main=['fantasy']
            if not main:errs.append(('世界観なし',n,it['where']));main=['fantasy']
            fit=[]
            for g in main:fit+=[x for x in XFIT.get(g,[]) if x not in main and x not in fit]
            if 'wafu_f' in main:cul='japan'
            if 'chuka_f' in main:cul='china'
        else:
            reality,main,fit,cul=RULE[c]
            if c=='Y':
                extra=[SG[g] for r in recs for g in r['genres'] if SG.get(g) in('wafu_f','chuka_f')];fit=fit+[g for g in dict.fromkeys(extra)]
        first=next((r for r in recs if r['src']=='manus' and r['type']!='基本職業'),None) or next((r for r in recs if r['src']=='manus'),None)
        d=DET.get(n,['','',''])
        desc,by_='',''
        if d[2]:desc,by_=d[2],'editorial'
        else:
            for r in [r for r in recs if r['name']==n and r['desc']]+[r for r in recs if r['desc']]:
                s=[x+'。' for x in r['desc'].split('。') if x];desc=''.join(s[:1] if len(s)>1 and r['src']=='manus' else s);by_='survey:'+r['src'];break
        if desc and not desc.endswith('。'):desc+='。'
        rdg=READ.get(n) or d[0] or next((r['reading'] for r in recs if r['name']==n and r['reading']),'')
        if not rdg:
            if auto:cache[n]=auto(n)
            rdg=cache.get(n,'')
        rdg=clean(rdg)
        ty=d[1] or next((r['type'] for r in recs if r['name']==n and r['type'] not in('','基本職業')),'') or next((r['type'] for r in recs if r['type'] not in('','基本職業')),'') or '職業'
        ty={'身分・役割':'社会的役割','専門技能':'職業','専門・スタイル':'職業','文化・スタイル':'職業','活動場所':'職業','業務対象':'専門分野','所属組織':'所属形態','所属':'所属形態','社会的立場':'社会的役割'}.get(ty,ty)
        en=next((r['en'] for r in recs if r['name']==n and r['en']),'') or next((r['en'] for r in recs if r['en']),'')
        o=dict(id='',name=n,reading=rdg,en=en,aliases=it['alias'],type=ty,reality=reality,genres=dict(main=sorted(main,key=GID.index),fit=sorted(fit,key=GID.index)),culture=cul,families=[f['id']],categories=[],desc=desc,descBy=by_)
        if first:
            era=first.get('era','')
            if era and c in('J','W','C','A','I-','Y') and not re.search(r'日本を中心に各地域|日本および世界各地|日本ほか$|神話・伝承|伝承世界|神話世界',era):o['era']=era
            for k,l in(('skills','skills'),('place','places'),('org','org'),('pos','position')):
                v=first.get(k)
                if v and VC[k][str(v)]<LIM[k]:o[l]=v
            if first.get('story') and TC[tpl(first)]<3:o['story']=first['story']
            o['_rel']=[x for r in recs for x in r.get('rel',[])]
        hit=[x for x in names if x in OFF]
        srcs=sorted({r['src'] for r in recs})
        o['check']='official-name' if hit else 'fiction' if reality=='fiction' else 'survey' if srcs else 'editorial'
        if hit:o['checkedName']=hit[0]
        if n in REF:o['descRef']=dict(title=REF[n][0],url=REF[n][1])
        o['from']=[[r['src'],r['id']] for r in recs] or [['atlas','supplement']]
        o['_cls']=c;o['_fam']=f;occ[n]=o
        want={'現代実在':'modern','歴史的実在':'historical','神話・伝承':'myth','架空':'fiction'}
        for r in recs:
            if r['name']==n and want.get(r['reality']) and want[r['reality']]!=reality:fixlog.append(dict(name=n,source=r['src'],from_=r['reality'],to=reality))
for k,v in ALSO.items():
    if k not in {f['id'] for f in fams}:errs.append(('ファミリー不明',k));continue
    for n in v:
        t=canon.get(n)
        if not t:errs.append(('also未解決',k,n));continue
        if k not in occ[t]['families']:occ[t]['families'].append(k)
nx=max([int(v[2:]) for v in IDS.values()],default=0)
errs+=[('参照先だけあって職業がない',n) for n in REF if n not in occ]+[('説明だけあって職業がない',n) for n in DET if n not in occ]
for n in occ:
    if n not in IDS:nx+=1;IDS[n]=f'oc{nx:05d}'
    occ[n]['id']=IDS[n]
FC={f['id']:f['cats'] for f in fams}
for o in occ.values():
    o['categories']=list(dict.fromkeys(c for f in o['families'] for c in FC[f]))
    rel=[]
    for x in o.pop('_rel',[]):
        t=canon.get(x)
        if t and t!=o['name'] and t not in rel:rel.append(t)
    o['related']=[occ[t]['id'] for t in rel[:6]]
fout=[]
for f in fams:
    f['_n']=[o for o in occ.values() if f['id'] in o['families']]
    selfn=canon.get(f['name'])
    rep=occ[selfn] if selfn and f['id'] in occ[selfn]['families'] else occ[f['items'][0]['name']]
    rel=[]
    for r in f['related']:
        t=next((x['id'] for x in fams if x['name']==r),None)
        if t:rel.append('family:'+t)
        elif r in canon:rel.append(occ[canon[r]]['id'])
        else:errs.append(('関連未解決',f['id'],r))
    mem={o['id'] for o in f['_n']};rel=[x for x in rel if x not in mem]
    gc={g:sum(g in o['genres']['main'] or g in o['genres']['fit'] for o in f['_n']) for g in GID}
    fout.append(dict(id=f['id'],name=f['name'],reading=clean(f['reading']),desc=rep['desc'],aliases=f['alias'],categories=f['cats'],members=[o['id'] for o in f['_n']],related=rel,counts=dict(all=len(f['_n']),**gc)))
for f in fams:
    pass
used={x for n in canon for x in [n]}
ledger=dict(version=VERSION,records=len(RAW),merged=[],excluded=[])
for r in RAW:
    if r['name'] in canon:
        stat['kept']+=1
        ledger['merged'].append([r['src'],r['id'],r['name'],occ[canon[r['name']]]['id']])
    elif r['name'] in EXC:stat['excluded']+=1;ledger['excluded'].append([r['src'],r['id'],r['name'],EXC[r['name']]])
    else:errs.append(('調査元の項目が行方不明',r['src'],r['name']))
ledger['realityChanged']=fixlog
for o in occ.values():
    for k in list(o):
        if k.startswith('_'):del o[k]
W=lambda p,x,**k:open(ROOT+'/data/'+p,'w',encoding='utf-8').write(json.dumps(x,ensure_ascii=False,**k))
W('categories.json',[dict(id=a,name=b,desc=c) for a,b,c in CATS],indent=1);W('genres.json',[dict(id=a,name=b) for a,b in GEN],indent=1)
L=lambda xs:'[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in xs)+'\n]\n'
open(ROOT+'/data/families.json','w').write(L(fout));open(ROOT+'/data/occupations.json','w').write(L(sorted(occ.values(),key=lambda o:o['id'])));W('ledger.json',ledger,separators=(',',':'))
json.dump(IDS,open(ids_p,'w'),ensure_ascii=False,indent=0);json.dump(cache,open(cache_p,'w'),ensure_ascii=False,indent=0)
W('meta.json',dict(name='創作職業辞典 — Creative Occupation Atlas',version=VERSION,schemaVersion=SCHEMA,families=len(fout),occupations=len(occ),reality=C.Counter(o['reality'] for o in occ.values()),check=C.Counter(o['check'] for o in occ.values())),indent=1)
print('families',len(fout),'occ',len(occ),dict(stat));print('reality',C.Counter(o['reality'] for o in occ.values()));print('check',C.Counter(o['check'] for o in occ.values()));print('desc',C.Counter(o['descBy'] for o in occ.values()));print('realityChanged',len(fixlog));print('story kept',sum('story' in o for o in occ.values()))
print('ERR',len(errs));[print(e) for e in errs[:60]]
