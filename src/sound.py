import math, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
from letter import WORK, LENGTH, SEND, ARRIVE, BACK, TRIP

SR=48000
N=SR*LENGTH
rng=np.random.default_rng(20000)
score=np.zeros((N,2),dtype='f');room=score.copy();direct=score.copy()
pi2=math.tau

def timebase(d):return np.arange(round(SR*d))/SR

def ramp(x):
    u=np.clip(x,0,1);return u*u*(3-2*u)

def env(t,attack,release):return ramp(t/attack)*ramp((t[-1]-t)/release)

def noise(n,lo,hi):
    filt=signal.butter(3,[lo,hi],btype='bandpass',fs=SR,output='sos')
    out=signal.sosfilt(filt,rng.standard_normal(n));return out/np.std(out)

def lay(start,x,pan=0.,wet=.27,bus=score):
    a=round(start*SR);b=min(N,a+len(x));s=max(a,0);x=x[s-a:b-a]
    stereo=x[:,None]*np.array([math.sqrt(1-pan),math.sqrt(1+pan)])
    bus[s:b]+=stereo
    room[s:b]+=stereo*wet

def note(n):return 440*2**((n-69)/12.)

def bed(start,end,notes,vol=.038,attack=2.,release=2.6,air=1.):
    t=timebase(end-start);e=env(t,attack,release)
    for index,n in enumerate(notes):
        hz=note(n);base=vol*min(1.5,(100/hz)**.54)
        for side in [-1,1]:
            v=hz*(1+side*rng.uniform(.00042,.0021))
            phase=pi2*v*t+rng.uniform(0,pi2)+.38*np.sin(pi2*t*.187+index)+.024*np.sin(pi2*4.23*t+side)
            a=np.sin(phase)+air*(.31*np.sin(phase*2+.26)+.17*np.sin(phase*3)+.071*np.sin(phase*4+.4))
            a+=.055*noise(len(t),max(30,hz-.91),hz+20.)
            a*=e*(.86+.14*np.sin(t*(.63+index*.19)+side*1.36))
            lay(start,a*base*.64,side*(.21 if hz<100 else .64),.32)

def chime(start,midi,amp=.055,dur=6.,pan=0.,reverse=False,metal=.4):
    t=timebase(dur);f=note(midi);a=np.zeros_like(t)
    for j,(ratio,gain) in enumerate([(1,1.),(2.002,.3),(3.006,.159),(4.043,.118),(5.38,.13*metal),(6.85,.12*metal),(9.41,.09*metal)]):
        a+=gain*np.sin(pi2*f*ratio*t+.086*np.sin(7.2*t))*np.exp(-(3.+j*.91)*t/dur)
    a+=.32*np.sin(pi2*f*1.003*t)*np.exp(-3.2*t/dur)
    a+=.091*noise(len(t),600,6800)*np.exp(-t*88.)
    a*=env(t,.0046,.5)*amp
    lay(start,a[::-1] if reverse else a,pan,.66)

def impact(at,amp=.22,d=4.,hz=38.):
    t=timebase(d);v=pi2*(hz*t+6.7*(1-np.exp(-12*t))+8*(1-np.exp(-.68*t)))
    a=np.sin(v)+.39*np.sin(2*v)+.12*np.sin(3.01*v)+.51*noise(len(t),32,94)
    a*=np.exp(-t*4./d);a+=noise(len(t),190,1120)*np.exp(-8.7*t)*.196
    lay(at,np.tanh(a*1.27)*amp*env(t,.008,.51),0,.39)

def wind(start,end,lo,hi,vol,inTime=1.,outTime=1.,bus=score):
    t=timebase(end-start); e=env(t,inTime,outTime)
    for p in [-.82,.82]:
        a=noise(len(t),lo,hi)*vol*.66
        a*=e*(.76+.24*np.cos(2.27*t+p)+.066*np.sin(t*4.16-p))
        lay(start,a,p,.092,bus)

def rush(start,end,volume,pan=1):
    t=timebase(end-start); x=t/(end-start)
    for s in [-1,1]:
        rise=(x**(2.9+s*pan*.73))*ramp((1-x)*36)
        a=.92*noise(len(x),67,338)+.42*noise(len(x),420,1720)+.13*noise(len(x),3900,9700)
        a+=np.sin(pi2*(t*73.+48.*t*x))*.9
        lay(start,a*volume*rise,s*.76,.36)

