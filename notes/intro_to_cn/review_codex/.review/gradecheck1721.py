from pathlib import Path
import tempfile,os,subprocess,json,re,sys,html
chrome=Path(os.environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe'
base=Path('.review/graded-1721.html').read_text(encoding='utf8')
driver=r"""
setTimeout(async()=>{
let q=s=>document.querySelector(s),wait=n=>new Promise(r=>setTimeout(r,n)), click=s=>{let b=q(s);if(!b)throw Error('missing '+s);b.click()}, body=()=>document.body.innerText,
test=(x,l)=>{if(!x)throw Error(l)}, log=[], noOverflow=()=>{document.getAnimations().forEach(a=>{if(a.effect.getTiming().iterations===1)a.finish()});test(document.documentElement.scrollWidth<=innerWidth+1,'overflow '+V.name+' '+curKey()+' '+document.documentElement.scrollWidth);let card=q('.main');if(card)test(card.scrollWidth<=card.clientWidth+1,'card overflow '+curKey());},
typeIn=val=>{let el=q('textarea[data-ans]');el.value=val;el.dispatchEvent(new Event('input',{bubbles:true}))}, copied='';
try{
 Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{copied=s}}});
 log.push(innerWidth,'warnings',WARN);
 test(WARN.length===0,'warnings');
 test(ofType('q').length===36 && REVS.q15.length===2 && REVS.q1[0].sub==='a-kyg69','old data');
 if(!sessionStorage.reloaded){
  go('home');await wait(450); noOverflow();
  click('[data-go="quiz:roundA"]');await wait(250);
  test(curKey()==='rA1','start A');typeIn('test rA1');await wait(650);
  sessionStorage.reloaded='1';location.reload();return;
 }
 test(q('textarea[data-ans]').value==='test rA1','reload');
 log.push('reload OK');
 const refs=['rA1','rA3','rA4','rA5','rA6','rA7','rA8'], ids=['a-5mydn','a-h76gj','a-zfjtj','a-2tj6r','a-xaxbw','a-68svc','a-cbbhs'];
 test(!REVS.rA2 && REVS.rA8.length===2,'no A2, both A8');
 for(let i=0;i<refs.length;i++){
   let k=refs[i],r=REVS[k].find(x=>x.sub===ids[i]);
   test(!!r && r._v===r.verdict,'verdict '+k);
   click('.exam-picks [data-index="'+(Number(k[2])-1)+'"]');await wait(90);noOverflow();
   click('.rvc[data-act=revsheet]');await wait(150);
   test(body().includes(ids[i]) && body().includes(r.why.slice(0,10)),'review '+k);closeSheet(true);
   let miss=missList().some(x=>x.id===r.id);
   test(miss===(i===2||i>=4),'miss '+k);
   if(miss)test(qOf(r.id+'#again') && r.redo[0]==='2026-12-22','again '+k);
   log.push(k+' '+r._v);
 }
 go('miss');await wait(250);click('[data-act=mopen][data-id="rv-a-68svc"]');await wait(180);
 test(!q('#again'),'hidden');click('.dock [data-act=open]');await wait(220);test(!!q('#again'),'redo');noOverflow();

 for(let sec of ['A','B']){
  go('home');await wait(300);noOverflow();click('[data-go="quiz:round'+sec+'"]');await wait(350);
  for(let k=1;k<=8;k++){
   let id='r'+sec+k;
   test(curKey()===id,'cur '+id);test(!q('.reveal') && q('.exam-picks').childElementCount===8,'hidden answer');
   noOverflow();typeIn('test '+id);
   test(q('.exam-picks [aria-current]').classList.contains('written'),'dot');
   if(k<8){click('.dock .exam-btn.pri'); await wait(80)}
  }
  click('.dock .exam-btn.pri');await wait(350);
  test(SUB.list.length===8 && SUB.list.every(u=>u.key.startsWith('r'+sec)),'submit group');
  test(!SUB.list.some(u=>u.a.rv),'no reveals while navigating');
  click('[data-act="subcopy"]');await wait(400);
  test(copied.includes('test r'+sec+'1')&&copied.includes('test r'+sec+'8')&&copied.includes('awesome-review'),'copy');
  closeSheet(true);await wait(200);log.push(sec+' export OK');
  go('quiz','round'+sec); await wait(200)
  for(let k=0;k<8;k++){
   click('.exam-picks [data-index="'+k+'"]');await wait(40);
   click('.dock [data-act=open]');await wait(90);noOverflow();
   test(q('.reveal .ans').textContent.trim().length>2 && q('.reveal .steps').textContent.includes('講義依據'),'reveal '+curKey());
  }
  click('.exam-picks [data-index="4"]');click('.dock [data-act=examjump]');test(curKey()==='r'+sec+'4','previous');
  click('.dock [data-act=open]');click('[data-g="不會"]');await wait(500);
  test(S.auto['r'+sec+'4'],'auto miss');log.push(sec+' reveal and miss OK');
 }
 go('home');await wait(300);test(body().includes('8/8'),'progress');
 go('quiz','t1');await wait(200);noOverflow();test(curKey()==='q1','t1');click('.dock [data-act=open]');await wait(350);test(body().includes('SABDC'),'previous feedback');
 go('miss');await wait(200);noOverflow();log.push('miss',missList().length);
 go('topics');await wait(200);noOverflow();test(body().includes('閉卷重測 B'),'topics');
 openExtra('plan');await wait(450);test(q('#chost').shadowRoot.textContent.includes('12/20'),'plan');
 go('quiz','roundB');await wait(200);typeIn('submission test');
 go('answers');await wait(250);click('[data-act=subopen]');await wait(300);click('[data-act=subcopy]');await wait(350);test(copied.includes('submission test'),'submit via answers');closeSheet(true);
 go('phone');await wait(300);click('[data-act=gen]');await wait(8000);
 log.push('QR',GEN.done,GEN.ok,GEN.nImgs);
 test(body().includes('內容一字不差'),'QR '+body().slice(-220));
 test(WARN.length===0,'warnings '+WARN);log.push('ALL PASS');
}catch(e){log.push(e.stack,body().slice(0,330))}
let out=document.createElement('pre');out.id='testlog';out.textContent=JSON.stringify(log);if(parent===window)document.body.append(out);else parent.postMessage(out.textContent,'*')
},500);
"""
def sourcecheck():
 data=json.loads(re.search('id="pack">(.*?)</script>',base,re.S)[1])
 targets=sorted({(it['file'],it['page']) for g in data['topics'][-2:] for it in g['basis']})
 targets=[('L10_network_alg_pre_1.pdf',15)]
 src=Path('.review/graded-source-1721.html').read_text(encoding='utf8')
 js="""setTimeout(async()=>{
 let targets=TARGETS,ok=0,fail=[],wait=n=>new Promise(r=>setTimeout(r,n));
 for(let [file,p] of targets){
  location.hash='file='+encodeURIComponent(file)+'&p='+p;await wait(160);
  let im=document.querySelector('.orig img');
  if(im && CUR && mname(CUR)===file && CUR.p===p && CUR.status==='已讀' && im.naturalWidth>100)ok++;
  else fail.push([file,p,im?.src,im?.naturalWidth])
 }
 let box=document.createElement('pre');box.id='testlog';box.textContent=JSON.stringify(['source',ok,fail,WARN]);document.body.append(box)
 },800);""".replace('TARGETS',json.dumps(targets))
 pos=src.rindex('})();')
 return src[:pos]+js+src[pos:]
def run(w,shot):
 with tempfile.TemporaryDirectory(prefix='cn-review-') as tmp:
  root=Path(tmp)
  f=root/'check.html'
  pos=base.rindex('})();')
  testhtml=sourcecheck() if shot=='source' else base[:pos]+('' if shot else driver)+base[pos:]
  if shot=='source':shot=''
  f.write_text(testhtml.replace('<head>','<head><base href="'+Path.cwd().as_uri()+'/">',1),encoding='utf8')
  url=f.as_uri()
  if w==390:
   wrapper=root/'phone.html'
   wrapper.write_text("""<!doctype html><meta charset=utf-8><style>body{margin:0;background:#dae0ea}iframe{border:0}</style><script>onmessage=e=>{if(typeof e.data==='string'){let p=document.createElement('pre');p.id='testlog';p.textContent=e.data;document.body.append(p)}}</script><iframe width=390 height=870 src="check.html"""+('#quiz:roundA' if shot=='A' else '#quiz:roundB' if shot=='B' else '')+'"></iframe>',encoding='utf8')
   url=wrapper.as_uri()
  elif shot in ['A','B']:url+='#quiz:round'+shot
  args=[str(chrome),'--headless=new','--user-data-dir='+str(root/'profile'),'--use-mock-keychain','--password-store=basic','--disable-background-networking','--disable-sync','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions','--window-size='+str(max(w,540))+',900','--virtual-time-budget='+('1250' if shot else '31000')]
  if shot:args+=['--screenshot='+str(Path('.review/retest-'+shot+'-'+str(w)+'.png').resolve())]
  else:args+=['--dump-dom']
  r=subprocess.run(args+[url],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=65)
  dom=r.stdout.decode('utf8','replace')
  if shot:print('shot',shot,w,r.returncode,r.stderr[-150:]);return
  match=re.findall(r'<pre id="testlog">([^\r\n]*?)</pre>',dom)
  print(w,html.unescape(match[-1]) if match else [r.returncode,len(dom),r.stderr[:300],dom[-160:]],flush=True)
for spec in sys.argv[1:]:
 w,_,shot=spec.partition('-')
 run(int(w),shot)
