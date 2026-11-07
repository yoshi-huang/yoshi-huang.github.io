from html import escape as e
w='#f4f9ff'; muted='#c0d1e6'; mint='#5fe1cb'; gold='#ffcf73'; red='#ff938b'; purple='#b4b3fc'; navy='#112643'; tile='#203b5c'
def T(x,y,v,c=w,n=14,a='middle',wt=600):
 return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{n}" fill="{c}" font-weight="{wt}">{e(str(v))}</text>'
def R(x,y,l,h,c=tile,r=7):return f'<rect x="{x}" y="{y}" width="{l}" height="{h}" fill="{c}" rx="{r}"/>'
def P(d,c=mint,flow=False,width=2):return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"'+(' class="trace"' if flow else '')+'/>'
def svg(g,alt,h=184):return f'<svg viewBox="0 0 360 {h}" role="img" aria-label="{e(alt)}" xmlns="http://www.w3.org/2000/svg">{g}</svg>'
def device(x,y,t,kind='pc',c=mint):
 paths=dict(pc='M-16 -11H16V10H-16Z M-20 15H20 M-3 10V15M3 10V15',router='M-17 0H17M10 -6L17 0L10 6M-10 -6L-17 0L-10 6M0 -16V16M-5 -11L0 -16L5 -11M-5 11L0 16L5 11',server='M-16 -14H16V-2H-16ZM-16 2H16V14H-16ZM-11 -8H-9M-11 8H-9M3 -8H10M3 8H10',sheet='M-12 -16H5L13 -8V16H-12ZM5 -16V-8H13M-6 -2H6M-6 4H6M-6 10H1',time='M0 -16A16 16 0 1 0 0 16A16 16 0 1 0 0 -16 M0 -10V0L7 5',lock='M-13 -2H13V16H-13ZM-8 -2V-8A8 8 0 0 1 8 -8V-2M0 5V10',net='M-16 13L0 -14L16 13ZM-20 9H-12V17H-20ZM12 9H20V17H12ZM-4 -18H4V-10H-4Z',wave='M-19 2Q0 -16 19 2M-12 8Q0 -4 12 8M-5 14Q0 9 5 14',bars='M-16 14V0H-10V14ZM-3 14V-9H3V14ZM10 14V-16H16V14Z',mail='M-18 -12H18V12H-18Z M-18 -12L0 3L18 -12',switch='M-20 -12H20V12H-20ZM-14 -4H10L6 -8M14 4H-10L-6 8')
 return f'<g transform="translate({x} {y})">'+R(-27,-26,54,52,tile,12)+P(paths[kind],c)+T(0,46,t,w,13)+'</g>'
def kind(t,i,k):
 for words,j in [('AP 無線 Wi-Fi 手機 基地台','wave'),('DNS 伺服 站 ISP R 的','server'),('瀏覽 電腦 主機 甲 A B C','pc'),('KB Mbps % 位元 速度','bars'),('信 請求 ACK GET','mail'),('ms 秒 等 RTT 傳 連線','time'),('VLAN 交換 埠','switch'),('金鑰 驗證 身分 私 密文','lock'),('HTML 內容 資料 表 資訊','sheet')]:
  if any(s==t or len(s)>1 and s in t for s in words.split()):return j
 return ('pc','router','server','sheet')[i] if k<=4 else ('sheet','switch','mail','pc')[i] if k<=7 else ('net','router','net','pc')[i] if k<=12 else ('sheet','lock','pc','server')[i]
def concept(t,k):
 path=t['path'];xv=[60,180,300] if len(path)==3 else [45,135,225,315]
 g=''
 for j,x in enumerate(xv[1:]):
  x0=xv[j]+30;x1=x-30
  g+=P(f'M{x0} 69H{x1}', '#426486')+P(f'M{x0} 69H{x1}',mint,True)+P(f'M{x1-6} 64L{x1} 69L{x1-6} 74')
 for i,v in enumerate(path):
  x=xv[i];g+=device(x,69,'',kind(v,i,k),[mint,gold,purple,mint][i])
  limit=86 if len(path)==4 else 116
  width=sum(8 if ord(s)<128 else 14 for s in v)
  if width>limit:
   cut=len(v)//2
   g+=T(x,119,v[:cut],w,13)+T(x,137,v[cut:],w,13)
  else:g+=T(x,119,v,w,13)
 return svg(g,'、'.join(path),155)
