from assemble import *
import figures as F
E=html.escape
for z in '1.12 1.15 1.22 1.26 3.17 3.24 3.34 3.42 3.53 3.60 4.10 4.18 5.8 11.11 12.8 15.12'.split():pages[z]['printed']=''
for z,v in zip('3.8 4.4 4.22 10.48 10.62 14.7 14.28 14.34 14.39'.split(),'1-8 3-4 3-22 5-55 5-63 6-7 7-28 7-34 7-39'.split()):pages[z]['printed']=v
index=[];extras=[];images={};tpl=[];inspected=set()
def mount(u,order):
 general=order<13
 key=u['key'];tag=u['keyword'] if general else '實驗 '+str(order-12)
 title=u['title'];topic=u['topic']
 refs=list(dict.fromkeys(t['z'] for t in u['steps'])) if general else u['refs'].split()
 mapped=' ＋ '.join(dict.fromkeys(abbr(fileof(z)) for z in refs))
 if general:
  d['topics'].append(dict(id=topic,name=tag+' · '+title,form='互動課 · 自編練習',count=u['goal']+' 依講義單元編排。',basis=[cite(z) for z in refs],**{'from':'觀察到'}))
 extras.append(dict(id=key,type='互動課',title=tag+' · '+title,topic=topic,when=u['goal'],where='電腦、手機',minutes=len(u['steps']),src={'from':'補充','checked':True}))
 entry=dict(key=key,title=title,tag=tag,goal=u['goal'],files=mapped,list=[])
 index.append(entry)
 cfg=dict(key=key,after=order+1<len(allunits),steps=[])
 sections=[]
 for z in refs:
  p=pages[z]
  if p['status']!='已讀':
   p.update(status='已讀',method='原頁圖核對主題',why='',fix='本次僅核對互動課引用的內容')
  if '互動課' not in p['topics']:p['topics'].append('互動課')
  inspected.add(z)
 for j,t in enumerate(u['steps']):
  ident=f'{key}-{j+1:02}';z=t['z'];p=pages[z];filename=files[fileof(z)]
  src={'from':t['source'],'checked':True,**cite(z)}
  if t.get('quote'):src['quote']=t['quote']
  note=label(z)
  span=abbr(fileof(z))+' p.'+t['span'].replace('-','–')
  bits=('pattern' if key=='lpm' else 'binary' if key=='crc' else '')
  typ='多選' if t['options'] and len(t['answer'])>1 else '單選' if t['options'] else '填空'
  num=typ=='填空'
  fields=t['fields']
  lab=None
  if general:
   art=F.concept(t,order+1)
  else:
   art,lab=F.lab(t,key,j)
  images[z]=base64.b64encode(Path(p['img']).read_bytes()).decode('ascii')
  stem=t['scene']+'\n'+t['prompt']+('\n'+' / '.join(fields) if num else '')
  if general and '圖中' in stem:stem='　'.join(t['path'])+'\n'+stem
  answer=t['answer'] if not num else '，'.join(f'{k} = {v}' for k,v in zip(fields,t['answer']))
  texts=[t['why']]+([t['english']] if t['english'] else [])+['講義原頁見 '+note+'。'+('該講範圍 '+span+'。' if general else '參照 '+'、'.join(label(z1) for z1 in refs)+'。')+'情境、題解與操作為補充。']
  if not general and not num:
   texts[1:1]=[chr(65+j)+'　'+v for j,v in enumerate(t['tips']) if v]
  item=dict(id=ident,type='q',topic=topic,lesson=key,src=src,form=typ,stem=stem,answer=answer,steps=texts)
  if not num:item['options']=t['options']
  d['items'].append(item)
  entry['list'].append(dict(id=ident,head=t['head'],fields=fields,expect=t['answer'] if num else None,bits=bits,file=filename,p=p['p'],img=z,span=span))
  cfg['steps'].append(dict(**{k:t[k] for k in ['head','why','tips','english','fields','options','answer']},lab=lab,bits=bits,source=filename+' · '+note,labOnly=not general))
  static='<ol type="A">'+''.join('<li>'+E(o)+'</li>' for o in t['options'])+'</ol>' if not num else '<p>'+E('　'.join(fields))+'</p>'
  stepname='閉卷挑戰' if not general and j==3 else '情境練習' if general else ['先猜結果','動手比較','換個條件'][j]
  sections.append(f'''<section data-step data-dur="12">
  <div class="stage"><div><figure class="board"><div class="tagline"><b>{E(tag)}　{E(u['keyword'] if not general else '情境圖')}</b><span>{E(span)}</span></div><div class="fig">{art}</div><figcaption class="scene">{E(t['scene'])}</figcaption></figure>
  <div class="experiment liveonly" hidden></div>
  <div class="cite tiny"><button class="source liveonly" type="button">看講義原圖</button><span>{E(note)} · {t['source']}題</span></div></div>
  <div class="task"><div class="cap">{stepname}　/　{typ}</div><h2>{E(t['head'])}</h2><p class="prompt">{E(t['prompt'])}</p>
  <div class="answers liveonly" data-try="{E(t['guide'])}"></div><div class="result liveonly" role="status" aria-live="polite"></div><div class="row liveonly replay" hidden></div>
  <div class="still">{static}<details><summary>思考後展開 · {typ}解說</summary><b>{E(answer)}</b><p>{E(t['why'])}</p><p>{E(t['english'])}</p></details><p class="tiny">靜態版請在課後題作答。圖解與解說為補充。</p></div>
  </div></div></section>''')
 controls=''.join('<option value="'+str(j)+'">'+E(t['head'])+'</option>' for j,t in enumerate(u['steps']))
 script=read('player.js').replace('COURSE_DATA',js(cfg))
 tpl.append(f'''<template data-extra="{key}"><style>{read('screen.css')}</style>
 <div class="cn" lang="zh-Hant"><main><header class="liveonly">
 <button type="button" class="menu">課程目錄</button><span class="track">{'<i></i>'*len(sections)}</span><strong class="count"></strong><select aria-label="跳到課程步驟">{controls}</select></header>
 {''.join(sections)}
 <nav class="liveonly" data-nav><button class="prev">← 上一步</button><button class="play">▷ 連播</button><span class="navhint"></span><button class="next major">下一步 →</button></nav>
 </main><div class="sourceLayer liveonly" role="dialog" aria-modal="true" aria-label="講義原圖" hidden><div class="row"><span class="sourcelabel"></span><button class="magnify">放大</button><button class="close">回到題目</button></div><div class="zoom"><img alt="講義"></div></div></div>
 <script>{script}</script></template>''')
