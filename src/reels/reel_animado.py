import base64,subprocess,sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
R=Path(__file__).resolve().parent.parent.parent; A=Path(os.environ.get('ANIM_DIR','/tmp/anim'))
OUT=os.environ.get('OUT','/tmp/reel_out'); os.makedirs(OUT,exist_ok=True)
R06=Path(os.environ.get('R06','/tmp/anim/R06-comemorando.png'))
b64=lambda p: base64.b64encode(Path(p).read_bytes()).decode()
FU=b64(R/'src/fontes/Urbanist-var.ttf'); FP=b64(R/'src/fontes/PlusJakartaSans-var.ttf'); LOGO=b64(R/'src/instagram/logo-radar.png')
CSS=f'''@font-face{{font-family:U;font-weight:100 900;src:url(data:font/ttf;base64,{FU})}}
@font-face{{font-family:P;font-weight:200 800;src:url(data:font/ttf;base64,{FP})}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1920px;position:relative;overflow:hidden;
background:radial-gradient(ellipse at 70% 75%,#3a2441 0,#1D1220 65%);color:#fff;font-family:P}}
.logo{{position:absolute;top:120px;left:70px;height:78px}}
.pg{{position:absolute;top:140px;right:70px;font:600 34px P;color:#B28AB1}}
.box{{position:absolute;top:260px;left:70px;width:940px}}
.tag{{display:inline-block;background:#F28A5B;color:#1D1220;font:800 34px U;padding:8px 24px;border-radius:999px;letter-spacing:2px;margin-bottom:26px}}
.num{{font:800 120px/1 U;color:#F28A5B;margin-bottom:14px}}
h1{{font:800 98px/1.02 U;letter-spacing:-1px;margin-bottom:26px}}
p{{font:500 50px/1.32 P;color:#EDE3EE}} p b{{color:#F28A5B;font-weight:700}}
.foot{{position:absolute;bottom:70px;left:70px;font:600 34px P;color:#B28AB1}}'''
def bg(cfg,out):
    html=f"<html><head><style>{CSS}</style></head><body><img class=logo src='data:image/png;base64,{LOGO}'><div class=pg>{cfg['pg']}</div><div class=box>"
    if cfg.get('tag'): html+=f"<div class=tag>{cfg['tag']}</div>"
    if cfg.get('num'): html+=f"<div class=num>{cfg['num']}</div>"
    html+=f"<h1>{cfg['t']}</h1><p>{cfg['p']}</p></div><div class=foot>@radardecorrida</div></body></html>"
    pg.set_content(html); pg.wait_for_timeout(250); pg.screenshot(path=out)
def run(c): subprocess.run(c,check=True)
nome=sys.argv[1]; cenas=json.load(open(sys.argv[2]))
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
    parts=[]
    for i,c in enumerate(cenas):
        png=f'{OUT}/{nome}-bg{i}.png'; bg(c,png)
        seg=f'{OUT}/{nome}-s{i}.mp4'; d=c['d']; H=c.get('h',1100); Y=c.get('y',1920-H-30)
        if c['clip']=='R06':
            inp=['-loop','1','-i',str(R06)]
            fc=f"[1:v]scale=-1:{H},zoompan=z='1+0.0008*on':d=1:s=hd1080,setsar=1[x];"
            fc=f"[1:v]chromakey=0x2BC03A:0.13:0.06,despill=green,scale=-1:{H},format=rgba[x];[0:v][x]overlay=x=W-w-40:y={Y}[v]"
        else:
            inp=['-stream_loop','-1','-ss',str(c.get('ss',0)),'-i',str(A/c['clip'])]
            cr=c.get('crop'); cro=f"crop={cr}," if cr else ''
            sc=f"scale={c['w']}:-1" if c.get('w') else f"scale=-1:{H}"
            fc=f"[1:v]fps=30,{cro}chromakey=0x2BC03A:0.13:0.06,despill=green,{sc},format=rgba[x];[0:v][x]overlay=x={c.get('x','W-w-10')}:y={Y}[v]"
        run(['ffmpeg','-v','error','-y','-loop','1','-framerate','30','-i',png,*inp,'-filter_complex',fc+",fade=t=in:st=0:d=0.25" if False else fc,
             '-map','[v]','-t',str(d),'-r','30','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',seg])
        parts.append(seg)
    b.close()
lst=OUT+'/list.txt'; Path(lst).write_text(''.join(f"file '{x}'\n" for x in parts))
tot=sum(c['d'] for c in cenas)
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',''+str(R/'midia/bomdia/musica.mp3')+'','-filter_complex',f"[1:a]atrim=0:{tot},afade=t=out:st={tot-1.5}:d=1.5[a]",
     '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-shortest',f'{OUT}/{nome}.mp4'])
print(tot)
