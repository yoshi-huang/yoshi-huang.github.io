from pathlib import Path
from collections import Counter
import json,re,datetime
def data(s,ident):
 m=re.search(r'<script type="application/json" id="'+ident+'">(.*?)</script>',s,re.S)
 return m,json.loads(m[1])
def replace(s,m,d):
 return s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):]
sp=Path('底稿.html')
backup=Path('.review/pre-retest-source-1221.html')
if not backup.exists(): backup.write_bytes(sp.read_bytes())
source=backup.read_bytes().decode('utf8')
sm,sd=data(source,'source')
fix={('L4_1_app_pre.pdf',40):'2-40',('L10_network_alg_pre_1.pdf',22):'5-22'}
fns={x['id']:x['name'] for x in sd['materials']}
pgs={}
for rec in sd['pages']:
 k=(fns[rec['m']],rec['p'])
 pgs[k]=rec
 if k in fix:
  assert rec['printed']==fix[k]
  rec['printed']=''
 if k==('L6_1_transport_pre.pdf',31):
  rec.update(status='已讀',method='看原圖',why='',fix='',topics=['可靠傳輸 · GBN / SR'])
 rec['img']=rec['img'].replace('原頁/','原頁/')
 assert Path(rec['img']).is_file()
assert len(pgs)==896
preview=Path('.review/rounds-preview.html')
pack=preview.read_bytes().decode('utf8')
m,d=data(pack,'pack')
d['made']=sd['made']=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
for topic in d['topics']:
 for r in topic['basis']:
  k=(r['file'],r['page'])
  if k in fix:r.pop('printed',None)
  if topic['id'].startswith('round'):
   assert pgs[k]['status']=='已讀' and pgs[k]['printed']==r.get('printed','')
source=replace(source,sm,sd).replace('「原頁/」','「原頁/」')
pack=replace(pack,m,d)
for key in ['5-22','2-40']:assert key not in pack
preview.write_bytes(pack.encode('utf8'))
Path('.review/source-preview-1221.html').write_bytes(source.encode('utf8'))
print(Counter(x['status'] for x in sd['pages']),d['made'])