for order,u in enumerate(allunits):mount(u,order)
books=[]
mapping={}
leads=read('intro.txt').strip().splitlines()
assert len(leads)==13
for j,u in enumerate(units):
 index[j]['overview']=leads[j]
 index[j]['first']=str(fileof(u['steps'][0]['z']))+'.1'
 for k,t in enumerate(u['steps']):
  index[j]['list'][k]['intro']=t['scene']
  for z in refs(fileof(t['z']),t['span']):mapping[z]=(j,k)
for f in range(1,16):
 book=dict(title=abbr(f),unit=mapping[f'{f}.1'][0],pages=[])
 for pnum in range(1,1+sum(fileof(z)==f for z in mapping)):
  z=f'{f}.{pnum}';p=pages[z];j,k=mapping[z]
  assert j==book['unit'] and Path(p['img']).is_file() and Path('materials',files[f]).is_file()
  book['pages'].append(dict(z=z,i=k,img=p['img'],txt=p['text']))
 books.append(book)
assert sum(len(b['pages']) for b in books)==880
assert d['items'][:121]==json.loads(m[1])['items']
assert len(set(it['id'] for it in d['items']))==len(d['items'])==270
d['extras']=extras+d['extras']
d['made']=a['made']=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
d['notes'].append('互動課按 L1–L13 共 15 份講義編排。880 頁均以原頁縮圖及文字索引盤點，重複與課務頁合併，代表頁內嵌可放大，未逐字核對所有投影片。互動題、解說及示意圖是自編或改編。實驗另參照 L14。')
print('selected',len(inspected),'images',len(images),'statuses',collections.Counter(p['status'] for p in a['pages']))
def tofile(n,s): (lib/n).write_bytes(s.encode('utf8'))
def write_preview():
 out=pack[:m.start(1)]+js(d)+pack[m.end(1):m.end()]+'\n'+'\n'.join(tpl)+'\n<script type="application/json" id="cn-images">'+js(images)+'</script>\n'+pack[m.end():]
 def sub(x,y):
  nonlocal out
  assert out.count(x)==1,(x[:100],out.count(x))
  out=out.replace(x,y)
 art=F.svg(F.P('M75 49H116L160 92H250M75 140H116L160 92M260 92H316',F.mint,True,2)+F.device(63,49,'','pc')+F.device(63,140,'','wave',F.gold)+F.device(183,92,'','router',F.mint)+F.device(309,92,'','server',F.gold)+F.R(125,68,13,9,F.gold,2)+F.R(239,88,13,9,F.mint,2),'網路上的封包')
 hub=read('hub.js').replace('CN_INDEX',js(index)).replace('CN_ART',art)+'\n'+read('reader.js').replace('CN_BOOKS',js(books))
 sub('var NOTES_OPEN = false;',hub+'\nvar NOTES_OPEN = false;')
 sub('.exam-picks{display:grid;',read('hub.css')+'\n'+read('reader.css')+'\n.exam-picks{display:grid;')
 sub('var th = TAG.offsetHeight, tw = TAG.offsetWidth;',"""if (document.querySelector('.cn.live')) TAG.style.display=dir&&!document.querySelector('.sourceLayer:not([hidden])')?'':'none';
    var th = TAG.offsetHeight, tw = TAG.offsetWidth;""")
 sub('  h += \'<div class="home-grid">','  if(xById.cnL01)h+=cnBanner();\n  h += \'<div class="home-grid">')
 sub('VIEWS.extras = function(){','VIEWS.extras = function(){\n  if(V.topic==="互動課" && xById.cnL01 && !PHONE && !MT)return cnIndexView();')
 sub("  if (d.ar === 'ready'){","  if(d.ar==='cn'){cnMessage(d);return;}\n  if (d.ar === 'ready'){")
 sub("  if (a === 'goto'){ var g =",'''  if(a==='cnread'){cnReader();return}
  if(a==='cnscroll'){var cnTarget=document.getElementById('unit'+el.dataset.cn); if(cnTarget)cnTarget.scrollIntoView();return}
  if(a==='cnpart'){cnStart={key:el.dataset.id,i:+el.dataset.pos};openExtra(el.dataset.id);return}
  if (a === 'goto'){ var g =''')
 sub('一步只講一個點：先猜，再親手拖一拖、點一點，看圖怎麼變，最後看結論。','先看情境再作答。可切換步驟、回看解說，也能放大講義原圖。先看原圖會記成用過提示。')
 sub('這一步弄明白了就點「下一步」。後面每一步能動手的地方，會亮一圈提醒你。','答對後點「下一步」。連播會在還沒答對的題目停下。要重練可點「重做這一步」。')
 sub('最難的那幾步，做成能動手的一課：先猜，再拖一拖、點一點看變化，最後做一道原題。','依講義選課。靜態版可逐步閱讀，並在課後題作答。')
 sub('function grade(id, g, extra){ S.g[id] =','function grade(id, g, extra){ if(S.g[id]&&S.g[id].cnDone)extra=Object.assign({cnDone:true},extra||{}); S.g[id] =')
 sub("if (a === 'lstatic'){ V.x.static = true;", "if (a === 'lstatic'){ V.x.step=(S.cn&&S.cn[V.topic])||0; V.x.static = true;")
 sub("if (a === 'lfull'){ V.x.static = false;", "if (a === 'lfull'){ cnStart={key:V.topic,i:V.x.step||0}; V.x.static = false;")
 sub("if(a==='cnread'){cnReader();", "if(a==='cnread'){cnReader(el.dataset.start);")
 out=out.replace('回覆習包','回複習包')
 out=out.replace('<html lang="zh-CN">','<html lang="zh-Hant">')
 tofile('preview.html',out)
 tofile('preview-source.html',source[:sm.start(1)]+js(a)+source[sm.end(1):])
 tofile('catalog.json',js(index))
 print('preview size',len(out.encode()))
write_preview()
if '--publish' in sys.argv:
 for f in ['複習包.html','底稿.html']:
  assert Path(f).read_bytes()==orig(f).encode('utf8'),'rebase '+f
 for fil,pre in [('底稿.html','preview-source.html'),('複習包.html','preview.html')]:
  Path(fil).write_bytes((lib/pre).read_bytes())
  assert Path(fil).read_bytes()==(lib/pre).read_bytes()