def nat(idx,mode):
 out=idx in (2,3);b=idx!=3
 if mode is not None:
  b=mode%2==1;out=mode>=2
 x=2 if b else 1
 g=P('M71 80H289','#466284',False,3)
 if out:g+=P('M72 80H287',mint,True,3)+P('M277 72L287 80L277 88')
 else:g+=P('M287 80H'+('207' if mode is None else '73'),gold,True,3)+P('M278 80H277',gold)
 g+=device(44,80,'主機 '+('B' if b else 'A'))+device(180,80,'NAT','router',gold)+device(316,80,'S','server',purple)
 g+=T(110,67,'LAN',muted,12)+T(250,67,'WAN',muted,12)+T(180,25,('去程    →    S' if out else '回程    ←    S'),gold,15)
 g+=R(6,139,348,37)+T(180,163,('公開埠 5001 ↔ A       5002 ↔ B' if mode is None else (f'10.0.0.{x}:3345 → 138.76.29.7:500{x}' if out else f'10.0.0.{x}:3345 ← 138.76.29.7:500{x}')),mint,14)
 return svg(g,'、'.join(['內網主機','NAT','伺服器 S',('送出請求' if out else '伺服器回覆')]))
def ack(i,m):
 start=0 if i==3 else 1;loss=2 if i==3 else 3
 data=i>=2 if m is None else m>=2
 sr=i!=0 if m is None else m%2
 g=T(180,22,('SR' if sr else 'GBN')+'   ·   '+('資料' if data else 'ACK')+str(loss)+' 遺失',gold)
 for j,name in enumerate(['資料','回覆','已確認']):
  g+=T(7,57+45*j,name,muted,13,'start')
  for col in range(6):
   n=start+col; x=58+49*col;y=36+j*45
   val=str(n);color=tile
   if j==int(not data) and n==loss:val='×';color=red
   if j==1 and data and n==loss:val='—'
   if j==1 and data and n>loss and not sr:val='?' if m is None else str(loss-1)
   if j==2:
    ok=n<loss or (n>loss if sr else not data) or (i==3 and m is not None)
    color=tile if m is None else mint if ok else gold
    val='?' if m is None else '✓' if ok else '待'
   g+=R(x,y,39,31,color)+T(x+19.5,y+21,val,w if color==tile else navy,15)
 return svg(g,'資料、確認與送端紀錄。叉號表示遺失。')
def crc(i,m):
 g=''
 if i==3:rows=[('D','101110'),('G','1001'),('R','???')]
 elif i<2:
  a=0b1101000
  for j in range(m or 0):a^=11<<(a.bit_length()-4)
  b=(11<<(a.bit_length()-4)) if a>=8 else 0
  rows=[('資料','1101'),('G','1011'),('補零','1101000')] if i==0 and m is None else [('目前',f'{a:07b}'),('XOR',f'{b:07b}' if b else '完成'),('餘數','001' if not b else '???')]
 else:
  a=0b1101001^(1<<(7-m) if m else 0)
  b=a
  while b>=8:b^=11<<(b.bit_length()-4)
  rows=[('收到',f'{a:07b}'),('G','1011'),('餘數',f'{b:03b}' if m!=None else '???')]
 for j,(label,v) in enumerate(rows):
  y=19+j*53
  g+=T(7,y+24,label,muted,14,'start')
  for k,z in enumerate(v):
   x=349-(len(v)-k)*41
   col=gold if j==2 and z!='?' else red if i==2 and j==0 and m==k+1 else tile
   g+=R(x,y,36,36,col)+T(x+18,y+24,z,navy if col!=tile else mint,18)
 return svg(g,'，'.join(a+' '+v for a,v in rows))
