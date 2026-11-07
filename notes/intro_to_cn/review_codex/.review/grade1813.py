from pathlib import Path
import json,re,datetime,itertools
p=Path('複習包.html');s=p.read_text(encoding='utf8')
m=re.search('<script type="application/json" id="pack">(.*?)</script>',s,re.S);d=json.loads(m[1])
assert d['id']=='cn-dec22' and d['made']=='2026-12-21 17:25'
now=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
by={x['id']:x for x in d['items']}
log=['\n## 2026-12-21 18:13 · B 組 7 題（學生標記沒看答案，未自評）']
def grade(n,sub,raw,said,why,fix,kind='',again=None):
 k='rB'+str(n);q=by[k]
 assert all(x in raw for x in said.split(' / ')) and 'rv-'+sub not in by
 v='錯' if kind else '對'
 row=dict(id='rv-'+sub,sub=sub,ref=k,topic=q['topic'],type='miss',verdict=v,said=said,why=why,fix=fix,src=q['src'],at=now)
 if kind:row.update(whyType=kind,redo=['2026-12-22'],again=dict(stem='[自編] '+again[0],answer=again[1]))
 d['items'].append(row)
 log.append(f'### {k} · {sub} · {v}\n~~~~text\n{raw}\n~~~~\n{why}\n{fix}')
