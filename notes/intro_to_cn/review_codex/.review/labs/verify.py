from assemble import *
from ipaddress import ip_network,collapse_addresses
import figures as F
from math import comb
from collections import Counter
def verify():
 out=read('preview.html')
 new=json.loads(re.search(r'id="pack">(.*?)</script>',out,re.S)[1])
 assert new['items'][:121]==d['items'] and new['id']==d['id']
 assert len(new['items'])==270 and len(set(i['id'] for i in new['items']))==270
 assert len(re.findall(r'<section data-step ',out))==149
 assert 'autoTest' not in out and "testing A1" not in out
 print('questions',Counter(x['type'] for x in new['items']),'new',Counter(x['src']['from'] for x in new['items'][121:]))
 for x in new['items'][121:]:
  if x['form']=='填空':assert x['answer'] and '=' in x['answer']
  else:assert all(0<=ord(q)-65<len(x['options']) for q in x['answer'])
 assert len(seen)==880 and max(seen.values())==1
 pics=json.loads(re.search(r'id="cn-images">(.*?)</script>',out,re.S)[1])
 for z,v in pics.items():assert base64.b64decode(v)==Path(pages[z]['img']).read_bytes()
 for z in seen:
  y=pages[z]
  assert Path(y['img']).read_bytes().startswith(b'\xff\xd8')
  assert Path('materials',files[fileof(z)]).is_file()
 print(len(pics),'embedded identical images,',len(seen),'originals,',len({fileof(z) for z in seen}),'PDFs')
 cols=[
 [12000/6000,2*10000/100000],
 [1000/100,comb(4,2),900*1000/1e6,min(8,30/10,5)],
 [1+2+1,(1+1)*2],
 [15*(1-.4),len(['.edu','auth']),6-4],
 [len({(ip,123,80) for ip in [1,2]}),4*16/8+20,1/(1+9)*100,4//2],
 [3/(1+9)*100,len(range(2,6)),100+30,80+4*5,100,8-5],
 [min(6,10)-4,12/2,2**3+1,10*1000*.020,40/4*3],
 [{(1,12):(2,22)}[1,12][1],max([(len(p),i) for p,i in [('',1),('10',2),('101',3)] if '100'.startswith(p)])[1],5-3,2/3*9,ip_network('10.0.0.0/26').num_addresses],
 [3+comb(3,2),list(collapse_addresses(map(ip_network,['10.0.0.0/24','10.0.1.0/24'])))[0].prefixlen,min(2+3,7),min(2+7,4+3),3-1],
 [min(9,3+4),2],
 [len('1001')-1,3/6*100],
 [2**2,dict(A=1,B=2,C=3)['C'],sum(x*y for x,y in zip([1,1],[1,-1]))],
 []]
 for u,v in zip(units,cols):
  vs=[float(t['answer'][0]) for t in u['steps'] if t['fields']]
  assert vs==v,(u['key'],vs,v)
 def divide(data,g):
  r=list(map(int,data));b=list(map(int,g));moves=[]
  for i in range(len(r)-len(b)+1):
   if not r[i]:continue
   mask=[0]*i+b+[0]*(len(r)-len(b)-i)
   r=[a^v for a,v in zip(r,mask)]
   moves.append((''.join(map(str,mask)),''.join(map(str,r))))
  return moves[-1][1][1-len(b):],moves
 crc,steps=divide('101110000','1001')
 packet='101110'+crc
 defs={u['key']:u['steps'] for u in lessons}
 for xor,r in steps:assert xor in defs['crc'][3]['why']
 crcsm,st=divide('1101000','1011')
 assert crcsm=='001'
 for i in range(1,5):assert st[i-1][1] in F.lab(None,'crc',1)[1]['notes'][i]
 for i in range(8):
  received=format(0b1101001^(1<<(7-i) if i else 0),'07b')
  expected=divide(received,'1011')[0]
  assert (expected!='000')==bool(i)
  assert '餘數 '+expected in F.crc(2,i)
 first=1000*8/(4*1000);second=1000*8/(2*1000);arrival=first*2+1
 start=max(first+1+second,arrival)
 values={('ack',2):[len(range(3,7)),len({3})],('ack',3):[max(range(6))+1,len(set(range(6))-set([0,1,3,4,5,2]))],('crc',1):[st[0][1]],('crc',3):[crc,packet,divide(packet,'1001')[0]],('delay',1):[max(3+4-5,0)],('delay',3):[start-arrival,start+second+1,min(4,2)],('web',1):[1+1+1+1],('web',3):[2*11,11+1,1+1+1]}
 for (key,k),valueset in values.items():
  got=defs[key][k]['answer']
  assert got==[str(int(x)) if type(x)==float else str(x) for x in valueset]
 for i in range(8):
  rule=max((len(p.strip('*')),j) for j,p in enumerate(defs['lpm'][3]['answer'],1) if format(i,'03b').startswith(p.strip('*')))
  assert rule[1]==[1,1,2,2,2,2,2,3][i]
 for i in range(16):
  best=max((len(p),j) for j,p in enumerate(['','1','1011'],1) if format(i,'04b').startswith(p))
  assert F.lab(None,'lpm',0)[1]['notes'][i].endswith('link '+str(best[1]))
 assert sum(bool(t['fields']) for u in allunits for t in u['steps'])==sum(map(len,cols))+len(values)+1==52
 print('checked 52 fill-in steps and CRC + forwarding permutations')
verify()
