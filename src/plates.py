import math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
from letter import texture, WORK


def dishes():
    w,h = 2880,1620
    master=Image.new('RGBA',(w,h*2))
    for ruin in (0,1):
        r=random.Random(1756+ruin); U=r.uniform; R=r.randint
        im=Image.new('RGBA',(w,h)); g=ImageDraw.Draw(im)
        def pts(ps):return [(round(u*1.2), round(v*1.2)) for u,v in ps]
        def poly(p,c):g.polygon(pts(p),fill=c)
        def line(p,c,b=1):g.line(pts(p),fill=c,width=max(1,round(b*1.2)),joint='curve')
        def box(a,b,x,y,c):poly([(a,b),(a,y),(x,y),(x,b)],c)
        def dot(p,a,c):
            x,y=p;g.ellipse(pts([(x-a,y-a),(x+a,y+a)]),fill=c)
        black=(4,8,14); mid=(14,22,32);light=(38,52,69);spec=(91,120,144)
        def dish(cx,cy,q,theta):
            def P(x,y):return cx+q*(x*math.cos(theta)-y*math.sin(theta)),cy-q*(y*math.cos(theta)+x*math.sin(theta))
            def L(p,c=mid,b=2):line([P(x,y) for x,y in p],c,b*q)
            def A(p,c):poly([P(x,y) for x,y in p],c)
            def B(x,y,a,b,c):box(cx+q*x,cy+q*y,cx+q*a,cy+q*b,c)
            B(-126,241,126,320,black);B(-108,228,108,250,light)
            for j in range(-100,109,14): B(j,247,j+4,309,mid)
            for side in (-1,1):
                poly([(cx+q*side*a,cy+q*b) for a,b in [(25,-30),(65,-30),(108,235),(20,235)]],mid if side<0 else black)
                for i in range(8):
                    y1=cy+(10+i*28)*q; x1=cx+q*side*(61+i*5)
                    line([(cx,y1),(x1,y1+25*q),(x1,y1),(cx,y1+25*q)],light,2*q)
                line([(cx+q*side*59,cy-20*q),(cx+q*side*103,cy+225*q)],light if side<0 else mid,5*q)
            B(-133,211,133,223,black);B(-132,192,132,195,mid)
            for a in range(-131,132,14):B(a,193,a+2,211,mid)
            B(-20,-10,36,228,black);B(43,0,48,211,light)
            for j in range(8,208,7):B(40,j,56,j+1,light)
            L([(-58,68),(-29,-22),(29,-22),(58,68)],black,25)
            dot((cx,cy),49*q,black);dot((cx,cy),33*q,mid);dot((cx,cy),17*q,black)
            def curve(a,off=0):return (a,92+171*(a/506)**2+off*math.sqrt(max(0,1-(a/506)**2)))
            for side in (-1,1):
                for band in range(3):
                    xx=range(0,520,23)
                    truss=[curve(side*x,-45-32*band) for x in xx]
                    for i in range(1,len(truss)):
                        x,y=truss[i];x0,y0=truss[i-1]
                        if ruin and r.random()<.23:continue
                        L([(x0,y0),(x,y),(x0,y0+42),(x,y+44),(x,y)],light if band==1 else black,2)
                L([(0,0),(side*455,206)],black,7)
                L([(0,13),(side*300,119)],mid,4)
            for a in range(-505,496,10):
                if ruin and (a<-320 or U(0,1)<.08):continue
                shade=R(15,28)+int(15*(505-a)/1010)
                A([curve(a,-55),curve(a+11,-55),curve(a+11,4),curve(a,4)],(shade-9,shade,shade+11))
                if a%30==-5 or a%30==25:L([curve(a,-60),curve(a,7)],black,2)
            for i in range(80):
                a=math.pi*2*i/80;b=a+math.pi*.025
                def rim(a,rad):return (506*math.cos(a)*rad,263+91*math.sin(a)*rad)
                tone=R(1,6)+int(9*(1-math.cos(a)))
                if not ruin or (math.cos(a)>-.64 and r.random()>.035):
                    A([rim(a,1),rim(b,1),(0,219)],(tone+5,tone+12,tone+21))
                    L([rim(a,1),rim(b,1)],spec if i<40 else light,2.8)
                    L([rim(a,1),(0,219)],mid,1)
                elif r.random()<.66:
                    x,y=rim(a,1);L([(x,y),(x-24,y-60),(x-21,y-R(80,285))],mid,2)
            for s in [-1,1]:
                arm=556 if not ruin else 330
                if ruin and s<0:continue
                for d in [-1,1]:
                    L([(s*(333+d*21),231),(s*(10+d*5),arm)],black,5)
                    L([(s*(352+d*12),324),(s*(10+d*5),arm)],light,2)
                for f in np.arange(0,1,.045):
                    x=s*(335*(1-f)+11*f); y=231+(arm-231)*f
                    L([(x+16*(1-f),y),(x-16*(1-f),y),(x-15*s,y+9)],mid,2)
                L([(s*477,264),(s*8,arm)],light,1)
            if not ruin:
                A([(-23,539),(23,539),(21,583),(-20,583)],black)
                L([(-12,583),(21,583)],spec,2);L([(0,578),(0,603)],black,3)
                dot(P(0,603),3*q,(237,55,22))
        if not ruin:dish(570,922,.38,.69)
        dish(1535,785,1,.44 if not ruin else 1.04)
        for a,b in [(65,961),(926,938),(2113,901)]:
            line([(a,b-145),(a,b+80)],black,5);line([(a-18,b-113),(a+16,b-113)],black,5)
            for offset in range(0,14,10):
                end=a+860
                wire=[(j,b-115+54*math.sin(math.pi*(j-a)/860)+offset-.03*(j-a)) for j in range(a,end,6)]
                if ruin:wire=[(x,y+.0018*(x-a)**2) for x,y in wire[:54]]
                line(wire,mid,1)
        box(347,913,900,1052,black);box(541,862,887,932,mid);box(558,870,889,929,black)
        box(548,854,895,865,(22,31,42));box(539,860,902,866,black)
        for x in range(556,891,25):
            if not ruin:box(x,878,x+19,912,(R(205,250),R(123,174),R(49,84)))
            else:box(x,878,x+19,912,(13,23,31))
            box(x,900,x+20,901,mid)
        for x in range(367,886,12):line([(x,932),(x,1039)],(10,16,22),2)
        if not ruin:
            dot((744,884),5,black);poly([(739,889),(748,889),(753,906),(749,918),(737,918),(733,902)],black)
            box(677,903,715,913,black);box(679,903,685,906,(142,214,255))
        for i in range(52):
            x=R(85,2260);y=R(982,1053);box(x,y,x+R(9,165),1094,black)
        for z in range(4):
            floor=[]; walk=0
            for i in range(0,2410,3):
                walk=walk*.965+U(-2.3,2.3)
                y=1018+47*z+walk+28*math.sin(i*.006+1.5*z)+18*math.cos(i*.011+z)
                if ruin:y-=108*(1+math.cos((i-673)*.004))*.5+21
                floor.append((i,y))
            poly(floor+[(2400,1350),(0,1350)],[(12,19,28),(9,15,23),(7,10,16),black][z] if not ruin else [(72,93,111),(53,70,89),(36,54,73),(17,30,46)][z])
            for x,y in floor:
                if not ruin and r.random()<.4:line([(x,y),(x+U(-4,5),y-R(1,19))],black,1)
                if ruin:line([(x,y),(x+R(5,130),y+U(-2,3))],(63-12*z,79-12*z,98-12*z),1)
        master.paste(im,(0,ruin*h))
    texture('dish',master)


