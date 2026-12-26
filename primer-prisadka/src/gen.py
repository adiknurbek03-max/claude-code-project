import math,ezdxf,json
from collections import OrderedDict
import os
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
OUT=HERE+'../'
W,D,H,T,LEG=600,500,720,16,100
IN=W-2*T; SB=H-T; SH=T+(H-2*T-T)//2   # низ полки
DH,DW,GAP=716,297,1.5; DZ=(H-DH)//2
BL,RD,DK='#2C99D6','#EB2F33','#1E2933'
SY=[50,250,450]; KY=[50,450]; RY=[20,50]; HZ=[100,DH-100]   # чашки от низа фасада
# hole: x,y,d,depth(0=сквозь),kind,use  kind: face / end0 / end1
sx_shelf=SH+8-T; sx_rail=H-8-T
side=[(sx_shelf,y,7,0,'face','конфирмат в полку') for y in KY]+\
 [(sx_rail,y,7,0,'face','конфирмат в царгу') for y in RY+[D-70+a for a in RY]]+\
 [(DZ+z-T+d,37,5,12,'face','планка петли') for z in HZ for d in(-16,16)]+\
 [(0,y,5,40,'end0','конфирмат из дна') for y in SY]
bottom=[(x,y,7,0,'face','конфирмат в бок') for x in(8,W-8) for y in SY]
shelf=[(0,y,5,40,'end0','конфирмат из бока') for y in KY]+[(IN,y,5,40,'end1','конфирмат из бока') for y in KY]
rail=[(0,y,5,40,'end0','конфирмат из бока') for y in RY]+[(IN,y,5,40,'end1','конфирмат из бока') for y in RY]
door=[(z,22.5,35,12,'face','чашка петли') for z in HZ]+[(z+d,32,3,10,'face','шурупы петли') for z in HZ for d in(-22.5,22.5)]
P=OrderedDict()
def add(k,**a):P[k]=a
add('A',n='бок левый',no='Л1',L=SB,B=D,t=T,q=1,mat='ЛДСП',h=side,flip=True,fn='A_bok_levyj',view='вид изнутри шкафа, перед сверху',ends=('низ','верх'))
add('B',n='бок правый',no='Л1',L=SB,B=D,t=T,q=1,mat='ЛДСП',h=side,flip=False,fn='B_bok_pravyj',view='вид изнутри шкафа, перед снизу (зеркально к левому)',ends=('низ','верх'))
add('C',n='дно',no='Л2',L=W,B=D,t=T,q=1,mat='ЛДСП',h=bottom,flip=False,fn='C_dno',view='вид сверху, сверлить снизу',ends=('лево','право'))
add('D',n='полка',no='Л3',L=IN,B=D,t=T,q=1,mat='ЛДСП',h=shelf,flip=False,fn='D_polka',view='вид сверху, отверстия в торцах',ends=('лево','право'))
add('E',n='царга',no='Л4',L=IN,B=70,t=T,q=2,mat='ЛДСП',h=rail,flip=False,fn='E_carga_2sht',view='вид сверху, отверстия в торцах',ends=('лево','право'))
add('F',n='фасад левый',no='М1',L=DH,B=DW,t=T,q=1,mat='МДФ',h=door,flip=False,fn='F_fasad_levyj',view='вид сзади, сторона петель снизу',ends=('низ','верх'))
add('G',n='фасад правый',no='М1',L=DH,B=DW,t=T,q=1,mat='МДФ',h=door,flip=True,fn='G_fasad_pravyj',view='вид сзади, сторона петель сверху',ends=('низ','верх'))
add('H',n='задняя стенка',no='Х1',L=H-4,B=W-4,t=3,q=1,mat='ХДФ',h=[],flip=False,fn='H_zadnyaya_stenka',view='',ends=('',''))
# ---- проверки
wm={'A':lambda x,y,s:(s,y,T+x),'B':lambda x,y,s:(W-s,y,T+x),'C':lambda x,y,s:(x,y,s),'D':lambda x,y,s:(T+x,y,SH+s),
 'E1':lambda x,y,s:(T+x,y,H-T+s),'E2':lambda x,y,s:(T+x,D-70+y,H-T+s)}
