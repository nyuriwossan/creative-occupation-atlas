import re,glob,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def parse():
    fams=[];cur=None
    for f in sorted(glob.glob(ROOT+'/source/families/*.txt')):
        for n,l in enumerate(open(f,encoding='utf-8'),1):
            l=l.strip()
            if not l: continue
            if l.startswith('# '):
                i,name,yomi,cats,alias=[x.strip() for x in l[2:].split('|')]
                cur=dict(id=i,name=name,reading=yomi,cats=cats.split(','),alias=alias.split(),items=[],related=[]);fams.append(cur);continue
            k,_,rest=l.partition(' ');names=rest.split()
            if k=='R': cur['related']+=names;continue
            cls,_,g=k.partition(':')
            for w in names:
                a=w.split('=');cur['items'].append(dict(name=a[0],alias=a[1:],cls=cls,g=g.split(',') if g else [],where=f'{os.path.basename(f)}:{n}'))
    return fams