def skyline():
    w,h=3400,1200
    city=Image.new('RGBA',(w,3*h));r=random.Random(614);U=r.uniform;R=r.randint
    for depth in range(3):
        plate=Image.new('RGBA',(w,h)); g=ImageDraw.Draw(plate)
        def rect(x,y,w,h,c):g.rectangle((round(x),round(y),round(x+w),round(y+h)),fill=c)
        def ln(x,y,X,Y,c,b=1):g.line((x,y,X,Y),fill=c,width=b)
        x=-90
        while x<w:
            W=R(38,117)+15*depth; boost=math.exp(-((x-2170)/480)**2)
            H=R(130,480)+R(0,300)*boost
            if depth==0:H+=R(80,250)
            if depth==2:H*=.65
            if 1950<x<2050 and depth==1:H=999;W=115
            if 1060<x<1220 and depth==1:H=794;W=93
            y=round(h-H);a=x+int(W*U(.52,.83)); tone=R(5,17);dark=(int(tone*.43),int(tone*.84),int(tone*1.36))
            rect(x,y,W,h-y,dark);rect(a,y,x+W-a,h-y,tuple(v+R(2,8) for v in dark))
            for i in range(R(1,5)):
                z=R(x,x+W-15);b=R(5,34);rect(z,y-b,R(4,min(36,W-1)),b,dark)
                if r.random()<.2:
                    top=y-b-R(18,94);ln(z+3,top,z+3,y,dark,2);rect(z+2,top,2,2,(208,33,13))
            dx=R(4,8) if depth<2 else R(7,10);dy=R(7,13);slit=r.choice([.34,.58,.8]);ww=R(1,3);brightness=U(.33,1.1); base=r.choice([(255,176,91),(255,209,141),(142,199,241),(152,204,205),(232,223,182)])
            if r.random()<.15:ln(x+1,y,x+1,h,tuple(int(v*.43) for v in base),2)
            for yy in range(y+6,h,dy):
                fill=U(.15,.91);fy=brightness*U(.28,1); shade=r.choice([base,base,(252,170,92),(102,170,221)])
                if r.random()<.08:ln(x,yy,x+W,yy,dark,4);continue
                for xx in range(x+4,x+W-3,dx):
                    if abs(xx-a)<2:continue
                    if r.random()>fill:continue
                    v=fy*U(.3,1.42)*(.75 if xx>a else 1); col=tuple(min(255,int(z*v)) for z in shade)
                    rect(xx,yy,int(dx*slit)-1,ww,col)
            x+=W+R(-11,24)
        city.paste(plate,(0,h*depth))
    texture('city',city)


