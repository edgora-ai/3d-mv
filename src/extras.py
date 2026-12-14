from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, subprocess, io
from letter import ROOT


def companion():
    template_path=os.environ.get('VIEWER_TEMPLATE')
    if not template_path:
        raise RuntimeError('Set VIEWER_TEMPLATE to the path of viewer.html to regenerate 余光.html')
    template=Path(template_path)
    page=template.read_text()
    page=page.replace('TITLE - EDIT','Afterlight').replace('SUBHEADER - EDIT','回信 · One pulse, two arrivals.').replace('<title>Generative Art Viewer</title>','<title>Afterlight · 回信</title>')
    panel='''<button class="button secondary" onclick="updateSeed()" style="margin-top:8px">Go to seed</button>
        </div><div class="control-section"><h3>Parameters</h3>'''
    for key,name,mn,mx,step,x in [('density','Stars',16000,140000,2000,96000),('winding','Arm winding',1.3,5,.01,3.24),('tilt','Disc opening',.15,1,.01,.51),('distance','Separation (px)',160,550,5,320)]:
        panel+=f'''<div class="control-group"><label for="{key}">{name}</label><div class="slider-container">
        <input type="range" id="{key}" min="{mn}" max="{mx}" step="{step}" value="{x}" oninput="updateParam('{key}',this.value)">
        <span class="value-display" id="{key}-value">{x}</span></div></div>'''
    panel+='</div><div class="control-section"><h3>Colors</h3>'
    for n,(name,c) in enumerate([('Ice','#97c8ff'),('Ember','#ffb16e'),('Return','#e6fbff')],1):
        panel+=f'''<div class="color-group"><label for="color{n}">{name}</label><div class="color-picker-container">
        <input type="color" id="color{n}" value="{c}" onchange="updateColor('color{n}', this.value)"><span class="color-value" id="color{n}-value">{c}</span></div></div>'''
    panel+='</div>'
    start=page.rindex('</div>',0,page.index('<!-- Parameters Section'))
    page=page[:start]+panel+page[page.index('<!-- Actions Section'):]
    page=page.replace('<h3>Actions</h3>','''<h3>Actions</h3><button class="button" style="margin-bottom:8px" onclick="initializeSystem()">Regenerate</button>''').replace('>Reset</button>','''>Reset</button><button class="button secondary" onclick="saveCanvas('afterlight-'+params.seed,'png')">PNG</button>''')
    js=(ROOT/'src/afterlight.js').read_text()
    page=page[:page.index('<script>')]+"<script>\n"+js+page[page.index('function updateSeedDisplay()'):page.index('function resetParameters()')]+page[page.index('// Initialize UI on load'):]
    with (ROOT/'余光.html').open('x') as f:f.write(page)


def cover():
    data=subprocess.check_output(['ffmpeg','-v','error','-ss','5.083','-i',str(ROOT/'回信.mp4'),'-frames:v','1','-f','image2pipe','-c:v','png','-'])
    original=Image.open(io.BytesIO(data)).convert('RGBA');label=Image.new('RGBA',original.size);d=ImageDraw.Draw(label)
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',186,index=3)
    en=ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman.ttf',32)
    for i,c in enumerate('回信'):d.text((306+258*i,339),c,font=font,anchor='mm',fill='#ffefd4')
    for i,c in enumerate('THE  REPLY'):d.text((251+41*i,492),c,font=en,anchor='mm',fill='#fff5e1')
    shadow=Image.new('RGBA',original.size,(0,4,16,0));shadow.putalpha(label.getchannel('A').filter(ImageFilter.GaussianBlur(9)))
    cover=Image.alpha_composite(Image.alpha_composite(original,shadow),label).convert('RGB')
    with (ROOT/'回信-封面.png').open('xb') as f:cover.save(f,format='PNG')

if __name__=='__main__':
    companion();cover()
