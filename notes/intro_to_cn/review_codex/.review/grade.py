from pathlib import Path
import json,re,datetime,collections
p=Path('複習包.html')
s=p.read_text(encoding='utf8')
m=re.search('<script type="application/json" id="pack">(.*?)</script>',s,re.S)
d=json.loads(m[1])
assert d['id']=='cn-dec22'
t=Path(r'C:/Users/yoshi/.codex/attachments/51fbc8c8-f02c-4f4f-a865-a5f84415f82e/貼上的文字.txt').read_text(encoding='utf8')
ids=list(dict.fromkeys(re.findall(r'## 第 \d+ 題 · (\w+) · .*?\n\n- 作答編號：(a-\w+)',t)))
lines=['q1|錯|SABDC　0　8S　9A　12B　11B|圖中初始距離、LS 每次更新、固定順序 S→A→B→D→C 與最終 (8,9,12,11) 都正確。已確認漏填一輪 DV。L10 p.20、L14 p.9。|第一輪只能用直連資訊。A=8，B=min(10,8+1)=9，C=min(8+5,10+3)=13，D=min(8+5,10+2)=12。下一輪才可用經 A 到 B 的捷徑，得到 C=12、D=11。|Undirected edges SA=2, SB=7, AB=1, BC=2, AC=8. Give S’s costs to A,B,C after one DV round and at convergence.|One round (2,3,9). C costs min(2+8,7+2)=9. Final (2,3,5) via S–A–B–C.']+Path('.review/feedback.txt').read_text(encoding='utf8').splitlines()
assert len(ids)==len(lines)==21
now=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
by={x['id']:x for x in d['items']}
results={}
log=['\n## 2026-12-20 15:57 作答批改','原始文字單見 .review/answers-1557.txt，含 q15 重複匯出。照片 IMG_4200.jpg 由學生確認。DV 初值 S=(8,10,∞,∞)，A=(8,1,5,5)，B=(10,1,3,2)，C=(∞,5,3,6)，D=(∞,5,2,6)。LS S→SA→SAB→SABD→SABDC，SA 後 9A 13A 13A，SAB 後 12B 11B，SABD 後 12B。未寫一輪 DV。']
for (qid,sub),line in zip(ids,lines):
 q,v,said,why,fix,*again=line.split('|')
 assert q==qid
 verdict={'對':'对','錯':'错','理':'答案对但理由错','只':'只有答案'}[v]
 if q!='q1':
  raw=t.split('作答編號：'+sub,1)[1].split('~~~~text\n',1)[-1].split('~~~~')[0]
  if q=='q15' and sub=='a-8d6tt':raw=t.split('作答編號：'+sub,1)[1].split('~~~~~text\n',1)[1].split('~~~~~')[0]
  said=said.replace('｜','|')
  assert all(x in raw for x in said.split(' / ')),(q,said)
 x=dict(id='rv-'+sub,type='miss',ref=q,sub=sub,topic=by[q]['topic'],verdict=verdict,said=said,why=why,fix=fix,at=now,src=by[q]['src'])
 if v!='對':
  x.update(redo=['2026-12-21'],whyType='其他' if v=='只' else '审题漏条件' if q in ['q1','q3'] else '计算失误' if q in ['q8','q16'] else '概念混淆',again=dict(stem='[自編] '+again[0],answer=again[1]))
 assert x['id'] not in by
 d['items'].append(x);results[q]=verdict
 log.append(f'- {qid} {sub} {verdict}。「{said}」{why} {fix}')
print(collections.Counter(results.values()))
log.append('12/21 閉卷重新驗證所有非「對」的題目。q12、q18 填空正確，補理由即可。未完成重測。')
d['today']=[dict(text='回看本次批改，重做錯題',go='miss'),dict(text='重新算一輪 DV 與收斂距離',go='quiz:t1'),dict(text='看 19 個重點與兩天安排',go='open:plan')]
d['made']=now
out=s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):]
Path('.review/answers-1557.txt').write_text(t,encoding='utf8')
Path('.review/before-1557.html').write_text(s,encoding='utf8')
p.write_text(out,encoding='utf8')
with Path('複習進度.md').open('a',encoding='utf8') as f:f.write('\n'.join(log)+'\n')
