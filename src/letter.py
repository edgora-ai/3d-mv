from pathlib import Path
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
WORK = Path(os.environ.get('ECHO_WORK', ROOT / '.work'))
if not (WORK/'README.md').is_file():
    raise RuntimeError(f'Work volume unavailable: {WORK}')
FPS, LENGTH = 24, 128
SEND, TRIP = 68., 365*86400*10000/13.8e9
ARRIVE, BACK = SEND + TRIP, SEND + 2*TRIP
CUES = [
    (0.8, 5.0, '假如今晚，你向一万光年外发去一句话。'),
    (5.25, 7.5, '「喂，能听见吗？」'),
    (8.1, 12.65, '把宇宙至今约 138 亿年的历史，压缩成一年。'),
    (13.05, 16.75, '年初，宇宙炽热而致密。'),
    (17.5, 21.9, '最初几亿年间，第一批恒星点亮了黑暗。'),
    (23.0, 28.55, '你刚吸入的氧原子，曾在恒星深处诞生。'),
    (29.6, 32.86, '直到九月初，地球才形成。'),
    (33.1, 36.9, '此后数十亿年，生命改变了这颗行星。'),
    (37.7, 43.0, '这一年只剩约 11 分钟时，智人出现了。'),
    (44.0, 48.6, '最后约 27 秒，有人开始耕种。'),
    (49.5, 53.8, '最后约 12 秒，最早的文字出现在泥板上。'),
    (54.6, 59.1, '最后一秒，城市亮起了电灯。'),
    (60.0, 64.65, '一个人活到八十岁，只占 0.18 秒。'),
    (65.05, 67.87, '现在，让这只钟继续走。'),
    (68.55, 72.7, '那句「能听见吗」，正以光速离开地球。'),
    (74.5, 79.05, '在这只钟上，单程就要将近 23 秒。'),
    (81.6, 86.35, '等它抵达，地球上就过去了一万年。'),
    (89.0, 94.6, '假如那边有人，一收到就回了话。'),
    (97.1, 101.85, '等回信的人，还会住在地球上吗？'),
    (102.5, 107.8, '还会有人，听得懂我们今天的语言吗？'),
    (108.89, 113.29, '这一来一回，够人类的文字史重演近四次。'),
    (113.8, 115.95, '「听见了。」'),
    (116.55, 119.6, '「你还在吗？」'),
]
TEXTURES = ['day','night','cloud','sky','titles','city','dish','grain','clay','spiral','noise']


def texture(name, im):
    if not isinstance(im,Image.Image): im = Image.fromarray(np.asarray(im,dtype=np.uint8))
    im = im.convert('RGBA')
    with (WORK/(name+'.rgba')).open('wb') as f:
        f.write(np.array(im.size,dtype='<u4').tobytes()); f.write(im.tobytes())
    print(name,im.size,flush=True)


def atlas():
    img = Image.new('RGBA',(2048,4096),(0,0,0,0))
    song = '/System/Library/Fonts/Supplemental/Songti.ttc'
    hei = '/System/Library/Fonts/Hiragino Sans GB.ttc'
    mono = '/System/Library/Fonts/Menlo.ttc'
    def text(x,y,s,f,size,index=0,kern=0,ink=(250,246,235,255)):
        font=ImageFont.truetype(f,size,index=index); canvas=ImageDraw.Draw(img)
        widths=[font.getlength(c) for c in s]; x-=0.5*(sum(widths)+(len(s)-1)*kern)
        for c,w in zip(s,widths):
            canvas.text((round(x),y),c,font=font,fill=ink,anchor='lm',stroke_width=0)
            x+=w+kern
    for i,(_,_,s) in enumerate(CUES):
        text(1024,116*i+54,s,song,62,6,5)
    for n in range(10):text(40+n*80,2896,str(n),mono,51,0)
    text(326,3008,'地球时间    ＋',hei,36,0,4)
    text(900,3008,'年',hei,36)
    text(1024,3412,'回信',song,235,3,102)
    text(1024,3626,'T H E   R E P L Y','/System/Library/Fonts/Supplemental/Times New Roman.ttf',34,0,10)
    text(1024,3880,'Earth & sky textures adapted from Solar System Scope   ·   CC BY 4.0',hei,30,0,1)
    texture('titles',img)
    (WORK/'captions.h').write_text('constant float2 cues[] = {'+','.join('float2(%.5f,%.5f)'%(a,b) for a,b,_ in CUES)+'};\n')


def maps():
    for i,id in enumerate(['earth_daymap','earth_nightmap','earth_clouds','stars_milky_way']):
        src=WORK/('8k_'+id+'.jpg')
        if id=='earth_clouds':
            hi=WORK/'clouds_full.jpg'
            src=hi if hi.exists() and hi.stat().st_size==11619184 else WORK/'2k_earth_clouds.jpg'
        with Image.open(src) as im:
            im.load(); print(id,im.size); assert im.width==2*im.height
            if id=='stars_milky_way':
                im=im.convert('RGB')
            elif im.width>6144: im=im.resize((6144,3072),Image.Resampling.LANCZOS)
            texture(TEXTURES[i],im)
    rng=np.random.default_rng(13800); field = rng.integers(0,256,(512,512,4),dtype=np.uint8)
    field[:,:,1]=np.roll(field[:,:,0],(-17,-37),axis=(0,1))
    texture('noise',field)


if __name__ == '__main__':
    import sys
    if 'atlas' in sys.argv: atlas()
    if 'maps' in sys.argv: maps()
