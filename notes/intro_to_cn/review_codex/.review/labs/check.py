from pathlib import Path
import re,sys,html,subprocess,os,tempfile,json,concurrent.futures
lib=Path(__file__).parent
chrome=Path(os.environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe'
source=(lib/'preview.html').read_text(encoding='utf8')
def run(spec):
 w,mode,*arg=spec.split('-')
 w=int(w);h=844 if w<800 else 800
 with tempfile.TemporaryDirectory(prefix='cn-offline-') as tmp:
  p=Path(tmp)
  text=source.replace('image.src=p.img;', 'image.src=new URL(p.img,"'+Path.cwd().as_uri()+'/").href;')
  shot=mode not in ['test','qr','old','quick','read']
  hook="""window.addEventListener('error',e=>parent.postMessage({error:e.message},'*'));"""
  js="""
const wait=n=>new Promise(r=>setTimeout(r,n)),q=s=>document.querySelector(s);
const log=(...a)=>parent.postMessage({log:JSON.stringify(a)},'*');
let responses=[];
addEventListener('message',e=>{if(e.data?.checked)responses.push(e.data.checked);if(e.data?.oops)log('child err',e.data.oops)});
const click=s=>{let a=q(s);if(!a)throw Error('missing '+s);a.click()};
const assert=(v,x)=>{if(!v)throw Error(x)};
const check=()=>{if(document.documentElement.scrollWidth>innerWidth+1)log('wide',V.name,document.documentElement.scrollWidth,[...document.body.querySelectorAll('*')].filter(f=>f.getBoundingClientRect().right>innerWidth+1).slice(0,6).map(x=>[x.localName,x.className,x.getBoundingClientRect().right]));};
setTimeout(async()=>{try{
 log('opening',innerWidth,WARN.length,WARN.slice(0,2),ofType('q').length,REVS.rB4.length,PACK.items.length,document.body.innerText.slice(0,90));
 assert(!WARN.length,'data warnings');
 assert(ofType('q').length===207 && PACK.items.length===270 && REVS.rD8.some(t=>t.id==='rv-a-54vwy'),'content counts');
 go('home');await wait(340);check();
 """
  if shot:
   if mode not in ['home','tour']:js+="S.seen[TOUR_KEY]=today();"
   if mode=='reader':js+="click('.cnBtns [data-act=nav]');await wait(400);click('.cnReadBtn');cnReader();q('.crPage').value=396;q('.crPage').dispatchEvent(new Event('change'));"
   elif mode=='index':js+="click('.cnBtns [data-act=nav]');await wait(400);q('.cnUnit details').open=true;"
   elif mode!='home':
    key='cnL01' if mode=='tour' else mode
    idx=(int(arg[0])-1 if arg and arg[0].isdigit() else 0)
    js+='cnStart={key:"'+key+'",i:'+str(idx)+'};openExtra("'+key+'");await wait(500);'
    if 'static' in arg:js+="click('[data-act=lstatic]');"
    if 'solve' in arg:js+="tourPost({autoTest:'solve'});"
    if 'page' in arg:js+="tourPost({autoTest:'page'});"
  if mode=='read':js+="""
 S.seen[TOUR_KEY]=today();click('.cnBtns [data-act=nav]');await wait(350);click('.cnReadBtn');await wait(230);
 const fire=(s,v,e='change')=>{q(s).value=v;q(s).dispatchEvent(new Event(e,{bubbles:true}))};
 const pic=()=>q('.crPhoto img');
 const validate=async()=>{await pic().decode();assert(pic().naturalWidth>100&&q('.crEmpty').hidden,'img');let r=q('.cnReader');assert(r.scrollWidth<=r.clientWidth+1,'reader width')};
 assert(q('.crPage').options.length===880,'pagination');await validate();click('.crNext');await validate();click('.crPrev');
 fire('.crFind','TCP','input');assert(q('.crPage').options.length>10,'filter');log('TCP hits',q('.crPage').options.length);
 fire('.crFind','zzzzzzzzzzzzz','input');assert(!q('.crEmpty').hidden,'miss filter');fire('.crFind','','input');
 for(let j=0;j<15;j++){fire('.crFile',String(j));await validate();assert(q('.crPage').options.length===cnBooks[j].pages.length,'file '+j)}
 fire('.crFile','');fire('.crPage',879);await validate();click('.crZoom');assert(pic().width>1000,'zoom');click('.crZoom');
 assert(q('.crNext').disabled&&q('.crMeta').textContent.includes('49 / 49'),'edge');
 if(innerWidth>=800){
 let pages=cnBooks.flatMap(v=>v.pages);
 let images=Object.values(JSON.parse(document.getElementById('cn-images').textContent)).map(x=>'data:image/jpeg;base64,'+x);
 let paths=pages.map(p=>new URL(p.img,DIR).href).concat(images);
 for(let z=0;z<paths.length;z+=8)await Promise.all(paths.slice(z,z+8).map(async url=>{let i=new Image();i.src=url;await i.decode();assert(i.naturalWidth>100,'decode');i.removeAttribute('src')}));
 log('decoded',pages.length,images.length)
 }
 click('.crJump');await wait(600);tourPost({autoTest:'last'});await wait(200);
 assert(V.topic==='cnL13'&&responses[0]?.last===7,'last question');
 tourPost({autoTest:'page'});await wait(250);tourPost({autoTest:'read'});await wait(350);
 assert(q('.crPage').value==='878','representative');click('.crPrev');fire('.crPage',831);click('.crJump');await wait(250);tourPost({autoTest:'last'});await wait(180);
 assert(responses[1]?.last===0,'first item');log('reader links passed');
 """.replace('DIR',json.dumps(Path.cwd().as_uri()+'/'))
  if mode=='qr':js+="""
 go('phone');await wait(500);click('[data-act=gen]');await wait(33000);
 log('codes',GEN.done,GEN.ok,GEN.nImgs,document.body.innerText.slice(-350));
 assert(document.body.innerText.includes('內容一字不差'),'QR');
 """
  if mode=='old':js+="""
 let buf='';Object.defineProperty(navigator,'clipboard',{value:{writeText:async s=>{buf=s}}});
 if(!sessionStorage.reloaded){
   go('quiz','roundA');await wait(300);
   let field=q('textarea[data-ans]');field.value='testing A1';field.dispatchEvent(new Event('input',{bubbles:true}));await wait(750);
   sessionStorage.reloaded='yes';location.reload();return;
 }
 go('quiz','roundA');await wait(250);assert(q('textarea[data-ans]').value==='testing A1','old input');
 go('answers');await wait(180);click('[data-act=subopen]');await wait(260);click('[data-act=subcopy]');await wait(330);assert(buf.includes('testing A1'),'export');
 closeSheet(true);go('quiz','t1');await wait(300);click('.dock [data-act=open]');await wait(400);
 assert(document.body.innerText.includes('SABDC'),'history');log('old inputs, export and reviews OK');
 for(let sec of 'ABCDE'){go('quiz','round'+sec);await wait(300);check();assert(curKey()==='r'+sec+'1','round '+sec);}
 go('quiz','cnL01');await wait(400);check();log('lecture quiz',curKey(),document.body.innerText.slice(-290));
 """
  if mode in ['test','quick']:js+="""
 click('.cnBtns [data-act=nav]');await wait(390);check();assert(q('.cnUnit'),'index');
 log('Index',document.querySelectorAll('.cnUnit').length,document.querySelectorAll('.cnStep').length);
 q('.cnUnit details').open=true;click('.cnUnit .cnStep button');await wait(1600);
 log('tour',!!TOUR,TOUR?.k,TOUR?.stops.length);
 for(let k=0;k<4;k++){if(TOUR){log('guide',q('.tour-p').textContent);click('[data-tour=next]');await wait(600)}}
 if(TOUR)tourEnd();
 S.seen[TOUR_KEY]=today();
 for(let u of CN.slice(0,LIMIT)){
  if(u!==CN[0]){openExtra(u.key);await wait(550)}
  check();responses=[];if(u===CN[0])log('doc',q('#lframe')?.srcdoc?.length,lessonReady(),q('#lframe')?.srcdoc?.slice(-180));
  tourPost({autoTest:'run'});
  for(let k=0;k<160&&!responses.length;k++)await wait(80);
  assert(responses.length,'frame '+u.key+' '+document.body.innerText.slice(-100));
  let v=responses[0];
  log('ran',u.key,v,cnProgress(u));
  assert(v.ok,'child failed '+u.key);
  assert(cnProgress(u)===u.list.length&&S.auto[u.list[0].id],'grade '+u.key);
  click('[data-act=lstatic]');await wait(200);check();
  assert(CT.steps.length===u.list.length,'static length');
  for(let k=0;k<u.list.length;k++){
   lessonShow(k);
   let s=CT.steps[k];
   assert(s.querySelector('.still').offsetHeight>0&&!s.querySelector('.answers').offsetHeight&&s.querySelector('svg').clientWidth>50,'static visibility '+u.key);
   assert(s.scrollWidth<=s.clientWidth+1,'static overflow '+u.key+' '+k);
  }
  click('[data-act=lfull]');await wait(400);assert(q('#lframe'),'return full');tourPost({autoTest:'last'});await wait(200);
  assert(responses.length===2&&responses[1].last===u.list.length-1&&responses[1].done===u.list.length,'restore '+u.key);
 }
 click('.cdock [data-to=quiz]');await wait(250);check();log('quiz',curKey(),V.queue.length);
 go('miss');await wait(250);check();assert(S.auto['cnL01-01'],'miss');
 log('miss count',missList().length,WARN.length);
 """.replace('LIMIT','20' if mode=='test' else '1')
  js+="""
 log('ALL PASS')
 }catch(e){log('ERROR',e.stack,document.body.innerText.slice(0,150))}
 },300)
 """
  child="""
 function attempt(ok){
  const t=part(),s=current();
  if(t.fields.length){list('input',s).forEach((el,k)=>el.value=ok?t.answer[k]:'99');q('.answers .major',s).click()}
  else {
   let p=ok?t.answer:([...'ABC'.slice(0,t.options.length)].find(c=>!t.answer.includes(c))||'A');
   for(const c of p) q('[data-letter='+c+']',s).click();
   if(t.answer.length>1)q('.answers .major',s).click();
  }
 }
 addEventListener('error',e=>parent.postMessage({oops:e.message},'*'));
 addEventListener('message',async e=>{
 if(!e.data?.autoTest)return;
 const wait=n=>new Promise(r=>setTimeout(r,n)),send=checked=>parent.postMessage({checked},'*');
 const assert=(x,k)=>{if(!x)throw Error(part().head+' '+k)};
 try{
  if(e.data.autoTest==='solve'){attempt(true);return}
  if(e.data.autoTest==='page'){slide();return}
  if(e.data.autoTest==='read'){q('.sourceLayer .row').lastElementChild.click();return}
  if(e.data.autoTest==='last'){send({last:i,done:done.size});return}
  let warn=[],checks=0,diags=0;
  for(let j=0;j<N;j++){
    assert(i===j,'index');let s=current();let t=part();
    let area=q('.answers',s);
    assert(area.offsetHeight>0&&next.disabled,'active items');
    if(area.getBoundingClientRect().bottom>innerHeight+1)warn.push([j,Math.round(area.getBoundingClientRect().bottom-innerHeight)]);
    assert(document.documentElement.scrollWidth<=innerWidth+1,'mobile viewport');
    let svg=q('.fig svg',s);
    for(let x of list('text',svg)){const r=x.getBoundingClientRect(),b=svg.getBoundingClientRect();assert(!x.textContent||r.left>=b.left-3&&r.right<=b.right+3,'graphic overflow '+x.textContent)}
    if(!j){attempt(false);assert(q('.wrong',s)&&next.disabled,'failed answer');if(t.answer.length>1&&t.options.length)list('[aria-pressed=true]',s).forEach(el=>el.click())}
    attempt(true);assert(done.has(j)&&q('.result',s).textContent&& !next.disabled,'answer accepted');
    if(t.lab){
     list('.experiment button',s).forEach(b=>{b.click();assert(q('output',s).innerText,'switch')});diags++;
    }
    if(!j||j===N-1){
     slide();
     for(let z=0;z<35&&!q('.sourceLayer img').naturalWidth;z++)await wait(60);
     assert(q('.sourceLayer img').naturalWidth>100,'picture');checks++;closeSlide();
    }
    if(j<N-1)next.click();
  }
  send({ok:true,checks,diags,warn});
 }catch(e){send({ok:false,error:e.stack?.slice(0,360)})}
 });
 """
  if mode not in ['home','tour','qr','old','index']:
   text=text.replace("show(0);tell('init');",child+"\nshow(0);tell('init');")
  pos=text.rindex('})();')
  text=text[:pos]+js+text[pos:]
  (p/'test.html').write_text(text.replace('<head>','<head><script>'+hook+'</script>',1),encoding='utf8')
  outer='''<!doctype html><meta charset="utf-8"><style>body{margin:0}iframe{border:none}pre{white-space:pre-wrap}</style><script>onmessage=e=>{let a=e.data?.log||e.data?.error;if(a){let n=document.createElement("pre");n.textContent=a;document.body.append(n)}}</script><iframe src="test.html" width="'''+str(w)+'" height="'+str(h)+'"></iframe>'
  top=p/'top.html';top.write_text(outer,encoding='utf8')
  args=[str(chrome),'--headless=new','--user-data-dir='+str(p/'profile'),'--use-mock-keychain','--password-store=basic','--disable-background-networking','--disable-sync','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions','--window-size='+str(max(w,540))+','+str(h),'--virtual-time-budget='+('3200' if shot else '118000')]
  if 'dark' in arg:args+=['--force-dark-mode']
  args+=['--screenshot='+str((lib/(spec+'.png')).resolve())] if shot else ['--dump-dom']
  node=['node',str(lib/'browser.cjs'),str(chrome),top.as_uri(),spec,str(w+20),str(h+20),'y' if shot else 'n']
  r=subprocess.run(node if mode!='qr' else args+[top.as_uri()],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=140)
  result=html.unescape(r.stdout.decode('utf8','replace'))
  (lib/(spec+'.log')).write_text(result,encoding='utf8')
  print(spec,r.returncode,result[-1900:],r.stderr[-180:],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(run,sys.argv[1:]))
