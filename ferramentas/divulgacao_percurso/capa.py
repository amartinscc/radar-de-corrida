import cv2, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD="/tmp/radar/src/fontes/"
fo=lambda s: ImageFont.truetype(FD+"Outfit-Bold.ttf", s)
def pj(s,w=600):
    f=ImageFont.truetype(FD+"PlusJakartaSans-var.ttf", s); f.set_variation_by_axes([w]); return f
def fr(v,t):
    c=cv2.VideoCapture(v); c.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,f=c.read(); return Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB))
def capa(out, sub, video, ts, rodape):
    W=1080; im=Image.new("RGB",(W,W),(12,11,15)); d=ImageDraw.Draw(im)
    lg=Image.open(FD+"logo-radar.png").convert("RGBA"); lg.thumbnail((240,90)); im.paste(lg,((W-lg.width)//2,40),lg)
    d.text((W//2,200),"O VÍDEO DO SEU PERCURSO",font=fo(70),fill=(244,236,244),anchor="mm")
    d.text((W//2,262),sub,font=pj(38,700),fill=(242,138,92),anchor="mm")
    cw,ch=290,516; xs=[W//2-330,W//2,W//2+330]
    for j,(x,t) in enumerate(zip(xs,ts)):
        f=fr(video,t).resize((cw,ch),Image.LANCZOS)
        m=Image.new("L",(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ch-1),28,fill=255)
        y=320 if j==1 else 345
        if j==1:
            g=Image.new("RGBA",(cw+80,ch+80),(0,0,0,0)); ImageDraw.Draw(g).rounded_rectangle((40,40,cw+40,ch+40),30,fill=(242,138,92,110)); g=g.filter(ImageFilter.GaussianBlur(18)); im.paste(g,(x-cw//2-40,y-40),g)
        im.paste(f,(x-cw//2,y),m)
        d.rounded_rectangle((x-cw//2-2,y-2,x+cw//2+1,y+ch+1),30,outline=(242,138,92) if j==1 else (60,54,66),width=3)
    d.text((W//2,1010),rodape,font=pj(30,600),fill=(169,155,171),anchor="mm")
    im.save(out,quality=90)