ck=[]
def ok(n,c):
    ck.append((n,bool(c)));assert c,n
ok(f'ширина {T} + {IN} + {T} = {W}',T+IN+T==W)
ok(f'высота {T} + {SB} = {H}, с ножками {H+LEG}',T+SB==H)
ok(f'внутри {SH-T} + {T} + {H-T-SH-T} = {H-2*T}',(SH-T)+T+(H-T-SH-T)==H-2*T)
ok(f'фасады 2 × {DW} + зазоры {W-2*DW} = {W}',2*GAP+3+2*DW==W)
ends=[wm[k](x,y,8) for k in wm for x,y,d,dp,kd,u in P[k[0]]['h'] if kd!='face']
thr=[]
for k in'ABC':
    for x,y,d,dp,kd,u in P[k]['h']:
        if d==7: thr.append(wm[k](x,y,T if k!='C' else T))
m=sum(any(a==b for b in ends) or any(abs(a[1]-b[1])+abs(a[2]-b[2])+abs(a[0]-b[0])<.01 for b in ends) for a in thr)
# для дна торец бока начинается на z=16, ось x=8 — сравнение то же
ok(f'сквозные отверстия совпали с торцевыми: {m} из {len(thr)}',m==len(thr)==len(ends))
pl=sorted({T+x for x,y,d,dp,kd,u in side if 'планка' in u}); cu=[DZ+z for z in HZ]
ok('планки петель стоят напротив чашек',[ (pl[0]+pl[1])/2,(pl[2]+pl[3])/2]==cu)
for k,p in P.items():
    f=[h for h in p['h'] if h[4]=='face']; e=[h for h in p['h'] if h[4]!='face']
    for i,a in enumerate(f):
        assert a[2]/2<=a[0]<=p['L']-a[2]/2 and a[2]/2<a[1]<p['B']-a[2]/2,(k,a)
        for b in f[i+1:]: assert math.dist(a[:2],b[:2])>(a[2]+b[2])/2+2,(k,a,b)
        for b in e:
            x0,x1=(0,b[3]) if b[4]=='end0' else (p['L']-b[3],p['L'])
            assert not(x0-a[2]/2<a[0]<x1+a[2]/2 and abs(a[1]-b[1])<(a[2]+b[2])/2),(k,a,b)
ok('отверстия не пересекаются и не выходят за край',True)
NC=len(thr); edge=2*SB+W+IN+2*IN
# ---- DXF
def xy(p,x,y):return (x,p['B']-y if p['flip'] else y)
for k,p in P.items():
    doc=ezdxf.new('R2010',setup=True);doc.units=4;ms=doc.modelspace()
    doc.layers.add('CONTOUR',color=7)
    ms.add_lwpolyline([(0,0),(p['L'],0),(p['L'],p['B']),(0,p['B'])],close=True,dxfattribs={'layer':'CONTOUR'})
    for x,y,d,dp,kd,u in p['h']:
        X,Y=xy(p,x,y)
        ly=(f'D{d}_'+(f'H{dp}' if dp else 'SKVOZ')) if kd=='face' else f'TOREC_D{d}_H{dp}'
        if ly not in doc.layers: doc.layers.add(ly,color={7:5,5:3,35:1,3:6}[d] if kd=='face' else 30)
        if kd=='face': ms.add_circle((X,Y),d/2,dxfattribs={'layer':ly})
        else:
            x1=dp if kd=='end0' else p['L']-dp
            ms.add_lwpolyline([(X,Y-d/2),(x1,Y-d/2),(x1,Y+d/2),(X,Y+d/2)],close=True,dxfattribs={'layer':ly})
    assert not doc.audit().errors; doc.saveas(OUT+'dxf/'+p['fn']+'.dxf')
