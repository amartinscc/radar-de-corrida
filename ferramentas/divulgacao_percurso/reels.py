"""Reels de divulgação do vídeo do percurso (visual com avatares, 14/12/2026).
Uso: python reels.py corrida|hyrox saida.mp4 ["Correu a FLA RUN?"] [clipe_do_gancho.mp4 tempo_inicial] [--sem-cta]
O gancho (3 s, tela cheia) é o único trecho que muda por prova; o resto é o vídeo padrão."""
import sys, os, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

KIND, OUT = sys.argv[1], sys.argv[2]
args = [a for a in sys.argv[3:] if not a.startswith("--")]
SEM_CTA = "--sem-cta" in sys.argv
GANCHO = args[0] if args else ("Correu uma prova?" if KIND == "corrida" else "Fez o HYROX?")
GCLIP = args[1] if len(args) > 1 else None
GT0 = float(args[2]) if len(args) > 2 else None
EX = "/tmp/ex"; FD = "/tmp/radar/src/fontes/"; SITE = "/home/claude/radar-de-corrida"
W, H, FPS = 1080, 1920, 30
OR, INK, MUT, BG = (242, 138, 92), (244, 236, 244), (169, 155, 171), (12, 11, 15)
fo = lambda s: ImageFont.truetype(FD + "Outfit-Bold.ttf", s)
def pj(s, w=700):
    f = ImageFont.truetype(FD + "PlusJakartaSans-var.ttf", s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
logo = Image.open(FD + "logo-radar.png").convert("RGBA"); logo.thumbnail((300, 110))
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

caps = {}
def fr(path, t):
    if path not in caps: caps[path] = cv2.VideoCapture(path)
    c = caps[path]; c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = c.read()
    if not ok: c.set(cv2.CAP_PROP_POS_FRAMES, c.get(cv2.CAP_PROP_FRAME_COUNT) - 2); ok, f = c.read()
    return Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))

if KIND == "corrida":
    I, D, G = f"{EX}/rua-ind.mp4", f"{EX}/rua-dupla.mp4", f"{EX}/rua-grupo.mp4"
    GCLIP = GCLIP or f"{EX}/gancho-flarun.mp4"; GT0 = 0.0 if GT0 is None else GT0
    CENAS = [(I, 6.0, "Seu avatar corre", "o trajeto oficial."),
             ("AV", 0, "Do seu jeito:", "avatar, camisa, pele e cabelo."),
             (D, 9.0, "Sozinho, em dupla", "ou com a turma."),
             (G, 10.0, "Cada um com", "a sua camisa."),
             (I, 21.2, "Com o seu", "tempo oficial.")]
    PRECO, URL, SUB = "9,90", "radardecorrida.com.br/corrida", "corrida de rua · no mapa da prova"
else:
    I, D, Q, A = f"{EX}/hx-ind.mp4", f"{EX}/hx-dupla.mp4", f"{EX}/hx-quarteto.mp4", f"{EX}/hx-amigos.mp4"
    GCLIP = GCLIP or f"{EX}/gancho-hyrox-tunel.mp4"; GT0 = 0.0 if GT0 is None else GT0
    CENAS = [(I, 9.0, "As 8 corridas", "e as 8 estações."),
             (I, 20.0, "Com o seu tempo", "e a colocação em cada trecho."),
             ("AV", 0, "Do seu jeito:", "avatar, camisa e pele."),
             (D, 14.0, "Dupla, quarteto", "ou a turma toda."),
             (A, 25.0, "Os amigos", "na mesma tela."),
             (I, 44.5, "Até a área", "de chegada.")]
    PRECO, URL, SUB = "19,90", "radardecorrida.com.br/percurso", "HYROX · individual, dupla, quarteto e amigos"
TG, TC, TCTA = 3.0, 2.5, 4.0
DUR = TG + TC * len(CENAS) + (0 if SEM_CTA else TCTA)
_L = ([('F','violeta','clara','loiro'),('M','laranja','media','castanho'),('F','rosa','escura','preto'),('M','azul','clara','ruivo'),('F','verde','media','castanho'),('M','preta','escura','preto')] if KIND == "corrida" else
      [('F','laranja','media','preto'),('M','azul','escura','preto'),('F','verde','clara','preto'),('M','rosa','media','preto'),('F','violeta','escura','preto'),('M','laranja','clara','preto')])
