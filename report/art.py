from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as hx
from reportlab.pdfbase.pdfmetrics import stringWidth
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
bg='#ffffff'
green=wire=red='#000000'
W,H=1980,1446
c=Canvas('pipe2.pdf',pagesize=(W,H+12));c.translate(0,-10)
c.setTitle('Two-stage carry-select datapath')
def rect(x,y,w,h,col=green,fill=None,lw=2.7):
    c.setLineWidth(lw);c.setStrokeColor(hx(col))
    if fill:c.setFillColor(hx(fill))
    c.rect(x,H-y-h,w,h,stroke=1,fill=int(bool(fill)))
def line(*p,col=wire,lw=1.9):
    c.setLineWidth(lw);c.setStrokeColor(hx(col));t=c.beginPath();t.moveTo(p[0],H-p[1])
    for x,y in zip(p[2::2],p[3::2]): t.lineTo(x,H-y)
    c.drawPath(t)
def dot(x,y):rect(x-2.9,y-2.9,5.8,5.8,red,red,0.1)
def lab(x,y,v,sz=21,col=green,bold=False,align=0):
    c.setFillColor(hx(col))
    f='Helvetica-Bold' if bold else 'Helvetica'
    if '_' in v and not v.startswith('mux'):
        s,b=v.split('_')
        parts=[(s,sz,0),(b,sz*.77,sz*.25)]
    else:parts=[(v,sz,0)]
    width=sum(stringWidth(s,f,size) for s,size,_ in parts)
    x-=width*(1+align)/2
    for s,size,drop in parts:
        c.setFont(f,size);c.drawString(x,H-y-sz*.32-drop,s);x+=stringWidth(s,f,size)
rect(0,-23,W,H+23,bg,bg,.1)
def bank(y,v):
    rect(94,y,1792,94)
    lab(990,y+46,v,30,bold=True)
    for j,l,r in [(32,'CLK','VCC'),(58,'RST','VSS')]:
        line(23,y+j,94,y+j);dot(94,y+j);lab(103,y+j,l,17,align=-1)
        line(1886,y+j,1957,y+j);dot(1886,y+j);lab(1877,y+j,r,17,align=1)
def bp(x,y,v,top=False):
    dot(x,y);lab(x,y+(17 if top else -18),v,21)
def fa(x,y,idx):
    rect(x,y,196,130);lab(x+98,y+64,'FA_'+idx,27,bold=True)
    for dx,v in [(35,'A'),(98,'B'),(161,'C_in')]:bp(x+dx,y,v,True)
    for dx,v in [(35,'S'),(161,'C_out')]:bp(x+dx,y+130,v)
def term(x,y,v,d):
    line(x,y,x,y+d);dot(x,y+d);lab(x,y+d+(-17 if d<0 else 19),v,22,wire)
bank(67,'R_in');bank(534,'R_mid');bank(1268,'R_out')
for i,v in enumerate(['C_in']+[f'{n}_{i}' for n in 'BA' for i in range(8)]):
    x=190+i*100
    term(x,67,v,-37);bp(x,67,v,True)
for i in range(9):
    x=175+i*203.75;v='S_'+str(i) if i<8 else 'C_out'
    bp(x,1362,v);term(x,1362,v,35)
def key(prefix,n,k):return prefix+'_'+str(n)+('' if not k else ','+k)
# The two stages have the same horizontal bit order. Each group contains two full adders.
uout=[]
for s,(bt,fy) in enumerate(((161,267),(628,739))):
    for j,x in enumerate([154,734,1314]):
        f=2*s+(4 if j else 0)
        k=['','0','1'][j]
        for i in range(2):
            xx=x+263*i;idx=str(f+i)+(','+k if k else '')
            fa(xx,fy,idx)
            for col,nm in enumerate('AB'):
                xxp=xx+35+col*63;label=nm+'_'+str(f+i)
                if j<2:
                    bp(xxp,bt,label);line(xxp,bt,xxp,fy)
        # Local carry wraps around to the second FA.
        y=fy+130
        line(x+161,y,x+161,y+47,x+230,y+47,x+230,fy-27,x+424,fy-27,x+424,fy)

        if j and not s:
            line(x+161,fy,x+161,fy-22);lab(x+161,fy-36,'1' if j==2 else '0',20,wire)
        else:
            bp(x+161,bt,'C_in' if f==0 else key('C',f,k))
            line(x+161,bt,x+161,fy)
        for l,dx in enumerate([35,298,424]):
            label=key('S',f+l,k) if l<2 else key('C',f+2,k)
            xp=x+dx
            if not s:
                line(xp,y,xp,534);bp(xp,534,label,True)
            elif j:
                uout.append((xp,label))
            elif l<2:
                line(xp,y,xp,1268);bp(xp,1268,label,True)
            else:
                line(xp,y,xp,1148,788,1148)