def glass(start,end,vol):
    t=timebase(end-start);u=t/(end-start)
    for i in range(9):
        base=note([49,50,56,57,61,62,73,74,81][i]);v=rng.uniform(-2.3,2.3)
        ph=pi2*(base*t*(1+v*.009*u)+.008*np.sin(29.*t)+.17*np.cos(t*1.56+v))
        a=(np.sin(ph)+.31*np.sin(ph*2.001)+.15*np.sin(ph*3.002))*vol
        a*=env(t,(end-start)*.82,.38)*(.84+.16*np.sin(4.4*t+v))
        lay(start,a,math.sin(i*2.31)*.72,.37)

def tick(at,volume=.04,pan=.1,high=False):
    t=timebase(.29);f=1573. if high else 1087.
    a=noise(len(t),890,6610)*np.exp(-t*223)
    a+=(np.sin(pi2*f*t)+.56*np.sin(pi2*f*1.48*t))*np.exp(-t*76.)
    a+=.8*np.sin(pi2*286*t)*np.exp(-t*49.)
    lay(at,a*volume*env(t,.00071,.03),pan,.46)

def ping(at,fall=False,vol=.053):
    for i,hz in enumerate([587.33,879.98] if not fall else [879.98,587.33]):
        t=timebase(.273-i*.042)
        a=np.sin(pi2*hz*t+.51*np.sin(pi2*7.8*t))+.21*np.sin(pi2*(hz*2.004)*t)
        lay(at+.354*i,vol*env(t,.011,.102)*a,-.16+i*.32,.47,direct)

def speech(at,clip,speed,answer=False):
    raw=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(WORK/(clip+'.aiff')),'-ac','1','-ar',str(SR),'-f','f32le','pipe:1']),dtype='f')
    voice=signal.resample(raw,round(len(raw)/speed));t=np.arange(len(voice))/SR
    voice=signal.sosfilt(signal.butter(3,[164 if answer else 221,4340 if answer else 3670],btype='bandpass',fs=SR,output='sos'),voice)
    voice=np.tanh(voice*3.5)*env(t,.006,.035)
    voice*=.101/(np.sqrt(np.mean(voice**2))+1e-9)
    if answer:
        voice*=.89+.11*np.sin(t*51.)
        lower=signal.resample(voice,round(len(voice)*1.015))
        lay(at+.044,lower*.29,-.37,.61,direct);lay(at+.087,voice*.22,.47,.74,direct)
    lay(at,voice,0,.32 if answer else .19,direct)
    for delay,amp in [(.203,.112),(.466,.064),(.911,.039)]:lay(at+delay,voice*amp,math.sin(19*delay)*.73,.32,direct)

def tuning(a,b):
    t=timebase(b-a);e=env(t,.013,.029)
    x=noise(len(t),1100,6440)*.012+noise(len(t),142,370)*.016
    x*=.41+np.sin(t*13.)**10
    for v in [0.,.03,b-a-.021]:
        x+=noise(len(t),710,7710)*.056*np.exp(-abs(t-v)*128)
    lay(a,x*e,0,.06,direct)