# ---- рисование
ca,sa,ce,se=[f(math.radians(a)) for a in(30,20) for f in(math.cos,math.sin)]
def pr(p):
    x,y,z=p;return (x*ca+y*sa,-(z*ce+(-x*sa+y*ca)*se))
def f(v):return f'{v:.2f}'
def num(v):return f'{v:g}'.replace('.',',')
def tx(x,y,s,sz=3.2,a='start',c=DK,w=400,ff='Inter',bg=False,ex=''):
    o=''
    if bg:
        ww=len(str(s))*sz*.6+1.2;x0=x-(ww/2 if a=='middle' else 0.6 if a=='start' else ww-.6)
        o=f'<rect x="{f(x0)}" y="{f(y-sz*.88)}" width="{f(ww)}" height="{f(sz*1.12)}" fill="#fff" {ex}/>'
    return o+f'<text x="{f(x)}" y="{f(y)}" font-size="{sz}" text-anchor="{a}" fill="{c}" font-weight="{w}" font-family="{ff}" {ex}>{s}</text>'
def ln(a,b,c=DK,w=.14,d=''):
    return f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="{c}" stroke-width="{w}" {"stroke-dasharray=%r"%d if d else ""}/>'
def poly(ps,fill,op=1,st=DK,w=.28):
    return f'<polygon points="{" ".join(f(a)+","+f(b) for a,b in ps)}" fill="{fill}" fill-opacity="{op}" stroke="{st}" stroke-width="{w}" stroke-linejoin="round"/>'
def boxes(e=0):
    "список деталей: буква, x0,y0,z0,x1,y1,z1 ; e - разнос"
    g=LEG
    b=[('H',2,D,2,W-2,D+3,H-2,(0,330*e,0)),('C',0,0,0,W,D,T,(0,0,-170*e)),('A',0,0,T,T,D,H,(-230*e,0,0)),
     ('D',T,0,SH,W-T,D,SH+T,(0,0,0)),('E',T,D-70,H-T,W-T,D,H,(0,0,190*e)),('E',T,0,H-T,W-T,70,H,(0,0,190*e)),
     ('B',W-T,0,T,W,D,H,(230*e,0,0)),
     ('F',GAP,-18,DZ,GAP+DW,-2,DZ+DH,(-330*e,-560*e,0)),('G',W-GAP-DW,-18,DZ,W-GAP,-2,DZ+DH,(-330*e+60*e,-560*e,0))]
    return [(k,x0+o[0],y0+o[1],z0+g+o[2],x1+o[0],y1+o[1],z1+g+o[2],o) for k,x0,y0,z0,x1,y1,z1,o in b]
