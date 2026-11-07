from listing import *
import json,datetime,html
T=Path.home()/'.agents/skills/awesome-review/模板'
made=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
def save(t,key,data,add=''):
 s=(T/(t+'.html')).read_text(encoding='utf8')
 a=s.index('>',s.index('id="'+key+'"',s.index('<script type="application/json"')))+1
 b=s.index('</script>',a)
 out=s[:a]+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+'</script>'+add+s[b+9:]
 Path(t+'.html').write_text(out,encoding='utf8')
def ref(code):
 i,p=map(int,code.split('.'))
 r={'file':fs[i-1].name,'page':p}
 ch={1:1,2:1,3:2,4:2,5:3,6:3,7:3,11:5,12:6,13:6,15:8}.get(i)
 if ch and (i,p) not in [(11,10),(15,3)] and not(i in [3,4] and p in [29,30,38]):r['printed']=f'{ch}-{p}'
 return r
items=[];topics=[];verified=set(); labels={}
plan="""<style>.cn{max-width:760px;margin:auto;color:#183849;background:#faf9f4;padding:5%;line-height:1.65;font-family:system-ui;overflow-wrap:anywhere}.cn h2{color:#00675f;margin:1.6em 0 .4em;border-top:2px solid;padding-top:.6em}.cn h3{margin-bottom:.25em}.cn small{color:#485b69}.cn p{margin:.4em 0}.cn article{border-bottom:1px solid #ccd6d3;padding:12px 0}.cn strong{color:#995020}</style><div class="cn"><small>INTRO TO COMPUTER NETWORKS　 /　 12.22</small><h1>兩天複習重點</h1><p>以下依你確認的範圍，把 16 小時拆成後段 10 小時、前段 6 小時。這是練習時間建議。L14 是票選難點，題型為依你描述設計的練法，沒有逐題配分或考古題頻率資料。</p>
<h2>12/20　先做會暴露錯誤的表格題</h2>
<p><strong>後段 5 小時</strong>　路由 2 h（先做第 1 題，分欄寫一輪和收斂）／LPM、CIDR、NAT 2 h／交換器與 VLAN 1 h。</p>
<p><strong>前段 3 小時</strong>　GBN、SR、TCP 序號與視窗 2 h／傳輸延遲、吞吐量 1 h。每段最後 10 分鐘蓋住筆記，重畫表格或用英文解釋。</p>
<h2>12/21　換條件再做</h2>
<p><strong>後段 5 小時</strong>　重做昨天錯題與前綴變式 30 min／CRC、MAC、ARP 90 min／BGP、排程、隧道 60 min／安全性質與憑證 60 min／閉卷混合練習 60 min。</p>
<p><strong>前段 3 小時</strong>　HTTP、DNS 60 min／TCP 與分流錯題 60 min／限時英文自測 40 min，訂正並圈出需寫上 A4 的條件 20 min。休息另計，保留睡眠。若前段錯題集中，先從後段已連續答對的練習挪時間，代價是減少變式練習。</p>
<h2>考場規則與範圍</h2><p>L14 p.3　12/22 13:20–15:10，閉卷，可攜 A4 共兩面，禁計算機，英文作答。是非題先寫 True 或 False，再說明規則及題目如何符合或違反它。填空先標清是埠號、封包號或 byte。</p>
<p>已看見 Exam Safe 標記的例子有 L8 p.35、76 的 IP 格式，L12 _1 p.3 無線導論（L13 p.2 再列），L13 p.20、21、23、34。只依原頁標示判讀，不延伸到整章。OCR 可能漏標。</p>
<p>以下為指定原頁的繁中整理，解題口訣與練法為補充。L10、L12 以檔名尾碼區分。頁碼是 PDF 頁次，點考點目錄可回查。</p>"""
data=Path('.review/data').read_text(encoding='utf8').splitlines()
order=[1,2,15,16,17,18,19,3,4,5,6,7,8,9,10,11,12,13,14]
for k in order:
 codes,title,note,form,stem,ans,*steps=data[k-1].split('|')
 codes=codes.split();verified.update(codes)
 basis=[ref(x) for x in codes]
 for x in codes:labels.setdefault(x,[]).append(title)
 tid='t'+str(k)
 topics.append(dict(id=tid,name=title,form=form,count=note,basis=basis,**{'from':'观察到' if '16.9' in codes or '16.7' in codes or '16.8' in codes or '16.5' in codes else '推断'}))
 src={'from':'自编','checked':True}
 if k in (1,17):src={'from':'改编','checked':True,**basis[-1 if k==1 else 2]}
 items.append(dict(id='q'+str(k),type='q',topic=tid,src=src,form=form,stem=stem,answer=ans,steps=steps))
 if k in (1,8):plan+='<h2>'+('L8–L14　60–65%' if k==1 else 'L1–L7　35–40%')+'</h2>'
 def tag(r):
  f=r['file'];return (f.split('_')[0]+(' _'+f[-5] if f.startswith(('L10','L12')) and f[-5].isdigit() else '') if f.startswith('L') else 'Note')+' p.'+str(r['page'])
 plan+=f'<article><small>{order.index(k)+1:02}　{form}</small><h3>{title}</h3><p>{note}</p><small>'+ ' · '.join(map(tag,basis))+'</small></article>'
