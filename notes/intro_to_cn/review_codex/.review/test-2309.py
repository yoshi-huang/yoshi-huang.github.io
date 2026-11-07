from pathlib import Path
src=Path('.review/browser1221.py').read_text(encoding='utf8')
src=src.replace('rounds-preview.html','grade-2309.html').replace('length===36','length===58')
i=src.index(" for(let sec of ['A','B'])")
j=src.index(" go('quiz','roundB');await wait(200);typeIn('submission test');",i)
src=src[:i]+r"""
 let reviews=PACK.items.slice(-12);
 test(PACK.items.filter(x=>x.type==='miss').length===63 && REVS.rB4.length===2,'prior reviews');
 for(let r of reviews){
   let id=r.ref;
   go('quiz',r.topic);await wait(110);
   click('.exam-picks [data-index="'+(Number(id[2])-1)+'"]');await wait(80);
   test(curKey()===id&&REVS[id].length===1&&REVS[id][0].sub===r.sub,'wrong ref '+id);
   click('.rvc[data-act=revsheet]');await wait(100);
   test(body().includes(r.sub)&&body().includes(r.fix.slice(0,16))&&body().includes(r.why.slice(0,11)),'review sheet '+id);
   closeSheet(true);await wait(90);
   click('.dock [data-act=open]');await wait(90);noOverflow();
   test(q('.reveal .rvw .quote').textContent===r.said && q('.reveal .rvw-why').textContent.includes(r.why.slice(0,9)), 'question review '+id);
   test(missList().some(x=>x.id===r.id)===(r.verdict!=='對'),'wrong notebook '+id);
   if(r.verdict!=='對'){
     test(r.redo[0]==='2026-12-22' && !!qOf(r.id+'#again'),'redo '+id);
     go('miss');await wait(140);click('[data-act=mopen][data-id="'+r.id+'"]');await wait(140);
     test(!q('#again'),'hidden '+id);click('.dock [data-act=open]');await wait(130);test(!!q('#again'),'redo visible '+id); noOverflow();
   }else test(!r.redo,'no redo '+id);
   log.push(id+' '+r.verdict);
 }
 go('home');await wait(180);noOverflow();
 """+src[j:]
src=src.replace("await wait(8000)","await wait(16000)").replace("'31000'","'47000'")
exec(compile(src,'check2309','exec'))
