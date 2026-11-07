def switchfig(x,y,w,h):
    t=y+11
    u,v=x+37,x+87
    for aa,bb in [(x+12,u-10),(u+10,v-10),(v+10,x+114)]:ln(aa,t,bb,t,.76)
    ln(u,t+6,u,t+17,.78)
    for pos,lab in [(x+6,'A'),(x+120,'C')]:circ(pos,t,6,lab)
    circ(u,t+23,6,'B')
    for pos,lab in [(u,'S1'),(v,'S2')]:node(pos,t,20,lab,12,7.35)
    for pos,lab in [(23,'1'),(51,'3'),(73,'1'),(101,'2')]:label(x+pos-4,t-5,8,lab,7.2)
    label(u+1,t+11,10,'2',7.15)
    label(x+48,t+6,28,'trunk',7.15)
    label(x+51,t+20,76,'同 VLAN，空表',7.15)
    grid(x+131,y+2,w-131,h-2,[31,17,17,17,18],[
        ['訊框','S1學','出埠','S2學','出埠'],
        ['A 問 C','A→1','~2,3~','A→1','~2~'],
        ['C 回 A','C→3','~1~','C→2','~1~'],
        ['B → C','B→2','~3~','B→1','~2~']],'c',7.15)
def fwdink(x,y,w,h):
    paste('N',(978,35,1197,100),x,y,77,h)
    grid(x+81,y+1,w-81,h-2,[25,28,47],[
        ['轉發','資料面 ns','本機查表 → 出埠'],
        ['選路','控制面 ms','建表 / SDN 集中控制'],
        ['Datagram','目的 IP','無連線，best effort']],'l',7.3,False,True)
def sched(x,y,w,h):
    for i,(a,b,c,d) in enumerate([('Priority','A 優先','12345','B 可能飢餓'),('RR','跳過空列','14253','每列一包'),('WFQ','w = 2:1',None,'R × wᵢ/Σw')]):
        yy=y+8+i*13
        tx(x,yy,49,a,7.3,'l',True,pad=1)
        tx(x+47,yy,57,b,7.3,'l',pad=0)
        tx(x+204,yy,67,d.replace('ᵢ','_{i}'),7.3,'r',pad=1)
        if c:
            for j,z in enumerate(c):
                rect(x+106+19*j,yy-5.5,19,11,.865 if int(z)>3 else 1,.44)
                label(x+106+19*j,yy,19,z,7.3)
        else:
            for a,dd,z in [(0,63,'A: 2R/3'),(63,32,'B: R/3')]:
                rect(x+106+a,yy-5.5,dd,11,1 if a==0 else .865,.44)
                label(x+106+a,yy,dd,z,7.1)

def foot(x,y,w,h):
    lw=341
    ln(x,y,x+w,y,.8)
    paste('N',(42,598,754,887),x,y+3,lw,h-3)
    a=x+lw+5;wid=w-lw-5
    tx(a,y+8,wid,'ARP   IP → 下一跳 MAC',9.2,'l',True,pad=0)
    tx(a,y+8,wid,'一般路由，無 NAT',7.15,'r',pad=.1)
    grid(a,y+15,wid,30,[28,72],[
        ['同網 / 跨網','查對方 / 查預設閘道 GW'],
        ['請求 → 回覆','廣播 FF:FF:FF:FF:FF:FF → 單播'],
        ['ARP 快取','[IP, MAC, TTL]，逾期重查']],'l',7.35,False,True)
    tx(a,y+52,wid,'~A → a~  IP 不變   MAC 逐跳換   TTL−1',7.35,pad=.5)
    tx(a,y+62,wid,'路由器重算 IPv4 checksum，TCP 不變',7.35,pad=.5)
    ln(a,y+69,x+w,y+69,.66)
    tx(a,y+76,wid,'DHCP   動態位址租用',8.5,'l',True,pad=.3)
    tx(a,y+76,wid,'UDP / 首次',7.2,'r',pad=.4)
    u=a+20;v=a+90
    for pos,name in [(u,'Client 68'),(v,'Server 67')]:
        label(pos-20,y+87,40,name,7.2,1)
        ln(pos,y+92,pos,y+137)
    label(a+106,y+87,wid-106,'DORA',7.3,1)
    for i,(s,k,lab) in enumerate([('Discover',1,'0.0.0.0 → 255.255.255.255'),('Offer',-1,'yiaddr、租期'),('Request',1,'選定伺服器 ID'),('ACK',-1,'IP、遮罩、GW、DNS')]):
        t=y+98+i*10.8
        seq(u if k>0 else v,v if k>0 else u,t,s)
        tx(a+106,t,wid-106,lab,7.22,pad=.2)