TOM = {"clara": "tom1", "media": "tom3", "escura": "tom5"}   # tons renomeados para tom1..tom6 (18/12/2026)
AVS = [Image.open(f"{SITE}/video/av/{a}-{b}-{TOM.get(c, c)}-{d}.webp").convert("RGBA") for a, b, c, d in _L]

CW = 700; CH = int(CW * 1920 / 1080); CY = 470
mask = Image.new("L", (CW, CH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, CW - 1, CH - 1), 44, fill=255)
glow = Image.new("RGBA", (CW + 120, CH + 120), (0, 0, 0, 0))
ImageDraw.Draw(glow).rounded_rectangle((60, 60, CW + 60, CH + 60), 44, fill=OR + (70,)); glow = glow.filter(ImageFilter.GaussianBlur(30))

def legenda(d, l1, l2, k):
    a = int(255 * ease(k * 4)); y = 230 + int(30 * (1 - ease(k * 4)))
    d.text((W // 2, y), l1, font=fo(82), fill=INK + (a,), anchor="mt")
    if l2: d.text((W // 2, y + 96), l2, font=fo(82 if len(l2) < 22 else 62), fill=OR + (a,), anchor="mt")

def gancho(t):
    proprio = "gancho" in os.path.basename(GCLIP)          # gancho feito para a divulgação: toca em velocidade normal
    im = fr(GCLIP, (t if proprio else GT0 + t * 0.5)).resize((W, H)).convert("RGBA")
    claro = np.asarray(im.convert("L"))[:500].mean() > 150   # fundo claro (mapa de dia): texto escuro
    z = 1.0 + 0.05 * t / TG; cw, ch = int(W * z), int(H * z)
    im = im.resize((cw, ch), Image.LANCZOS).crop(((cw - W) // 2, (ch - H) // 2, (cw - W) // 2 + W, (ch - H) // 2 + H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    if not claro:
        for y in range(0, 900): od.line((0, y, W, y), fill=(12, 10, 28, int(215 * (1 - y / 900) ** 1.3)))
    if os.environ.get("TAPA_TOPO"):   # clipe que já tem texto queimado no alto (ex.: topo.mp4 das páginas proposta): cobre o alto
        for y in range(0, 870): od.line((0, y, W, y), fill=BG + (255 if y < 790 else int(255 * (870 - y) / 80),))
    im.alpha_composite(ov); d = ImageDraw.Draw(im)
    k = ease(t / 0.35); s = 1.25 - 0.25 * k
    f = fo(int(118 * s))
    while d.textlength(GANCHO, font=f) > 980 and f.size > 60: f = fo(f.size - 4)
    linhas = [GANCHO]
    if d.textlength(GANCHO, font=f) > 980 or len(GANCHO) > 18:
        p = GANCHO.split(); m = len(p) // 2 if len(p) > 2 else 1; linhas = [" ".join(p[:m]), " ".join(p[m:])]; f = fo(int(112 * s))
        while max(d.textlength(x, font=f) for x in linhas) > 980 and f.size > 56: f = fo(f.size - 4)
    for j, l in enumerate(linhas):
        c1 = ((17, 19, 23) if claro else INK) if j == 0 else ((91, 46, 224) if claro else OR)
        d.text((W // 2, 300 + j * f.size * 1.05), l, font=f, fill=c1 + (int(255 * k),), anchor="mm",
               **({} if claro else dict(stroke_width=2, stroke_fill=(12, 10, 28, int(120 * k)))))
    if t > 1.2:
        a = ease((t - 1.2) / 0.4)
        d.text((W // 2, 300 + len(linhas) * f.size * 1.05 + 30), "Tem vídeo do seu percurso.", font=fo(56), fill=((60, 64, 72) if claro else INK) + (int(255 * a),), anchor="mm")
    if not claro: im.alpha_composite(logo, (60, 70))
    else:
        lg = logo.copy(); bgl = Image.new("RGBA", (lg.width + 24, lg.height + 24), (17, 19, 23, 255))
        m = Image.new("L", bgl.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bgl.width - 1, bgl.height - 1), 18, fill=255); bgl.putalpha(m)
        bgl.alpha_composite(lg, (12, 12)); im.alpha_composite(bgl, (48, 58))
    return im

def cena(t):
    j = int(t // TC); c = CENAS[j]; tl = t - j * TC; k = tl / TC
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im)
    if c[0] == "AV":
        hh = 400   # 2 fileiras de 3, cada avatar entra em sequência
        for q, av in enumerate(AVS):
            aq = ease((tl - q * 0.12) / 0.35)
            if aq <= 0: continue
            pc = av.resize((int(av.width * hh / av.height), hh), Image.LANCZOS)
            pc.putalpha(pc.split()[3].point(lambda v: int(v * aq)))
            col, lin = q % 3, q // 3
            cx = W // 2 + (col - 1) * 300; yy = 640 + lin * 470 + int(40 * (1 - aq))
            im.alpha_composite(pc, (cx - pc.width // 2, yy))
        d.text((W // 2, 1640), "Feminino ou masculino · 6 cores de camisa" if KIND == "corrida" else "Feminino ou masculino · 5 cores de camisa",
               font=pj(36, 700), fill=MUT + (255,), anchor="mm")
        d.text((W // 2, 1700), "tom de pele" + (" e cor do cabelo" if KIND == "corrida" else ""), font=pj(36, 700), fill=MUT + (255,), anchor="mm")
    else:
        f = fr(c[0], c[1] + tl).resize((CW, CH), Image.LANCZOS)
        esc = 1.0 + 0.035 * (1 - ease(tl * 3)); cw, ch = int(CW * esc), int(CH * esc)
        f = f.resize((cw, ch)); m = mask.resize((cw, ch))
        im.alpha_composite(glow.resize((cw + 120, ch + 120)), (W // 2 - cw // 2 - 60, CY + CH // 2 - ch // 2 - 60))
        im.paste(f, (W // 2 - cw // 2, CY + CH // 2 - ch // 2), m)
    legenda(d, c[2], c[3], k)
    return im

def cta(t):
    im = Image.new("RGBA", (W, H), BG + (255,)); d = ImageDraw.Draw(im); a = lambda t0: ease((t - t0) / 0.4)
    lg = Image.open(FD + "logo-radar.png").convert("RGBA"); lg.thumbnail((520, 190))
    im.alpha_composite(lg, ((W - lg.width) // 2, 360))
    d.text((W // 2, 700), "O vídeo do", font=fo(96), fill=INK + (int(255 * a(0.2)),), anchor="mm")
    d.text((W // 2, 810), "seu percurso", font=fo(96), fill=OR + (int(255 * a(0.3)),), anchor="mm")
    d.text((W // 2, 920), SUB, font=pj(36, 700), fill=MUT + (int(255 * a(0.5)),), anchor="mm")
    d.text((W // 2, 1080), "a partir de", font=pj(40, 600), fill=MUT + (int(255 * a(0.8)),), anchor="mm")
    d.text((W // 2, 1180), "R$ " + PRECO, font=fo(150), fill=INK + (int(255 * a(0.9)),), anchor="mm")
    al = int(255 * a(1.3)); bw = 900
    d.rounded_rectangle(((W - bw) // 2, 1360, (W + bw) // 2, 1480), 60, fill=OR + (al,))
    d.text((W // 2, 1420), URL, font=pj(40, 800), fill=BG + (al,), anchor="mm")
    d.text((W // 2, 1560), "Link na bio · entrega em até 24 h", font=pj(34, 600), fill=MUT + (al,), anchor="mm")
    return im

def quadro(t):
    if t < TG: im = gancho(t)
    elif t < TG + TC * len(CENAS): im = cena(t - TG)
    else: im = cta(t - TG - TC * len(CENAS))
    # transição curta entre blocos
    for b in [TG] + [TG + TC * (j + 1) for j in range(len(CENAS))]:
        if b - 0.12 < t < b and b < DUR:
            im = Image.blend(im.convert("RGB"), quadro(b + 0.001).convert("RGB"), (t - (b - 0.12)) / 0.12).convert("RGBA")
    return im

if __name__ == "__main__":
    n = int(DUR * FPS); tmp = OUT + ".v.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n): pr.stdin.write(np.asarray(quadro(i / FPS).convert("RGB")).tobytes())
    pr.stdin.close(); pr.wait()
    M = f"{SITE}/midia/bomdia/musica.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", M, "-filter_complex",
                    f"[1:a]atrim=0:{DUR},volume=0.8,afade=t=in:d=0.3,afade=t=out:st={DUR - 1.2}:d=1.2[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT + ".tmp.mp4"], check=True)
    os.replace(OUT + ".tmp.mp4", OUT); os.remove(tmp); print("OK", OUT, DUR)
