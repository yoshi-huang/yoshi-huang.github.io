from pathlib import Path
import json,sys,re
src=Path('.review/browser1221.py').read_text(encoding='utf8')
src=src.replace('rounds-preview.html','new-pack.html').replace('source-preview-1221.html','new-src.html')
src=src.replace('assert len(targets)==39',"""targets=[(i['file'],i['page']) for i in json.loads(Path('.review/en-refs.json').read_text(encoding='utf8'))]
 assert len(targets)==47""")
src=src.replace("ofType('q').length===36", "ofType('q').length===58").replace("!sessionStorage.reloaded","!sessionStorage.reloaded")
src=src.replace(" for(let sec of ['A','B']){",r"""
 test(REVS.rB4.length===2 && REVS.rA8.length===2 && PACK.items.filter(i=>i.type==='miss').length===51,'history');
 go('home'); await wait(220); click('[data-go="open:readEN"]');await wait(400);
 const sh=q('#chost').shadowRoot;
 test(sh.querySelector('.reading')&&sh.textContent.includes('receiver')&&sh.textContent.includes('每個要求'),'reading page');
 test(sh.querySelector('.reading').scrollWidth<=sh.querySelector('.reading').clientWidth+1,'reading overflow');
 noOverflow();log.push('guide OK');closeViewer();await wait(220);
 for(let sec of ['E','C','D','A','B']){
  let N=sec==='E'?6:8;""")
src=src.replace('for(let k=1;k<=8;k++){','for(let k=1;k<=N;k++){').replace('childElementCount===8','childElementCount===N').replace('if(k<8)','if(k<N)').replace('SUB.list.length===8','SUB.list.length===N').replace("copied.includes('test r'+sec+'8')","copied.includes('test r'+sec+N)").replace('k=0;k<8;k++','k=0;k<N;k++')
src=src.replace("   noOverflow();typeIn('test '+id);",r"""
   noOverflow();
   test((sec==='E'&&k<=3)===!!q('.split-aid'),'guidance at '+id);
   if(q('.split-aid')){
     click('.split-aid summary');test(q('.split-aid').open&&!q('.reveal'),'guide opens');noOverflow();
   }
   if(['rD1','rC2'].includes(id))test(q('.mixfig svg').getBoundingClientRect().width>100, 'diagram '+id);
   if(id==='rC4')test(document.querySelectorAll('.mixfig td').length===16,'parity');
   if(id==='rC5')test(q('.mixfig tbody').textContent==='P121Q129','loss table');
   if(id==='rC8')test(q('.mixfig tbody').textContent==='A20048B10011C20029','route table');
   if(id==='rD8')test(document.querySelectorAll('.mixfig td').length===9&&q('.mixfig tbody').textContent.includes('R2(5, 12)(6, 8)'),'VC table');
   if(id==='rD3')test(q('.mixfig tbody').textContent==='1X₁Y₁2X₂–','FIFO');
   test(q('.stem').textContent.includes(cur().stem.split('\n').slice(-1)[0]),'preserve task '+id);
   typeIn('test '+id);""")
src=src.replace("   test(q('.stem').textContent.includes(cur().stem.split('\\n').slice(-1)[0]),", "   test(q('.stem').textContent.includes(cur().stem.split('\\n').slice(-1)[0]),")
src=src.replace("go('home');await wait(300);test(body().includes('8/8'),'progress');","go('home');await wait(300);test(body().includes('8/8')&&body().includes('6/6'),'progress');")
src=src.replace("test(q('.reveal .ans').textContent.trim().length>2", "test(q('.reveal .ans').textContent.trim().length>2")
src=src.replace('await wait(8000)','await wait(16000)').replace("'31000'","'59000'").replace('timeout=65','timeout=100')
src=src.replace("  if w==390:", """  hh='#quiz:round'+shot[0] if shot and shot[0] in 'ABCDE' else '#open:readEN' if shot=='guide' else ''
  if shot and len(shot)==2 and shot[1].isdigit():
   testhtml=testhtml[:testhtml.rindex('</body>')]+'<script>setTimeout(()=>{document.querySelector(\\'.exam-picks [data-index=\\"'+str(int(shot[1])-1)+'\\"]\\').click()},440)</script></body></html>'
   f.write_text(testhtml,encoding='utf8')
  if w==390:""")
src=src.replace("('#quiz:roundA' if shot=='A' else '#quiz:roundB' if shot=='B' else '')","hh").replace("elif shot in ['A','B']:url+='#quiz:round'+shot","elif hh:url+=hh")
src=src.replace(".review/retest-", ".review/mixcheck-")
exec(compile(src,'isolated_runner','exec'))

