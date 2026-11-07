from pathlib import Path
import re
for f,n in [('複習包','test'),('底稿','source')]:
 p=Path(f+'.html')
 s=re.sub(r'<template data-extra="x\d+">.*?</template>','',p.read_text(encoding='utf8'),flags=re.S)
 p.write_text(s,encoding='utf8')
 j="""setTimeout(async()=>{
 let log=[],sleep=ms=>new Promise(r=>setTimeout(r,ms)),q=a=>document.querySelector(a),act=a=>q('[data-act="'+a+'"]')?.click(),body=()=>document.body.innerText;
 try{
 log.push(innerWidth,document.documentElement.scrollWidth,body().slice(0,18),body().includes('数据提示'))
 if(typeof go=='function'){
 go('home');await sleep(500);log.push(WARN,body().slice(0,70));openExtra('plan');await sleep(500);log.push([body().slice(0,90),document.querySelector('iframe')?.srcdoc.includes('12/20'),document.documentElement.scrollWidth]);go('topics');log.push(body().includes('路由演算法'));go('quiz','t1');let box=q('textarea[data-ans]');box.value='practice';box.dispatchEvent(new Event('input',{bubbles:true}));await sleep(550);if(!sessionStorage.done){sessionStorage.done=1;location.reload();return}
 log.push(JSON.stringify(localStorage).includes('practice'));act('open');await sleep(200);log.push(body().includes('关键步'));let no=Array.from(document.querySelectorAll('button')).find(b=>b.textContent.includes('不会'));no?.click();go('miss');log.push(body().includes('自动记入'));go('answers');await sleep(600);act('subopen');await sleep(650);log.push(!!q('[data-act=subcopy]'));go('phone');await sleep(650);act('gen');await sleep(6500);log.push(body().includes('内容一字不差'))
 }
 }catch(e){log.push(e.stack)}
 let out=document.createElement('pre');out.id='checkresult';out.textContent=JSON.stringify(log);if(parent===window)document.body.append(out);else parent.postMessage(out.textContent,'*')
},350);"""
 a=s.rindex('})();')
 Path('.review/'+n+'.html').write_text(s[:a]+j+s[a:],encoding='utf8')



