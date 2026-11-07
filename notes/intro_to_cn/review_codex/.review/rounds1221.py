from pathlib import Path
import datetime, json, re
from listing import fs
p=Path('複習包.html')
backup=Path('.review/pre-retest-1221.html')
srcbytes=p.read_bytes()
if not backup.exists(): backup.write_bytes(srcbytes)
s=backup.read_bytes().decode('utf8')
m=re.search(r'<script type="application/json" id="pack">(.*?)</script>',s,re.S)
d=json.loads(m[1])
assert d['id']=='cn-dec22' and len(d['items'])==42
original=json.loads(m[1])
new=[]
basis={'A':[], 'B':[]}
parents={}
def ref(code):
 i,n=map(int,code.split('.'))
 f=fs[i-1]
 assert (Path('原頁')/f'{f.stem}-{n}.jpg').exists()
 r=dict(file=f.name,page=n)
 if i in [2,6,7,12,13,15]:
  r['printed']=str({2:1,6:3,7:3,12:6,13:6,15:8}[i])+'-'+str(n)
 return r
def cite(r):
 f=r['file']
 tag=f.split('_')[0]+('_1' if f.startswith('L10_') and f.endswith('_1.pdf') else '_0' if f.startswith('L12_') else '')
 return tag+' p.'+str(r['page'])+('（印 '+r['printed']+'）' if 'printed' in r else '')
def question(label,parent,kind,codes,form,stem,answer,steps,pitfall,points=()):
 refs=[ref(code) for code in codes.split()]
 section=label[0]
 tid='round'+section
 assert label==('A' if len(new)<8 else 'B')+str(len(new)%8+1)
 for r in refs:
  if r not in basis[section]:basis[section].append(r)
 origin={'from':kind,'checked':True}
 if kind=='改編':origin.update(refs[0])
 x=dict(id='r'+label,type='q',topic=tid,src=origin,form=form,stem=label+'　'+stem,answer=answer,steps=steps+['講義依據見 '+'、'.join(map(cite,refs))+'。'],pitfall=pitfall)
 if points:x['points']=[dict(label=k,keywords=v) for k,v in points]
 new.append(x)
 parents[label]='q'+str(parent)
