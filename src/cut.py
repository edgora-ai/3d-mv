import subprocess,sys,os,time
from pathlib import Path
from PIL import Image,ImageDraw
from letter import WORK, ROOT, FPS, LENGTH


def render(timestamps,w=1920,h=1080,rate=FPS):
    args=[str(WORK/'renderer'),str(ROOT/'src/screen.metal'),str(WORK),str(w),str(h),str(rate)]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    # A simultaneous producer prevents the timing list from filling the pipe while the GPU emits frames.
    import threading
    def feed():
        with proc.stdin as f: f.write(('\n'.join('%.7f'%t for t in timestamps)+'\n').encode())
    writer=threading.Thread(target=feed);writer.start()
    return proc,writer


def samples(times,tag,w=1152,h=648):
    proc,writer=render(times,w,h);out=Image.new('RGB',(3*576,((len(times)+2)//3)*346),'#131317');g=ImageDraw.Draw(out)
    for i,t in enumerate(times):
        data=proc.stdout.read(w*h*4)
        if len(data)!=w*h*4:raise RuntimeError('Missing frame %.3f'%t)
        im=Image.frombytes('RGBA',(w,h),data).convert('RGB');im.save(WORK/('%s-%05.2f.jpg'%(tag,t)),quality=94)
        x,y=(i%3)*576,(i//3)*346;out.paste(im.resize((576,324),Image.Resampling.LANCZOS),(x,y));g.text((x+9,y+327),'%06.2f'%t,fill='#ece4cb')
    writer.join();assert proc.wait()==0
    out.save(WORK/(tag+'.jpg'),quality=94)


def encode():
    dest=ROOT/'回信.mp4'
    if os.path.lexists(dest):raise FileExistsError(dest)
    assert (WORK/'master.wav').is_file()
    proc,writer=render([i/FPS for i in range(FPS*LENGTH)])
    args=['ffmpeg','-hide_banner','-nostdin','-v','warning','-n','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r',str(FPS),'-i','pipe:0','-i',str(WORK/'master.wav'),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-profile:v','high','-crf','16','-preset','fast','-g','48','-threads','6','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=回信 | The Reply','-metadata','comment=原创思想实验。Earth and sky maps adapted from Solar System Scope https://www.solarsystemscope.com/textures/ CC BY 4.0 https://creativecommons.org/licenses/by/4.0/',str(dest)]
    run=subprocess.Popen(args,stdin=proc.stdout);proc.stdout.close();result=run.wait();writer.join();assert proc.wait()==0 and result==0
    print(dest,dest.stat().st_size)

if __name__=='__main__':
    if sys.argv[1]=='encode':encode()
    elif len(sys.argv)>2:samples([float(x) for x in sys.argv[2:]],sys.argv[1],1920,1080)
    else:
        samples([2.4,6.45,9.55,14.5,18.6,21.25,24.5,28.,30.7,33.7,36.7,39.6,46.5,51.,56.7,61.7,66.3,68.56],sys.argv[1]+'A')
        samples([70.7,73.,77.,82.7,85.2,89.6,90.87,94.4,98.6,101.7,105.,108.,109.8,114.8,117.8,120.45,122.5,125.8],sys.argv[1]+'B')
