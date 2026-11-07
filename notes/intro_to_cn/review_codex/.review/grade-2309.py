from pathlib import Path
import re,datetime,json,collections,zlib
w=Path('.review')
p=Path('複習包.html')
base=p.read_bytes()
assert base==(w/'new-pack.html').read_bytes()
s=base.decode('utf8')
match='id="pack">(.*?)</script>'
m=re.search(match,s,re.S)
d=json.loads(m[1])
t=m[1]
for name,body in re.findall('<template data-extra="([^"]+)">(.*?)</template>',s,re.S):
 t+='\0'+name+'\0'+body
assert '%08x'%zlib.crc32(t.replace('\r\n','\n').encode('utf8'))=='0b794d6f'
assert d['id']=='cn-dec22' and len(d['items'])==109
by={x['id']:x for x in d['items']}
ai=(w/'answers-1221-2309.md').read_text(encoding='utf-8-sig')
fb=json.loads((w/'feedback-2309.json').read_text('utf8'))
rows=re.findall(r'## 第 (\d+) 題 · (\w+) · ([^\n]+)\n\n- 作答編號：([^\n]+)\n- 題幹開頭：([^\n]+)\n- 先作答還是先看答案：([^\n]+)\n.*?~~~~text\n(.*?)\n~~~~',ai,re.S)
assert len(rows)==len(fb)==12 and '0b794d6f' in ai
time=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
log=['\n### '+time+' 批改紀錄 · 每題按所交文字判讀']
new=[]
for i,(n,k,form,sub,begin,when,raw) in enumerate(rows,1):
 q=by[k]
 assert int(n)==i and form==q['form']
 assert re.sub(r'\s+',' ',q['stem'].replace('\n',' ⏎ ')).startswith(begin.rstrip('…').rstrip()),k
 v,said,why,fix,*rem=fb[k]
 assert said in raw and not any(r.get('sub')==sub for r in d['items']), (k,said,raw)
 assert v in ('錯','對','答案對但理由錯','只有答案')
 if '又改過' in when:why+='\n本次按看過答案後的訂正版判斷，還需閉卷重做。'
 row=dict(id='rv-'+sub,type='miss',ref=k,topic=q['topic'],sub=sub,verdict=v,said=said,why=why,fix=fix,at=time,src=q['src'])
 if v!='對':
  kind,st,ans=rem
  row.update(whyType=kind,redo=['2026-12-22'],again=dict(stem='[自編] '+st,answer=ans))
 else:assert not rem
 assert row['id'] not in by
 new.append(row)
 log.append(f'#### {k} · {sub} · {v} · {when}\n\n~~~~text\n{raw}\n~~~~\n\n{why}\n\n{fix}')
 print(k,sub,v,repr(said))
assert len(set(i['ref'] for i in new))==12
assert len(set(i['id'] for i in new))==12
counts=collections.Counter(i['verdict'] for i in new)
print(counts)
assert counts=={'對':4,'錯':4,'答案對但理由錯':2,'只有答案':2}
d['items'].extend(new);d['made']=time
out=s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):]
x=json.loads(re.search(match,out,re.S)[1]);orig=json.loads(m[1])
assert x['items'][:109]==orig['items'] and x['items'][109:]==new
assert {**x,'items':orig['items'],'made':orig['made']}==orig
assert sum('redo' in i for i in new)==8
(w/'grade-2309.html').write_bytes(out.encode('utf8'))
(w/'log-2309.md').write_text('\n\n'.join(log)+'\n',encoding='utf8')
assert all(raw in (w/'log-2309.md').read_text(encoding='utf8') for *_,raw in rows)
assert 16//2==8 and 8+3==11
for segments,want in [(['1','2','3','4','12','23','34','41'],(8,12)),(['1','2','3','4','1234'],(5,8))]:
 assert (len(segments),sum(map(len,segments)))==want
assert [sum(x)%2 for x in [[0,0],[1,1]]]==[0,0]
assert [sum(x)%2 for x in zip([0,0],[1,1])]==[1,1]
assert {(2,9):(5,11),(4,9):(6,11)}[4,9]==(6,11)
