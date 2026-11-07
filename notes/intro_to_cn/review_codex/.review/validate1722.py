from pathlib import Path
s=Path('複習包.html').read_text(encoding='utf8')
a=s.rindex('})();')
test="""setTimeout(async()=>{let log=[WARN,innerWidth],wait=()=>new Promise(r=>setTimeout(r,250));try{for(let k of ['q17','rv-a-zqsxf#again','rA8','q13'])log.push([k,REVS[k].map(r=>r.sub)]);go('quiz','t17');await wait();log.push(document.body.innerText.slice(0,240));go('miss');await wait();log.push(document.body.innerText.slice(0,160),missList().filter(x=>x.id.startsWith("rv-a-") && x.m.at.startsWith("2026-12-21")).map(x=>x.id))}catch(e){log.push(e.message)}let p=document.createElement('pre');p.id='checkresult';p.textContent=JSON.stringify(log);if(parent===window)document.body.append(p);else parent.postMessage(p.textContent,'*')},400);"""
Path('.review/test.html').write_text(s[:a]+test+s[a:],encoding='utf8')

