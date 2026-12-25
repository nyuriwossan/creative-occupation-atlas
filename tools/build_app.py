"""data/*.json から、画面用の軽い1ファイル data/app.json を作る。--single を付けると、全部入りの dist/index.html も作る"""
import json,os,sys,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=lambda p:json.load(open(f'{R}/data/{p}.json',encoding='utf-8'))
O=J('occupations');F=J('families');G=J('genres');C=J('categories');M=J('meta')
gi={g['id']:i for i,g in enumerate(G)};fi={f['id']:i for i,f in enumerate(F)};oi={o['id']:i for i,o in enumerate(O)}
RL=['modern','historical','myth','fiction'];CK=['official-name','survey','editorial','fiction'];CU=['','japan','china','west','other']
# 別名の読み（検索専用。画面には出さない）。SudachiPyがあれば足りない分を作り、結果を保存しておく
YP=R+'/source/alias_readings.json';Y=json.load(open(YP,encoding='utf-8')) if os.path.exists(YP) else {}
need=sorted({a for x in O+F for a in x['aliases']}-set(Y))
if need:
    try:
        from sudachipy import dictionary,tokenizer
        T=dictionary.Dictionary().create();h=lambda s:''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in s)
        for a in need:Y[a]=re.sub('[・（）()　 ]','',h(''.join(w.reading_form() for w in T.tokenize(a,tokenizer.Tokenizer.SplitMode.C) if w.part_of_speech()[0] not in('補助記号','空白'))))
        json.dump(Y,open(YP,'w',encoding='utf-8'),ensure_ascii=False,indent=0,sort_keys=True)
    except ImportError:print('別名の読みが足りない:',len(need))
hira=lambda s:''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in s)
ay=lambda l:[Y[a] for a in l if a in Y and Y[a] and Y[a]!=hira(a)]
types=sorted({o['type'] for o in O})
def occ(o):
    r=dict(i=o['id'],n=o['name'],y=o['reading'],t=types.index(o['type']),r=RL.index(o['reality']),k=CK.index(o['check']),m=[gi[g] for g in o['genres']['main']],f=[gi[g] for g in o['genres']['fit']],b=[fi[x] for x in o['families']])
    for a,b in(('en','e'),('aliases','a'),('desc','d'),('era','z'),('skills','s'),('places','p'),('org','o'),('position','w'),('story','u'),('checkedName','kn')):
        if o.get(b if False else a):r[b]=o[a]
    if o.get('descRef'):r['sr']=[o['descRef']['title'],o['descRef']['url']]
    if o['culture']:r['c']=CU.index(o['culture'])
    if ay(o['aliases']):r['h']=ay(o['aliases'])
    if o['related']:r['l']=[oi[x] for x in o['related']]
    return r
def mem(f):  # 主な所属の職業を先に、ほかのファミリーから来た職業を後に並べる
    own=[m for m in f['members'] if O[oi[m]]['families'][0]==f['id']];return [oi[m] for m in own+[m for m in f['members'] if m not in set(own)]]
fam=[dict(i=f['id'],n=f['name'],y=f['reading'],a=f['aliases'],h=ay(f['aliases']),d=f['desc'],c=[next(i for i,c in enumerate(C) if c['id']==x) for x in f['categories']],m=mem(f),l=[['f',fi[r[7:]]] if r.startswith('family:') else ['o',oi[r]] for r in f['related']]) for f in F]
app=dict(v=M['version'],types=types,genres=[g['name'] for g in G],gid=[g['id'] for g in G],cats=[c['name'] for c in C],fam=fam,occ=[occ(o) for o in O])
s=json.dumps(app,ensure_ascii=False,separators=(',',':'));open(R+'/data/app.json','w',encoding='utf-8').write(s);print('app.json',len(s.encode())//1024,'KB')
# 中身が変わったときだけ読み直されるよう、index.html の参照に内容の指紋を付ける
import hashlib
ip=R+'/index.html';h=open(ip,encoding='utf-8').read()
for f in('styles/app.css','src/core.js','src/app.js','data/app.json'):
    d=hashlib.sha256(open(f'{R}/{f}','rb').read()).hexdigest()[:8];h,n=re.subn(re.escape(f)+r'(\?v=[0-9a-f]+)?"',f'{f}?v={d}"',h);assert n==1,f
open(ip,'w',encoding='utf-8').write(h)
if '--single' in sys.argv:
    rd=lambda p:open(f'{R}/{p}',encoding='utf-8').read();h=re.sub(r'\?v=[0-9a-f]+"','"',rd('index.html'));h=re.sub(r'<link rel="preload"[^>]*>','',h)
    h=h.replace('<link rel="stylesheet" href="styles/app.css">','<style>'+rd('styles/app.css')+'</style>')
    h=h.replace('<script src="src/core.js" defer></script><script src="src/app.js" defer></script>','')
    body='<script>window.COA_DATA='+s.replace('</','<\\/')+'</script><script>'+rd('src/core.js')+'</script><script>'+rd('src/app.js')+'</script>'
    h=h.replace('</body>',body+'</body>');os.makedirs(R+'/dist',exist_ok=True);open(R+'/dist/index.html','w',encoding='utf-8').write(h);print('single',len(h.encode())//1024,'KB')
