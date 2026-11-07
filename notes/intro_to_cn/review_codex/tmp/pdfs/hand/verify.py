from collections import Counter
import re
from pathlib import Path
from pypdf import PdfReader
import pdfplumber,sys
from ipaddress import ip_interface
import math
pdf=Path(sys.argv[1] if len(sys.argv)>1 else "tmp/pdfs/hand/print.pdf")
r=PdfReader(pdf,strict=True)
assert len(r.pages)==2
print("PDF",pdf.resolve(),pdf.stat().st_size,"bytes",r.viewer_preferences)
assert r.viewer_preferences.get('/Duplex')=='/DuplexFlipLongEdge'
with pdfplumber.open(pdf) as doc:
    for i,pg in enumerate(doc.pages):
        assert abs(pg.width/72*25.4 - 210)<0.001 and abs(pg.height/72*25.4 - 297)<0.001
        p=r.pages[i]
        for f in p['/Resources']['/Font'].get_object().values():
            f=f.get_object()
            if '/FontDescriptor' in f:
                assert '/FontFile2' in f['/FontDescriptor']
            else: assert str(f['/BaseFont'])=='/Helvetica'
        assert '/Annots' not in p
        names=list(p['/Resources']['/XObject'])
        print('Vector clips',names)
        assert all(p['/Resources']['/XObject'][key]['/Subtype']=='/Form' for key in names)
        assert len(names)>=5 and any(key.startswith('/NoteN') for key in names)
        if i:assert len([key for key in names if key.startswith('/NoteT')])>=3
        c=pg.chars
        margins=(min(z['x0'] for z in c),pg.width-max(z['x1'] for z in c),min(z['top'] for z in c),pg.height-max(z['bottom'] for z in c))
        assert min(margins)>8.8
        chars=''.join(z['text'] for z in c)
        assert not any(s in chars for s in ['(cid:','\ufffd','\x00'])
        assert all(s in chars for s in [
            ('CRC','101101','Dijkstra','Bellman-Ford','1.191','RIP','BGP','ARP','VLAN','128 位元','0x8100','常見公告政策','255.255.255.255'),
            ('Reno','DASH','If-Modified-Since','Selective Repeat','RTO','可用性','304','100, 500','nonce','500 ms','跳過缺口','1→2→4→8→9','ACK 170')][i])
        assert all('Consolas' in z['fontname'] or 'NotoSansTC' in z['fontname'] for z in c)
        assert re.search(r'[\u4e00-\u9fff]',chars)
        for label in ('Consolas','NotoSansTC'):
            sizes=Counter(round(z['size'],2) for z in c if label in z['fontname'])
            print(label,sizes.most_common(4))
            assert sizes.most_common(1)[0][0]==(7.6 if label=='Consolas' else 6.6)
        print('Type:',Counter(round(z['size'],2) for z in c).most_common(6))
        print(i+1,len(c),'characters. Margins (mm)',[round(z*25.4/72,2) for z in margins], 'fonts', sorted(set(z['fontname'] for z in c)))
def rem(d,g):
    while d.bit_length()>=g.bit_length():
        d^=g<<(d.bit_length()-g.bit_length())
    return d
for d,g,want in [('100101','1011','110'),('1011','101','01')]:
    bits=len(g)-1
    assert rem(int(d,2)<<bits,int(g,2))==int(want,2)
    assert rem(int(d+want,2),int(g,2))==0
for inp,out in [('72.0/20',('64.0','79.255')),('1.141/26',('1.128','1.191'))]:
    net=ip_interface('192.168.'+inp).network
    assert [str(z)[8:] for z in (net.network_address, net.broadcast_address)]==list(out)
nodes='SABCD'
edge={n:{m:0 if n==m else math.inf for m in nodes} for n in nodes}
for e in ['SA8','SB10','AB1','AC5','AD5','BC3','BD2','CD6']:
    a,b,w=e[0],e[1],int(e[2:])
    edge[a][b]=edge[b][a]=w
dv=edge
for row in [[0,8,9,13,12],[0,8,9,12,11],[0,8,9,12,11]]:
    dv={s:{t:min(edge[s][v]+dv[v][t] for v in nodes) for t in nodes} for s in nodes}
    assert list(dv['S'].values())==row
dist=edge['S'].copy()
order=''
while len(order)<len(nodes):
    u=min((v for v in nodes if v not in order),key=dist.get)
    order+=u
    for v in nodes:dist[v]=min(dist[v],dist[u]+edge[u][v])
assert order=='SABDC' and list(dist.values())==row
assert [2*(1+3),2+3,2+1]==[8,5,3]
assert sum(1+8000/(1000*x) for x in [2,4])==8
assert (99+1,499+1,99+1+30)==(100,500,130)
w,f=5,5
for new,want in [(1,(6,4,2)),(2,(7,4,3)),(0,(7,7,0))]:
    w+=int(new>0);f-=new
    assert (w,f,w-f)==want
    f=w
print("Verified CRC, CIDR, LS, DV, HTTP, delay, Seq/ACK, cwnd and PDF.")