question('A1',16,'自編','8.40 9.5','計算',
"""A host is configured as 172.16.5.158/27 on a conventional IPv4 LAN.
(a) Give the network and broadcast addresses.
(b) Give the first and last usable addresses, the total number of addresses and the usable host count.
Show how you found the block boundaries.""",
"""Network 172.16.5.128, broadcast 172.16.5.159.
Usable range 172.16.5.129–172.16.5.158.
32 addresses, 30 usable hosts.""",
['前 27 位固定，主機位有 5 位。每一段含 2⁵ = 32 個位址。','158 落在 128 到 159。二進位切成 100｜11110，將後五位全清零得 128，全部設為 1 得 159。','一般 IPv4 LAN 扣除頭尾，留下 129 到 158。題目的 .158 本身就是最後一台可用主機。'],
'31 是相對於網段起點的偏移量。算廣播要從 .128 加 31。')
question('A2',13,'改編','6.65 6.43 6.44','數字填充',
"""TCP starts with client ISN 299 and server ISN 899. The handshake carries no data. The client then sends 18 bytes. After receiving them, the server replies with 7 bytes and acknowledges all 18. All bytes arrive in order.
Give (Seq, ACK) for each segment.
(a) The client's final handshake ACK
(b) The server's 7-byte reply
(c) The client's pure ACK for that reply
Show each direction's data byte range.""",
"""(a) (300, 900)
(b) (900, 318)
(c) (318, 907)
Client data bytes 300–317. Server data bytes 900–906.""",
['兩個方向分開記。各自的 SYN 佔一號，交握第三步的純 ACK 不佔號。','用戶端從 300 送 18 bytes，最後一個編號是 317。伺服器下一個期待 318，自己的資料從 900 起算。','伺服器送 900 到 906，所以用戶端回 ACK 907。用戶端下一個可用序號仍是 318。'],
'ACK 寫下一個期待的 byte。不要在純 ACK 之後把 Seq 再加 1。')
question('A3',5,'改編','16.5 13.41 13.42 13.50','編號填充＋簡答',
"""Two learning switches start with empty tables. All ports below belong to one VLAN. There are no other ports or frames.
S1 ports   1–A    2–B    3–S2
S2 ports   1–S1   2–C    3–D
① A broadcasts an ARP request for C.
② C unicasts its reply to A.
③ B sends a unicast frame to A.
For each frame, list the new source→port entry and the outgoing ports at each switch. Use “–” if a switch sees no frame. If only B moves to VLAN 2, would B receive ①? Why?""",
"""① S1 learns A→1, sends on {2,3}. S2 learns A→1, sends on {2,3}.
② S2 learns C→2, sends on {1}. S1 learns C→3, sends on {1}.
③ S1 learns B→2, sends on {1}. S2 –.
No. The broadcast stays in A's VLAN.""",
['每台交換器都用該幀的來源 MAC 和本機入埠學習，再用目的 MAC 查出埠。','① S2 從自己的 1 號埠收到廣播，學到 A。② 回覆先到 S2，S1 收到時入埠是 3。兩台都已有 A 的位置。','③ S1 已知 A 在埠 1，所以不會把這一幀送到 S2。若只有 B 換 VLAN，第一次廣播也不會送給 B。'],
'學到的埠和實際轉送的埠要分欄寫。S1 的 3 與 S2 的 1 是同一條線的兩端。',
[('逐幀列來源和入埠','source MAC, ingress port'),('逐幀列出埠與未收到的交換器','egress ports, S2 –'),('說明 VLAN 範圍','broadcast domain')])
question('A4',9,'自編','3.29 3.30 16.12','計算',
"""A browser fetches an HTML page. The HTML reveals two images and one CSS file. Only the CSS reveals a font. All files are tiny and on one server. Start with no connection or cached files. Ignore DNS, TLS, processing and transmission time. No parallel connections.
Count RTTs for (a) serial nonpersistent HTTP, (b) one persistent connection without pipelining, and (c) one persistent connection with pipelining. Show the request batches in (c).""",
"""(a) 10 RTTs. (b) 6 RTTs. (c) 4 RTTs.
In (c) the rounds are TCP setup → HTML → both images and the CSS → font.""",
['總共 5 份檔案。非持續連線每份都要建立 TCP 再請求，5 × 2 = 10。','持續連線只建立一次。逐份請求時是 1 + 5 = 6。','管線化依發現順序分批。第 1 RTT 建連，第 2 RTT 取 HTML，第 3 RTT 取兩張圖與 CSS，第 4 RTT 才能取字型。'],
'字型網址要等 CSS 回來才知道。把所有相依物件都放到 HTML 後的同一批會少一輪。')
question('A5',1,'改編','16.9 10.20 10.10','計算',
"""An undirected network has exactly these links and costs.
SA=3, SB=9, AB=2, AC=8, AD=10, BC=2, BD=5, CD=1.
All routers start with direct costs, zero to self and ∞ otherwise.
(a) Write S's distance vector in order (A,B,C,D) initially, after ONE synchronous exchange, and at convergence. Show both first-round candidates for D.
(b) Give Dijkstra's settlement order from S and the final path to D.""",
"""Initially (3, 9, ∞, ∞).
After one exchange (3, 5, 11, 13). D costs min(3 + 10, 9 + 5) = 13.
At convergence (3, 5, 7, 8).
Order S, A, B, C, D. The best path to D is S–A–B–C–D.""",
['第一輪用 S 到 A、B 的直連成本 3、9。A 留在 3，B 降為 3 + 2 = 5，C 取 min(3 + 8, 9 + 2) = 11。','D 的兩個候選值為 13、14。第一輪內不能拿新算出的 B = 5 再更新 D。','用 Dijkstra 驗算。固定 A 後 B、C、D 為 5、11、13。固定 B 後 C、D 為 7、10。固定 C 後 D 降至 8。'],
'提交前檢查三列距離是否都有填。只寫最短路徑還缺初始向量與第一次交換。')
question('A6',2,'改編','11.22','是非＋理由',
"""R selects exit E for external prefix X via iBGP. Before an internal link failure, OSPF reaches E through interface 2. After reconvergence, its only route to E uses interface 4. The BGP route and next hop are unchanged.
True or false? R can now forward packets for X on interface 4 without selecting a different BGP exit. Explain each protocol's role.""",
"""True. BGP still selects E for X. OSPF now resolves E via interface 4, so R forwards traffic for X on interface 4.""",
['先寫外部前綴 X 對應哪個出口。題設已指定選擇 E。','再查如何從 R 抵達 E。域內路由重新收斂後，通往同一個 E 的本地介面由 2 改成 4。'],
'出口路由器和本機出埠是兩個不同的決定。',
[('指出哪個決定維持不變','BGP, X via E'),('說明改變的域內路徑','OSPF, interface 4')])
question('A7',12,'自編','6.30 6.31 6.35','編號填充＋理由',
"""Packets 1–6 fit in the sender window and all reach the receiver in order. The receiver sends an ACK for every packet. Only ACK(3) is lost. All other ACKs arrive before any timeout. There is no new data or sequence wraparound.
For Go-Back-N and Selective Repeat, give the sender base after these ACKs and the packets retransmitted on the first timeout, if any. Explain what ACK(4) covers in each protocol.""",
"""GBN has base 7 and no retransmission. ACK(4) covers packets 1–4, and ACK(6) covers all six.
SR has base 3 and retransmits only packet 3. ACK(4) confirms packet 4 alone.""",
['這次遺失的是 ACK，接收端已經收齊資料。GBN 的 ACK(4) 會一起確認第 3 包，ACK(6) 使 base 前進到 7。','SR 分別記錄每一包。即使 4、5、6 有確認，3 仍未確認，逾時只重送 3。'],
'本題 ACK(n) 依講義的封包編號定義。勿套用 TCP 的下一個 byte 編號。',
[('GBN 的 base 與重傳集合','7, cumulative, none'),('SR 的 base 與重傳集合','3, individual ACK, only 3')])
question('A8',7,'改編','15.33 15.48 16.14','簡答',
"""The registrar publishes a plaintext timetable and a digital signature on its digest. Lina has validated a certificate that binds the registrar to a public key. The signature verifies with that key.
Which two properties of the timetable can Lina check? What does the certificate establish? Can another student read the timetable without a private key? Explain.""",
"""Lina can check integrity and authenticate the signer as the registrar. The certificate binds the registrar's identity to the public key. Anyone can read the plaintext because the signature provides no confidentiality.""",
['先問資料能否公開閱讀。時刻表以明文發佈，所以讀取不需要私鑰。','驗簽可核對訊息完整性。可信憑證把驗簽公鑰與註冊組身分連起來，因此能核對簽署者。'],
'分開寫出完整性、來源驗證與機密性。憑證綁定身分和公鑰，沒有把時刻表加密。',
[('說明兩項可驗證性質','integrity, sender authentication'),('交代憑證的用途','identity, public key'),('判定旁人能否閱讀','plaintext, no confidentiality')])
question('B1',17,'改編','16.8 9.22','是非＋理由',
"""Two clients connect to 128.119.40.186:80. The NAT table contains
10.0.0.1:3345 ↔ 138.76.29.7:5001
10.0.0.2:3345 ↔ 138.76.29.7:5002
A server reply arrives for public port 5002.
(a) Write its destination IP:port on the WAN and LAN sides.
(b) True or false? The NAT can always leave the TCP checksum untouched when the application data is unchanged. Name the two changed fields covered by that checksum.""",
"""(a) 138.76.29.7:5002 → 10.0.0.2:3345.
(b) False. The destination IP in the TCP pseudo-header and the destination port in the TCP header change. NAT must account for both in the TCP checksum.""",
['回程先查 WAN 欄的 5002，對到第二台主機。伺服器仍是來源，改寫的是目的端。','檢查碼除了資料，也涵蓋 TCP 標頭與 IP 偽標頭。埠在前者，IP 位址在後者，因此要更新檢查碼。'],
'兩位用戶的內部埠都叫 3345，必須從外部埠反查。偽標頭的說明是補充。', 
[('還原第二台主機的端點','5002 → 10.0.0.2:3345'),('指出兩個改動的位置','destination IP, pseudo-header, destination port')])
question('B2',8,'自編','2.30 2.40','計算',
"""A sender transmits two 1,500-byte packets back to back starting at t = 0. They cross a 6 Mbps link and then a 3 Mbps link via one store-and-forward router. The propagation delays are 1 ms and 2 ms respectively. The router serves packets in arrival order. No other traffic or processing delay.
When does each packet's last bit reach the destination? Show transmission times, the second packet's queueing delay, and the steady-state bottleneck rate.""",
"""Each packet needs 2 ms then 4 ms of transmission. Last-bit arrivals are 9 ms and 13 ms. The second packet waits 2 ms at the router. The bottleneck is 3 Mbps.""",
['每包 1,500 × 8 = 12,000 bits。兩段傳輸分別花 2 和 4 ms。兩包的最後一個 bit 在 t = 3、5 ms 抵達路由器。','第一包佔用第二段的傳送器到 t = 7，再傳播 2 ms 於 t = 9 抵達。','第二包從 t = 5 等到 7，傳送至 11，於 13 抵達。第二段每 4 ms 才能送出一包，限制長期吞吐量。'],
'鏈路可以在前一包的最後一個 bit 還在傳播時就傳下一包。不能直接把第一包的端到端時間乘二。')
question('B3',15,'改編','16.7 8.23','編號填充＋簡答',
"""Use 4-bit destinations. Addresses 0000–0111 go to link 1. Addresses 1000–1111 go to link 2 except for 1011, which goes to link 3.
Write exactly three longest-prefix rules, including a default to link 1. Give the links for 0111, 1010, 1011, 1111. List all matching prefix lengths for 1011 and state why one wins.""",
"""Default /0 → 1, 1*** /1 → 2, 1011 /4 → 3.
Outputs in order are 1, 2, 3, 2. For 1011, /0, /1 and /4 match. The /4 rule is the most specific.""",
['先以 /0 接住所有位址，第一位為 1 的半段交由 /1 覆蓋。','只有 1011 要再改走 3。若只寫 101*，會把 1010 一起改走 3。','依序核對四個位址，最長符合長度為 0、1、4、1。'],
'符合多條規則時，比較前綴長度。不要根據規則列出的先後順序決定。',
[('剛好三條規則且有預設','/0, /1, /4'),('列出例外命中的所有長度','longest matching prefix')])
question('B4',3,'改編','12.17 12.16','計算',
"""For data D = 1101 and generator G = 1011, use modulo-2 long division to compute the CRC.
Show the padded dividend and the XOR steps. Give the fixed-width remainder, the complete transmitted bit string and the receiver's remainder if no bits change.""",
"""Dividend 1101000. CRC 001. Transmit 1101001. The receiver obtains 000.""",
['G 有 4 位，餘數要留 3 位。先在 D 後補 3 個零。','1101000 XOR 1011000 = 0110000\n0110000 XOR 0101100 = 0011100','0011100 XOR 0010110 = 0001010\n0001010 XOR 0001011 = 0000001','取低三位 001 接回原資料 1101，得到 1101001。用相同除式驗算可整除。'],
'餘數不能省略前導零。題目還要求完整傳送字串與接收端驗算。')
question('B5',10,'改編','4.38 4.40','是非＋理由',
"""A local DNS resolver has a valid cached referral and address for the .edu TLD server. It has no other useful cached records. It performs an iterative A lookup for a host under .edu. The TLD returns a usable referral to the authoritative server, which has the final A record.
True or false? The resolver can skip the root and still needs two external queries. Name the servers in order. How many external queries would the same lookup need immediately afterward with a valid cached answer?""",
"""True. It queries the .edu TLD server and then the authoritative server. A repeat lookup uses the valid cached A record and needs zero external queries.""",
['快取有 .edu 的轉介與位址，足以跳過 root，仍缺主機的 A 記錄。','Local 先問 TLD，再問權威伺服器，共送出兩個外部查詢。下一次直接用完整且未過期的答案。'],
'只數本地解析器往外送的查詢。不要把回覆、主機問本地解析器的封包也算進去。',
[('說明第一次查詢順序','TLD → authoritative'),('比較兩種快取內容','referral vs. cached A record, 0')])
question('B6',18,'自編','8.30 8.31 8.32','編號填充＋理由',
"""Equal-sized packets are queued in FIFO order. All are ready at time zero and no others arrive.
A holds 1, 2, 3. B holds 4. C holds 5, 6.
(a) List the departure order for strict priority B > C > A.
(b) List it for work-conserving round robin cycling B → A → C, starting at B. Explain what happens on the second visit to B.
(c) Separately, all three queues stay backlogged with WFQ weights A:B:C = 2:1:3. Give C's long-run share.""",
"""(a) 4, 5, 6, 1, 2, 3.
(b) 4, 1, 5, 2, 6, 3. B is empty on the second visit, so the server immediately moves to A.
(c) 3/(2 + 1 + 3) = 1/2.""",
['嚴格優先權每次都挑最高的非空佇列。B 送完先清 C，最後清 A。','RR 第一輪送 4、1、5。第二輪 B 空，跳過後送 2、6。第三輪只剩 A 的 3。','(c) 是另一個流量情境。三個佇列都有資料，C 佔總權重 6 中的 3。'],
'空佇列不會佔掉一次傳送時間。WFQ 的長期頻寬占比也不代表唯一的逐包順序。',
[('列出兩條完整序列','priority, round robin'),('解釋空佇列','skip empty B'),('權重分母包含三類','3/6')])
question('B7',14,'自編','7.15 7.37 7.38','計算',
"""Use MSS units. At time 0, cwnd = 2 and ssthresh = 8. For five lossless RTTs, double cwnd if it is below ssthresh at the start of the RTT. Otherwise add 1. The sender is never limited by rwnd during these five RTTs.
(a) List cwnd at the end of each RTT and name the first RTT with linear growth.
(b) Immediately afterward, rwnd becomes 9 with 6 MSS still in flight. How many additional MSS may be sent now? Show the limiting window.""",
"""(a) 4, 8, 9, 10, 11 MSS. RTT 3 is the first linear increase.
(b) rwnd is limiting. min(11, 9) − 6 = 3 MSS.""",
['從 RTT 0 的 2 開始。前兩輪加倍到 4、8。','第 3 輪開始時等於門檻，依題設改成每輪加 1，所以依序得到 9、10、11。','兩種視窗同時限制在途量，上限是 9。扣掉已在途的 6，還能再送 3。'],
'起始值屬於 RTT 0。達門檻後先檢查題目的更新條件。')
question('B8',4,'自編','12.28','計算＋簡答',
"""In slotted ALOHA, A, B and C independently transmit with probability 1/2 in a given slot.
(a) Find the probability that A succeeds.
(b) Find the probability that exactly one host succeeds.
(c) Give the probabilities of an idle slot and a collision. Check that the three slot outcomes sum to 1. Explain why (a) and (b) differ.""",
"""(a) 1/8. (b) 3/8. (c) Idle 1/8, collision 4/8.
1/8 + 3/8 + 4/8 = 1. Any of three mutually exclusive single-sender events gives a success.""",
['A 成功需要 A 傳且 B、C 都不傳，機率是 (1/2)³。','恰有一人成功有三種互斥且等可能的情況，合計 3/8。','無人傳是 1/8。剛好兩人傳有三種，三人都傳有一種，所以碰撞是 4/8。'],
'指定 A 的成功機率已包含在全體成功機率中。驗算時不要再把它加一次。',
[('分開指定與任一成功事件','independent attempts, mutually exclusive successes'),('檢查閒置、成功、碰撞','idle + success + collision = 1')])