def sw(i,m):
 g=''
 if i==3:
  g=P('M57 61H300M126 61V108')+device(28,61,'A')+device(126,61,'','switch',gold)+device(234,61,'S2','switch',gold)+device(332,61,'C')+device(126,132,'B','pc',purple)+T(126,23,'S1')
 else:
  g=P('M65 70H295 M180 70V125','#527499',False,3)
  if i==1:g+=P('M292 70H180V125',gold,True,3)
  else:g+=P('M180 126V70',gold,True,3)
  if m!=None and i!=1:g+=P('M180 70H300',mint,True,3)+(P('M180 70H60',mint,True,3) if m==0 else '')
  vlan=i==2 if m==None else m==1
  g+=device(43,70,'1 · A','pc',purple if vlan else mint)+device(317,70,'3 · C')+device(180,70,'','switch',gold)+device(180,135,'2 · B')
  g+=T(180,22,('C → B  ·  單播' if i==1 else 'B → 全體  ·  廣播'),gold)+T(43,136,('VLAN 2' if vlan else 'VLAN 1'),muted,12)+T(317,136,'VLAN 1',muted,12)
 return svg(g,'主機與交換器的連接位置。')
def delay(i,m):
 if i==3:return svg(P('M60 76H300',mint,True)+device(33,76,'來源')+device(180,76,'R','router',gold)+device(327,76,'終點','server')+T(107,58,'4 Mbps')+T(254,58,'2 Mbps')+T(179,158,'每段傳播 1 ms',gold),'兩段鏈路速率 4、2 Mbps，每段傳播 1 ms')
 end=14 if i==2 else 10
 k=294/end
 ready=m if m!=None else 5
 g=''
 for j in range(0,end+1,2 if end>10 else 1):
  x=55+k*j
  g+=P(f'M{x} 22V145','#37516d',False,1)+T(x,162,j,muted,12)
 g+=T(20,162,'ms',muted,12)
 def bar(y,a,b,c,name):
  return R(55+k*a,y,(b-a)*k,29,c,4)+T(55+k*(a+b)/2,y+20,name,navy,12)
 if i==0:
  g+=T(25,54,'包 1')+bar(35,0,2,mint,'送')+bar(35,2,3,gold,'走')+T(25,109,'包 2')+bar(90,2,4,mint,'送')
  if m!=None:g+=bar(90,4,5,gold,'走')
 else:
  g+=T(25,49,'包 1')+bar(30,3,7,mint,'出口忙')+T(25,115,'包 2')
  g+=P(f'M{55+ready*k} 71V143',gold)+T(55+ready*k,85,'到齊',gold,12)
  if m!=None and ready<7:g+=bar(96,ready,7,gold,'等')
  if i==2:
   g+=bar(96,7,11,mint,'送')+(bar(96,11,13,purple,'走') if m!=None else '')
 return svg(g,'時間軸。送代表傳送，走代表傳播，等代表在出口排隊。')
