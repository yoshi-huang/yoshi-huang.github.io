from rounds1221 import new,parents,original
from ipaddress import ip_interface
from itertools import product
from collections import deque,Counter
from fractions import Fraction
from math import inf
byq={x['id'][1:]:x for x in new}
assert len(byq)==16
assert set(parents.values())=={x['ref'] for x in original['items'] if x['type']=='miss' and x['verdict'] not in ['對','对']}|{'q4','q10','q15'}
older={x['id']:x for x in original['items']}
for letter in 'AB':
 assert sum(1 for l,k in parents.items() if l[0]==letter and (int(k[1:])<=7 or int(k[1:])>=15))==5
def check(label,*vals):
 ans=byq[label]['answer']
 for v in vals:assert str(v) in ans,(label,v,ans)
 print(label,'OK',*vals)
net=ip_interface('172.16.5.158/27').network
hosts=list(net.hosts())
check('A1',net.network_address,net.broadcast_address,hosts[0],hosts[-1],net.num_addresses,len(hosts))
n={'C':299,'S':899}
seq=[]
for side,count in zip('CSCCSC',[1,1,0,18,7,0]):
 seq.append((n[side],n['C' if side=='S' else 'S']))
 n[side]+=count
check('A2',*[seq[i] for i in (2,4,5)],'300–317','900–906')
tables={'S1':{},'S2':{}}
edges={'S1':['A','B','S2'],'S2':['S1','C','D']}
trace=[]
def frame(node,prev,src,dst):
 ports=edges[node]
 seen=tables[node]
 pin=ports.index(prev)+1
 seen[src]=pin
 out=[i+1 for i,n in enumerate(ports) if n!=prev and (dst not in seen or seen[dst]==i+1)]
 trace.append(node+' learns '+src+'→'+str(pin)+', sends on {'+','.join(map(str,out))+'}')
 for k in out:
  if ports[k-1] in edges:frame(ports[k-1],node,src,dst)
frame('S1','A','A','*')
frame('S2','C','C','A')
frame('S1','B','B','A')
assert len(trace)==5
check('A3',*trace,'S2 –','No.')
deps=[[],[0],[0],[0],[3]]
def tim(keep,pipe):
 t=int(keep)
 end=[]
 for needs in deps:
  t=max([end[i] for i in needs]+[int(keep)]) if pipe else t
  t+=1+(not keep)
  end.append(t)
 return max(end)
check('A4',*(str(tim(a,b))+' RTTs' for a,b in [(0,0),(1,0),(1,1)]))
edges='SA3 SB9 AB2 AC8 AD10 BC2 BD5 CD1'.split()
vs='SABCD'
direct={(i,j):0 if i==j else inf for i in vs for j in vs}
for e in edges:
 a,b=e[:2]
 direct[a,b]=direct[b,a]=int(e[2:])
curr=direct.copy()
def vect():
 return str(tuple(curr['S',j] for j in vs[1:])).replace('inf','∞')
vectors=[vect()]
for _ in vs:
 curr={(i,j):min(direct[i,k]+curr[k,j] for k in vs) for i in vs for j in vs}
 vectors.append(vect())
def paths(v,path,c):
 if v=='D':yield c,path
 for t in vs:
  if t not in path and direct[v,t]<inf: yield from paths(t,path+t,c+direct[v,t])
cost,path=min(paths('S','S',0))
assert cost==curr['S','D']
check('A5',vectors[0],vectors[1],vectors[-1],'–'.join(path),', '.join(sorted(vs,key=lambda t:curr['S',t])))
check('A6','True.', 'interface '+str({'E':4}[{'X':'E'}['X']]))
got={1,2,4,5,6}
rxs=[set(range(1,max(got)+1)),got]
bases=[next(i for i in range(1,8) if i not in rx) for rx in rxs]
check('A7','base '+str(bases[0]),'base '+str(bases[1]),'no retransmission','only packet 3')
check('A8','integrity','authenticate','binds','no confidentiality')
nat={5001:('10.0.0.1',3345),5002:('10.0.0.2',3345)}
check('B1','138.76.29.7:5002','%s:%d'%nat[5002],'False.','pseudo-header','destination port')
arrivals=[0,0]
for prop,rate in [(1,6),(2,3)]:
 free=0
 for idx,t in enumerate(arrivals):
  wait=max(free-t,0)
  free=t+wait+Fraction(1500*8,rate*1000)
  arrivals[idx]=free+prop
check('B2',*(str(a)+' ms' for a in arrivals),str(wait)+' ms','3 Mbps')
rules={'':1,'1':2,'1011':3}
def lpm(n):
 keys=[s for s in rules if f'{n:04b}'.startswith(s)]
 return rules[max(keys,key=len)]
assert [lpm(i) for i in range(16)]==[1]*8+[2]*3+[3]+[2]*4
check('B3',', '.join(map(str,map(lpm,[7,10,11,15]))))
# Enumerate all possible codewords by carryless multiplication, independently of long division.
def product_bits(a,b):
 n=0
 for i in range(a.bit_length()):
  if (a>>i)&1:n^=b<<i
 return n
cw=[product_bits(x,11) for x in range(16) if product_bits(x,11)>>3==13]
assert cw==[0b1101001]
import re
for step in byq['B4']['steps']:
 for a,b,c in re.findall(r'([01]{7}) XOR ([01]{7}) = ([01]{7})',step):assert int(a,2)^int(b,2)==int(c,2)
check('B4',f'{cw[0]:07b}',f'{cw[0]&7:03b}','000')
check('B5','True.', 'TLD server and then the authoritative server','zero')
qs={'A':[1,2,3],'B':[4],'C':[5,6]}
pri=[pkt for k in 'BCA' for pkt in qs[k]]
rr=[qs[c][idx] for idx in range(3) for c in 'BAC' if idx<len(qs[c])]
check('B6',', '.join(map(str,pri)),', '.join(map(str,rr)),Fraction(3,sum([2,1,3])))
w=[2]
for i in range(5):w.append(w[-1]+(w[-1] if w[-1]<8 else 1))
check('B7',', '.join(map(str,w[1:])), 'RTT '+str(next(i for i in range(1,len(w)) if w[i]-w[i-1]==1)),str(min(9,w[-1])-6)+' MSS')
slots=list(product([0,1],repeat=3))
counts=Counter(min(sum(x),2) for x in slots)
check('B8',*(str(k)+'/8' for k in [slots.count((1,0,0)),counts[1],counts[0],counts[2]]))
print('mapping',parents)
