"""前の版（既定は git の HEAD）と比べ、IDが消えたり、別の職業に使い回されたりしていないか確かめる。 python3 tools/check_ids.py [比べる版]"""
import json,subprocess,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ref=sys.argv[1] if len(sys.argv)>1 else 'HEAD'
def old(p):
    r=subprocess.run(['git','-C',R,'show',f'{ref}:{p}'],capture_output=True);return json.loads(r.stdout) if r.returncode==0 else None
new=lambda p:json.load(open(f'{R}/{p}',encoding='utf-8'));a=old('data/occupations.json');b=new('data/occupations.json')
if a is None:print('比べる版がない（初回）');sys.exit(0)
B={o['id']:o for o in b};ng=[]
for o in a:
    n=B.get(o['id'])
    if not n:ng.append(('消えた',o['id'],o['name']))
    elif n['name']!=o['name'] and o['name'] not in n['aliases']:ng.append(('別の職業になった',o['id'],o['name'],n['name']))
F={f['id'] for f in new('data/families.json')};ng+=[('ファミリーが消えた',f['id'],f['name']) for f in old('data/families.json') if f['id'] not in F]
up=[o['name'] for o in b if o['check']=='official-name' and next((x['check'] for x in a if x['id']==o['id']),'official-name')!='official-name']
print('追加',len(B)-len({o['id'] for o in a}&set(B)),'／名称確認済みに上がった',len(up),up[:10]);[print(x) for x in ng];print('不合格' if ng else '合格');sys.exit(bool(ng))
