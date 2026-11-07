from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject as NM, DictionaryObject as DD, DecodedStreamObject, RectangleObject, NumberObject
import logging
logging.getLogger('pypdf').setLevel(logging.ERROR)
placements=[]
def paste(src,box,x,y,w,h):
    f=72/(178 if src=='N' else 128)
    l,t,r,b=[v*f for v in box]
    k=min(w/(r-l),h/(b-t))
    a=x+(w-(r-l)*k)/2
    z=y+(h-(b-t)*k)/2
    assert a>=M-.1 and z>=M-.1 and a+(r-l)*k<=W-M+.1 and z+(b-t)*k<=H-M+.1
    placements.append((cv.getPageNumber()-1,src,(l,t,r,b),a,z,k))
def clip(src,box):
    return lambda x,y,w,h:paste(src,box,x,y,w,h)
def stream(wr,data,bbox=None,res=None):
    st=DecodedStreamObject()
    st.set_data(data)
    st=st.flate_encode()
    if bbox is not None:
        st.update({NM('/Type'):NM('/XObject'),NM('/Subtype'):NM('/Form'),NM('/FormType'):NumberObject(1),NM('/BBox'):RectangleObject(bbox),NM('/Resources'):res})
    return wr._add_object(st)
def n_ink(n):
    for j,ref in enumerate(n['/Annots']):
        ann=ref.get_object()
        if '/AP' not in ann or '/Rect' not in ann:continue
        ap=ann['/AP']['/N']
        if not hasattr(ap,'get_data') or b'nan' in ap.get_data():continue
        a,b,c,d,e,f=map(float,ap.get('/Matrix',[1,0,0,1,0,0]))
        x,y,xx,yy=map(float,ap['/BBox'])
        pts=[(a*u+c*v+e,b*u+d*v+f) for u in (x,xx) for v in (y,yy)]
        xs,ys=list(zip(*pts))
        l,bot,r,t=map(float,ann['/Rect'])
        dx,dy=max(xs)-min(xs),max(ys)-min(ys)
        if min(dx,dy,r-l,t-bot)<=0:continue
        sx=(r-l)/dx;sy=(t-bot)/dy
        op=f"q {sx:.8f} 0 0 {sy:.8f} {l-min(xs)*sx:.8f} {bot-min(ys)*sy:.8f} cm /I{j} Do Q\n"
        yield (l,bot,r,t),j,ap,op
def finish():
    p=Path.home()/'Downloads'
    n=PdfReader(p/'Note Dec 2 2026 at 13_20_19.pdf').pages[0]
    t=PdfReader(p/'L7_1_transport_pre.pdf - PDF Expert.pdf').pages[0]
    wr=PdfWriter(clone_from=out)
    heights={'N':float(n.mediabox.height),'T':float(t.mediabox.height)}
    ink=list(n_ink(n))
    # The last text object of the original lecture slide precedes the flattened drawing layer.
    content=t.get_contents().get_data()
    marker=b'ET Q Q q /Cs2 cs '
    assert content.rfind(marker)==content.rfind(b'ET')
    content=content[content.rindex(marker)+len(b'ET Q Q '):]
    assert len(re.findall(rb'\bq\b',content))==len(re.findall(rb'\bQ\b',content))
    res=DD({NM(k):t['/Resources'][k].clone(wr) for k in ['/ColorSpace','/XObject']})
    tpres=stream(wr,content,list(t.mediabox),res)
    pages=['','']
    for i,(pg,kind,(l,u,r,b),x,y,k) in enumerate(placements):
        page=wr.pages[pg];rh=heights[kind]
        if '/XObject' not in page['/Resources']: page['/Resources'][NM('/XObject')]=DD()
        xos=page['/Resources']['/XObject']
        xname='/Note'+kind+str(i+1)
        if kind=='T':
            xos[NM(xname)]=tpres
        else:
            cmds=[];objs=DD()
            for (x1,y1,x2,y2),idx,ap,cmd in ink:
                if x2<=l or x1>=r or y2<=rh-b or y1>=rh-u:continue
                objs[NM(f'/I{idx}')]=ap.indirect_reference.clone(wr)
                cmds.append(cmd)
            assert cmds
            xos[NM(xname)]=stream(wr,''.join(cmds).encode(),(l,rh-b,r,rh-u),DD({NM('/XObject'):objs}))
        w=(r-l)*k;h=(b-u)*k
        pages[pg]+=f'q {x:.6f} {H-y-h:.6f} {w:.6f} {h:.6f} re W n {k:.8f} 0 0 {k:.8f} {x-l*k:.7f} {H-y-(rh-u)*k:.7f} cm {xname} Do Q\n'
        print(xname,pg+1,'at',round(x),round(y),'size',round(w),round(h))
    for i,cmds in enumerate(pages):
        pg=wr.pages[i]
        pg[NM('/Contents')]=stream(wr,cmds.encode()+b'\nq\n'+pg.get_contents().get_data()+b'\nQ\n')
    wr.write(out.with_name('print.pdf'))
