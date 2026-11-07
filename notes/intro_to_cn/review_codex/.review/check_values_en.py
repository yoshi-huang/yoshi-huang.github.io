from pathlib import Path
import re,json,itertools as I,ipaddress as ip
from fractions import Fraction
def load(path,key='pack'):
 return json.loads(re.search('id="'+key+'">(.*?)</script>',Path(path).read_text(encoding='utf8'),re.S)[1])
d=load('.review/new-pack.html')
o=load('.review/pre-en-複習包.html')
sd=load('.review/new-src.html','source')
assert len(d['items'])==109 and d['items'][:87]==o['items'] and d['id']==o['id']
assert all(x['id']==y['id'] for x,y in zip(o['topics'],d['topics']))
items={it['id'][1:]:it for it in d['items'][87:]}
assert len(items)==22 and all(x['type']=='q' for x in items.values())
for key,it in items.items():
 assert it['stem'].startswith(key) and len(it['steps'])==3 and it['points'] and it['answer']
 assert it['src']['checked'] and '講義依據' in it['steps'][-1]
 print(key,it['answer'])
def xorrem(s,g):
 n=int(s,2);d=int(g,2)
 while n.bit_length()>=d.bit_length():n^=d<<(n.bit_length()-d.bit_length())
 return n
assert xorrem("1101000","1011")==1 and xorrem("1101001","1011")==0
def matches(addr,pfx):
 return [len(p) for p in pfx if addr.startswith(p)]
assert matches('1011',['','1','1011'])==[0,1,4]
assert matches('1010',['','1','10','1011'])==[0,1,2]
assert [i+1 for i,(a,b) in enumerate(zip('1010','1011')) if a!=b]==[4]
server='198.51.100.4:443'
mapping={'203.0.113.8:6200':'10.0.0.6:3400'}
assert [mapping['203.0.113.8:6200'],'203.0.113.8:6200',server]==[s.split(' = ')[-1] for s in items['E2']['answer'].splitlines()]
sw={}; out=[]
for a,port,dest in [('A',1,'all'),('B',1,'A'),('C',2,'B')]:
 sw[a]=port
 out.append(({sw[dest]} if dest in sw else {1,2,3})-{port})
assert out==[{2,3},set(),{1}]
for cache in [set(),{'font'}]:
 deps={'HTML':set(),'X':{'HTML'},'Y':{'HTML'},'font':{'X'},'image':{'Y'}}
 layers=[]
 while set(deps)-cache:
  batch={k for k,v in deps.items() if k not in cache and v<=cache}
  assert batch
  cache|=batch;layers.append(batch)
 assert len(layers)==3 and 'image' in layers[-1]
a=set(range(1,6)); ack=a-{2,5}
assert a-set(range(1,max(ack)+1))=={5} and a-ack=={2,5} and min(a-ack)==2
def valid(mat):
 return all(sum(row)%2==0 for row in [*mat,*zip(*mat)])
block=[list(map(int,r.split())) for r in items['C4']['stem'].splitlines()[1:5]]
def toggle(mat,cells):
 b=[row[:] for row in mat]
 for i,j in cells:b[i][j]^=1
 return b
possible=[p for p in I.product(range(4),repeat=2) if valid(toggle(block,[p]))]
assert possible==[(1,2)]
corrected=toggle(block,possible)
assert corrected[1][2]==0
for row in I.combinations(range(3),2):
 for col in I.combinations(range(3),2):
  assert valid(toggle(corrected,I.product(row,col)))
assert 12//2==6 and 12//2+3==9
nets=[ip.ip_network('10.4.%d.0/24'%n) for n in range(8,12)]
assert [str(n) for n in ip.collapse_addresses(nets)]==['10.4.8.0/22']
assert [ip.ip_address('10.4.%d.7'%n) in nets[2] for n in (10,11)]==[True,False]
assert sum(sum(v)*2>6 for v in I.product([0,1],repeat=4))==1 and 6//2==3
rows=[r.split() for r in items['C8']['stem'].splitlines()[1:4]]
for length,expected in [('4','C'),('2','A')]:
 rows[0][2]=length
 assert min(rows,key=lambda r:(-int(r[1]),int(r[2]),int(r[3])))[0]==expected
for segments,want in [(['1','2','3','12','23','13'],(6,9)),(['1','2','3','123'],(4,6))]:
 assert (len(segments),sum(map(len,segments)))==want
assert min(k for k in range(1,10) if 2*k>=8+2)==5 and Fraction(2,8+2)==Fraction(1,5)
qs=[['X₁','Y₁'],['X₂']];order=[]
while any(qs):
 used=set()
 for q in reversed(qs):
  if q and q[0][0] not in used:
   used.add(q[0][0]);order.append(q.pop(0))
assert order==['X₂','X₁','Y₁']
rates=[max(r for r in [1,3,6] if r<=w) for w in (5,2)]
assert rates==[3,1] and rates[1]*2/2==1
assert ''.join(c if n>rnd else '-' for rnd in range(2) for c,n in zip('ABCD',[3,0,1,2]))=='A-CD A--D'.replace(' ','')
e=(7*80+112)//8;v=(3*8+abs(e-112))//4
assert (e,v,e+4*v)==(84,13,136)
maps={}
for row in items['D8']['stem'].splitlines()[1:4]:
 r,p,v,op,ov=map(int,re.findall(r'\d+',row));maps[r,p,v]=op,ov
op,ov=maps[1,1,7]
assert (op,ov)==(2,12) and maps[2,5,ov]==(6,8) and maps[1,3,7]==(4,15)
assert sum(x['type']=='q' for x in d['items'])==58
print('PASS · all quantitative checks, references and 87 prior records preserved')