src={'from':'改编','checked':True,**ref('16.7')}
items.extend([dict(id='diag',topic='t15',type='q',form='简答',stem='000–001 → 1, 010–110 → 2, 111 → 3. Write three longest-prefix rules.',answer='00* → 1, 111 → 3, default → 2.',steps=['先固定兩個例外，再用 /0 涵蓋其餘。'],src=src),dict(id='review1',type='miss',ref='diag',topic='t15',verdict='对',at=made,said='000/2 -> #1\n111 -> #3\nother (010/2、100/1) -> #2',why='other 當作單一預設規則時，八個輸出全對。100/1 包含 111，較長的 /3 會優先。',fix='寫成 000/2、111/3、000/0。若括號各列一條，總共四條。',src=src)])
verified.update('8.35 8.76 14.3 15.2 15.20 15.21 15.23 15.34'.split())
verified.update('16.'+str(p) for p in range(1,15))
notes=['老師公布的後段比重依你的確認採 60–65%，取代 L14 p.3 的舊比例。L14 為票選難點。','17 份 PDF 已建立索引，僅選頁核圖。筆記 p.1 部分細字未核，p.2 預覽空白。沒有完整考古題頻率。','重點是課件摘要，練法與英文解答為補充。手機實機未核。']
pack=dict(v=1,kind='review',id='cn-dec22',title='計算機網路 · 期末複習',made=made,exam=dict(when='2026-12-22 13:20–15:10',form='閉卷 · 英文 · A4 兩面 · 禁計算機',said='兩天後考試，每天能讀八小時，目標是85分以上'),notes=notes,today=[dict(text='看 19 個重點與兩天安排',go='open:plan'),dict(text='先算路由表，分清一輪與收斂',go='quiz:t1'),dict(text='換一題驗證最長前綴',go='quiz:t15')],topics=topics,items=items,extras=[dict(id='plan',type='附页',title='19 個重點與兩天安排',minutes=12),dict(id='sources',type='底稿',file='底稿.html',title='原頁與搜尋索引')])
save('複習包','pack',pack,'<template data-extra="plan">'+plan+'</div></template>')
mats=[];rows=[]
for i,f in enumerate(fs,1):
 mid='m'+str(i);pp=pages(i)
 mats.append(dict(id=mid,name=f.name,what='Review Session · Week XIV' if i==16 else '署名及日期未核',pages=len(pp),how='Windows OCR 索引，選頁看原圖'))
 for p,path in enumerate(pp,1):
  code=f'{i}.{p}';ok=code in verified;img=path.with_suffix('.jpg')
  if i==17:img=Path('.review')/(f.stem+'-'+str(p)+'.png')
  assert img.exists()
  rows.append(dict(m=mid,p=p,printed=ref(code).get('printed',''),status='已读' if ok else '读不全' if i==17 else '未读',method='看原图' if ok or i==17 else '系统识别',img=img.as_posix(),text=path.read_text(encoding='utf8') if i!=17 else ('手寫圖解，CRC、MAC、ARP、NAT、CIDR、BGP、快取' if p==1 else '預覽空白'),why='' if ok else '首版只建索引，未逐字核對' if i!=17 else '細字未全核或空白',fix='' if ok else '按需回看原頁',topics=labels.get(code,[])))
assert len(rows)==896 and len(items)==21
save('底稿','source',dict(title='計算機網路 · 逐頁索引',made=made,how='已讀指已看圖核對相關內容。英文 OCR 僅供搜尋，公式與表格請看圖。',materials=mats,pages=rows))
print(len(verified))
print([x for x in (T/'複習包.html').read_text(encoding='utf8').splitlines() if x.startswith('var VNAME')])
