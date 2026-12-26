"""Drawing tools for the ornamental styles: birds, fish, flowers, vines and beads. y goes up, the baseline is 0, a capital is 700 tall."""
import math,sys
from pathops import Path,op,PathOp,FillType,LineCap,LineJoin
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
def flat(p): p.simplify(fix_winding=True); p.fillType=FillType.EVEN_ODD; return p
def fill(d):
    p=Path(); parse_path(d,p.getPen()); p.fillType=FillType.WINDING; return flat(p)
def both(*ps):
    r=Path(); r.fillType=FillType.EVEN_ODD
    for p in ps: r=op(r,p,PathOp.UNION); r.fillType=FillType.EVEN_ODD
    return r
def cut(a,*bs):
    for b in bs: a=op(a,b,PathOp.DIFFERENCE); a.fillType=FillType.EVEN_ODD
    return a
def inside(a,b): r=op(a,b,PathOp.INTERSECTION); r.fillType=FillType.EVEN_ODD; return r
def pen(d,w,cap=LineCap.ROUND_CAP):
    p=Path(); parse_path(d,p.getPen()); p.stroke(w,cap,LineJoin.ROUND_JOIN,4); p.convertConicsToQuads(); p.fillType=FillType.WINDING; return flat(p)
def disc(x,y,r,s=None):
    k=.5523; s=s or r
    return fill(f"M{x+r} {y} C{x+r} {y+k*s} {x+k*r} {y+s} {x} {y+s} C{x-k*r} {y+s} {x-r} {y+k*s} {x-r} {y} C{x-r} {y-k*s} {x-k*r} {y-s} {x} {y-s} C{x+k*r} {y-s} {x+r} {y-k*s} {x+r} {y} Z")
class Spine:
    def __init__(s,d,n=40):
        rec=DecomposingRecordingPen(None); parse_path(d,rec); P=[]; last=None
        for c,a in rec.value:
            if c=="moveTo": P=[a[0]]; last=a[0]
            elif c in("lineTo","curveTo"):
                q=[last,*a] if c=="curveTo" else [last,tuple(last[i]*2/3+a[0][i]/3 for i in(0,1)),tuple(last[i]/3+a[0][i]*2/3 for i in(0,1)),a[0]]
                for k in range(1,n+1):
                    t=k/n; P.append(tuple((1-t)**3*q[0][i]+3*t*(1-t)**2*q[1][i]+3*t*t*(1-t)*q[2][i]+t**3*q[3][i] for i in(0,1)))
                last=a[-1]
        s.P=P; s.R=[0]
        for a,b in zip(P,P[1:]): s.R.append(s.R[-1]+math.dist(a,b))
        s.L=s.R[-1]
    def at(s,u,off=0):
        """Point at distance u along, off to the left of travel; and direction."""
        u=max(0,min(s.L,u)); i=next((i for i in range(1,len(s.R)) if s.R[i]>=u),len(s.R)-1)
        a,b=s.P[i-1],s.P[i]; d=s.R[i]-s.R[i-1] or 1; t=(u-s.R[i-1])/d; ang=math.atan2(b[1]-a[1],b[0]-a[0])
        return a[0]+(b[0]-a[0])*t-math.sin(ang)*off,a[1]+(b[1]-a[1])*t+math.cos(ang)*off,ang
def smooth(marks,t):
    for (a,x),(b,y) in zip(marks,marks[1:]):
        if t<=b: k=(t-a)/(b-a) if b>a else 1; k=k*k*(3-2*k); return x+(y-x)*k
    return marks[-1][1]
def closed(L,R):  # smooth closed outline from two sides
    pts=L+R[::-1]; return "M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)+" Z"
def ribbon(sp,marks,a=0,b=None,steps=90,shift=0):
    b=sp.L if b is None else b; L=[];R=[]
    parts=[]
    for k in range(steps+1):
        u=a+(b-a)*k/steps; w=smooth(marks,k/steps)/2
        L.append(sp.at(u,shift+w)[:2]); R.append(sp.at(u,shift-w)[:2])
    for i in range(0,steps,6):
        j=min(steps,i+7); parts.append(fill(closed(L[i:j],R[i:j])))
    return both(*parts)
