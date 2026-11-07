from pathlib import Path
import re,json,datetime,collections
root=Path('.review')
def take(p):
 b=Path(p).read_bytes()
 bak=root/('pre-en-'+p)
 if not bak.exists():bak.write_bytes(b)
 assert bak.read_bytes()==b, 'file changed, rebase '+p
 s=b.decode('utf8')
 m=re.search(r'<script type="application/json" id="(?:pack|source)">(.*?)</script>',s,re.S)
 return s,m,json.loads(m[1])
def replace(s,m,d):
 return s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):]
s,m,d=take('複習包.html')
ss,sm,sd=take('底稿.html')
assert d['id']=='cn-dec22' and len(d['items'])==87
data=json.loads((root/'mixed-rounds.json').read_text(encoding='utf8'))
files={i['id']:i['name'] for i in sd['materials']}
pages={p['m'][1:]+'.'+str(p['p']):p for p in sd['pages']}
assert len(pages)==896
assert all(Path(p['img']).is_file() for p in sd['pages'])
for code in ['4.19','12.14','15.8']:
 pages[code]['printed']=''
 for t in d['topics']:
  for base in t['basis']:
   if base['file']==files[pages[code]['m']] and base['page']==pages[code]['p']:
    base.pop('printed',None)
def ref(c):
 p=pages[c]
 r=dict(file=files[p['m']],page=p['p'])
 if p['printed']:r['printed']=p['printed']
 return r
def cite(c):
 r=ref(c)
 f=r['file'].split('_')[0]
 if c.startswith('11.'):f+='_1'
 if c.startswith('13.'):f+='_0'
 return f+' p.'+str(r['page'])+('（印 '+r['printed']+'）' if r.get('printed') else '')
titles={'E':'英文拆題與短答','C':'混合補漏 C','D':'混合補漏 D'}
kinds={'E':'讀題、改寫、簡答','C':'排序、讀表、是非、計算','D':'拓樸、填空、配對、改錯'}
tags={'E':['最長前綴','NAT 回程','簽署與驗證','同埠過濾','HTTP 相依關係','遺失確認'],
      'C':['DHCP','跨網段 MAC 與 ARP','Conditional GET','二維同位檢查','TCP 失包狀態','路由彙總','電路保留與共享','BGP 選路'],
      'D':['子網拓樸','停止等待利用率','隊首阻塞','CIA 與來源驗證','DASH','TDMA 與 FDMA','RTT 估計','虛擬電路']}
used=set()
wasnew=set()
def mark(c,tag):
 p=pages[c]
 if p['status']!='已讀':wasnew.add(c)
 p.update(status='已讀',method='看原圖',why='',fix='')
 if tag not in p['topics']:p['topics'].append(tag)
 used.add(c)
for c in '16.3 16.4 16.6 16.7 16.8 16.11 16.12 12.16 12.17 6.31'.split():mark(c,'英文短答與混合練習')
for c in '6.27 6.29'.split():mark(c,'停止等待利用率')
for sec,items in data.items():
 bases=[]
 topic='round'+sec
 for n,refs,form,stem,answer,guide,how,pit,*pts in items:
  idx=int(n)-1
  label=sec+n
  assert len(pts)>1
  codes=refs.split()
  for c in codes:
   mark(c,tags[sec][idx])
   if ref(c) not in bases:bases.append(ref(c))
  src={'from':'自編','checked':True}
  if label in ['C1','C2','C3','C4','C5','C6','C7','D1','D3','D6','D8']:
   src.update(ref(codes[0]));src['from']='改編'
  note='講義依據見 '+'、'.join(cite(c) for c in codes)+'。'
  steps=[guide,how,note]
  q=dict(id='r'+label,type='q',topic=topic,src=src,form=form,stem=label+'　'+stem,answer=answer,steps=steps,pitfall=pit,points=[dict(label=x.split('|')[0],keywords=x.split('|')[1]) for x in pts])
  d['items'].append(q)
 intro='依你已交的 B3、B1、A8、q5、A4、A7 各換一種問法。前三題可展開讀題示範，後三題自行拆題。' if sec=='E' else '依 12/21 原有 36 題及錯題變式與講義的對照選題。後段 5 題、前段 3 題。這是練習配置，並無出題頻率資料。'
 desc='　'.join(sec+str(k+1)+' '+w for k,w in enumerate(tags[sec]))
 d['topics'].append(dict(id=topic,name=titles[sec],form=kinds[sec],count=intro+'\n'+desc,**{'from':'推斷'},basis=bases))