def web(i,m):
 if i==3:return svg(device(45,65,'主檔','sheet')+P('M75 65H114',mint,True)+''.join(R(120+j%5*46,28+int(j/5)*45,37,37)+T(139+j%5*46,52+j//5*45,j+1,mint) for j in range(10))+T(180,152,'HTML  →  10 JPEGs',gold),'一份 HTML 與十張圖')
 if i==2 and m!=None:
  g=''
  batches=[['連','頁','連','圖','連','圖','連','樣','連','字'],['連','頁','圖','圖','樣','字'],['連','頁','圖 × 2 + 樣','字']][m]
  for j,v in enumerate(batches):
   wid=334/len(batches);x=13+j*wid
   g+=R(x,60,wid-4,42,gold if v=='連' else mint)+T(x+(wid-4)/2,86,v,navy,12)
  return svg(g+T(180,30,'一格代表一個 RTT',muted)+T(180,143,str(len(batches))+' RTT',gold,20),'每一格是一個來回，連代表建立連線。')
 g=P('M76 87H105V35H147 M105 87H147 M105 87V139H147',mint,True)
 g+=P('M219 139H275' if m!=1 else 'M105 87H126V113H255V139H275',gold,True)
 for x,y,label,c in [(6,70,'HTML',mint),(147,18,'圖片 1',w),(147,70,'圖片 2',w),(147,122,'CSS',w),(275,122,'字型',gold)]:
  g+=R(x,y,72,34,c)+T(x+36,y+22,label,navy)
 return svg(g,'由 HTML 讀到圖片和樣式表，再依引用取得字型。')
def lpm(i,m):
 if i==3:
  return svg(''.join(R(5+j*44,37,41,40)+T(25+j*44,62,f'{j:03b}',mint)+T(25+j*44,108,'#'+str(1 if j<2 else 3 if j==7 else 2),gold) for j in range(8))+T(180,157,'8 個目的位址   ·   3 個出口',muted),'000、001 走 1，111 走 3，其餘走 2。')
 v=f'{(m if m!=None else (10 if i==2 else 11)):04b}'
 g=T(13,29,'目的 '+v,gold,16,'start')+T(341,29,'出埠',muted,13,'end')
 for j,(p,l) in enumerate([('0000',0),('1000',1),('1011',4)]):
  y=43+j*46;ok=v[:l]==p[:l];c=mint if m!=None and ok else tile
  g+=R(9,y,342,37,c)+T(27,y+24,p+' /'+str(l),navy if c==mint else w,15,'start')+T(214,y+24,('符合' if ok else '不符') if m!=None else '？',navy if c==mint else muted)+T(318,y+24,j+1,navy if c==mint else w)
 return svg(g,'目的 '+v+'，對照三個前綴。')
def lab(t,key,i):
 fn=globals()[key]
 fig=fn(i,None)
 if i==3:return fig,None
 title,opts,pick,vals,notes='',[],0,[],[]
 if key=='nat':
  title='哪個端點改了？切換觀察方向。'
  opts=['回 A','回 B','A 送出','B 送出'];pick=3 if i==2 else 1
  notes=['目的端換回 A。','目的端換回 B。','改寫 A 的來源。','改寫 B 的來源。']
 elif key=='ack':
  title='同樣少一個回覆，送端會補哪些包？'
  opts=['GBN 掉確認','SR 掉確認','GBN 掉資料','SR 掉資料'];pick=[0,1,2][i]
  notes=['不重送，base = 7。','只補 3，base = 3。','補送 3–6，base = 3。','只補 3，base = 3。']
 elif key=='crc':
  if i==2:
   title='哪一位變了？點一個位置，重新驗算。';opts=['原樣']+list('1234567')
   notes=['沒偵測到錯誤。']+['左起第 '+str(j)+' 位反轉，偵測到錯誤。' for j in range(1,8)]
  else:
   title='每做一次 XOR，最左的 1 移到哪裡？';opts=['起點','第 1 步','第 2 步','第 3 步','第 4 步'];pick=i
   notes=['把 G 對齊最左邊的 1。','剩 0110000。','剩 0011100。','剩 0001010。','剩 0000001，取低三位。']
 elif key=='sw':
  title='把 A 換到另一個 VLAN，出埠怎麼變？';opts=['A 在 VLAN 1','A 在 VLAN 2'];pick=int(i==2)
  notes=['出 1、3。','只出 3。'] if i!=1 else ['仍只出 2。','B 和 C 的位置不變，仍出 2。']
 elif key=='delay':
  if i==1:
   title='延後第二包，哪一刻開始不用等？';opts=[str(j)+' ms' for j in range(5,10)];vals=list(range(5,10))
   notes=[f'在 {j} ms 到齊，等 {max(0,7-j)} ms，於 {max(j,7)} ms 開始傳送。' for j in vals]
  else:
   title='辨認時間軸上的區段。';opts=['傳送與傳播'];vals=[5];notes=['綠色是送上線，黃色是沿線傳播。' if i==0 else '黃色是排隊，綠色是傳送，紫色是傳播。']
 elif key=='web':
  if i==2:
   title='換一種方式，總趟數怎麼變？';opts=['各自建連','共用逐份','共用管線'];pick=1
   notes=['每份先建連。','連線只建立一次。','已知的物件同批請求。']
  else:
   title='把字型網址移到 HTML，會省幾趟？';opts=['CSS 引用','HTML 引用']
   notes=['4 RTT，字型要另等一趟。','3 RTT，字型和圖片、CSS 同一批。']
 elif key=='lpm':
  title='點選要翻轉的位元，再找最長的匹配。';opts=list('1011');vals=list(range(16));pick=10 if i==2 else 11
  notes=[f'{j:04b}  →  link '+str(3 if j==11 else 2 if j>=8 else 1) for j in vals]
 return fig,dict(title=title,opts=opts,at=pick,notes=notes,frames=[fn(i,v) for v in vals or range(len(opts))])