def left1():
    q=Col()
    q.title('L2 鏈路層   檢錯與媒體存取','L11   |   網卡 NIC = L1 + L2')
    q.fig(96,clip('N',(45,95,749,342)))
    q.line('~1-D~ 偵測奇數位翻轉   ~2-D~ 錯列 × 錯欄修 1 位，四角同錯可漏檢')
    q.line('~Checksum~  FFFF + 0001 → 0001 → ~FFFE~    含檢查碼總和 FFFF')
    q.line('~CRC 編碼 / 驗算~   r = G 位數−1   R = (D × 2^{r}) mod G   傳 D || R')
    q.line('突發錯誤 ≤ r 位必檢出     D=1011   G=101 → ~101101~')
    q.gap(3)
    q.fig(103,clip('N',(46,364,635,587)))
    q.line('~理想~ M 人各 R/M   ~隨機~ 輕載效率高   ~輪流~ 等待、單點失效')
    q.tab([22,20,31,27],"""
ALOHA|碰撞區間|成功量 / 幀時|最佳參數
Slotted|1 幀|Np(1−p)^{N−1}|p*=1/N
Pure|2 幀|Ge^{−2G}|G*=½""",'lcc')
    q.line("~Slotted~  q=1−p   空槽=q^{N}   碰撞=1−q^{N}−Npq^{N−1}   指定 A=pq^{N−1}")
    q.line("N=2,p=½ → ~A:¼ 任一:½~   Slotted 上限 1/e   Pure 上限 1/(2e)")
    q.line("~CSMA/CD~  L/R ≥ 2d_{prop}   碰撞 m 次 → K=0,…,2^{min(m,10)}−1")
    q.title('乙太網路   Ethernet 802.3','L12   |   64-1518 B 不含前導與 SFD')
    q.tab([20,13,13,14,26,14],"""
前導+SFD|目的|來源|Type|資料+填補|CRC
7+1|6|6|2|46-1500|4""",'c')
    q.line("7 × 10101010 + 10101011    Type 指上層協定    CRC 錯 → 丟棄")
    q.tab([27,36,37],"""
共用匯流排|半雙工|共用碰撞域
交換式|全雙工|無碰撞、無 ACK
MAC / IP|48 位元，IEEE 分配|IP 分層，依子網""",hd=False)
    q.title('Switch   先學來源 → 再查目的','[VLAN, MAC, 入埠, 時間]')
    q.fig(41,switchfig)
    q.gap(2)
    q.line("已知 → 指定埠   同入埠 → 過濾   未知或廣播 → 同 VLAN 除入埠")
    q.line("~A,C:V1  B:V2~   首幀 S1 只出 3    B→C 需經 L3")
    q.tab([22,78],"""
Access|單一 VLAN，1 VLAN = 1 廣播域
Trunk|多 VLAN，來源 MAC 後加 4 B 標籤，重算 FCS
802.1Q|TPID 0x8100 [16] | PCP 3 | DEI 1 | VID 12
VXLAN|將 L2 訊框封裝進 IP 封包""".replace(" | "," / "),hd=False,first=True)
    q.title('L3 路由器   交換結構','L8   |   記憶體 / 匯流排 / Crossbar')
    q.fig(31,fwdink)
    q.fig(37,fabric)
    q.title('排程   FIFO 先進先出','等長同時就緒   A=123  B=45   A 先')
    q.fig(42,sched)
    return q