# Four wires per operand pair bypass the first pair of adders. Named buses keep each group clear.
for xp,label in [(650,'A_3:2'),(709,'B_3:2'),(1229,'A_7:6'),(1288,'B_7:6')]:
    bp(xp,161,label);bp(xp,534,label,True);line(xp,161,xp,534)
    line(xp-9,350,xp+9,332);lab(xp+7,316,'2',16,wire)

# Dots identify branches. White gaps separate crossing wires.
def across(x1,x2,y):
    pad=6 if x2>x1 else -6
    line(x1+pad,y,x2-pad,y,col=bg,lw=9)
    line(x1,y,x2,y)
def junction(x,y):
    c.setFillColor(hx(wire));c.circle(x,H-y,4.8,stroke=0,fill=1)
for y,fy in [(161,267),(628,739)]:
    for xp,dy in [(769,49),(832,36),(1032,23),(1095,10)]:
        line(xp+580,y+dy,xp+580,fy)
for xp,label in [(662,'S_0'),(720,'S_1')]:
    bp(xp,628,label);line(xp,628,xp,1141);line(xp,1155,xp,1268);bp(xp,1268,label,True)
rect(788,1092,707,106);lab(1140,1146,'mux4_sum',24,bold=True)
rect(1620,1092,204,106);lab(1722,1146,'mux2_tg',23,bold=True)
dot(788,1148);lab(797,1147,'Sel',18,align=-1)
line(1545,1065,1545,1148,1620,1148);dot(1620,1148);lab(1629,1147,'Sel',17,align=-1)
routes=[]
for j in [0,1]:
    for i in range(4):
        xp=846+j*339+i*78
        v=key('S',i+4,str(j))
        bp(xp,1092,v,True)
        if i<2:
            src=(1209+i*48) if j==0 else (1798+i*52)
            bp(src,628,v)
        else:src=dict((name,x) for x,name in uout)[v]
        routes.append((src,628 if i<2 else 869,[1014,992,968,946][i]-j*11,xp))
    x1=1677+j*91;v=key('C',8,str(j));bp(x1,1092,v,True)
    routes.append((1158+j*580,869,1038 if j==0 else 924,x1))
for x,y,m,t in routes:
    line(x,y,x,m)
    line(t,m,t,1092)
for x,y,m,t in routes:across(x,t,m)
across(578,1545,1065);junction(578,1065)
for y,fy in [(161,267),(628,739)]:
    for xp,dy in [(769,49),(832,36),(1032,23),(1095,10)]:
        across(xp,xp+580,y+dy);junction(xp,y+dy)
    for x in (154,734,1314):across(x+230,x+424,fy-27)
for i,xp in enumerate([884,1048,1212,1376,1722]):
    v='S_'+str(i+4) if i<4 else 'C_out';bp(xp,1198,v);line(xp,1198,xp,1268);bp(xp,1268,v,True)
# Measured post-layout stage 2 path. Only bit 6 of the sum selector is the endpoint.
hot='#b4101c'
for x in (154,417):rect(x,739,196,130,hot,lw=4)
for points in [(315,628,315,739),(315,869,315,916,384,916,384,712,578,712,578,739),(578,869,578,1148,788,1148),(1212,1198,1212,1268)]:
    line(*points,col=hot,lw=5)
lab(595,1002,'C_4',21,hot,True,-1)

c.showPage();c.save()
