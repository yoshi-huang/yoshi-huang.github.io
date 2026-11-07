import math, re
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from functools import lru_cache
W,H=A4
M=3.5*mm
G=4.5*mm
C=(W-M*2-G)/2
Y=H-2*M
out=Path('tmp/pdfs/hand/base.pdf')
cv=canvas.Canvas(str(out),pagesize=A4,pageCompression=1,pdfVersion=(1,7))
cv.setTitle("計算機網路期末大抄 | 手寫剪貼版 · 窄邊 | L1-L14")
cv.setViewerPreference('PrintScaling','None')
cv.setAuthor("Intro to Computer Networks")
cv.setViewerPreference('Duplex','DuplexFlipLongEdge')
fonts={}
for k,p in [('m','consola.ttf'),('n','consolab.ttf'),('c','Book.ttf'),('d','Bold.ttf')]:
    ft=TTFont(k,str((base if k in 'cd' else Path('C:/Windows/Fonts')) / p))
    fm.registerFont(ft)
    fonts[k]=ft.face.charWidths

def ln(x,y,xx,yy,line=.45,g=0):
    cv.setLineWidth(line);cv.setStrokeGray(g);cv.line(x,H-y,xx,H-yy)
def rect(x,y,w,h,g=1,l=.5,edge=0):
    cv.setFillGray(g);cv.setStrokeGray(edge);cv.setLineWidth(l)
    cv.rect(x,H-y-h,w,h,stroke=bool(l),fill=1)
def arrow(x,y,x2,y2,l=.7):
    ln(x,y,x2,y2,l)
    a=math.atan2(y2-y,x2-x)
    for a1 in (a-.42,a+.42):
        ln(x2,y2,x2-4*math.cos(a1),y2-4*math.sin(a1),l)
def circ(x,y,r,txt):
    cv.setFillGray(1);cv.setLineWidth(.65);cv.setStrokeGray(0)
    cv.circle(x,H-y,r,fill=1,stroke=1);tx(x-r,y,2*r,txt,7.7,'c',1,pad=0)
@lru_cache(None)
def fmt(s,b):
    mono=True; idx='';runs=[]
    for tok in re.findall(r'[_^]\{[^{}]+\}|.',str(s)):
        if tok=='~':b=not b;continue

        idx=tok[0] if len(tok)>1 else ''
        for c in (tok[2:-1] if idx else tok):
            code=ord(c);t='n' if b else 'm'
            if code not in fonts[t]:t='d' if b else 'c'
            if code not in fonts[t]:
                raise ValueError((s,c,code,t))
            if runs and (t,idx)==runs[-1][:2]:
                runs[-1]=(t,idx,runs[-1][2]+c)
            else:runs.append((t,idx,c))
    return [(t,idx,st,len(st)*(.53 if t in 'mn' else 1.06)*(.765 if idx else 1)) for t,idx,st in runs]
def tw(s,sz=7.4,b=False):return sum(z[-1] for z in fmt(s,b))*(sz+.2)
mins=[]
def tx(x,y,w,s,size=7.4,align='l',b=False,pad=3):
    if not s:return
    rs=fmt(s,b);width=tw(s,size,b)
    size+=.2
    scale=min(1,(w-pad*2)/width)
    if scale<.975:print('fit',round(scale,2),round(size*scale,1),str(s))
    mins.append([size*scale,str(s)])
    start=x+{'l':pad,'c':(w-width*scale)/2,'r':(w-width*scale-pad)}[align]
    cv.saveState();cv.translate(start,H-y-size*.32*scale);cv.scale(scale,scale);cv.setFillGray(0)
    xx=0
    for f,idx,st,wd in rs:
        factor=(.765 if idx else 1)
        fs=(size-1 if f in 'cd' else size)*factor
        cv.setFont(f,fs)
        dy=({'^':.395,'_':-.205,'':0}[idx] +((.32-.377*fs/size) if f in ('c','d') else .025))*size
        if f in 'cd':
            for i,ch in enumerate(st):
                cell=1.06*size*factor
                cv.drawString(xx+cell*i+(cell-fs)*.5,dy,ch)
        else:
            cv.saveState()
            cv.translate(xx,dy)
            cv.scale(.53/fm.stringWidth('0',f,1),1)
            cv.drawString(0,0,st)
            cv.restoreState()
        xx+=wd*size
    cv.restoreState()

