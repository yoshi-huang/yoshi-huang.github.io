def lsgraph(x,y,w,h):
    # same example as L14
    pos={'S':(10,38),'A':(50,12),'B':(50,64),'C':(111,12),'D':(111,64)}
    for a,b,k,p,q in [('S','A','8',24,17),('S','B','10',22,58),('A','B','1',42,38),
                      ('A','C','5',81,6),('B','D','2',81,70),('A','D','5',67,19),
                      ('B','C','3',93,36),('C','D','6',119,38)]:
        ax,ay=pos[a];bx,by=pos[b]
        sp=a+b in ['SA','AB','BC','BD']
        ln(x+ax,y+ay,x+bx,y+by,1.38 if sp else .58,0 if sp else .32)
        tx(x+p-6,y+q,12,k,7.4,'c',sp,pad=0)
    for node,(u,v) in pos.items():circ(x+u,y+v,8,node)
    rows=[['N′','A','B','C','D'],['S','8S','10S','∞','∞'],['SA','-','~9A~','13A','13A'],
        ['SAB','-','-','~12B~','~11B~'],['SABD','-','-','12B','-'],['SABDC','-','-','-','-']]
    grid(x+130,y+1,w-130,55,[29,16,18,19,18],rows,'c',7.45)
    grid(x+130,y+60,w-130,55,[33,12,13,14,14,14],[
        ['DV(S)','S','A','B','C','D'],
        ['直連','0','8','10','∞','∞'],
        ['8+DV(A)','-','8','9','13','13'],
        ['10+DV(B)','-','11','10','13','12'],
        ['~第一輪~','~0~','~8~','~9~','~13~','~12~'],
        ['~收斂~','~0~','~8~','~9~','~12~','~11~']],'c',7.35)
    for i,s in enumerate(['~LS~ 固定 S→A→B→D→C','S→A→B→C = 8+1+3 = ~12~','~DV~ 只用鄰居上一輪的向量','~D_{x}(y)=min_{v}[c(x,v)+D_{v}(y)]~']):
        tx(x,y+80+i*9.8,128,s,7.35,pad=1)

def fabric(x,y,w,h):
    # HOL blocking and competing packets
    a=x+3
    for j,items in enumerate([['B','A'],['','A']]):
        yy=y+10+17*j
        for k,s in enumerate(items):
            if s:node(a+8+16*k,yy,16,s,11)
        arrow(a+33,yy,a+46,yy)
    rect(a+46,y+3,34,31,1,.5)
    ln(a+46,y+10,a+80,y+10,.75)
    ln(a+46,y+27,a+80,y+10,.75)
    arrow(a+80,y+10,a+101,y+10)
    arrow(a+80,y+27,a+101,y+27)
    label(a+103,y+10,10,'A',7.4,1)
    label(a+103,y+27,10,'B',7.4,1)
    for i,s in enumerate(['~HOL blocking~ 隊首 A 擋住 B','N 個輸入埠 → 目標 NR','到達率 > R → 排隊，滿則丟新包']):
        tx(x+129,y+6+i*12,141,s,7.4,pad=.5)
def tunnel(x,y,w,h):
    a=x+58;b=x+213;t=y+15
    for u,l in [(x+9,'A'),(a,'B'),(b,'E'),(x+262,'F')]:circ(u,t,7,l)
    annotated(x+16,a-7,t,'IPv6',7)
    annotated(b+7,x+255,t,'IPv6',7)
    arrow(a+7,t,a+21,t)
    arrow(b-21,t,b-7,t)
    rect(a+21,t-11,b-a-42,22,.94)
    label(a+22,t,57,'IPv4  B→E',7.2,1)
    rect(a+77,t-7,53,14)
    label(a+77,t,53,'IPv6 A→F',7.1)
    label(a-21,t+12,42,'封裝',7)
    label(b-21,t+12,42,'解封裝',7)

