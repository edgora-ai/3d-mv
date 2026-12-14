import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
from letter import texture,WORK
from plates import fb

size=3072
shape=(size,size)
rng=np.random.default_rng(22852)
y,x=np.indices(shape,dtype='f')*2/size-1
radius=np.hypot(x,y)
logr=np.log(radius+.043)
phase=np.arctan2(y,x)+3.24*logr+0.11*fb(shape,325,rng)

def shear(scale,twist):
    a=twist*logr;c=np.cos(a);s=np.sin(a)
    return map_coordinates(fb(shape,scale,rng),[(1+x*s+y*c)*size/2,(1+x*c-y*s)*size/2],order=1,mode='wrap')

clouds=shear(160,3.05);silicate=shear(77,2.82); knots=shear(19,1.82)
t=(phase+.08*clouds)*2
wave=np.exp(2.55*(np.cos(t)-1))+.44*np.exp(4.9*(np.cos(t*2+.7)-1))
rolloff=np.clip((.97-radius)/.4,0,1)**2
population=rolloff*(.15+.72*wave)*np.exp(-radius*1.23)*np.clip(.96+.13*knots+.21*clouds,.14,1.95)
dust=np.exp(-.7*np.maximum(0,.59*silicate+.33*clouds+.27*knots+.79*np.cos(t+.84)+.28)**1.38)
red=np.maximum(0,(knots+clouds*.36)-2.1)**1.82*population
bulge=np.exp(-radius*7.6)*(.68+.24*dust)+np.exp(-radius*32)*1.14
old=bulge*(.6+.4*dust)+.19*np.exp(-radius*4)
young=population*(.12+.88*dust)*(1-.74*np.exp(-radius*7))
img=np.zeros((*shape,3),'f')
for j,(a,b,c) in enumerate(zip([1,.71,.44],[.68,1.09,1.65],[.68,.12,.23])):
    img[:,:,j]=a*old+b*young+red*c
for n,sz,glow in [(1670000,.42,.76),(201000,.87,2.3),(5421,1.34,6.4)]:
    py,px=rng.integers(0,size,(2,n));col=rng.random(n,dtype='f')**1.8
    lum=(population[py,px]+.29*bulge[py,px])*rng.exponential(1,n)*glow
    for j in range(3):
        sky=np.zeros(shape,'f'); mult=[.52+.8*col,.84+.27*col,1.52-.65*col][j]
        np.add.at(sky,(py,px),lum*mult)
        img[:,:,j]+=(gaussian_filter(sky,sz)+gaussian_filter(sky,sz*4)*.32)*dust
img=1-np.exp(-img*1.35)
res=Image.fromarray(np.clip(img*255,0,255).astype('uint8'));texture('spiral',res);res.thumbnail((800,800));res.save(WORK/'spiral.jpg',quality=95)