wind(0.,7.45,55,320,.019,.91,1.)
wind(.25,5.6,820,1890,.005,1.22,1.6)
bed(.1,7.55,[26,38,45,57],.019,2.2,2.4)
chime(.92,74,.025,4.1,-.33,False,1.5)
for i in range(4):tick(1.12+i,.021-.003*i,.19,i%2)
ping(4.51);tuning(5.17,7.33);speech(5.38,'call1',.938);speech(6.007,'call2',.943)
rush(6.94,7.5,.028);impact(7.5,.242,6.7,35.9);wind(7.45,17.2,27,96,.069,.13,3.)
bed(7.48,17.1,[26,38,45,53,57],.032,.57,4.)
wind(7.5,16.88,810,3360,.012,.34,4.)
chime(8.68,62,.061,8.,.28);chime(12.5,57,.05,4.7,-.35)
bed(13.5,23.,[31,38,50,58],.026,3.2,4.)
chime(16.17,81,.031,2.42,.25,True);chime(18.43,81,.039,7.3,.25)
for j in range(11):chime(rng.uniform(17.7,21.95),rng.choice([74,77,81,84,88]),rng.uniform(.003,.016),2.7,rng.uniform(-.9,.9))
rush(19.,21.959,.051);impact(21.96,.169,5.4,36.7)
bed(20.1,30.98,[26,33,41,50,57,64,69],.033,2.43,3.3)
wind(21.9,30.,320,1320,.016,1.8,3.)
for pos,m,v in [(22.,62,.06),(23.5,69,.044),(25.7,72,.045),(28.55,65,.035),(31.04,57,.06),(33.24,64,.05),(35.04,62,.043)]:chime(pos,m,v,6.2,math.cos(pos)*.38)
rush(27.4,29.,.046,-1);impact(29.,.196,4.36,41.)
bed(28.44,37.37,[29,36,48,57,65],.031,1.7,2.3)
wind(29.,34.,45,290,.035,.39,1.77);wind(32.,37.4,790,2840,.011,2.6,.6)
print('cosmos',flush=True)
wind(36.81,44.5,61,269,.021,.81,2.)
wind(36.99,43.9,1010,5970,.008,.14,1.)
for j in range(171):
    t=timebase(.082);crack=noise(len(t),410,7100)*np.exp(-t*rng.uniform(89,523))
    lay(rng.uniform(37.1,43.6),crack*rng.uniform(0,.042),rng.uniform(-.78,.78),.063)
for t in [37.36,38.79,40.16,41.43,42.57,43.53]:
    impact(t,.091,.545,50);impact(t+.193,.052,.423,63.)
bed(37.,46.5,[38,45,50],.019,1.91,3.7)
wind(43.,49.73,1900,6100,.011,1.,1.2);wind(43.1,49.2,90,640,.016,.71,1.08)
for i in range(19):
    t=timebase(.321);phase=pi2*(rng.uniform(1330,2470)*t+247*t*np.sin(6*t+2.5))
    lay(rng.uniform(43.63,48.13),np.sin(phase)*env(t,.19,.09)*.00295,rng.uniform(-1,1),.8)
bed(42.1,51.4,[34,41,53,62,69],.024,2.16,3.51)
for t,n in [(43.55,62),(45.,69),(46.86,65),(49.1,60),(51.03,57),(52.96,55)]:chime(t,n,.042,5.1,math.cos(t)*.29)
for j in range(6):
    a=49.12+j*.815
    for k in [0,.275,.434]:
        t=timebase(.129);lay(a+k,.038*noise(len(t),415,2380)*env(t,.012,.096),j*.22-.58,.23)
        tick(a+k,.029,-.25,j%2)
bed(48.,56.4,[36,43,48,52],.026,1.92,2.91)
rush(51.3,54.,.029);impact(54.,.115,3.72,43.65)
wind(54.,59.79,85,410,.032,.78,.96);wind(54.3,59.68,1280,8200,.009,.53,1.18)
bed(53.74,61.87,[29,36,41,48,60],.032,.87,2.43)
for i in range(17):
    t=54.09+i*.319
    tick(t,.025,rng.uniform(-.71,.71),i%2);chime(t,[57,62,69,65][i%4],.012+i*.00094,2.08,.55*math.sin(i))
rush(57.13,59.59,.031);impact(59.5,.119,2.68,39.)
bed(59.16,65.2,[26,38,50,57],.016,1.04,3.1)
for t in (60.5,61.5,62.5):
    impact(t,.165 if t==62.5 else .09,.53,49.);impact(t+80*365*86400/13.8e9,.085,.47,64.)
