(function(){
'use strict';
const cfg=COURSE_DATA,root=document.querySelector('.cn'),q=(s,n=root)=>n.querySelector(s),list=(s,n=root)=>[...n.querySelectorAll(s)];
const sections=list('[data-step]'),select=q('select'),prev=q('.prev'),next=q('.next'),play=q('.play'),N=sections.length;
let i=0,auto=false,timer,focusBack,started=false;
const done=new Set(),tried=new Set(),hints=new Set(),redo=new Set();
const current=()=>sections[i], part=()=>cfg.steps[i], tell=(action,more={})=>parent.postMessage({ar:'cn',lesson:cfg.key,action,i,...more},'*');
root.classList.add('live');
function button(txt,click,to,cls=''){
 const b=document.createElement('button');b.type='button';b.textContent=txt;b.className=cls;b.addEventListener('click',click);to.append(b);return b;
}
function nav(){
 clearTimeout(timer);
 const ready=done.has(i);
 q('.count').textContent=(i+1)+' / '+N;
 select.value=i;
 [...select.options].forEach((opt,j)=>opt.textContent=(done.has(j)?'✓ ':'')+(j+1)+'  '+cfg.steps[j].head);
 list('.track i').forEach((a,j)=>a.className=i===j?'on':done.has(j)?'ok':'');
 prev.disabled=!i;next.disabled=!ready;next.textContent=i===N-1?(cfg.after?'下一課 →':'課程目錄'):'下一步 →';
 play.textContent=auto?'Ⅱ 暫停':(ready&&i===N-1?'↻ 回放':'▷ 連播');
 play.setAttribute('aria-pressed',auto);
 q('.navhint').textContent=auto?(ready?'讀完這一步後會自動前進':'等你答對再繼續'):(ready?'可繼續或回看前面的步驟':'先作答，答對再前進');
 if(auto&&ready){
  if(i===N-1){auto=false;nav();return}
  timer=setTimeout(()=>show(i+1),1000*Number(current().dataset.dur));
 }
}
function testArea(s,t){
 const area=q('.answers',s);area.replaceChildren();area.hidden=false;
 q('.result',s).replaceChildren();q('.experiment',s).hidden=true;q('.replay',s).hidden=true;
 q('.fig',s).innerHTML=t.initial;
 const multi=t.options.length&&t.answer.length>1;
 const form=document.createElement('div');form.className='answers';area.append(form);
 if(t.options.length){
  t.options.forEach((text,k)=>{
   const letter=String.fromCharCode(65+k);
   const b=button('',()=>{
    if(multi)b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true');
    else check(letter);
   },form,'option');
   const l=document.createElement('b');l.textContent=letter;b.append(l,document.createTextNode(text));b.dataset.letter=letter;
   if(multi)b.setAttribute('aria-pressed','false');
  });
 }else{
  const inputs=document.createElement('div');inputs.className='fields';form.append(inputs);
  t.fields.forEach((name,k)=>{
   const label=document.createElement('label');label.textContent=name;
   const f=document.createElement('input');f.required=true;f.autocomplete='off';f.maxLength=24;
   f.inputMode=t.bits==='pattern'?'text':t.bits?'numeric':'decimal';label.append(f);inputs.append(label);
  });
 }
 if(multi||!t.options.length){
  button(multi?'檢查選取的項目':'檢查答案',evaluate,form,'major');
  form.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT'&&e.key==='Enter'&&!e.isComposing){e.preventDefault();evaluate()}});
 }
 function evaluate(){
  let ans=multi?list('[aria-pressed=true]',form).map(b=>b.dataset.letter).join(''):list('input',form).map(f=>f.value.trim().normalize('NFKC').replace(/[xX]/g,'*'));
  if(!ans.length||Array.isArray(ans)&&ans.some(x=>!x)){q('.result',s).textContent='請先完成作答。';return}
  check(ans);
 };
}
function simulation(s,t){
 const lab=t.lab;if(!lab)return;
 const host=q('.experiment',s);host.replaceChildren();host.hidden=false;
 const title=document.createElement('strong');title.textContent=lab.title;host.append(title);
 const buttons=document.createElement('div');buttons.className='row';host.append(buttons);
 const note=document.createElement('output');note.setAttribute('aria-live','polite');host.append(note);
 let pos=lab.at;
 function draw(){
  q('.fig',s).innerHTML=lab.frames[pos];note.textContent=lab.notes[pos];
  list('button',buttons).forEach((b,j)=>{
   if(cfg.key==='lpm'){const v=(pos>>(3-j))&1;b.textContent=v;b.setAttribute('aria-label','翻轉左起第 '+(j+1)+' 位，目前為 '+v);b.setAttribute('aria-pressed',!!v)}
   else b.setAttribute('aria-pressed',j===pos);
  });
 }
 if(lab.opts.length>1)lab.opts.forEach((opt,j)=>button(opt,()=>{pos=cfg.key==='lpm'?pos^(1<<(3-j)):j;draw()},buttons));
 draw();
}
function explanation(s,t,again){
 const box=q('.result',s);box.className='result';box.replaceChildren();
 const head=document.createElement('b');
 const last=i===N-1;
 head.textContent=again?'回看解說':tried.has(i)||hints.has(i)?'已訂正或用過提示 · 稍後再試一次':last?'本次挑戰答對了':'答對了';
 const key=document.createElement('p');key.className='key';
 key.textContent=t.fields.length?t.fields.map((v,j)=>v+' = '+t.answer[j]).join('　'):[...t.answer].map(x=>x+'　'+t.options[x.charCodeAt(0)-65]).join('、');
 const line=document.createElement('p');line.textContent=t.why;box.append(head,key,line);
 if(t.english){const en=document.createElement('p');en.lang='en';en.className='en';en.textContent=t.english;box.append(en)}
 q('.answers',s).hidden=true;
 const bar=q('.replay',s);bar.hidden=false;bar.replaceChildren();
 button('重做這一步',()=>{auto=false;done.delete(i);tried.delete(i);hints.delete(i);redo.add(i);testArea(s,t);nav();window.scrollTo(0,0)},bar);
 if(t.lab)simulation(s,t);
 if(!again&&t.lab&&innerWidth<=900)q('.board',s).scrollIntoView({block:'start'});
}
function check(ans){
 const t=part(),s=current(),letters=typeof ans==='string';
 let bad=-1;
 if(letters){if(ans!==t.answer)bad=[...ans].find(c=>!t.answer.includes(c))?.charCodeAt(0)-65}
 else bad=t.answer.findIndex((v,j)=>t.bits?ans[j]!==v:!/^(?:\d+\.?\d*|\.\d+)$/.test(ans[j])||Number(ans[j])!==Number(v));
 const right=letters?ans===t.answer:bad===-1;
 if(!tried.has(i)||right)tell('answer',{ans,hint:hints.has(i),retry:tried.has(i)});
 if(right){done.add(i);explanation(s,t,false);nav();return}
 tried.add(i);const box=q('.result',s);box.replaceChildren();box.className='result wrong';
 const head=document.createElement('b');head.textContent=letters?'再試一次':t.fields[bad]+' 要再檢查';box.append(head);
 const why=document.createElement('p');
 why.textContent=!t.labOnly?t.why:(t.tips[bad]||'目前選到的都符合，還少了其他符合條件的項目。');
 if(!t.labOnly&&letters)why.textContent='你選了「'+t.options[bad]+'」。'+t.why;
 box.append(why);
 if(!letters&&navigator.userActivation?.isActive){const f=list('input',s)[bad];if(f){f.focus({preventScroll:true});f.select()}}
 if(t.labOnly)button('看解題提示',()=>{hints.add(i);why.textContent=t.why;box.lastChild.hidden=true},box);
 if(box.getBoundingClientRect().bottom>innerHeight)box.scrollIntoView({block:'nearest'});
}
function show(j){
 i=Math.max(0,Math.min(N-1,j));
 sections.forEach((s,k)=>s.hidden=k!==i);
 if(done.has(i)&&!q('.answers',current()).hidden)explanation(current(),part(),true);
 nav();window.scrollTo(0,0);
 if(started)tell('cursor');
}
function slide(){
 focusBack=document.activeElement;
 const o=q('.sourceLayer'),pic=q('img',o);
 q('.zoom').classList.remove('big');q('.magnify').textContent='放大';
 q('.sourcelabel').textContent=part().source;
 o.hidden=false;pic.removeAttribute('src');pic.alt='載入講義原圖';auto=false;nav();
 root.querySelector('main').inert=true;if(navigator.userActivation?.isActive)q('.close',o).focus();
 if(!done.has(i))hints.add(i);
 tell('page');
}
function closeSlide(){if(q('.sourceLayer').hidden)return;q('.sourceLayer').hidden=true;root.querySelector('main').inert=false;if(focusBack&&navigator.userActivation?.isActive)focusBack.focus()}
q('.close').onclick=closeSlide;
if(!cfg.steps[0].labOnly)button('逐頁讀講義',()=>{closeSlide();tell('read')},q('.sourceLayer .row'));
q('.magnify').onclick=e=>e.target.textContent=q('.zoom').classList.toggle('big')?'符合寬度':'放大';
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeSlide()});
select.onchange=()=>{auto=false;show(+select.value)};
prev.onclick=()=>{auto=false;show(i-1)};
next.onclick=()=>{auto=false;if(i===N-1)tell('next');else show(i+1)};
play.onclick=()=>{auto=!auto;if(auto&&i===N-1&&done.has(i))show(0);else nav()};
q('.menu').onclick=()=>tell('menu');
sections.forEach((s,k)=>{
 const t=cfg.steps[k];t.initial=q('.fig',s).innerHTML;
 q('.source',s).onclick=slide;
 testArea(s,t);
});
window.addEventListener('message',e=>{
 if(e.source!==parent||!e.data||e.data.key!==cfg.key)return;
 const d=e.data;
 if(d.cn==='load'&&!started){
  started=true;
  d.solved.forEach(j=>done.add(j));
  if(d.hint)hints.add(d.at);
  show(d.at);
 }else if(d.cn==='goto'&&Number.isInteger(d.at)){
  auto=false;closeSlide();show(d.at);if(!done.has(i))hints.add(i);
 }else if(d.cn==='image'&&d.idx===i){
  const pic=q('.sourceLayer img');pic.alt=part().source;pic.src=d.src;
 }
});
show(0);tell('init');
})();
