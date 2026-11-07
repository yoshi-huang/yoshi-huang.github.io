def samples(x,y,w,h):
    y+=1
    for i,(n,info,b) in enumerate([('A','',0),('R','',0),('B','',0)]):
        a=x+12+i*123.5
        circ(a,y+14,7.5,n)
    for a,t,s in [(x+12,'2 Mbps + 1 ms','4 + 1'),(x+135.5,'4 Mbps + 1 ms','2 + 1')]:
        annotated(a+8,a+115.5,y+14,t,7.35)
        label(a+22,y+20,80,s,7.4,1)
    label(x,y+31,w,'1000 B = 8000 bits    t = ~8 ms~     瓶頸 ~2 Mbps~',7.5)
def http(x,y,w,h):
    a=x+93
    for i,(n,spans) in enumerate([('非持續串行',[('TCP',1),('H',1),('T',1),('1',1),('T',1),('2',1),('T',1),('3',1)]),
                                   ('並行 k=3',[('TCP',1),('H',1),('T',1),('1-3',1)]),
                                   ('持續，逐一',[('TCP',1),('H',1),('1',1),('2',1),('3',1)]),
                                   ('持續，管線化',[('TCP',1),('H',1),('1-3',1)])]):
        yy=y+7+i*12.3
        tx(x,yy,60,n,7.3,pad=.15)
        label(x+60,yy,28,str(len(spans)),7.6,1)
        for j,(v,num) in enumerate(spans):
            rect(a+22*j,yy-5.3,22,10.6,.87 if v[0]=='T' else 1,.4)
            label(a+22*j,yy,22,v,7.1,v=='H')

def cacheInk(x,y,w,h):
    for i,(box,title,cap) in enumerate([
        ((794,1101,1095,1202),'未命中   GET','200 物件 → 存入'),
        ((1124,994,1425,1095),'驗證   未修改','304 無本文 → 沿用'),
        ((1123,1105,1424,1216),'驗證   已修改','200 新物件 → 更新')]):
        a=x+w*i/3;ww=w/3
        label(a,y+5,ww,title,7.4,1)
        paste('N',box,a+1,y+10,ww-2,32)
        label(a,y+48,ww,cap,7.3)
        if i:ln(a,y+1,a,y+51,.33,.65)
def dns(x,y,w,h):
    for i,s in enumerate(['Root','TLD','Auth']):
        v=x+223
        z=y+7+15*i
        node(v,z,46,s,11,7.3)
        arrow(x+123,y+22,v-23,z,.58)
    node(x+16,y+22,32,'Host')
    node(x+100,y+22,46,'Local')
    annotated(x+32,x+77,y+22,'query',7.15)
    for i,s in enumerate(['1','2','3']):
        label(x+247,y+7+15*i,20,s,7.4,1)
    tx(x,y+5,89,'~迭代 Iterative~',7.25,pad=.2)
    tx(x,y+37,161,'遞迴   H → L → Root → TLD → Auth',7.25,pad=.2)
def hybrid(x,y,w,h):
    a=x+10
    for j,(l,m,r) in enumerate([('m → H(m)','A− 簽章','A+ 驗簽'),('m','B+ 加密','B− 解密'),('ID + K_{A}^{+}','CA 簽章','CA+ 驗證')]):
        t=y+8+j*14
        node(a+27,t,54,l)
        arrow(a+54,t,a+93,t)
        node(a+121,t,56,m)
        arrow(a+149,t,a+184,t)
        node(a+216,t,64,r)