COL={'ЛДСП':('#FFFFFF','#EEF2F5','#DDE4EA'),'МДФ':(BL,BL,BL),'ХДФ':('#F3EBDD','#E9DFCD','#DDD0B8')}
class V:
    def __init__(s,area,e=0,legs=True,pad=0):
        s.e=e;s.b=boxes(e);pts=[pr(c) for b in s.b for c in[(b[i],b[j],b[k]) for i in(1,4) for j in(2,5) for k in(3,6)]]
        if legs: pts+=[pr((0,0,0)),pr((W,0,0))]
        x0,x1=min(p[0] for p in pts),max(p[0] for p in pts);y0,y1=min(p[1] for p in pts),max(p[1] for p in pts)
        ax,ay,aw,ah=area;s.k=min(aw/(x1-x0),ah/(y1-y0));s.ox=ax+(aw-s.k*(x1-x0))/2-s.k*x0;s.oy=ay+(ah-s.k*(y1-y0))/2-s.k*y0;s.legs=legs
    def p(s,c):
        a=pr(c);return (s.ox+s.k*a[0],s.oy+s.k*a[1])
    def disc(s,c,ax,r,fill,w=.18):
        q=[]
        for i in range(24):
            t=i*math.pi/12;u,v=r*math.cos(t),r*math.sin(t)
            q.append(s.p((c[0],c[1]+u,c[2]+v) if ax=='x' else (c[0]+u,c[1]+v,c[2]) if ax=='z' else (c[0]+u,c[1],c[2]+v)))
        return poly(q,fill,1,DK,w)
    def draw(s,hi=None,holes=True,lw=.28):
        o=''
        if s.legs:
            for x,y in((50,440),(550,440),(50,60),(550,60)):
                z1=LEG+(-170*s.e)
                a,b=s.p((x-18,y,z1)),s.p((x+18,y,z1));c,d=s.p((x+14,y,z1-LEG)),s.p((x-14,y,z1-LEG))
                o+=poly([a,b,c,d],'#4A5560',1,DK,.15)
        for k,x0,y0,z0,x1,y1,z1,of in s.b:
            m=P[k]['mat'];top,fr,rt=COL[m];op=1
            if m=='МДФ':op=.12
            if hi is not None:
                if k==hi:top=fr=rt=BL;op=.75
                else:
                    top,fr,rt=('#fff',)*3;op=.1 if m=='МДФ' else 1
            c=lambda *q:[s.p(a) for a in q]
            o+=poly(c((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)),top,op,DK,lw)
            o+=poly(c((x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)),rt,op,DK,lw)
            o+=poly(c((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)),fr,op,DK,lw)
            if not holes: continue
            if m=='ЛДСП':  # кромка спереди
                e=(c((x0,y0,z0),(x0,y0,z1)) if k in'AB' else c((x0,y0,z1),(x1,y0,z1)));o+=ln(e[0],e[1],BL,.7)
            for hx,hy,d,dp,kd,u in P[k]['h']:
                if k in'AB' and kd=='face':
                    if k=='B' and dp:continue   # с этой стороны не видно
                    o+=s.disc((x1,y0+hy,z0+hx),'x',max(d/2,5),DK if d==7 else BL)
                if k=='C':o+=s.disc((x0+hx,y0+hy,z1),'z',5,DK) if s.e else ''
                if k in'DE' and kd=='end1':o+=s.disc((x1,y0+hy,z0+8),'x',4,DK) if s.e else ''
                if k in'FG' and d==35:
                    o+=s.disc((x0+hy if k=='F' else x1-hy,y1,z0+hx),'y',17.5,'#fff',.2)
        return o
    def dim(s,a,b,off,t,row=0):
        A,B=s.p(a),s.p(b);a2=tuple(i+j for i,j in zip(a,off));b2=tuple(i+j for i,j in zip(b,off));C,E=s.p(a2),s.p(b2)
        o=ln(A,C,BL,.12)+ln(B,E,BL,.12)+ln(C,E,BL,.2)
        for q in(C,E):o+=ln((q[0]-.9,q[1]+.9),(q[0]+.9,q[1]-.9),BL,.35)
        return o+tx((C[0]+E[0])/2,(C[1]+E[1])/2+1.2,t,3.6,'middle',bg=True,w=600)
def call(p,q,t,anc='start'):
    return ln(p,q,DK,.15)+f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r=".6" fill="{DK}"/>'+tx(q[0]+(1 if anc=="start" else -1),q[1]+1.1,t,3.2,anc)
def bub(p,q,t):
    return ln(p,q,DK,.15)+f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r=".5" fill="{DK}"/><circle cx="{f(q[0])}" cy="{f(q[1])}" r="3" fill="#fff" stroke="{BL}" stroke-width=".35"/>'+tx(q[0],q[1]+1.25,t,3.6,'middle',w=700)
def table(x,y,ws,head,rows,sz=3.2,rh=5.6):
    o=f'<rect x="{x}" y="{y}" width="{sum(ws)}" height="{rh}" fill="{BL}"/>'
    def row(r,yy,c,w):
        o='';xx=x
        for a,wd in zip(r,ws):o+=tx(xx+1.2,yy+rh*.68,a,sz,c=c,w=w);xx+=wd
        return o
    o+=row(head,y,'#fff',600)
    for i,r in enumerate(rows):
        yy=y+rh*(i+1);o+=row(r,yy,DK,400)+ln((x,yy+rh),(x+sum(ws),yy+rh),'#C9D3DB',.15)
    return o