def grid(x,y,w,h,ratios,rows,align='l',size=7.4,header=True,first=False):
    k=h/len(rows)
    if header:rect(x,y,w,k,.932,0)
    col=[w*float(r)/sum(ratios) for r in ratios]
    for i,vs in enumerate(rows):
        assert len(vs)==len(ratios),vs
        left=x
        for j,v in enumerate(vs):
            if j and i==0:ln(left,y,left,y+h,.34,.52)
            tx(left,y+(i+.5)*k,col[j],v,size,align[min(j,len(align)-1)],(i==0 and header) or (j==0 and first),pad=2.05)
            left+=col[j]
        if i>0:ln(x,y+k*i,x+w,y+k*i,.43 if (i==1 and header) else .32,.28 if (i==1 and header) else .56)
    for a,d,e,f in [(x,y,x+w,y),(x,y+h,x+w,y+h),(x,y,x,y+h),(x+w,y,x+w,y+h)]:ln(a,d,e,f,.44,.32)

class Col:
    def __init__(self):self.ops=[];self.aftergrid=False
    def add(self,h,fun,fix=False):self.ops.append((h,fun,fix));self.aftergrid=False
    def gap(self,d=3):self.add(d,None)
    def title(self,t,extra=''):
        if self.ops:self.gap(5.9)
        def draw(x,y,w,h):
            lim=tw(extra,7.15)+4 if extra else 0
            tx(x,y+h*.43,w-lim,t,9.4,'l',True,pad=.4)
            if extra:tx(x+w-lim,y+h*.43+1,lim,extra,7.15,'r',pad=.4)
            ln(x,y+h-.5,x+w,y+h-.5,.84)
        self.add(13.9,draw,1);self.gap(2.1)
    def line(self,s,size=7.4,al='l',height=10.4):
        if self.aftergrid:self.gap(2.3)
        self.add(height,lambda x,y,w,h:tx(x,y+h/2,w,s,size,al,pad=1.5))
    def tab(self,ratio,data,align='l',size=7.4,hd=True,first=False,rh=10.6):
        if self.ops and self.ops[-1][1] is not None:self.gap(2.3)
        rows=[r.split('|') for r in data.strip().splitlines()]
        self.add(len(rows)*rh,lambda x,y,w,h:grid(x,y,w,h,ratio,rows,align,size,hd,first))
        self.aftergrid=True
    def fig(self,h,f):self.add(h,f,1)
    def draw(self,x,top=M,bottom=H-M):
        Y=bottom-top
        fixed=sum(h for h,fn,fix in self.ops if fix)
        var=sum(h for h,fn,fix in self.ops if not fix)
        scale=(Y-fixed)/var
        print('Column height',round(var+fixed), 'scale',round(scale,3),'row height',round(scale*10.6,2))
        y=top
        for h,fun,fix in self.ops:
            rh=h if fix else scale*h
            if fun:fun(x,y,C,rh)
            y+=rh
        assert abs(y-bottom)<.1
def page(left,right):
    left.draw(M);right.draw(M+C+G)
    cv.showPage()

def label(x,y,w,t,size=7.4,b=0):
    tx(x,y,w,t,size,'c',b,pad=.75)
def node(x,y,w,t,hh=12,sz=7.4):
    rect(x-w/2,y-hh/2,w,hh)
    label(x-w/2,y,w,t,sz,1)
def annotated(xa,xb,y,t,sz=7.4):
    arrow(xa,y,xb,y,.65)
    label(min(xa,xb),y-5.4,abs(xa-xb),t,sz)
def seq(xa,xb,y,t,sz=7.3):
    arrow(xa,y-2.6,xb,y+2.6,.64)
    w=tw(t,sz)+5
    rect((xa+xb-w)/2,y-4.6,w,9.2,1,0)
    label((xa+xb-w)/2,y,w,t,sz)
def pathrow(x,y,w,nodes,arrows,widths):
    filler=(w-sum(widths))/(len(nodes)-1)
    for i,(name,cw) in enumerate(zip(nodes,widths)):
        node(x+cw/2,y,cw,name)
        if i<len(arrows):annotated(x+cw,x+cw+filler,y,arrows[i])
        x+=cw+filler