d['made']=sd['made']=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
d['today']=[dict(text=t,go='quiz:round'+k) for k,t in [('E','E 組 · 英文拆題與短答'),('C','C 組 · 讀表、改錯與計算'),('D','D 組 · 看圖、配對與反推')]]
d['notes'].append('E 組以已交的作答設計英文練習。C、D 補原題庫未單獨檢驗的內容。新增題圖、練習條件、例句和自查表為補充，並非教師配分。原頁見考點目錄與底稿。')
d['extras'].insert(0,dict(id='readEN',type='附頁',title='英文作答示範',minutes=3,src={'from':'補充','checked':True}))
assert len(d['items'])==len(set(x['id'] for x in d['items']))==109
assert d['items'][:87]==json.loads(m[1])['items']
assert all(pages[c]['status']=='已讀' for c in used)
print('pages checked, new',len(used),len(wasnew),sorted(wasnew),collections.Counter(p['status'] for p in sd['pages']))
print('all refs',sorted(used))
out=replace(s,m,d)
def change(a,b):
 global out
 assert out.count(a)==1,(out.count(a),a[:64])
 out=out.replace(a,b)
def addBefore(a,b):
 change(a,b.replace('\n','\r\n')+'\r\n'+a)
guide=(root/'english-guide.html').read_text(encoding='utf8').strip()
old={it['id']:it for it in json.loads(m[1])['items']}
log=Path('複習進度.md').read_text(encoding='utf8')
for snippet,key in [('List all matching prefix lengths for 1011 and state why one wins.','rB3'),("Give the fixed-width remainder, the complete transmitted bit string and the receiver's remainder if no bits change.",'rB4'),('Only the CSS reveals a font.','rA4')]:
 assert snippet in old[key]['stem'] and snippet in re.sub('<[^>]*>','',guide)
for snippet in ['link 3 has the strictest (longest-prefix)','everyone will be broadcasted','1000/1 -> link 2']:
 assert snippet in log
addBefore('<template data-extra="plan">',guide)
change("return topic === 'roundA' || topic === 'roundB';","return /^round[ABCDE]$/.test(topic || '');")
change("  return '<nav class=\"exam-picks\" aria-label=\"切換題目\">'", """  var info=V.topic==='roundE' ? '建議 10 分鐘 · E1–E3 可看拆題示範，E4–E6 閉卷。' : (/^round[CD]$/.test(V.topic) ? '建議 20 分鐘 · 英文作答 · 不用計算機' : '建議 25 分鐘 · 英文作答 · 不用計算機');
  return '<nav class="exam-picks" style="grid-template-columns:repeat('+V.queue.length+',minmax(0,1fr))" aria-label="切換題目">'""")
change('建議 25 分鐘 · 英文作答 · 不用計算機<br>點題號可換題，圓點表示已填答。整組寫完再看解析。',"""' + info + '<br>點題號可換題，圓點表示已填答。末題可按「交本組」。""")
addBefore("  return h + '</section>';\r\n}\r\nfunction meterHTML",'''  h += '<div class="more-practice"><button data-act="goto" data-go="open:readEN">英文作答示範</button><button data-act="goto" data-go="quiz:roundA">重測 A</button><button data-act="goto" data-go="quiz:roundB">重測 B</button><button data-act="goto" data-go="miss">錯題本</button></div>';''')
addBefore('.exam-picks{display:grid;', (root/'round-style.css').read_text(encoding='utf8').strip())
addBefore('function examBar(){',(root/'round-visuals.js').read_text(encoding='utf8').strip())
change("""  h += '<div class="stem">' + body(it, 'stem') + '</div>';""","""  h += '<div class="stem">' + practiceStem(it) + '</div>';
  if (!V.open && /^rE[123]$/.test(it.id)) h += '<details class="split-aid"><summary>拆題練習 · 先自己找，再展開</summary><div>' + rich(it.steps[0]) + '</div></details>';""")
change("""    h += '<div class="lbl">答案</div><div class="ans">' + ansBody(it) + '</div>';""","""    h += '<div class="lbl">' + (/^round[CDE]$/.test(it.topic) ? '英文參考寫法' : '答案') + '</div><div class="ans">' + ansBody(it) + '</div>';""")
(root/'new-pack.html').write_bytes(out.encode('utf8'))
(root/'new-src.html').write_bytes(replace(ss,sm,sd).encode('utf8'))
(root/'en-refs.json').write_text(json.dumps([ref(c) for c in sorted(used)],ensure_ascii=False),encoding='utf8')