def leaf(x,y,ang,l,w):
    c,s=math.cos(ang),math.sin(ang); f=lambda u,v:f"{x+u*c-v*s:.1f} {y+u*s+v*c:.1f}"
    return fill(f"M{f(0,0)} C{f(l*.25,w*.75)} {f(l*.7,w*.6)} {f(l,0)} C{f(l*.7,-w*.6)} {f(l*.25,-w*.75)} {f(0,0)} Z")
def bird(d,w=96,side=1,wing=(.3,.62),flip=1,tail=3,crest=True,lift=True):
    """A bird whose body follows the line d from head to tail. side: where its back is (1 left of travel)."""
    sp=Spine(d); L=sp.L; h=w*.44
    body=ribbon(sp,[(0,h*1.2),(.06,h*1.0),(.17,w*.44),(.40,w*1.12),(.56,w*1.05),(.84,w*.46),(1,w*.4)])
    x,y,a=sp.at(0); hx,hy=x,y; out=a+math.pi
    head=disc(hx,hy,h)
    # beak: a hooked triangle turned to the front
    face=math.radians(flip)
    c,s=math.cos(face),math.sin(face); up=1 if c>=0 else -1; f=lambda u,v:(hx+u*c-v*s*up,hy+u*s+v*c*up)
    q=lambda *k:" ".join(f"{m:.1f}" for z in k for m in f(*z))
    beak=fill(f"M{q((h*.35,h*.85))} C{q((h*1.5,h*.8),(h*2.3,h*.25),(h*2.25,-h*.75))} C{q((h*1.8,-h*.2),(h*1.2,-h*.45),(h*.4,-h*.75))} Z")
    parts=[body,head,beak]; turn=1 if math.sin(face-out)>0 else -1
    if crest:
        for k,g in enumerate((-20,10,40)):
            ang=out-turn*math.radians(g+8); r0=h*.8; r1=h*(1.75-.12*k)
            p=(hx+math.cos(ang)*r0,hy+math.sin(ang)*r0); e=(hx+math.cos(ang)*r1,hy+math.sin(ang)*r1)
            parts+=[pen(f"M{p[0]} {p[1]} L{e[0]} {e[1]}",w*.075),disc(*e,w*.085)]
    # tail feathers fan out
    tx,ty,ta=sp.at(L)
    for k in range(tail):
        g=(k-(tail-1)/2)*24; x0,y0,_=sp.at(L-w*.35); parts.append(leaf(x0,y0,ta+math.radians(g),w*1.35,w*.42))
    W=w*.085; cuts=[]
    if lift:
        x0,y0,a0=sp.at(L*(wing[0]+.05),side*w*.38); plume=[]
        for k in range(4):
            g=a0+side*math.radians(12+13*k); l=w*(1.75-.27*k); plume.append(leaf(x0,y0,g,l,w*.5))
        wingp=Path(); wingp.fillType=FillType.EVEN_ODD
        for p in plume:
            q=Path(); p.draw(q.getPen()); q.stroke(W*1.5,LineCap.ROUND_CAP,LineJoin.ROUND_JOIN,4); q.convertConicsToQuads(); q.fillType=FillType.WINDING
            wingp=both(cut(wingp,flat(q)),p)
        parts.append(wingp)
    b=both(*parts)
    ex,ey=hx+math.cos(face)*h*.12,hy+math.sin(face)*h*.12
    cuts.append(cut(disc(ex,ey,h*.46),disc(ex,ey,h*.2)))
    for t in(.17,.205):  # collar
        p,q2=sp.at(L*t,w),sp.at(L*t,-w); cuts.append(pen(f"M{p[0]} {p[1]} L{q2[0]} {q2[1]}",W))
    # wing: outline and feathers
    A,B=L*wing[0],L*wing[1]; wm=[(0,w*.1),(.18,w*.55),(.5,w*.5),(1,0)]
    wo=ribbon(sp,wm,A,B); wi=ribbon(sp,[(0,0),(.18,w*.36),(.5,w*.31),(1,0)],A+w*.12,B-w*.35)
    feathers=[]
    for k in range(9):
        u=A+(B-A)*(.3+.075*k); o=w*.3; p,m,q2=sp.at(u,o),sp.at(u+w*.24,0),sp.at(u,-o); feathers.append(pen(f"M{p[0]} {p[1]} Q{m[0]} {m[1]} {q2[0]} {q2[1]}",W*.9))
    cuts.append(cut(wo,wi)); cuts.append(inside(both(*feathers),wi)) ; u=A+(B-A)*.16
    m=sp.at(u); cuts.append(cut(disc(m[0],m[1],w*.13),disc(m[0],m[1],w*.055)))
    # scales between wing and tail
    for k in range(3):
        u=L*wing[1]+w*(.15+.26*k)
        if u<L-w*.5: m=sp.at(u); cuts.append(disc(m[0],m[1],w*(.075-.012*k)))
    for k in range(tail):
        g=ta+math.radians((k-(tail-1)/2)*24); x0,y0,_=sp.at(L-w*.35); f=lambda r:(x0+math.cos(g)*r,y0+math.sin(g)*r)
        p,q2=f(w*.62),f(w*1.08); cuts.append(pen(f"M{p[0]} {p[1]} L{q2[0]} {q2[1]}",W*.8))
    return cut(b,*cuts)
