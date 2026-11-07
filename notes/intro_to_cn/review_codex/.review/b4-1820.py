from pathlib import Path
from datetime import datetime
import json,re
p=Path('複習包.html');s=p.read_text(encoding='utf8')
m=re.search(r'<script type="application/json" id="pack">(.*?)</script>',s,re.S)
d=json.loads(m[1])
q=next(i for i in d['items'] if i['id']=='rB4')
assert d['id']=='cn-dec22' and d['made']=='2026-12-21 18:15'
t=datetime.now().strftime('%Y-%m-%d %H:%M')
item=dict(id='rv-a-6mttu-rev1820',type='miss',ref='rB4',sub='a-6mttu',topic=q['topic'],src=q['src'],at=t,verdict='錯',said='1011 / 1101 000 … CRC is 001 … 1101 001',why='18:20 訂正。除數 1011、補零、四步 XOR、商 1111、三位 CRC 001 和傳送字串 1101001 全對。只漏了題目最後要求的接收端餘數。傳送端除的是補零資料，接收端除的是收到的完整字串。L11 pp.16–17（印 6-16、6-17）。',fix='With no bit errors, dividing 1101001 by 1011 using modulo-2 division gives a remainder of 000.',whyType='審題漏條件',redo=['2026-12-22'])
assert item['id'] not in {i['id'] for i in d['items']}
d['items'].append(item);d['made']=t
out=s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):]
p.write_text(out,encoding='utf8')
new=json.loads(re.search(r'<script type="application/json" id="pack">(.*?)</script>',p.read_text(encoding='utf8'),re.S)[1])
assert new['items'][:-1]==json.loads(m[1])['items'] and new['items'][-1]==item
raw="""                 1 111
1011 / 1101 000
           1011
           ----------
             110 0
             101 1
           ----------
              11 10
              10 11
           ----------
                1 010
                1 011
           ----------
                0 001

CRC is 001

packet:
d      CRC
1101 001"""
with Path('複習進度.md').open('a',encoding='utf8') as f:
 f.write('\n## 2026-12-21 18:20 · rB4 · a-6mttu · 錯（漏答）\n學生先寫後看答案再改，自評會。保留原批改，本次屬同一題訂正，不重複計題。\n~~~~text\n'+raw+'\n~~~~\n'+item['why']+' '+item['fix']+'\n已用程式獨立核對兩次除法。12/22 考前不看提示重做一次，確認有列收端餘數。\n')
print(new['made'],new['items'][-1]['id'])