def right2():
    q=Col()
    q.title('封裝   Encapsulation','L1-2   |   協定 = 格式、順序、動作')
    q.tab([20,20,20,20,20],"""
應用層|傳輸層|網路層|鏈路層|實體層
message|segment|datagram|frame|bits
行程|port|IP|MAC|訊號""",'c')
    q.line("~DSL~ 專線→DSLAM   ~HFC~ 共用→CMTS   ~全網狀~ N(N−1)/2 條")
    q.line("~電路交換~ FDM/TDM，容納 floor(R/r) 人   ~封包交換~ 統計多工")
    q.line("P(k)=C(N,k)p^{k}(1−p)^{N−k}     P(過載)=Σ_{kr>R} P(k)")
    q.title('多工與分流','L5-6   |   UDP vs TCP')
    q.tab([18,35,47],"""
分流|UDP*|TCP
識別欄位|本機 IP、port|雙方 IP、port 四元組
來源不同|同一 socket|不同連線
資料|盡力傳送|可靠有序位元組流
標頭|8 B|≥20 B，全雙工""",'lcc')
    q.line("*無連線 UDP   [來源埠|目的埠|長度含標頭|checksum] 各 16 位元")
    q.title('儲存轉送延遲   Store & Forward','1 Mbps = 1000 bits/ms')
    q.tab([24,30,23,23],"""
處理|排隊|傳輸 TX|傳播
d_{proc}|d_{q}, ρ=aL/R|L/R|d/s
檢錯、查表|ρ→1 等待↑|位元/線速|距離/波速""",'c')
    q.line("~t_{1}~ = Σ_{逐跳}(d_{proc}+d_{q}+L/R+d/s)     ~t_{n}~ = t_{1}+(n−1)L/R_{min}*")
    q.fig(38,samples)
    q.line("*等長、無競爭    ~k 流均分~ min(R_{s},R_{c},R/k)   BDP=R×RTT")
    q.line("~traceroute~  TTL 1,2,… → ICMP → 到各跳的 RTT    * 無回覆")
    q.title('HTTP   往返次數','L3-4  |  T=TCP H=HTML n=3 略 DNS/TLS/TX')
    q.fig(51,http)
    q.tab([23,21,30,26],"""
非持續串行|並行 k 條|Persistent|Pipeline
2(n+1)|2+2ceil(n/k)|2+n|2+1""",'c')
    q.line("~GET~ 網址參數   ~POST~ 本文   ~HEAD~ 僅標頭   ~PUT~ 取代資源")
    q.line("301 永久轉址   400 請求錯誤   404 找不到   505 版本不支援")
    q.line("~無狀態~   S → Set-Cookie → C → Cookie → S[ID]")
    q.title('快取   Conditional GET','新鮮直接回傳   過期送 If-Modified-Since')
    q.fig(54,cacheInk)
    q.line("命中率 h   ~平均~ hD_{hit}+(1−h)D_{miss}    ~外線負載~ (1−h)aL/R")
    q.title('DNS 名稱解析   UDP / TCP 53','(name, value, type, TTL)')
    q.fig(46,dns)
    q.tab([15,36,14,35],"""
A|主機名 → IPv4|AAAA|主機名 → IPv6
NS|區域 → 權威 NS|MX|網域 → 郵件主機
CNAME|別名 → 正式名稱|TTL|快取有效期""",hd=False,first=True)
    q.line("~TLD~ NS + glue A   ~權威~ A、MX   有效快取 → 直接回覆")
    q.tab([21,34,45],"""
C/S|常駐、固定 IP|P2P 節點也提供服務
郵件|SMTP 25 推送|IMAP 143 收信
Web|HTTP 80 / HTTPS 443|H2 走 TCP，H3 走 QUIC
QUIC|UDP + TLS，1 RTT|有票證續連可 0 RTT
串流|CBR 固定 / VBR 可變|緩衝抵銷延遲抖動
DASH|清單 → 分段下載|用戶選畫質，CDN 多地複本""",hd=False,first=True)
    q.title('網路安全   A → B','L13-14   |   + 公鑰   − 私鑰   S 會談金鑰')
    q.fig(44,hybrid)
    q.line("~C~ 機密性    ~I~ 完整性    ~Auth~ 來源驗證    ~Eff~ 長訊息效率")
    q.tab([52,10,10,15,13],"""
L14 簡化模型|C|I|Auth|Eff
K_{A}^{−}(m)|-|Y|Y|-
K_{B}^{+}(m)|Y|-|-|-
K_{B}^{+}(K_{A}^{−}(m))|Y|Y|Y|-
K_{B}^{+}(S), S(m,H(m))|Y|Y|-|Y
K_{B}^{+}(S), S(m,K_{A}^{−}(H(m)))|Y|Y|Y|Y""",'lcc',7.55,rh=11.8)
    q.line("~僅簽章~ 明文可讀   ~混合~ RSA(S) + AES_{S}(m)   H 定長摘要")
    q.tab([19,38,43],"""
ap1 / 2|自稱身分 / IP|可偽造 spoofing
ap3|密碼 / 固定密文|可重播 replay
ap4|nonce R → K_{AB}(R)|一次性挑戰，需共用金鑰
ap5|nonce R → A 私鑰簽 R|未驗公鑰 → 中間人 MITM""",hd=False,first=True)
    q.line("~DoS~ 降低可用性   ~區塊/金鑰~ DES 64/56  AES 128/{128,192,256}")
    return q
