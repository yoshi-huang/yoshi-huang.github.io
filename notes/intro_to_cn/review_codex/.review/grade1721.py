from pathlib import Path
from datetime import datetime
import re,json,collections,itertools
w=Path('.review')
p=Path('複習包.html')
sp=Path('底稿.html')
def parse(file,key):
 text=file.read_bytes().decode('utf8')
 m=re.search('<script type="application/json" id="'+key+'">(.*?)</script>',text,re.S)
 return text,m,json.loads(m[1])
def rendered(text,m,d):
 return (text[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+text[m.end(1):]).encode('utf8')
raw=(w/'answers-1221-1721.md').read_text(encoding='utf8')
inputs=re.findall(r'## (rA\d) (a-\w+)\n~~~~text\n(.*?)\n~~~~',raw,re.S)
assert [(i,sub) for i,sub,_ in inputs]==list(zip(['rA'+i for i in '1345678'],['a-5mydn','a-h76gj','a-zfjtj','a-2tj6r','a-xaxbw','a-68svc','a-cbbhs']))
s,m,d=parse(p,'pack')
assert d['id']=='cn-dec22' and d['items'][:58]==parse(w/'rounds-preview.html','pack')[2]['items']
assert any(x.get('sub')=='a-fd9rp' and x.get('ref')=='rA8' for x in d['items'])
assert inputs[-1][-1]==Path('複習進度.md').read_text(encoding='utf8').split('rA8 · a-fd9rp · 錯',1)[1].split('~~~~text\n',1)[1].split('\n~~~~',1)[0]
now=datetime.now().strftime('%Y-%m-%d %H:%M')
old={x['id']:x for x in d['items']}
subs={x.get('sub') for x in old.values()}
revs=[]
def add(num,verdict,quote,why,fix,kind='',again=None):
 key,sub,body=inputs[len(revs)]
 assert key=='rA'+str(num) and quote in body and sub not in subs and old[key]['type']=='q'
 row=dict(id='rv-'+sub,type='miss',ref=key,sub=sub,topic=old[key]['topic'],verdict=verdict,said=quote,why=why,fix=fix,src=old[key]['src'],at=now)
 if verdict!='對':
  assert kind and again
  row.update(redo=['2026-12-22'],whyType=kind,again=dict(stem='[自編] '+again[0],answer=again[1]))
 if num==8:row['why']+=' 本段與 a-fd9rp 文字相同，保留兩個作答編號，複習時只需重做一次。'
 revs.append(row)
add(1,'對','network: 172.16.5.128 - 172.16.5.159',
'這是正確的整段範圍。你另列的廣播 .159、可用主機 .129–.158、共 32 個位址及 30 個可用主機都對。158 的二進位 10011110 和 32−27＝5 也正確。題目問 network address 時，單寫起點 .128，再畫出 100｜11110 的分界，推導就完整了。L8 p.40。',
'The last octet is 100|11110. Setting the five host bits to 00000 gives 172.16.5.128. Setting them to 11111 gives 172.16.5.159. Hosts run from .129 to .158.')
add(3,'對','S2: A->1     (actually is S1)',
'學到 A→1 正確。我把兩處括號理解為實體相鄰的交換器。① S2 的埠 1 接到 S1，幀的來源 MAC 仍是 A。兩台都學 A→1、出 2 和 3。② S2 學 C→2，S1 的埠 3 接到 S2，所以學 C→3，兩台都出 1。③ S1 學 B→2 並只出 1，請按題意補上「S2 –」。你對 VLAN 的判斷正確，B 改到 VLAN 2 後收不到 A 的廣播。L12_0 pp.42、50（印 6-42、6-50）。',
'The switch learns the original source MAC on the incoming port. For frame ③, S2 sees no frame. Flooding stays within the VLAN.')
add(4,'錯','(1(TCP) + 1)(1html + 1css + 2pic) = 8',
'每份檔案重建連線要 2 RTT，這條規則對。三式都漏了題幹的「Only the CSS reveals a font.」字型是第 5 份檔案。非持續連線為 5×2＝10。共用連線逐份取為 1＋5＝6。你最後一式已把 HTML 單列，這步對。題設忽略傳送時間，當下已知的兩張圖與 CSS 可在同一趟往返（RTT）取回，讀完 CSS 才知道字型網址，還要再一趟。L3 pp.29–30。',
'Serial nonpersistent HTTP takes 10 RTTs. Persistent HTTP without pipelining takes 6. With pipelining it takes 4. The four rounds are TCP setup → HTML → both images and CSS → font.',
'審題漏條件',('One new TCP connection is used with HTTP pipelining. HTML identifies a CSS file and an image. The CSS identifies two fonts. All objects are tiny, uncached and on the same server. Ignore DNS, TLS and processing. Give the RTT count and batches.',
'4 RTTs. TCP setup → HTML → CSS and image → both fonts together.'))
add(5,'對','(3,9,inf,inf)->(3,5,11,13) --> (3,5,7,8)',
'初值、第一輪和收斂值都正確。S-D=inf 說明沒有直連邊。第一輪經 A 的成本是 3＋10＝13，經 B 是 9＋5＝14，取 13。Dijkstra 固定順序 SABCD 正確，最短路徑 S–A–B–C–D 的成本 3＋2＋2＋1＝8。文字已答足題目，附圖未收到，圖上的演算未核。L10 pp.10、20。',
'The first round uses the initial vectors. D costs min(3 + 10, 9 + 5) = 13. At convergence, S–A–B–C–D costs 8.')
add(6,'答案對但理由錯','iBGP: inter-AS, tell R exit E is the gateway that can reach external prefix X.',
'True 和「X 經 E，OSPF 決定怎麼到 E」都對。錯在把 iBGP 標為 inter-AS。BGP 處理跨 AS 路由資訊，但 iBGP 的兩端位於同一個 AS，負責在內部傳遞這些資訊。不同 AS 之間由 eBGP 交換路由。題設指定重新收斂後只剩介面 4，所以改變的是 R 到 E 的出埠，E 本身不變。「no matter how」只適用於本題 E 仍可達且選路未變的條件。L10_1 p.15（印 5-15）、p.22。',
'True. R learns via iBGP within its AS that X is reachable through E. OSPF now routes R to the same E via interface 4 instead of 2.',
'概念混淆',('An AS border router learns prefix X from a neighboring AS, then distributes the route to R in its own AS. R uses OSPF inside this AS. Name the protocol for each of the two advertisements and the protocol that resolves the path to the border router.',
'eBGP between ASes, iBGP within the AS, and OSPF to reach the border router.'))
add(7,'錯','GBN: does not cover anything.',
'這句錯在漏掉 GBN 的累積確認。1–6 號資料全到了，遺失的是 ACK(3)。GBN 的 ACK(4) 已確認 1–4，ACK(6) 又確認到 6，所以不會逾時重傳 3–6。你對 SR 的兩句都對，ACK(4) 只確認 4，3 逾時只補 3。兩個 sender base 都漏填。base 指最早還未確認的編號，全部確認時指下一號，所以 GBN 為 7，SR 為 3。你補充的 TCP 有「確認到 4 之前」的概念，但單位是 byte。TCP ACK 4 表示下一個期待 byte 4，無法推成第 3 個封包已收到。L6 pp.30、35、43（印 3-30、3-35、3-43）。',
'GBN: ACK(4) covers packets 1–4. After ACK(6), base = 7 and no packet is retransmitted. SR: ACK(4) covers only packet 4. Base = 3. Only packet 3 is retransmitted on timeout.',
'概念混淆',('Packets 1–5 arrive in order. The receiver ACKs each one. Only ACK(2) is lost. All other ACKs arrive before timeout. There is no new data or wraparound. For GBN and SR, give the sender base and any retransmissions. What does ACK(3) cover?',
'GBN has base 6 and no retransmissions. ACK(3) covers 1–3. SR has base 2 and retransmits only 2 on timeout. ACK(3) covers 3 alone.'))
add(8,'錯','Integrity: modify the plaintext will change the digital signature.',
'Integrity 這個性質選對了。只改明文時，原簽章不會自動改變。用改過的內容重算摘要後，原簽章無法通過驗證。第二項寫 signer authentication 或 sender authentication。你兩次寫到 Lina，角色都顛倒了。註冊組簽署，Lina 驗證。題設說她已驗過憑證，憑證將註冊組的身分與其公鑰綁定。你說旁人能讀明文是對的，機密性的英文是 confidentiality。L13 pp.33、48（印 8-33、8-48）。',
'Lina verifies integrity and authenticates the registrar as the signer. The certificate binds the registrar’s identity to its public key. Anyone can read the plaintext, so there is no confidentiality.',
'概念混淆',('A library publishes a signed plaintext notice. Sam verifies it using the public key in a validated library certificate. Who signed, who verified, what does the certificate bind, and can a passerby read the notice? What happens if the date changes but the signature is kept?',
'The library signed and Sam verified. The certificate binds the library to its public key. Anyone can read the notice. The original signature fails to verify against the changed notice.'))
assert len(revs)==7 and {x['ref'] for x in revs if 'redo' in x}=={'rA4','rA6','rA7','rA8'}
assert len(set(x['id'] for x in revs)-set(old))==7
d['items'].extend(revs)
d['made']=now
ss,ms,src=parse(sp,'source')
pg=next(z for z in src['pages'] if z['m']=='m11' and z['p']==15)
assert pg['img']=='原頁/L10_network_alg_pre_1-15.jpg'
pg.update(status='已讀',method='看原圖',why='',fix='',topics=['自治系統 · OSPF / BGP'])
src['made']=now
for dest,content in [('pre-grade-1721.html',s.encode('utf8')),('pre-source-1721.html',ss.encode('utf8')),('graded-1721.html',rendered(s,m,d)),('graded-source-1721.html',rendered(ss,ms,src))]:
 f=w/dest
 if dest.startswith('pre-') and f.exists():assert f.read_bytes()==content
 else:f.write_bytes(content)
print(collections.Counter(x['verdict'] for x in revs))
for x in revs:print(x['ref'],x['sub'],x['verdict'],x.get('redo',''),x['said'])