pages=[]
def page(t,sub,body):
    n=len(pages)+1
    pages.append(f'<svg viewBox="0 0 297 210"><rect width="297" height="210" fill="#fff"/>'+tx(12,17,t,8,ff='WW',w=500)+tx(12,23.5,sub,3.4,c='#5A6875')
     +tx(285,17,'white wood',7,'end',BL,500,'WW')+ln((12,27),(285,27),BL,.4)+body+tx(12,204,'пример, не для распила: размеры и петли условные',3.2,c=RD)+tx(285,204,f'лист {n}',3.2,'end','#5A6875')+'</svg>')
# лист 1
v=V((42,38,120,140));b=v.draw()
b+=v.dim((0,-18,0),(W,-18,0),(0,-90,0),W)+v.dim((W,0,0),(W,D,0),(90,0,0),D)
b+=v.dim((0,-18,0),(0,-18,LEG),(-90,0,0),LEG)+v.dim((0,-18,LEG),(0,-18,LEG+H),(-90,0,0),H)+v.dim((0,-18,0),(0,-18,LEG+H),(-190,0,0),LEG+H)
X=196
b+=call(v.p((W,300,600)),(X-6,62),'корпус ЛДСП 16')+call(v.p((60,-18,LEG+660)),(52,40),'фасады МДФ 16','end')+call(v.p((400,D,LEG+H-90)),(X-6,48),'задняя стенка ХДФ 3')
b+=tx(X,82,'что внутри',5.5,ff='WW',w=500)
for i,l in enumerate([f'корпус {W} × {D} × {H}, ножки {LEG}',f'глубина с фасадом {D}+2+16 = {D+18}',f'полка одна, проёмы {SH-T} и {H-2*T-SH}',f'2 фасада {DH} × {DW}, зазор 3',f'петли 4 шт, по 2 на фасад',f'крепёж: конфирмат 7×50, {NC} шт',f'кромка спереди (голубая линия)']):
    b+=tx(X,90+i*6.2,'— '+l,3.4)
b+=tx(X,143,'проверка',5.5,ff='WW',w=500)
short=[f'{T} + {IN} + {T} = {W} ✓',f'{T} + {SB} = {H} ✓',f'отверстия совпали: {m} из {len(thr)} ✓']
for i,l in enumerate(short):b+=tx(X,150.5+i*6,l,3.4)
page('шкаф с двумя фасадами','лист 1: общий вид. фасады прозрачные, чтобы видеть полку и петли',b)
# лист 2 разнос
v=V((24,34,130,164),1);b=v.draw()
seen=set();tg={'H':(1,1,1),'C':(.5,0,.5),'A':(.5,0,1),'D':(.5,0,.5),'E':(.7,0,.5),'B':(1,.6,1),'F':(0,0,.5),'G':(.3,0,1)}
of={'H':(4,-8),'C':(6,14),'A':(-9,-6),'D':(4,10),'E':(4,-20),'B':(5,-9),'F':(-7,-6),'G':(-2,-9)}
for k,x0,y0,z0,x1,y1,z1,o in v.b:
    if k=='E' and y0>100 or k in seen:continue
    seen.add(k);a=tg[k];p=v.p((x0+a[0]*(x1-x0),y0+a[1]*(y1-y0),z0+a[2]*(z1-z0)));b+=bub(p,(p[0]+of[k][0],p[1]+of[k][1]),k)
kr={'A':'перед','B':'перед','C':'перед','D':'перед','E':'перед','F':'нет','G':'нет','H':'нет'}
X=170
b+=tx(X,38,'детали',5.5,ff='WW',w=500)+table(X,41,[8,29,14,28,10,15,11],['','деталь','мат.','размер','шт','кромка','№'],[[k,p['n'],p['mat'],f"{p['L']} × {p['B']}",p['q'],kr[k],p['no']] for k,p in P.items()],3.1)
b+=tx(X,101,'фурнитура',5.5,ff='WW',w=500)+table(X,104,[70,45],['название','шт'],[['конфирмат 7×50',NC],['петля накладная с планкой',4],[f'ножка {LEG} мм',4],['шуруп 16 мм: петли и планки',16]],3.2)
b+=tx(X,143,'порядок сборки',5.5,ff='WW',w=500)
for i,l in enumerate(['прикрутить планки петель к бокам A и B','поставить бока на дно C, стянуть конфирматами','вставить полку D и две царги E','проверить диагонали, прибить стенку H','прикрутить ножки, поставить корпус','навесить фасады F и G, отрегулировать']):
    b+=tx(X,150.5+i*6.2,f'{i+1}. {l}',3.4)