def cidrInk(x,y,w,h):
    ln(x,y,x+w,y,.73)
    paste('N',(779,271,1418,441),x,y+2,w,h-2)
    rect(x+126,y+1,w-126,8,1,0)
    tx(x+121,y+7,w-121,'最長前綴 LPM   h=32−x   位址數 2^{h}',7.3,'r',True,pad=0)
def bgpInk(x,y,w,h):
    ln(x,y,x+w,y,.73)
    paste('N',(782,464,1460,698),x,y+2,w,h-2)
    tx(x+113,y+8,w-113,'L10   prefix + AS-PATH + NEXT-HOP',7.3,'r',True,pad=0)
def right1():
    q=Col()
    q.title('L3 網路層   VC / NAT','L8-9   |   10/8  172.16/12  192.168/16')
    q.fig(72,clip('N',(781,102,1417,270)))
    q.line('~VC~ 建路後逐跳換標籤   ~NAT~ 改去程來源 / 回程目的，重算 TCP checksum')
    q.tab([38,24,38],"""
LAN 10.0.0.1:3345|→ 去 / 回 ←|WAN 138.76.29.7:5001""",'c',7.3,hd=False)
    q.line("~IPv6~ 128 位元 / 固定標頭 40 B    隧道中繼查外層 IPv4 目的 E")
    q.fig(32,tunnel)
    q.gap(3)
    q.fig(75,cidrInk)
    q.line("~網路 N~ = IP AND 遮罩    ~廣播 B~ = N + 2^{h}−1    一般可用 2^{h}−2")
    q.tab([18]+[9.1]*9,"""
前綴|/22|/23|/24|/25|/26|/27|/28|/29|/30
遮罩段|252|254|255|128|192|224|240|248|252
位址數|1024|512|256|128|64|32|16|8|4
可用數|1022|510|254|126|62|30|14|6|2""",'lcc',7.3)
    q.line("區塊寬 b=256−遮罩段   起點=floor(該段/b)×b   預設路由 /0")
    q.tab([23,24,28,25],"""
192.168.…|網路位址|可用主機|廣播位址
72.0/20|~64.0~|64.1-79.254|~79.255~
1.141/26|~1.128~|1.129-1.190|~1.191~""",'c')
    q.line("~切分~ /x → 2^{k} 個 /(x+k)    ~合併~ 對齊且相鄰的兩段 /x → /(x−1)")
    q.line('~數子網~ 斷開路由器介面，含互連網段   ICANN → 5 RIR → ISP → 子網')
    q.tab([18]+[10]*8,"""
目的|000|001|010|011|100|101|110|111
出埠|1|1|2|2|2|2|2|3""",'c')
    q.line("~00* → 1    111 → 3    */0 → 2~     重疊時 0101 優先於 010*、0***")
    q.title('最短路徑   LS / DV','L9-10   |   粗線為最短路徑樹，距離+前驅')
    q.line("~Dijkstra~ 選未固定最小的 w → D(v) ← min[D(v), D(w)+c(w,v)]")
    q.fig(116,lsgraph)
    q.tab([12,40,48],"""
LS|全網洪泛，O(n²)|成本隨負載變 → 可能振盪
DV|Bellman-Ford，鄰居交換|成本升高 → 迴圈、數到 ∞""",hd=False,first=True)
    q.gap(5)
    q.fig(96,bgpInk)
    q.line("~RIP~ 每 30 秒交換   ~EIGRP~ DV-based   ~OSPF~ IP，區域 → ABR → 骨幹")
    q.line("~BGP~  Path vector / TCP 179   路徑含自己則拒收   ~IGP~ 查往出口介面")
    q.line("local pref 高 → AS-PATH 短 → 到出口成本低 (hot potato)")
    q.line('~常見公告政策~ 自身 / 客戶路徑 → 全部   同儕 / 上游路徑 → 只給客戶')
    return q
