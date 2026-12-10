# Frame audit (Whyforia rule, 9 Dec 2026): text/cards over faces, heads cut by the frame, unpainted edges,
# people of different size in the same scene (10 Dec 2026).
# usage: python3 scripts/audit_frames.py graphics/motion scenes_epNNN <shot list from epNNN.py --list>
# Every walk/run must pass stride= (kit02 raises otherwise), so skating feet fail loudly.
import sys,os,math,re,collections
MOT=sys.argv[1]; sys.path.insert(0,MOT)
os.environ['WHY_SCALE']='1'
import cairo, engine, kit02
import importlib; S=importlib.import_module(sys.argv[2])
EV=[]
real_text=engine.text
def text(ctx,s,x,y,color=None,a=1.0,align="left",face=engine.HEAD,size=60,bold=True,italic=False,tracking=0.0,**kw):
    args=dict(a=a,align=align,face=face,size=size,bold=bold,italic=italic,tracking=tracking)
    if color is None: w=real_text(ctx,s,x,y,**args)
    else: w=real_text(ctx,s,x,y,color,**args)
    if a>0.15 and s.strip():
        x0=x-(w/2 if align=="center" else (w if align=="right" else 0))
        pts=[ctx.user_to_device(px,py) for px,py in ((x0,y-size*0.72),(x0+w,y-size*0.72),(x0,y+size*0.12),(x0+w,y+size*0.12))]
        EV.append(("text",s,pts))
    return w
for m in (kit02,S): m.text=text
real_card=kit02.card
def card(ctx,x,y,w,h,col=kit02.WHITE,r=24,a=1.0,lw=7,rot=0.0):
    real_card(ctx,x,y,w,h,col,r,a,lw,rot)
    if a>0.15 and w>5:
        pts=[ctx.user_to_device(px,py) for px,py in ((x-w/2,y-h/2),(x+w/2,y-h/2),(x-w/2,y+h/2),(x+w/2,y+h/2))]
        EV.append(("card","",pts))
for m in (kit02,S): m.card=card
real_bubble=kit02.bubble
def bubble(ctx,x,y,w,h,col=kit02.WHITE,tail=-1,a=1.0,lw=6):
    real_bubble(ctx,x,y,w,h,col,tail,a,lw)
    if a>0.15:
        pts=[ctx.user_to_device(px,py) for px,py in ((x-w/2,y-h/2),(x+w/2,y-h/2),(x-w/2,y+h/2),(x+w/2,y+h/2))]
        EV.append(("bubble","",pts))
for m in (kit02,S): m.bubble=bubble
real_draw=kit02.Char.draw
def draw(self,ctx,t,x,y,facing=1,action="idle",**kw):
    if kw.get("alpha",1.0)>0.15:
        s=self.scale*self.L["h"]*1.45
        seated=kw.get("seat") or action=="sit"
        hy=y+s*(-150-210-52+(66 if seated else 0)); hx=x+2*s*facing
        c=ctx.user_to_device(hx,hy); e=ctx.user_to_device(hx+50*s,hy)
        EV.append(("head",self.L.get("hair_style",""),(c,math.hypot(e[0]-c[0],e[1]-c[1]))))
    return real_draw(self,ctx,t,x,y,facing,action,**kw)
kit02.Char.draw=draw
durs=collections.defaultdict(float)
for ln in open(sys.argv[3]):
    m=re.match(r'\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(\w+)/(\d+)',ln)
    if m: durs[(m.group(4),int(m.group(5)))]+=float(m.group(3))
def ov(box,head):
    xs=[p[0] for p in box]; ys=[p[1] for p in box]
    (cx,cy),r=head
    nx=min(max(cx,min(xs)),max(xs)); ny=min(max(cy,min(ys)),max(ys))
    return math.hypot(nx-cx,ny-cy) < r*0.8
bad=[]; errs=[]
for k,fn in S.SHOTS.items():
    d=durs.get(k,4.0)
    for t in [i*d/8 for i in range(9)]:
        EV.clear()
        s_=cairo.ImageSurface(cairo.FORMAT_ARGB32,1920,1080); c=cairo.Context(s_)
        try: fn(c,t,d)
        except Exception as e: errs.append((k,t,repr(e))); break
        heads=[(i,e) for i,e in enumerate(EV) if e[0]=="head"]
        if t in (0.0, d):
            s_.flush(); buf=s_.get_data(); st=s_.get_stride()
            for (px,py) in ((2,2),(1917,2),(2,1077),(1917,1077),(960,2),(960,1077),(2,540),(1917,540)):
                if buf[py*st+px*4+3]<250: bad.append((k,round(t,2),"BLANK","unpainted frame edge",f"{px},{py}")); break
        for i,e in heads:
            (cx,cy),r=e[2]
            if (cy-r< -0.2*r or cx<0.3*r or cx>1920-0.3*r) and -2*r<cy and -2*r<cx<1920+2*r and cy<1080:
                bad.append((k,round(t,2),"EDGE","head cut by frame",f"{cx:.0f},{cy:.0f},r{r:.0f}"))
        rs=[h[2][1] for _,h in heads if h[2][1]>8]
        if len(rs)>1 and max(rs)/min(rs)>1.3:   # owner, 10 Dec 2026: no giants next to other people in the same scene
            bad.append((k,round(t,2),"SCALE","people of different size in one scene",f"{max(rs)/min(rs):.2f}x"))
        for i,e in enumerate(EV):
            if e[0] in("text","card","bubble"):
                for j,h in heads:
                    if ov(e[2],h[2]): bad.append((k,round(t,2),e[0],e[1],"over" if i>j else "under"))
print("ERRORS",len(errs))
for x in errs: print(" ",x)
seen=set()
for b in bad:
    key=(b[0],b[2],b[3],b[4])
    if key in seen: continue
    seen.add(key); print(b)