def barley():
    w,h=3200,1320; dst=Image.new('RGBA',(w,3*h));r=random.Random(270);U=r.uniform;R=r.randint
    for l in range(3):
        plate=Image.new('RGBA',(w,h));g=ImageDraw.Draw(plate)
        for n in range((1730,440,85)[l]):
            x=U(0,w); y=U(760,1090)-l*95
            if l==2 and n%3==0:y-=U(80,210)
            k=U(.65,1.12)*[.42,.84,1.52][l];a=U(-.28,.47);b=R(12,40);col=(b+15,b,int(b*.56));bright=(b*3+40,b*2,b)
            def P(X,Y):return (x+k*(X*math.cos(a)+Y*math.sin(a)),y+k*(X*math.sin(a)-Y*math.cos(a)))
            def L(p,c,z):g.line([P(*v) for v in p],fill=c,width=max(1,round(z*k)))
            L([(0,135),(0,0),(34,-340),(5,-740),(10,-1300)],col,3)
            for side in [-1,1]:
                t=-U(33,205);g.polygon([P(9,t),P(12+side*33,t+75),P(9+side*100,t+147),P(12+side*32,t+47)],fill=col)
                for i in range(14):
                    Y=i*8+side*2; X=side*U(9,16)*(1-max(0,i-10)*.14)
                    g.polygon([P(0,Y),P(X,Y+11),P(X*1.15,Y+27),P(0,Y+15)],fill=col)
                    L([(X,Y+12),(X*1.55,Y+36),(X*U(2.1,3),Y+U(62,117))],bright if r.random()<.27 else col,1)
                    if r.random()<.47:L([(0,Y),(X,Y+13),(X*1.1,Y+25)],bright,1.2)
        if l==0:plate=plate.filter(ImageFilter.GaussianBlur(1.5))
        dst.paste(plate,(0,h*l))
    texture('grain',dst)


def fb(shape,base,rng):
    h,w=shape;layer=np.zeros(shape,'f');amp=1
    while base>=1:
        field=rng.standard_normal((max(2,round(h/base)),max(2,round(w/base))),dtype='f')
        layer+=np.asarray(Image.fromarray(field).resize((w,h),Image.Resampling.BICUBIC))*amp
        base/=2; amp*=.67
    return layer


