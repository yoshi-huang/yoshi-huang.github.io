from pathlib import Path
import datetime,re,json,collections
p=Path('複習包.html')
s=p.read_text(encoding='utf8')
m=re.search('<script type="application/json" id="pack">(.*?)</script>',s,re.S)
d=json.loads(m[1])
t=Path(r'C:/Users/yoshi/.codex/attachments/23d025fe-4cde-4e42-804d-e2748485332c/貼上的文字.txt').read_text(encoding='utf8')
subs=re.findall(r'## 第 (\d+) 題 · (\S+) · .*?\n\n- 作答編號：(a-\w+).*?~~~~text\n(.*?)\n~~~~',t,re.S)
assert len(subs)==14 and d['id']=='cn-dec22'
by={x['id']:x for x in d['items']}
data="""q2|對|but still need intra-AS to record how to reach the gateway router.|False 正確。你已分清 iBGP 傳播外部前綴與下一跳資訊、域內路由找出如何到達出口。中文的「只給」稍強，BGP 也傳遞路徑屬性。L10 _1 p.22。|iBGP advertises the external prefix. The router still needs an intra-AS route to reach the selected next hop.
q17|錯|src IP: 10.0.0.1 -> 138.76.29.7|來源 IP、3345→5001 和固定目的 128.119.40.186:80 都符合去程。題目問 reply，回程時伺服器是來源。你想到 IP 參與檢查碼是對的，fake head 應寫 pseudo-header。本題還有 TCP 目的埠改變。L9 p.22、L14 p.8。|Reply destination before NAT: 138.76.29.7:5001. After NAT: 10.0.0.1:3345. Both the pseudo-header IP and TCP destination port change.
q5|錯|everyone will be broadcasted, so every know A.|學習次序 A→1、C→3、B→2 和最終表都對，後兩幀只到 A、C 也對。題目要逐幀列出埠，第一幀的 everyone 沒排除入埠，也沒列編號。B、C 收到查詢不代表兩者必定新增 ARP 表項。L12 _0 pp.41–42、L11 p.45。|Egress ports: {2,3}, {1}, {3}. Learn the source on ingress. Flood only to other forwarding ports in the VLAN.
q7|對|Auth(True): Bob can identify the sender is Alice or not through digital signature.|C、I、Auth 三項均對。明文可讀，Bob 以已認證的 Alice 公鑰驗簽，可檢查內容完整性與簽署者身分。若 A 指 availability，簽章確實不保證送達或可用性。L13 pp.33、48。|Bob can verify integrity and authenticate Alice as the signer. The plaintext remains readable.
q9|對|1 + 1(HTML) + 1 = 3|非持續共四次建立連線及四次請求，8 RTT。持續且不管線化為 1+1+3=5。管線化先取 HTML，再連續送出三個請求，共 3。更精確地說，請求可連續發出，回應不用同時抵達。L3 pp.29–30。|After receiving the HTML, the client sends all three requests without waiting for individual responses.
q13|答案對但理由錯|Client 100 : first handshake (SYN) / Server 500 : second handshake (SYN-ACK)|你要求的第三個封包 (100,500)、資料 100–129、伺服器 (500,130) 全對。按封包標籤讀，前兩行 SYN 的 Seq 應是 99 和 499。若 100、500 是指送完後的下一個序號，數值對，請標 next Seq。L6 pp.43、65。|SYN Seq=99 → SYN-ACK Seq=499, ACK=100 → ACK Seq=100, ACK=500. A SYN consumes one sequence number. A pure ACK consumes none.
q14|對|wnd = min(6, 10) = 6 / cwnd = 8+1 = 9|取較小視窗再減在途量，剩 2 MSS。若每段滿載才等於兩段。P1、P2–3、P4–7、P8–15 的分組符合題設。到 8 時開始擁塞避免，第 4 RTT 後為 9。L7 pp.15、37–38。|2 MSS more can be sent. The window evolves as 1 → 2 → 4 → 8 → 9 MSS.
rv-a-rx7ms#again|對|internal forwarding table (intra-AS protocol) tell the router how to reach R|到達 R 是正確目標。括號要區分協定和表格。域內路由協定計算路徑，轉送表提供下一跳及出介面。L10 _1 p.22。|The forwarding table must resolve the next hop and outgoing interface toward R.
rv-a-emfc2#again|對|TCP/UDP checksum will compute with src/dest IP fake head.|Yes 正確。即使 TCP 埠不變，改 IP 也會改 TCP 檢查碼涵蓋的偽標頭。UDP 用檢查碼時同樣包含兩端 IP。英文用 pseudo-header。L14 p.8，偽標頭說明為補充。|Yes. The TCP pseudo-header includes the source and destination IP addresses.
rv-a-zqsxf#again|錯|B broadcasts: {All port}|B 從 2 進，廣播只出 1、3，不能送回 2。後兩幀出 2、1 都對，三步累積學習 B→2、A→1、C→3 也全對。L12 _0 pp.41–42。|Egress ports: {1,3}, {2}, {1}. Exclude the incoming port.
rv-a-nprkg#again|錯|No. signature won't hide the content. it support Integrity and Authority.|No 和 integrity 都對。Authority 是權威或權限，無法表達驗證簽署來源。你在 q7 已正確說明這個概念，這裡要寫 sender authentication 或 authenticity。L13 p.33、L14 p.14。|A digital signature supports integrity and origin authentication. It does not hide the content.
rv-a-avxwc#again|對|(1TCP) + (1html) + 1(obj) = 3|六次各 2 RTT 得 12。共用一條 TCP 連線逐一請求得 7。最後的 1(obj) 若指整批五個請求，算式正確，共 3。L3 pp.29–30。|12, 7, 3 RTTs. The last RTT covers all five pipelined requests.
rv-a-fewas#again|對|1 -> 2 -> 4 -> 4+1 -> 4+2|變更門檻後仍正確。前兩輪翻倍到 4，後兩輪各加 1，得到 6 MSS。L7 pp.37–38。|After four RTTs, cwnd is 6 MSS.
rA8|錯|Integrity: modify the plaintext will change the digital signature. / authority: digital signature can be identified as Lina.|你有指出 integrity，旁人能讀明文也對。竄改明文不會自動改掉原簽章，而會使原簽章對改後內容驗證失敗。Lina 是驗證者，簽署者是註冊組。憑證綁定註冊組身分與公鑰。第二項用 origin authentication，機密性名詞用 confidentiality。L13 pp.33、48。|Lina can verify integrity and authenticate the registrar as the signer. The certificate binds the registrar’s identity to its public key. Anyone can read the plaintext because it is not encrypted.""".splitlines()
assert len(data)==len(subs)
now=datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
log=['\n## 12/21 17:22 作答單第二次批改','以下為本次 14 份作答，未確認是否全程閉卷。rA8 只收到 a-fd9rp，舊 a-cbbhs 原文未附。']
counts=collections.Counter()
for (num,key,sub,raw),line in zip(subs,data):
 k,v,said,why,fix=line.split('|')
 assert key==k and all(a in raw for a in said.split(' / ')),key
 orig=by[key.split('#')[0]]
 x=dict(id='rv-'+sub,ref=key,sub=sub,topic=orig['topic'],type='miss',at=now,verdict=v,said=said,why=why,fix=fix,src=orig['src'])
 if '#again' in key:
  x.update(stem=orig['again']['stem'],answer=orig['again']['answer'],src={'from':'自編','checked':True})
 if v!='對':x.update(redo=['2026-12-22'],whyType='審題漏條件' if key in ['q17','q5'] else '概念混淆')
 assert x['id'] not in by
 d['items'].append(x);counts[v]+=1
 log.append(f'### {num} · {key} · {sub} · {v}\n\n~~~~text\n{raw}\n~~~~\n\n{why} {fix}')
print(counts)
log.append('建議 12/22 考前不看提示重做 q17、q5、q13、交換器變式、簽章變式與 rA8。優先分辨 NAT 方向、廣播排除入埠、註冊組與 Lina 角色、SYN 的 Seq 與 next Seq。')
d['made']=now
out=s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):]
Path('.review/pre-1722.html').write_text(s,encoding='utf8')
p.write_text(out,encoding='utf8')
with Path('複習進度.md').open('a',encoding='utf8') as f:f.write('\n\n'.join(log)+'\n')
