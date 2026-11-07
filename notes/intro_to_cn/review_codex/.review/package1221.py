from rounds1221 import *
from verify1221 import byq
for section in 'AB':
 tid='round'+section
 d['topics'].append(dict(id=tid,name='閉卷重測 '+section,form='混合練習',count='8 題英文練習，L8–14 共 5 題、L1–7 共 3 題。題量依你確認的比重安排。這是練習配置，無考古題頻率或逐題配分資料。',basis=basis[section],**{'from':'推斷'}))
d['items']+=new
d['today']=[dict(text='閉卷重測 A · 英文作答',go='quiz:roundA'),dict(text='閉卷重測 B · 英文作答',go='quiz:roundB'),dict(text='回看錯題與上次批改',go='miss')]
d['notes']=[d['notes'][0],d['notes'][1],'12/21 兩組重測涵蓋上次 13 道待驗證題目，另加最長前綴、DNS 與 Slotted ALOHA。各組建議 25 分鐘，時間和自查要點皆為練習建議。','題目為改編或自編，英文答案及中文解析為補充。講義頁碼在各題解析末尾，L10_1、L12_0 以檔名尾碼區分。手機實機未核。']
d['made']=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
assert len({x['id'] for x in d['items']})==len(d['items'])==58
assert original['items']==d['items'][:42] and original['topics']==d['topics'][:19]
out=s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):]
def change(old,new):
 global out
 assert out.count(old)==1,(old,out.count(old))
 out=out.replace(old,new)
change('.qm{display:flex;',""".exam-picks{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:5px;margin:3px 0 12px}
.exam-picks button{background:var(--surface);text-align:center;border:1px solid var(--line-2);border-radius:9px;color:var(--ink-2);min-height:38px;position:relative;font-weight:600;font-size:14px;padding:0;cursor:pointer}
@media(max-width:465px){
  .hero .cd{font-size:clamp(21px,6.3vw,28px);white-space:nowrap}
  .hero .cd small{font-size:12px;margin:0 3px 0 1px}
  .hero .cd-w{font-size:12px;line-height:1.6}
  .hero .go kbd{display:none}
  .hero .go .gt{font-size:15px;white-space:normal}
}
@media(max-width:365px){
  .hero .cd-row{display:block}
  .hero .cd-w{text-align:left;margin-top:8px}
}
.exam-picks button.written{color:var(--good-text);background:var(--good-soft)}
.exam-picks button.written:after{content:"";position:absolute;width:4px;height:4px;border-radius:50%;bottom:3px;left:calc(50% - 2px);background:currentColor}
.exam-picks button[aria-current]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.exam-help{font-size:13px;color:var(--ink-2);line-height:1.55;margin:0 2px 10px}
.dock-in .btn.exam-btn{min-width:0;padding:0 5px;white-space:nowrap;font-size:15px}
.qm{display:flex;""")
change('function todoState(t){',"""function examRound(topic){ return topic === 'roundA' || topic === 'roundB'; }
function examWritten(id){ return attsOf(id).some(hasContent); }
function examBar(){
  return '<nav class="exam-picks" aria-label="切換題目">' + V.queue.map(function(id,i){
    var done = examWritten(id), label = id.slice(1);
    return '<button data-act="examjump" data-index="' + i + '"' + (i===V.pos ? ' aria-current="step"' : '') + (done ? ' class="written"' : '') + ' aria-label="' + label + (done ? ' 已作答' : ' 未作答') + '">' + label + '</button>';
  }).join('') + '</nav><p class="exam-help">建議 25 分鐘 · 英文作答 · 不用計算機<br>點題號可以換題，圓點表示已填答。寫完本組再看解析或交給 Agent 批改。</p>';
}
function todoState(t){""")
change("  if (mo){ var list = ofType(mo.t, topic), c = tally(list), done = list.length - c.none;", """  if (mo){ var list = ofType(mo.t, topic), c = tally(list), done = list.length - c.none;
    if (name==='quiz' && examRound(topic)) done=list.filter(function(it){return examWritten(it.id) || !!status(it.id);}).length;""")
change("  var h = bar(V.x.one ? '這道題' : modeTitle('刷題'),","  var isExam = examRound(V.topic) && !V.x.one;\n  var h = bar(V.x.one ? '這道題' : modeTitle('刷題'),")
change("(V.x.one ? '' : qmeter()) + '<div class=\"stage\"><article class=\"card main has-tools", "(V.x.one ? '' : (isExam ? examBar() : qmeter())) + '<div class=\"stage\"><article class=\"card main has-tools")
change("    if (mcq && !V.x.showOpts) h += hintBtn", """    if (isExam){
      h += '<button class="btn exam-btn" data-act="examjump" data-index="' + (V.pos-1) + '"' + (V.pos===0 ? ' disabled' : '') + '>上一題</button>'
        + '<button class="btn exam-btn" data-act="open">看解析</button>'
        + (V.pos+1 < V.queue.length ? '<button class="btn pri exam-btn" data-act="examjump" data-index="' + (V.pos+1) + '">下一題</button>' : '<button class="btn pri exam-btn" data-act="subopen" data-keys="' + esc(V.queue.join(',')) + '">交本組</button>');
    } else if (mcq && !V.x.showOpts) h += hintBtn""")
change("  if (a === 'open'){ markReveal(); V.open = true;", """  if (a === 'examjump' && V.name==='quiz' && examRound(V.topic)){
    var npos = Number(el.getAttribute('data-index'));
    if (!Number.isInteger(npos) || npos<0 || npos>=V.queue.length) return;
    flushAns(); UNDO=null; inkReset();
    var dir=npos<V.pos?'back':'fwd';
    V.pos=npos; V.open=false;
    V.x={ built:true, res:V.x.res, only:V.x.only, shuffle:V.x.shuffle, rvk:V.x.rvk };
    paint(dir); return;
  }
  if (a === 'open'){ markReveal(); V.open = true;""")
change("  var a = attFor(key, true); a.text = val; touchAtt(a);", """  var a = attFor(key, true); a.text = val; touchAtt(a);
  var pick=$('.exam-picks [aria-current]');
  if (pick && curKey()===key){
    var written=examWritten(key);
    pick.classList.toggle('written',written);
    pick.setAttribute('aria-label',pick.textContent+(written?' 已作答':' 未作答'));
  }""")
change("if (it.points && it.points.length) h += '<div class=\"lbl\">採分要點<span", """if (it.points && it.points.length) h += '<div class="lbl">' + (examRound(it.topic) ? '自查要點' : '採分要點') + '<span""")
change("it.points && it.points.length ? ['採分要點 ' + it.points.length", "it.points && it.points.length ? [(examRound(it.topic) ? '自查要點 ' : '採分要點 ') + it.points.length")
change(" : '先在上面寫（寫在紙上的拍照附上），再看答案，然後自己判會不會')", " : isExam ? '按「下一題」會保留作答。最後一題可按「交本組」匯出這組作答。' : '先在上面寫（寫在紙上的拍照附上），再看答案，然後自己判會不會')")
change("點題號可以換題，圓點表示已填答。寫完本組再看解析或交給 Agent 批改。","點題號可換題，圓點表示已填答。整組寫完再看解析。")
assert p.read_bytes() in [backup.read_bytes(),Path('.review/rounds-preview.html').read_bytes() if Path('.review/rounds-preview.html').exists() else b'']
Path('.review/rounds-preview.html').write_bytes(out.encode('utf8'))
print('validated preview',len(out))