grade(1,'a-cqep4','''(a).
WAN side
dest: 128.119.40.186:80
LAN side
dest: 138.76.29.7:5002

(b).
False
modify IP:port will make TCP checksum error, because TCP checksum need these 4 info(src/dest IP/port) to compute.''','dest: 128.119.40.186:80 / dest: 138.76.29.7:5002 / False',
'伺服器在回程是來源。你寫在 LAN 的公開端點實際是 WAN 目的端。用 5002 找第二列，內部目的端就是 10.0.0.2:3345。False 正確，兩端 IP 和埠都受檢查碼涵蓋，但這次只改目的 IP 和目的埠。舊值未必每次都不同，不能假定永遠可沿用。L14 p.8、L9 p.22。',
'WAN destination 138.76.29.7:5002 → LAN destination 10.0.0.2:3345. NAT must account for the destination IP in the TCP pseudo-header and the destination port in the TCP header.','審題漏條件',('Same table: 10.0.0.1:3345 ↔ 138.76.29.7:5001. A reply from 128.119.40.186:80 arrives for port 5001. Give its source and both destinations.','Source stays 128.119.40.186:80. Destination 138.76.29.7:5001 → 10.0.0.1:3345.'))
grade(2,'a-se56n','''1,500-byte = 12000 bits = 12 Kb = 0.012 Mb
0.012/6 = 2ms;  0.012/3 = 4ms (d_trans)

last bit reach the destination: d_trans+d_prop
first packet: 2+1+4+2 = 9ms
second packet: 2(p1 trans at 6Mbps link) + (2+1) + 2(p1 trans at 3Mbps link) + (4+2) = 2+2+1+2+4+2 = 13ms

all: 13 ms

queueing delay:
2(p1 trans at 6Mbps link) + 2(p1 trans at 3Mbps link) = 4ms

bottleneck: 3 Mbps link''','2(p1 trans at 6Mbps link) + 2(p1 trans at 3Mbps link) = 4ms',
'換算 12,000 bits、兩段傳輸 2 和 4 ms、到達 9 和 13 ms、瓶頸 3 Mbps 都對。第一段的 2 ms 是第二包晚出發的時間。路由器在 t=3 收齊第一包，從 3 傳到 7。第二包在 t=5 收齊，只等到 7。你的 13 ms 式子其實已用對這段等待。L2 pp.30、40（印 1-30、1-40）。',
'Router queueing delay = 7 − 5 = 2 ms. Packet 2 arrives at 7 + 4 + 2 = 13 ms.','概念混淆',('P1 occupies the router output from 4 to 10 ms. P2 arrives in full at 7 ms and needs 6 ms to transmit and 1 ms to propagate. Give its wait and last-bit arrival.','Wait 10−7=3 ms. Arrival 10+6+1=17 ms.'))
grade(3,'a-7d55g','''(a).
0000/0 -> link 1
1000/1 -> link 2
1011/4 -> link 3

(b).
0111 -> link 1
1010 -> link 2
1011 -> link 3
1111 -> link 2

only 1011 will go to link 3 because link 3 has the strictest (longest-prefix) and only 1011 is fitted.''','only 1011 will go to link 3 because link 3 has the strictest (longest-prefix) and only 1011 is fitted.',
'三條規則、四個輸出 1、2、3、2，以及只有 1011 能符合 /4 都對。缺的是題目另要求列出 1011 同時符合哪些長度。/0 接受全部，/1 接受開頭為 1 的位址，/4 才是精確匹配。本題按漏答判定。L14 p.7。',
'1011 matches /0, /1 and /4. The /4 rule wins because it has the longest matching prefix.','審題漏條件',('Default → 1, 10** → 2, 100* → 3. For 1001, list all matching lengths and the winning link.','/0, /2, /3. Link 3 wins.'))
grade(4,'a-6mttu','''                 1
1101 / 1101 000
           1101
           ----------
                    000

CRC is 000

packet:
d      CRC
1101000''','1101 / 1101 000 / CRC is 000 / 1101000',
'補三個 0 正確。左邊除數要用 G=1011，你用了資料 D=1101。1101000 是補零的被除數。每一步把 1011 對齊最左邊的 1 再 XOR。題目還要寫收端餘數。L11 p.17（印 6-17）。',
'1101000 XOR 1011000 = 0110000\n0110000 XOR 0101100 = 0011100\n0011100 XOR 0010110 = 0001010\n0001010 XOR 0001011 = 0000001\nCRC = 001. Send 1101001. Receiver remainder = 000.','審題漏條件',('D=1010, G=1011. Give the padded dividend, CRC, transmitted bits and receiver remainder.','1010000 XOR 1011000 = 0001000. XOR 0001011 = 0000011. CRC 011, send 1010011, receiver 000.'))
grade(5,'a-akdfk','''True
The resolver can skip the root, because local DNS resolver has a valid cached for .edu TLD. The resolver can start with .edu TLD.

local DNS resolver -> .edu TLD
.edu TLD -> local DNS resolver
local DNS resolver -> Authoritative DNS Server
Authoritative DNS Server -> local DNS resolver

How many external queries would the same lookup need immediately afterward with a valid cached answer?  0, has already cached''','True / The resolver can start with .edu TLD. / 0, has already cached',
'有效的 .edu 轉介與位址讓你跳過 root。四個箭頭的往返順序正確，只有向外的兩次請求算查詢。第二次已有有效 A 記錄，外部查詢為零。L4 pp.38、40。','Two external queries: the .edu TLD server, then the authoritative server. A valid cached answer reduces the next lookup to zero external queries.')
grade(7,'a-qquze','''(a).
initial : cwnd = 2  [Slow Start]
1RTT : cwnd = 4
2RTT : cwnd = 8  [Congestion Avoidence]
3RTT : cwnd = 9
4RTT : cwnd = 10
5RTT : cwnd = 11

(b).
wnd = min(9, 11) = 9
9-6 = 3, 3 additional MSS may be sent.''','2RTT : cwnd = 8  [Congestion Avoidence] / 3RTT : cwnd = 9 / wnd = min(9, 11) = 9',
'五個數值與可再送 3 MSS 都對。按你在第 2 輪結束時標示進入新階段理解。該輪仍由 4 倍增至 8，第 3 輪才首次線性增加。考試請明寫 RTT 3，拼作 Congestion Avoidance。較小的 rwnd=9 是限制。L7 pp.15、37–38。','4, 8, 9, 10, 11 MSS. RTT 3 is the first linear increase. The receive window limits the sender to 9 − 6 = 3 additional MSS.')
grade(8,'a-gnkv4','''(a).
1/2 * (1/2)^2 = 1/8

(b).
(1/2) nCr(3,1) * (1/2)^2 = 3/8

(c).
idle slot:
(1/2)^3 = 1/8
collision:
1- idle - success = 1 - 1/8 - 3/8 = 1/2

only 3 status: everybody idle, collision or somebody succeed.

(d).
(a) means the choosen one(A) succeed; (b) means somebody succeed, it can be anybody.''','1/2 * (1/2)^2 = 1/8 / (1/2) nCr(3,1) * (1/2)^2 = 3/8 / 1- idle - success = 1 - 1/8 - 3/8 = 1/2',
'指定 A 成功只計 A 傳、B 和 C 靜默。任一成功有三個互斥選擇，乘 3 正確。閒置和碰撞也正確，補集算式已驗證三種情況涵蓋全部。L11 p.28（印 6-28）。','Idle + exactly one success + collision = 1/8 + 3/8 + 4/8 = 1. A specific host succeeds with probability 1/8.')
assert [1 if n<8 else 3 if n==11 else 2 for n in range(16)]==[max([(0,1)]+([(1,2)] if i>=8 else [])+([(4,3)] if i==11 else []))[1] for i in range(16)]
assert [sum(sum(x)==k for x in itertools.product(range(2),repeat=3)) for k in range(4)]==[1,3,3,1]
w=2
for i in range(5):w=w*2 if w<8 else w+1
assert w==11 and min(9,w)-6==3
tx=[1500*8/r/1000 for r in (6,3)]
a,b=tx[0]+1,2*tx[0]+1
assert (a+tx[1]+2,a+tx[1]-b,a+2*tx[1]+2)==(9,2,13)
def crc(x):
 while x>=8:x^=11<<(x.bit_length()-4)
 return x
assert list(map(crc,[104,105,80,83]))==[1,0,3,0]
log.append('3 題對，4 題錯或漏答。B6 本單未附。12/22 考前建議不看提示重做 B1、B2、B3、B4。B7 按 RTT 2 結束時切換判讀。變式及英文訂正自編。')
d['made']=now
Path('.review/pre-1813.html').write_text(s,encoding='utf8')
p.write_text(s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):],encoding='utf8')
with Path('複習進度.md').open('a',encoding='utf8') as f:f.write('\n\n'.join(log)+'\n')
print(now,len(d['items']))