page('сборка по деталям','лист 2: каждая деталь с буквой, чёрные точки — конфирмат, голубые — планки петель',b)
# листы деталей
def part(k,box,showt=True):
    p=P[k];ax,ay,aw,ah=box;s=min(aw/p['L'],ah/p['B']);L,B=p['L']*s,p['B']*s;x0=ax+(aw-L)/2;y0=ay+(ah-B)/2
    def q(x,y):
        a,c=xy(p,x,y);return (x0+a*s,y0+B-c*s)
    o=f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(L)}" height="{f(B)}" fill="#F8FAFC" stroke="{DK}" stroke-width=".35"/>'
    if p['mat']=='ЛДСП':o+=ln(q(0,0),q(p['L'],0),BL,1)
    ty=[];ids=OrderedDict()
    for h in p['h']:ids.setdefault((h[2],h[3],h[4]!='face',h[5]),[]).append(h)
    for i,(key,hs) in enumerate(ids.items(),1):
        for x,y,d,dp,kd,u in hs:
            c=q(x,y)
            if kd=='face':
                r=max(d*s/2,.9);o+=f'<circle cx="{f(c[0])}" cy="{f(c[1])}" r="{f(r)}" fill="{"#fff" if dp else DK}" stroke="{DK}" stroke-width=".3"/>'
                if d==35:o+=ln((c[0]-r-1,c[1]),(c[0]+r+1,c[1]),RD,.15)+ln((c[0],c[1]-r-1),(c[0],c[1]+r+1),RD,.15)
            else:
                e=q(dp if kd=='end0' else p['L']-dp,y);o+=ln((c[0],c[1]-.45),(e[0],e[1]-.45),RD,.3)+ln((c[0],c[1]+.45),(e[0],e[1]+.45),RD,.3)+ln((e[0],e[1]-.45),(e[0],e[1]+.45),RD,.3)
    # размеры по длине: координаты от левого края
    def chain(vals,horiz,base,total):
        if not set(vals)-{0,total}:return ''
        o='';vs=[0]+sorted(set(vals)-{0,total})+[total]
        pos=lambda a:x0+a*s if horiz else y0+B-a*s
        for a in vs:
            c=pos(a);o+=ln((c,y0+B),(c,base),BL,.1) if horiz else ln((x0,c),(base,c),BL,.1)
            o+=ln((c-.8,base+.8),(c+.8,base-.8),BL,.3) if horiz else ln((base-.8,c+.8),(base+.8,c-.8),BL,.3)
        o+=ln((pos(0),base),(pos(total),base),BL,.18) if horiz else ln((base,pos(0)),(base,pos(total)),BL,.18)
        last=[-99,-99,-99]
        for a,c in zip(vs,vs[1:]):
            t=num(c-a);mid=(pos(a)+pos(c))/2;hw=len(t)*3.2*.31+.3
            r=next(i for i in range(3) if mid-hw>last[i]) if horiz else next(i for i in range(3) if abs(mid-last[i])>3.6)
            last[r]=mid+hw if horiz else mid
            o+=tx(mid,base+4+r*3.7,t,3.2,'middle') if horiz else tx(base-1.4-r*7.5,mid+1.1,t,3.2,'end')
        return o
    face=[h for h in p['h']]
    o+=chain([h[0] for h in face],True,y0+B+5,p['L'])
    o+=chain([xy(p,0,h[1])[1] for h in face],False,x0-5,p['B'])
    c=y0-7;o+=ln((x0,c),(x0+L,c),BL,.2)+''.join(ln((a,y0),(a,c-1),BL,.1)+ln((a-.8,c+.8),(a+.8,c-.8),BL,.35) for a in(x0,x0+L))+tx(x0+L/2,c+1.2,p['L'],3.8,'middle',bg=True,w=700)
    c=x0+L+7;o+=ln((c,y0),(c,y0+B),BL,.2)+''.join(ln((x0+L,a),(c+1,a),BL,.1)+ln((c-.8,a+.8),(c+.8,a-.8),BL,.35) for a in(y0,y0+B))+tx(c,y0+B/2+1.3,p['B'],3.8,'middle',bg=True,w=700)
    if p['mat']=='ЛДСП':
        pt=q(p['L']/2,0);o+=tx(pt[0],pt[1]+(4.2 if p['flip'] else -1.8),'перед, кромка',3.2,'middle',BL,600)
    if B>30:o+=tx(x0+L/2,y0+B/2,f'{k}',9,'middle','#C3CED7',700)
    rows=[[('торец ' if e else '')+f'Ø{num(d)}','сквозь' if not dp else f'{dp}',len(hs),u] for (d,dp,e,u),hs in ids.items()]
    return o,rows
