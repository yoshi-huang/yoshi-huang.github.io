import re, json, html, base64, collections, random, datetime, sys, hashlib
from pathlib import Path
from course import lessons
import more

lib=Path(__file__).parent
def read(name):return (lib/name).read_text(encoding="utf8")
def orig(name):return (lib/(('before-course-' if name=='複習包.html' else 'original-')+name)).read_bytes().decode('utf8')
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
pack=orig('複習包.html')
source=orig('底稿.html')
m=re.search(r'id="pack">(.*?)</script>',pack,re.S)
sm=re.search(r'id="source">(.*?)</script>',source,re.S)
d=json.loads(m[1]); a=json.loads(sm[1])
assert d['id']=='cn-dec22' and len(d['items'])==121
assert collections.Counter(i['type'] for i in d['items'])==dict(q=58,miss=63)
pages={p['m'][1:]+'.'+str(p['p']):p for p in a['pages']}
files={int(t['id'][1:]):t['name'] for t in a['materials']}
def fileof(z):return int(z.split('.')[0])
def cite(z):
 p=pages[z]
 return dict(file=files[fileof(z)],page=p['p'],**({'printed':p['printed']} if p['printed'] else {}))
def abbr(k):return {10:'L10',11:'L10_1',13:'L12_0',14:'L12_1'}.get(k,files[k].split('_')[0])
def label(z):
 p=pages[z]
 return abbr(fileof(z))+' p.'+str(p['p'])+('（印 '+p['printed']+'）' if p['printed'] else '')
def fileid(n):return n+(n>10)+(n>12)
def seq(r):
 v=list(map(int,r.split('-')))
 return range(v[0],v[-1]+1)
def refs(k,span):return [f'{k}.{p}' for part in span.split(',') for p in seq(part)]
units=[]
seen=collections.Counter()
for f in sorted(lib.glob('??.txt')):
 for row in read(f.name).strip().splitlines():
  if not row:continue
  if row.startswith('#'):
   num,title,goal=row[1:].split('|')
   n=int(num)
   u=dict(key=f'cnL{n:02}',title=title,goal=goal,topic=f'unit{n}',keyword=f'L{n}',steps=[])
   units.append(u)
   continue
  loc,head,path,scene,prompt,answers,why=row.split('|')
  span,p=loc.split('@')
  k=fileid(n)+int(span.startswith('b'))
  span=span.lstrip('b')
  z=f'{k}.{p}'
  ids=refs(k,span); seen.update(ids)
  assert z in ids,(n,head,z)
  parts=answers.split('~')
  if parts[0].startswith('='):
   fields=parts[1:];answer=[parts[0][1:]];tips=['再對照左側的已知條件與單位。'];opts=[]
  else:
   fields=[];opts=parts[:]
   random.Random(137*n+len(u['steps'])).shuffle(opts)
   answer=chr(65+opts.index(parts[0]))
   tips=['' if t==parts[0] else '再想想「'+t+'」和題目的條件怎麼對應。' for t in opts]
  u['steps'].append(dict(head=head,scene=scene,prompt=prompt,options=opts,fields=fields,answer=answer,why=why,
        english='',tips=tips,guide='填入數值，核對推算過程。' if fields else '選出符合圖中條件的答案。',source='自編',path=path.split('>'),z=z,span=span))
expected={z for z in pages if fileof(z)<=15}
assert set(seen)==expected and max(seen.values())==1,(set(seen)^expected,seen.most_common(5))
assert len(units)==13
for u in lessons:
 for i,t in enumerate(u['steps']):
  t['z']=u['refs'].split()[0]
  if u['key']=='ack':t['z']=['6.30','6.35','6.32','6.36'][i]
  if u['key']=='delay':t['z']=['2.31','2.30','2.31','2.40'][i]
  if u['key']=='web':t['z']=['3.28','3.30','3.30','3.28'][i]
  if u['key']=='nat' and i==2:t['z']='9.22'
  if u['key']=='sw':t['z']=['13.42','13.41','13.50','16.5'][i]
  if u['key']=='crc' and i!=3:t['z']='12.16'
  if u['key']=='lpm' and i!=3:t['z']='8.23'
  t['span']=str(pages[t['z']]['p'])
  if t['source']=='原題' and i==3:
   if u['key']=='nat':t['quote']='Does the TCP header stay unchanged as A’s packet crosses the routers?'
   if u['key']=='ack':t['quote']='what happens when ack2 arrives?'
   if u['key']=='sw':t['quote']='What if A and C are in VLAN 1 and B in VLAN 2?'
   t['source']='改編'
  if u['key']=='crc':t['why']=t['why'].replace('000100100','000010010')
allunits=units+lessons
print([len(u['steps']) for u in units],sum(len(u['steps']) for u in units),'steps+',len(lessons)*4,'labs')
if '--list' in sys.argv:
 for u in units:
  print(u['key'],[(t['z'],pages[t['z']]['printed']) for t in u['steps']])
 sys.exit(0)