wind(64.96,67.95,85,437,.018,.24,.58);tuning(66.31,67.98);ping(67.31,False,.038)
speech(66.56,'call2',.953)
print('earth',flush=True)
impact(SEND,.211,6.7,36.707);rush(SEND-1.,SEND,.03)
wind(67.9,75.,83,340,.029,.37,2.83)
bed(67.55,77.13,[26,38,45,52,64],.031,1.04,3.97)
chime(68.13,62,.055,8.,-.25);chime(71.26,69,.031,6.,.42)
bed(73.,84.88,[22,34,41,50,53,60],.031,2.49,1.95)
impact(75.02,.139,6.,29.13);chime(75.,65,.044,8.,.21);chime(79.,64,.04,8.,-.42)
for j in range(40):
    a=68+j*(TRIP/20);tick(a,.036+.014*math.sin(j*.34),.23*(-1)**j,j%2)
    if j%2==0:impact(a,.068,.89,54.)
    if j%4==2:chime(a,[74,81,77,76,73][(j//4)%5],.021,4.46,.41*math.sin(j))
rush(81.17,83.5,.031);glass(78.45,88.,.0093);rush(83.47,88.,.072,-1)
wind(83.39,88.57,55,175,.06,.48,.71)
impact(88.,.208,5.,33.);bed(86.1,96.86,[33,40,45,52,61],.031,2.3,2.32)
chime(88.05,57,.046,6.9);chime(88.37,83,.032,2.51,.46,True,1.8)
ping(ARRIVE,True,.058);chime(ARRIVE,74,.063,7.,-.12);impact(ARRIVE,.162,3.1,36.7)
wind(91.,97.,160,957,.014,2.24,1.9)
bed(94.85,104.12,[26,38,45,53,57,62],.032,2.16,3.89)
rush(94.13,96.5,.051);impact(96.5,.192,4.,36.7)
for j in range(11):
    chime(96.55+j*.874,[62,69,65,64,57,60,61,62,57,64,73][j],.037,6.82,.42*math.cos(j),metal=1.43)
wind(96.54,109.32,90,350,.031,.82,1.32)
bed(100.7,109.21,[22,29,34,41,49,57],.043,3.1,1.1)
glass(97.44,108.62,.0146);rush(104.1,108.51,.05)
wind(108.46,114.,82,550,.012,.16,.39,direct);wind(108.48,113.66,1290,6970,.004,.35,.47,direct)
print('return',flush=True)
ping(BACK,True,.047);tuning(BACK-.051,115.69);speech(114.36,'reply1',.831,True)
tuning(116.52,118.97);speech(116.91,'reply2',.836,True)
impact(119.61,.19,5.71,36.707);bed(119.6,127.82,[26,38,45,52],.026,1.3,4.)
chime(119.77,62,.065,7.7,.02);chime(121.04,69,.031,6.4,.37);chime(123.13,61,.028,4.8,-.26)
wind(120.,127.79,90,352,.014,.91,2.)
tick(125.67,.034,.21,False)

for side in (0,1):
    t=timebase(5.4);ir=noise(len(t),83,5440)*np.exp(-t*1.36)*ramp((t-.036)/.085)
    ir/=np.linalg.norm(ir)
    for j,pos in enumerate([.058,.096,.135,.171,.265,.37]):ir[round((pos+rng.uniform(0,.025))*SR)]+=.31/(1+j*.35)
    room[:,side]=signal.oaconvolve(room[:,side],ir.astype('f'))[:N]

for i in range(2):
    score[:,i]=signal.sosfilt(signal.butter(2,26,btype='highpass',fs=SR,output='sos'),score[:,i])
t=np.arange(N,dtype='f')/SR
dip=1.-.932*ramp((t-108.29)/.288)*ramp((119.67-t)/.169)
reverb=1.-.87*ramp((t-108.345)/.94)*ramp((113.74-t)/.87)
out=(score*dip[:,None]+room*reverb[:,None]+direct)*ramp(t/.187)[:,None]*ramp((LENGTH-.14-t)/1.54)[:,None]
out=signal.sosfilt(signal.butter(2,23,btype='highpass',fs=SR,output='sos'),out,axis=0)
master=(np.tanh(out*1.58)*.912).astype('f')
assert np.isfinite(master).all() and master.shape==(N,2)
wavfile.write(WORK/'master.wav',SR,master)
for a,b in [(0,5),(5,7.5),(7.5,37),(37,54),(54,68),(68,91),(91,108.5),(109,113.5),(114,118.7),(119.7,128)]:
    x=master[round(a*SR):round(b*SR)]
    print('%6.1f–%5.1fs  RMS %.1f dBFS, peak %.1f'%(a,b,20*np.log10(np.std(x)),20*np.log10(np.max(abs(x)))))