# --- Georgian parts
def stroke(d,w=46,a=None,b=None):
    """A pen stroke; its ends are 'f' flared, 'o' a ball, or None."""
    sp=Spine(d); m=[(0,w*1.9 if a=="f" else w*.62),(min(.4,55/sp.L),w*.95 if a=="f" else w*.7),(.5,w),(1-min(.4,55/sp.L),w*.95 if b=="f" else w*.7),(1,w*1.9 if b=="f" else w*.62)]
    p=[ribbon(sp,m)]
    for e,u in((a,0),(b,sp.L)):
        if e=="o": x,y,_=sp.at(u); p.append(disc(x,y,w*.72))
    return both(*p)
def beads(d,us,w=46):
    sp=Spine(d); p=[];c=[]
    for u in us:
        x,y,a=sp.at(u); 
        for o,r in((-w*.95,.62),(0,.95),(w*.95,.62)):
            m=sp.at(u+o); p.append(disc(m[0],m[1],w*r)) 
        c.append(disc(x,y,w*.36))
    return p,c
def heart(x,y,ang,r):
    c,s=math.cos(ang),math.sin(ang); f=lambda *k:" ".join(f"{x+(u*c-v*s)*r:.1f} {y+(u*s+v*c)*r:.1f}" for u,v in k)
    return fill(f"M{f((0,0))} C{f((.35,.55),(.75,.95),(1.15,.75))} C{f((1.5,.55),(1.35,.1),(1.05,0))} C{f((1.35,-.1),(1.5,-.55),(1.15,-.75))} C{f((.75,-.95),(.35,-.55),(0,0))} Z")
def flower(x,y,ang,r,n=5,spread=150):
    """A palmette: petals in a fan with veins, on a small cup."""
    ps=[];cs=[]
    for k in range(n):
        g=ang+math.radians(spread*(k/(n-1)-.5)); l=r*(1-.28*abs(k/(n-1)-.5)*2)
        c,s=math.cos(g),math.sin(g); w=r*.4
        f=lambda *q:" ".join(f"{x+u*c-v*s:.1f} {y+u*s+v*c:.1f}" for u,v in q)
        ps.append(fill(f"M{f((0,0))} C{f((l*.4,w*.35),(l*.6,w*.85),(l*.85,w*.6))} C{f((l*1.05,w*.35),(l*1.05,-w*.35),(l*.85,-w*.6))} C{f((l*.6,-w*.85),(l*.4,-w*.35),(0,0))} Z"))
        cs.append(leaf(x+c*l*.42,y+s*l*.42,g,l*.45,w*.42))
    out=Path(); out.fillType=FillType.EVEN_ODD
    order=sorted(range(n),key=lambda k:-abs(k-(n-1)/2))
    for k in order:  # nearer petals leave a gap round themselves
        q=Path(); ps[k].draw(q.getPen()); q.stroke(r*.09,LineCap.ROUND_CAP,LineJoin.ROUND_JOIN,4); q.convertConicsToQuads(); q.fillType=FillType.WINDING
        out=both(cut(out,both(flat(q),ps[k])),ps[k])
    return cut(both(out,disc(x,y,r*.17)),*cs)
def spiral(x,y,r,a0,turns=1.35,cw=1,w0=20,w1=11):
    n=60; pts=[]
    for k in range(n+1):
        t=k/n; rr=r*(1-t)**.85+r*.10; a=a0+cw*2*math.pi*turns*t; pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
    ps=[]
    for k,(p,q) in enumerate(zip(pts,pts[1:])): ps.append(pen(f"M{p[0]:.1f} {p[1]:.1f} L{q[0]:.1f} {q[1]:.1f}",w0+(w1-w0)*k/n))
    return both(*ps,disc(*pts[-1],w1*1.15))
