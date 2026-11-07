def tcpseg(x,y,w,h):
    # 32 bit rows, TCP
    rows=[([16,16],['src port','dst port']),([32],['sequence #']),([32],['acknowledgment #']),([4,3,9,16],['HL','0','flags','rwnd']),([16,16],['checksum','urgent ptr']),([32],['options + padding'])]
    for j,(sizes,labs) in enumerate(rows):
        grid(x,y+2+9.1*j,152,9.1,sizes,[labs],'c',7.1,False)
    for i,v in enumerate(['~TCP 每列 32 位元~','HL × 4 = 標頭長度 (B)','SYN FIN RST : 連線管理','ACK : 確認號有效','ECE CWR : 壅塞通知','MSS=MTU−IP與TCP標頭']):
        tx(x+160,y+6.55+i*9.1,w-160,v.replace(' : ', '  '),7.25,pad=0)
def syn(x,y,w,h):
    a=x+54;b=x+w-54
    for t in [a,b]:arrow(t,y+11,t,y+h-2,.58)
    label(x,y+5,102,'Client  x=99',7.5,1)
    label(x+w-102,y+5,102,'Server  y=499',7.5,1)
    label(a+14,y+5,b-a-28,'(Seq, ACK)',7.45)
    for i,(t,d,l,r) in enumerate([
        ('SYN   (99, -)',1,'SYN SENT','LISTEN'),
        ('SYN + ACK   (499, 100)',-1,'','SYN RCVD'),
        ('ACK   ~(100, 500)~',1,'ESTAB','ESTAB'),
        ('30 B   (100, 500)',1,'100-129',''),
        ('ACK   (500, ~130~)',-1,'','等 130')]):
        yy=y+16+i*10.05
        seq(a if d==1 else b,b if d==1 else a,yy,t,7.55)
        label(x,yy,51,l,7.2)
        label(b+2,yy,51,r,7.2)
def pipe(x,y,w,h):
    xx=x
    for i,(s,j) in enumerate([('已確認',3),('在途',4),('可送',2),('窗外',2)]):
        width=w*j/11
        rect(xx,y+3,width,12,[.89,1,.95,1][i],.5)
        label(xx,y+9,width,s,7.2)
        xx+=width
    a=x+3*w/11;b=x+9*w/11
    for z in [a,b]:ln(z,y+15,z,y+24,.5)
    arrow(a,y+21,b,y+21,.52);arrow(b,y+21,a,y+21,.52)
    rect((a+b)/2-39,y+16,78,9,1,0)
    label((a+b)/2-39,y+21,78,'min(rwnd,cwnd)',7.25)

def rdtInk(x,y,w,h):
    paste('T',(25,154,522,547),x,y,134,105)
    k=x+137; ww=w-137
    for j,s in enumerate(['~2.0~ checksum 檢錯，NCK 即 NAK','~2.1~ 回覆損壞 → 重傳、去重','~2.2~ 重複 ACK 觸發重傳']):
        tx(k,y+5+9.6*j,ww,s,7.3,pad=.5)
    grid(k,y+32,ww,55,[30,38,32],[
        ['滑動窗','GBN','SR'],
        ['ACK n','至 n','僅 n'],
        ['計時器','最早一包','逐包'],
        ['重傳','base 至尾','逾時包'],
        ['收窗','1','N'],
        ['N 上限','M−1','M/2']],'c',7.33)
    tx(k,y+93,ww,'M=2^{k} 序號空間，N 傳送窗',7.28,pad=.2)
    tx(k,y+103,ww,'~SR~ 舊包再 ACK，base 移至缺口',7.28,pad=.2)
    paste('T',(25,585,709,836),x,y+108,w,h-108)
def renoInk(x,y,w,h):
    u=188
    paste('T',(720,214,1472,885),x,y,u,h)
    a=x+u+4;d=w-u-4
    ln(a-2,y+4,a-2,y+h-4,.46,.4)
    sections=[
        ('左下綠框更正',['逾時 → 回到 SS','W=1，慢啟動']),
        ('左上   慢啟動 SS',['W < T','每 RTT 約 ×2']),
        ('右上   壅塞避免 CA',['W ≥ T','每新 ACK 加 1/W']),
        ('右下   快速恢復 FR',['3 dupACK → FR','新 ACK → CA'])]
    for i,(title,items) in enumerate(sections):
        t=y+(h-2)*i/4+2
        rect(a+1,t,d-1,11,.93,0)
        label(a+1,t+5.5,d-1,title,7.25,1)
        for j,s in enumerate(items):label(a+1,t+17.5+j*10.4,d-1,s,7.25)
def left2():
    q=Col()
    q.title('L4 傳輸層   TCP 標頭','L5-6   |   UDP 與 TCP 分流見右欄')
    q.fig(58,tcpseg)
    q.title('可靠傳輸 RDT   停等 N=1','0 ↔ 1  |  Go-Back-N / Selective Repeat')
    q.fig(190,rdtInk)
    q.line('~U~ = min(1, N(L/R)/(RTT+L/R))   ~滿載~ N ≥ ceil(1+RTT×R/L)')
    q.title('TCP   三向交握與序號','L6   |   SYN、FIN 各 +1，純 ACK +0')
    q.fig(65,syn)
    q.line("~Seq′ = Seq + 資料長度 + SYN + FIN~   ACK = 下一個缺的 byte")
    q.line("兩向交握可能半開    關閉  FIN→ ←ACK ←FIN ACK→")
    q.tab([38,62],"""
收到的資料|回覆規則（*已暫存 150-169）
依序，首段|延遲 ACK ≤500 ms
依序，尚欠 ACK|第二段到 → 立即累積確認
跳過缺口|立即 dupACK   150-169 → ACK 130
從左補缺口|立即 ACK      130-149 → ACK 170*""")
    q.title('RTT   逾時與流量控制','S=SampleRTT，不採重傳樣本')
    q.tab([22,78],"""
估計與偏差|E′=7E/8 + S/8       D′=3D/4 + abs(S−E′)/4
逾時|RTO=E′+4D′          重傳最早未確認段
rwnd 接收窗|接收緩衝區 − (LastByteRcvd − LastByteRead)
在途 flight|LastByteSent − LastByteAcked""",hd=False,first=True)
    q.fig(27,pipe)
    q.line("~可再送~ = max(0,min(rwnd,cwnd)−flight)     min(6,10)−4 = ~2~")
    q.title('TCP Reno   壅塞控制','L7 p.39   W=cwnd (MSS)   T=ssthresh')
    q.fig(167,renoInk)
    q.line("T=8   ~1→2→4→8→9~    3 dup = 同一 ACK 共 4 次   Tahoe → 1")
    q.line("~SS~ W=5 T=8   送 P20-24   A_{n} 表示已收至 n，未逾時")
    q.tab([28,19,10,16,27],"""
事件|新確認|W|剩在途|再送
A_{20}|1|6|4|2 → 25,26
A_{21} 丟失，收 A_{22}|2|7|4|3 → 27-29
A_{23}、A_{24} 丟失|0|7|7|0""",'c')
    q.tab([18,37,45],"""
AIMD|+1/RTT, 3 dup ×½|K 條流，同 RTT → R/K
CUBIC|W_{max} + C(t−K)^{3}|接近 W_{max} 時放慢
BBR|BtlBw × RTT_{min}|探測 → 巡航 → 降速排空
ECN|路由器標記 IP|收端回 ECE，送端回 CWR""",hd=False,first=True)
    return q
