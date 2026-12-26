"""Carve flames into the thick strokes of a glyph."""
import math,numpy as np
from fontTools.pens.basePen import BasePen
from kit import *
class Lines(BasePen):
    """The outline as short straight steps."""
    def __init__(self,step): super().__init__(None); self.step,self.out=step,[]
    def _moveTo(self,p): self.out.append([p])
    def _go(self,*a):
        q=(self.out[-1][-1],*a); d=len(q)-1; n=max(1,int(sum(math.dist(x,y) for x,y in zip(q,q[1:]))/self.step))
        self.out[-1]+=[tuple(sum(math.comb(d,i)*(1-k/n)**(d-i)*(k/n)**i*q[i][z] for i in range(d+1)) for z in(0,1)) for k in range(1,n+1)]
    _lineTo=_curveToOne=_qCurveToOne=_go
    def _closePath(self): self._go(self.out[-1][0])
def polys(p,step=22):
    pen=Lines(step); p.draw(pen); return [c for c in pen.out if len(c)>3]
def field(p,g):
    P=polys(p); B=np.array([x for c in P for x in c]); x0,y0=B.min(0)-g; x1,y1=B.max(0)+g
    X=np.arange(x0,x1+g,g); Y=np.arange(y0,y1+g,g); xx,yy=np.meshgrid(X,Y); ins=np.zeros(xx.shape,int)
    for c in P:
        for a,b in zip(c,c[1:]):
            if a[1]==b[1]: continue
            up=(a[1]<=yy)&(b[1]>yy); dn=(b[1]<=yy)&(a[1]>yy); m=up|dn
            if m.any():
                xi=a[0]+(yy-a[1])/(b[1]-a[1])*(b[0]-a[0]); ins+=np.where(m&(xi>xx),np.where(up,1,-1),0)
    pts=np.stack([xx[ins!=0],yy[ins!=0]],1); D=np.full(xx.shape,-1.0); N=np.zeros(xx.shape+(2,))
    if len(pts):
        ds=[];ns=[]
        for i in range(0,len(pts),4000):
            v=pts[i:i+4000,None]-B[None]; q=(v**2).sum(2); j=q.argmin(1); ds.append(np.sqrt(q.min(1))); ns.append(v[np.arange(len(j)),j])
        D[ins!=0]=np.concatenate(ds); N[ins!=0]=np.concatenate(ns)
    return X,Y,D,N
def flame(x,y,ang,l,w,s=1):
    """Small base, thick middle, flickering tip."""
    c,k=math.cos(ang),math.sin(ang); f=lambda *q:" ".join(f"{x+(u*l)*c-(v*w*s)*k:.1f} {y+(u*l)*k+(v*w*s)*c:.1f}" for u,v in q)
    return fill(f"M{f((-.5,0))} C{f((-.42,.62),(-.12,.98),(.08,.62))} C{f((.2,.4),(.3,.12),(.55,.42))} C{f((.42,-.1),(.34,-.5),(.08,-.72))} C{f((-.14,-.88),(-.4,-.6),(-.5,0))} Z")
def carve(p,rim=.36):
    return carve_with(p,lambda x,y,a,d,i:flame(x,y,a,d*2.0,d*(1-rim),1 if i%2 else -1))
def carve_with(p,mark,g=16,least=62,most=170):
    X,Y,D,N=field(p,g); cand=[]
    H,W=D.shape
    for j in range(1,H-1):
        for i in range(1,W-1):
            d=D[j,i]
            if d<least: continue
            if d<D[j-1:j+2,i-1:i+2].max()-g*.45: continue
            cand.append((d,j,i))
    # ridge: the nearest edges lie on two sides
    cand.sort(key=lambda t:(-round(t[0]/12),t[1],t[2])); got=[];cuts=[]
    for d,j,i in cand:
        x,y=X[i],Y[j]; d=min(d,most)
        if any(math.hypot(x-a,y-b)<(d+e)*1.18 for a,b,e in got): continue
        # tangent: the direction in which the stroke stays thick
        best=max(range(0,180,12),key=lambda t:sum(min(d,at(X,Y,D,g,x+math.cos(math.radians(t))*d*m,y+math.sin(math.radians(t))*d*m)) for m in(-1.5,-1,-.6,.6,1,1.5)))
        ang=math.radians(best)
        if best<8: ang=0.0
        got.append((x,y,d)); cuts.append(mark(x,y,ang,d,len(got)))
    if not cuts: return p,0
    keep=cut_ring(p,least*.41)
    whole=[c for c in cuts if abs(inside(c,keep).area)>.8*abs(c.area)]  # a flame that would be clipped by the edge is left out
    return (cut(p,*whole) if whole else p),len(whole)
def at(X,Y,D,g,x,y):
    i=int(round((x-X[0])/g)); j=int(round((y-Y[0])/g)); return D[j,i] if 0<=j<D.shape[0] and 0<=i<D.shape[1] else -200
def cut_ring(p,r):
    q=Path(); p.draw(q.getPen()); q.stroke(2*r,LineCap.ROUND_CAP,LineJoin.ROUND_JOIN,4); q.convertConicsToQuads(); q.fillType=FillType.WINDING
    return cut(both(p),flat(q))
def glyph(gs,n):
    p=Path(); gs[n].draw(p.getPen(glyphSet=gs)); p.fillType=FillType.WINDING; return flat(p)
def crown(p):
    """Flames that rise from the top of an opening letter."""
    x0,y0,x1,y1=p.bounds; X,Y,D,N=field(p,24); top=[x for j in range(len(Y)) for i,x in enumerate(X) if D[j,i]>0 and Y[j]>y1-70]
    cx=min(max(sum(top)/len(top),x0+330),x1-330); base=y1-60; out=Path(); out.fillType=FillType.EVEN_ODD
    for dx,deg,l,w,s in((-300,140,620,120,1),(300,40,620,120,-1),(-150,112,820,150,1),(150,68,820,150,-1),(0,90,1180,205,1)):
        a=math.radians(deg); q=flame(cx+dx+math.cos(a)*l*.45,base+math.sin(a)*l*.45,a,l,w,s); h=Path(); q.draw(h.getPen()); h.stroke(44,LineCap.ROUND_CAP,LineJoin.ROUND_JOIN,4); h.convertConicsToQuads(); h.fillType=FillType.WINDING
        i=flame(cx+dx+math.cos(a)*l*.36,base+math.sin(a)*l*.36,a,l*.5,w*.42,s); out=both(cut(out,flat(h),q),cut(q,i))
    return both(p,out)