def draw_svg(p):
    s=SVGPathPen(None); p.draw(s); return s.getCommands()
A={}
def halo(p,w):
    q=Path(); p.draw(q.getPen()); q.stroke(w,LineCap.ROUND_CAP,LineJoin.ROUND_JOIN,4); q.convertConicsToQuads(); q.fillType=FillType.WINDING
    return both(flat(q),p)
def over(a,b,gap=22): return both(cut(a,halo(b,gap)),b)
def rosette(x,y,r):
    p=both(*(leaf(x,y,math.radians(60*k+30),r,r*.62) for k in range(6)))
    return both(cut(disc(x,y,r*1.28),disc(x,y,r*1.08)),cut(p,disc(x,y,r*.2)))
def g_an():
    c="M150 655 C135 520 120 330 170 210 C230 80 350 20 560 30"
    b,h=beads(c,[330])
    p=both(stroke(c,60,"f","o"),stroke("M80 700 C190 660 330 735 490 700",40,"o","o"),*b)
    vine="M160 330 C240 300 250 380 330 370"; return cut(both(p,pen(vine,18),leaf(228,328,-.9,95,60),leaf(240,352,1.7,85,55),flower(330,370,.35,200)),*h),660
def g_tan():
    bowl=fill("M440 710 L440 -10 C200 -10 70 140 70 350 C70 560 200 710 440 710 Z")
    field=fill("M396 672 L396 28 C215 34 104 168 104 350 C104 532 215 666 396 672 Z")
    v=both(pen("M250 350 C180 330 140 260 175 185",20),spiral(262,196,88,math.pi*1.02,1.15,1,20,13),pen("M250 350 C320 370 385 440 340 520",20),spiral(252,518,88,.02,1.15,1,20,13),
           leaf(250,350,1.95,150,72),leaf(250,350,-1.2,150,72),disc(250,350,24),leaf(180,300,2.7,60,38),leaf(345,425,-.6,52,34),leaf(262,108,.15,110,46),leaf(252,606,-.05,120,42),leaf(150,455,1.7,90,42))
    st="M445 725 L445 -25"; b,h=beads(st,[375])
    t=both(pen("M150 590 C90 650 110 720 60 760",16),leaf(75,735,2.1,70,44),leaf(98,672,.9,60,40),pen("M150 110 C90 50 110 -20 60 -60",16),leaf(75,-35,-2.1,70,44),leaf(98,28,-.9,60,40))
    return cut(both(cut(bowl,inside(v,field)),stroke(st,54,"f","f"),*b,stroke("M470 355 C540 425 640 425 650 325",40,None,"o"),t),*h),730
def g_man():
    bowl=fill("M452 330 C300 440 70 380 70 180 C70 40 170 -30 265 -30 C380 -30 452 50 452 170 Z")
    field=fill("M396 300 C290 375 112 330 112 180 C112 70 185 10 265 10 C350 10 396 70 396 170 Z")
    f=both(flower(258,75,math.pi/2,205,5,190),pen("M258 75 L258 0",22),leaf(258,40,.35,105,52),leaf(258,40,math.pi-.35,105,52))
    c="M425 725 L425 150"; b,h=beads(c,[215])
    return cut(both(cut(bowl,field),inside(f,both(field,bowl)),stroke("M425 725 L425 160",56,"f",None),stroke("M150 690 C250 745 420 690 570 725",40,"o","o"),*b,stroke("M430 390 C520 370 600 400 650 450",38,None,"o"),pen("M130 340 C60 390 90 460 40 490",16),leaf(62,465,2.2,75,46),leaf(88,410,.6,60,38)),*h),710
def g_san():
    c="M130 725 L130 260 C130 70 230 0 340 0 C470 0 545 90 545 230 C545 300 530 350 495 400"
    b,h=beads(c,[200])
    f=both(pen("M338 10 C330 120 350 200 335 300",20),leaf(338,70,.55,150,78),leaf(338,70,math.pi-.55,150,78),leaf(340,175,.75,105,56),leaf(340,175,math.pi-.75,105,56),flower(335,300,math.pi/2,175,5,170))
    return cut(both(stroke(c,60,"f","o"),*b,f),*h),660
