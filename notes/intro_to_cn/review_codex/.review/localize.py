from pathlib import Path
import re,json
p=Path('複習包.html')
s=p.read_text(encoding='utf8')
m=re.search('<script type="application/json" id="pack">(.*?)</script>',s,re.S)
d=json.loads(m[1])
for x in d['items']:
 if x.get('sub'):
  for k in ['verdict','whyType']:
   if k in x:x[k]=x[k].translate(str.maketrans('错对审题计算误概','錯對審題計算誤概'))
assert len(set(x['sub'] for x in d['items'] if x.get('sub')))==21
p.write_text(s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):],encoding='utf8')