def sheet(k,extra=''):
    p=P[k];o,rows=part(k,(34,44,150,126))
    X=208
    th=V((X+6,34,56,56));o+=th.draw(hi=k,holes=False,lw=.15)
    o+=tx(X,99,'отверстия',5.5,ff='WW',w=500)+table(X,102,[18,14,8,37],['диаметр','глуб.','шт','для чего'],rows,3.1)
    y=102+5.6*(len(rows)+1)+8
    for i,l in enumerate([f"материал: {p['mat']} {p['t']}",f"левый край на чертеже — {p['ends'][0]}",'чёрная точка — насквозь','кружок — не насквозь']+(['красная линия — сверлить в торец,','по центру толщины, 8 мм'] if any(h[4]!='face' for h in p['h']) else [])+([extra] if extra else [])):o+=tx(X,y+i*5.4,l,3.2)
    page(f"{p['n']} — деталь {k.lower()}",f"{p['L']} × {p['B']} × {p['t']}, {p['q']} шт, № {p['no']}. {p['view']}",o)
for k in'ABC':sheet(k)
# полка + царга
o1,r1=part('D',(34,42,150,88));o2,r2=part('E',(34,164,150,18));X=208
th=V((X+6,34,56,56));o=o1+o2+th.draw(hi='D',holes=False,lw=.15)
o+=tx(12,149,'царга — деталь e, 2 шт',5.5,ff='WW',w=500)
o+=tx(X,99,'отверстия',5.5,ff='WW',w=500)+table(X,102,[10,19,12,8,28],['','диаметр','глуб.','шт','для чего'],[['D']+[*r1[0][:3],'конфирмат'],['E']+[*r2[0][:3],'конфирмат']],3.1)
for i,l in enumerate(['материал: ЛДСП 16','красная линия — сверлить в торец,','по центру толщины, 8 мм','у царги E — 4 шт на одну деталь']):o+=tx(X,128+i*5.4,l,3.2)
page('полка — деталь d и царга — деталь e',f"полка {IN} × {D}, 1 шт, № Л3; царга {IN} × 70, 2 шт, № Л4. вид сверху",o)
for k in'FG':sheet(k)
css='''@font-face{font-family:WW;src:url(WWLine-Regular.ttf);font-weight:400}@font-face{font-family:WW;src:url(WWLine-Medium.ttf);font-weight:500}
@page{size:297mm 210mm;margin:0}body{margin:0}svg{display:block;width:297mm;height:210mm;page-break-after:always}svg:last-child{page-break-after:auto}'''
open(HERE+'p.html','w').write(f'<meta charset=utf8><style>{css}</style>'+''.join(pages))
for n,c in ck:print('OK',n)
print('кромка',edge/1000,'конф',NC)