def relics():
    from scipy.ndimage import map_coordinates
    rng=np.random.default_rng(685);r=random.Random(12);R=r.randint
    w,h=2816,1584;shape=(h,w); y,x=np.indices(shape,dtype='f'); rough=fb(shape,134,rng)
    def warp(m,z):return map_coordinates(m,[y+z*fb(shape,17,rng),x+z*fb(shape,23,rng)],order=1)
    im=Image.new('L',(w,h)); g=ImageDraw.Draw(im)
    def hand(X,Y,K,A):
        def p(x,y):return (X+K*(x*math.cos(A)-y*math.sin(A)),Y+K*(y*math.cos(A)+x*math.sin(A)))
        path=[(-112,385),(-92,234),(-128,168),(-174,85),(-238,7),(-302,-38),(-306,-60),(-291,-74),(-265,-72),(-200,-43),(-151,-2),(-132,-9),(-126,-42),(-164,-238),(-162,-267),(-151,-280),(-133,-278),(-121,-261),(-70,-82),(-61,-75),(-49,-81),(-52,-304),(-45,-333),(-31,-342),(-16,-337),(-8,-315),(1,-104),(13,-86),(24,-93),(59,-286),(70,-302),(84,-304),(96,-294),(98,-270),(70,-73),(76,-54),(88,-57),(141,-199),(155,-212),(168,-208),(174,-191),(127,-30),(120,3),(123,65),(113,132),(75,227),(89,384)]
        g.polygon([p(a,b) for a,b in path],fill=255)
    hand(1550,756,1.33,.16);hand(540,360,.74,-.56);hand(2400,1010,.61,.48)
    m=warp(np.asarray(im,dtype='f')/255,1.75);fog=gaussian_filter(m,57);splash=gaussian_filter(m,11)
    paint=np.clip((fog*3+splash*.3+.13*rough)*np.maximum(0,1.14-m*1.12),0,1)
    paint*=np.clip(1-(y-1080)/205,0,1);paint=gaussian_filter(paint,.96)
    mottle=fb(shape,65,rng); ridge=abs(fb(shape,525,rng));cracks=np.exp(-ridge*27)
    rock=rough*.5+mottle*.36+.55*np.abs(rough)-cracks*1.1
    def channels(relief,albedo):
        dy,dx=np.gradient(gaussian_filter(relief,1.24)); v=128+relief*30+rng.normal(0,4,shape)
        return np.clip(np.stack([v,128+dx*460,128+dy*460,albedo*255],axis=2),0,255).astype('uint8')
    a=channels(rock,paint)
    clay=Image.new('L',(w,h));g=ImageDraw.Draw(clay)
    def wedge(px,py,alpha,k):
        def P(u,v):return px+k*(u*math.cos(alpha)-v*math.sin(alpha)),py+k*(u*math.sin(alpha)+v*math.cos(alpha))
        g.polygon([P(-8,-15),P(77,0),P(-8,16)],fill=80)
        for j in range(20):
            g.polygon([P(-7+j*.65,(-14+j*.7)),P(75-j*3.5,0),P(-7+j*.65,14-j*.7)],fill=80+9*j)
    glyphs=[[(0,15,0),(37,0,90),(77,0,90)],[(0,3,0),(0,38,0),(0,73,0)],[(0,0,35),(0,95,-35),(88,0,90)],[(0,0,90),(26,20,0),(26,56,0)],[(0,0,45),(72,0,135),(38,42,90)],[(0,16,0),(90,0,90),(55,34,135)],[(0,0,90),(41,0,90),(80,24,90),(63,79,180)]]
    for k in range(12):
        py=6+152*k;g.line((-10,py,w+10,py+2),fill=106,width=5)
        for j in range(20):
            x0=j*151+28+R(-9,9);y0=py+R(17,30)
            for xx,yy,deg in r.choice(glyphs):wedge(x0+xx,y0+yy,math.radians(deg+R(-6,6)),r.uniform(.85,1.2))
    c=gaussian_filter(warp(np.asarray(clay,dtype='f')/255,.96),1.4)
    b=channels(rock*.4-c*3.35,c)
    texture('clay',np.concatenate([a,b]))


if __name__=='__main__':
    for name,func in [('dish',dishes),('city',skyline),('grain',barley),('clay',relics)]:
        if len(sys.argv)==1 or name in sys.argv:func()
