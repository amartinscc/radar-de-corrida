# Gera as páginas de compartilhamento do radar a partir dos dados do index.html (bloco radar-data):
#   prova/<slug>/index.html e tenis/<slug>/index.html, com metadados de prévia (Open Graph) no HTML,
#   e a imagem de prévia 1200x630 de cada item em og/<tipo>-<slug>.jpg.
# Não altera o index.html. Uso: python3 src/paginas.py
# O slug é o mesmo que a página calcula em JavaScript (função slugItem do template): mude os dois juntos.
import base64, hashlib, html, io, json, math, re, sys, unicodedata, pathlib, datetime

# Campos de controle dos achados (gravados pela tarefa de achados): não entram na chave das imagens de prévia.
CAMPOS_CONTROLE = ('desde', 'conferido', 'motivos', 'hyrox')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from PIL import Image, ImageDraw, ImageFont, ImageFilter

VERSAO = 'v3'  # v2 (27/11/2026): padrão profissional do Radar, sem foto/@ da Aline  # mude para forçar a regravação de todas as imagens
root = pathlib.Path(__file__).resolve().parent.parent
FONTES = root / 'src' / 'fontes'
SITE = 'https://' + (root / 'CNAME').read_text().strip().strip('/') + '/'

MES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']
MESF = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
DOW = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom']
ST = {'cancelada': 'Cancelada pela organização', 'adiada': 'Adiada', 'aberta': 'Inscrições abertas', 'esgotada': 'Esgotada',
      'parcial': 'Alguns lotes esgotados', 'embreve': 'Inscrições em breve', 'confira': 'Confira no site'}


def slug(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:70].rstrip('-')


def slugs(itens, base, extra):
    """slug base; se dois itens tiverem o mesmo, os dois ganham o complemento (cidade/UF ou loja)."""
    b = [base(i) for i in itens]
    return [x + '-' + slug(extra(i)) if b.count(x) > 1 else x for i, x in zip(itens, b)]


def prova_base(p): return slug(p['nome']) + '-' + p['data']
def prova_extra(p): return (p.get('cidade') or '') + ' ' + (p.get('uf') or 'RJ')
def tenis_base(o): return slug(' '.join(x for x in [o.get('marca') or '', o['nome'], o.get('genero') or ''] if x))


AFIL_AMAZON = 'amartins0b-20'  # mesmo código da constante AFIL do template
AFIL_RAKUTEN_ID = '7KhHq5G3aIo'  # token de publisher da Aline na Rakuten
AFIL_NETSHOES_MID = '43984'  # MID da Netshoes (Netshoes WL) na Rakuten
AFIL_PUMA = 'https://www.awin1.com/cread.php?awinmid=32675&awinaffid=3132864&ued={URL}&platform=ma'  # Puma na Awin (mesmo do template)
AFIL_ZATTINI = 'https://click.linksynergy.com/deeplink?id=7KhHq5G3aIo&mid=43985&murl={URL}'  # Zattini WL na Rakuten (MID 43985), mesmo do template
AFIL_RAKUTEN_LOJAS = {  # demais lojas da Rakuten (desde 15/12/2026): domínio -> MID, mesmo do template
    'newbalance.com.br': '50290',  # New Balance BR
    'umbro.com.br': '47611',  # Umbro BR
    'fila.com.br': '47612',  # Fila BR
}
AFIL_DECATHLON = 'https://www.awin1.com/cread.php?awinmid=19296&awinaffid=3132864&ued={URL}&platform=ma'  # Decathlon na Awin (MID 19296), mesmo do template
AFIL_MIZUNO = 'https://www.awin1.com/cread.php?awinmid=51271&awinaffid=3132864&ued={URL}&platform=ma'  # Mizuno na Awin (MID 51271), mesmo do template
AFIL_OLYMPIKUS = 'https://www.awin1.com/cread.php?awinmid=17698&awinaffid=3132864&ued={URL}&platform=ma'  # Olympikus na Awin (MID 17698), mesmo do template
AFIL_LAURI = 'https://www.awin1.com/cread.php?awinmid=118977&awinaffid=3132864&ued={URL}&platform=ma'  # Lauri Esporte na Awin (MID 118977), mesmo do template
AFIL_FUTFANATICS = 'https://www.awin1.com/cread.php?awinmid=17893&awinaffid=3132864&ued={URL}&platform=ma'  # Fut Fanatics na Awin (MID 17893), mesmo do template
AFIL_ML_WORD, AFIL_ML_TOOL = 'amartins', '42642259'  # Mercado Livre: matt_word e matt_tool do link meli.la da Aline (mesmos do template)


PARAM_SITE = {}  # parâmetro de campanha por site (campo manual "link_param" do parceiro; preenchido no main), igual ao template
def afil(u):
    """link de afiliada da Aline, com o marcador de origem da Awin (clickref=pagina-produto) nas lojas da Awin"""
    v = _afil(u)
    if v.startswith('https://www.awin1.com/cread.php') and 'clickref=' not in v:
        v += '&clickref=pagina-produto&clickref2=produto'
    return v


def _afil(u):
    """link de afiliada da Aline: Amazon recebe tag=; Mercado Livre recebe matt_word/matt_tool; Netshoes vira deep link da Rakuten. Os dados guardam o link limpo."""
    try:
        from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode, quote
        x = urlsplit(u)
        pp = PARAM_SITE.get(re.sub(r'^www\.', '', x.hostname or ''))
        if pp:
            q = dict(parse_qsl(x.query, keep_blank_values=True)); q.update(dict(parse_qsl(pp)))
            return urlunsplit((x.scheme, x.netloc, x.path, urlencode(q), x.fragment))
        if re.search(r'(^|\.)puma\.com$', x.hostname or '') and AFIL_PUMA:
            return AFIL_PUMA.replace('{URL}', quote(u, safe=''))
        if re.search(r'(^|\.)decathlon\.com\.br$', x.hostname or '') and AFIL_DECATHLON:
            return AFIL_DECATHLON.replace('{URL}', quote(u, safe=''))
        if re.search(r'(^|\.)mizuno\.com\.br$', x.hostname or '') and AFIL_MIZUNO:
            return AFIL_MIZUNO.replace('{URL}', quote(u, safe=''))
        if re.search(r'(^|\.)olympikus\.com\.br$', x.hostname or '') and AFIL_OLYMPIKUS:
            return AFIL_OLYMPIKUS.replace('{URL}', quote(u, safe=''))
        if re.search(r'(^|\.)lauriesporte\.com\.br$', x.hostname or '') and AFIL_LAURI:
            return AFIL_LAURI.replace('{URL}', quote(u, safe=''))
        if re.search(r'(^|\.)futfanatics\.com\.br$', x.hostname or '') and AFIL_FUTFANATICS:
            return AFIL_FUTFANATICS.replace('{URL}', quote(u, safe=''))
        if re.search(r'(^|\.)zattini\.com\.br$', x.hostname or '') and AFIL_ZATTINI:
            return AFIL_ZATTINI.replace('{URL}', quote(u, safe=''))
        for dom, mid in AFIL_RAKUTEN_LOJAS.items():
            if re.search(r'(^|\.)' + re.escape(dom) + '$', x.hostname or ''):
                return 'https://click.linksynergy.com/deeplink?id=' + AFIL_RAKUTEN_ID + '&mid=' + mid + '&murl=' + quote(u, safe='')
        if re.search(r'(^|\.)netshoes\.com\.br$', x.hostname or '') and AFIL_NETSHOES_MID:
            return 'https://click.linksynergy.com/deeplink?id=' + AFIL_RAKUTEN_ID + '&mid=' + AFIL_NETSHOES_MID + '&murl=' + quote(u, safe='')
        if re.search(r'(^|\.)mercadolivre\.com\.br$', x.hostname or '') and AFIL_ML_WORD:
            q = [(k, v) for k, v in parse_qsl(x.query, keep_blank_values=True) if k not in ('matt_word', 'matt_tool')] + [('matt_word', AFIL_ML_WORD), ('matt_tool', AFIL_ML_TOOL)]
            return urlunsplit((x.scheme, x.netloc, x.path, urlencode(q), x.fragment))
        if re.search(r'(^|\.)amazon\.com\.br$', x.hostname or ''):
            q = [(k, v) for k, v in parse_qsl(x.query, keep_blank_values=True) if k != 'tag'] + [('tag', AFIL_AMAZON)]
            return urlunsplit((x.scheme, x.netloc, x.path, urlencode(q), x.fragment))
    except Exception:
        pass
    return u
def tenis_extra(o): return o.get('loja') or ''


def _nk(s): return re.sub(r'[^a-z0-9]+', '', unicodedata.normalize('NFD', str(s or '').lower()).encode('ascii', 'ignore').decode())


def achados_ativos(d):
    """achados que aparecem no site: só de parceiros ativos da aba Parceiros (link de afiliada ou cupom da Aline).
    Mesma regra do template (data.ofertas filtrado por LOJAS): mude os dois juntos."""
    lojas = {_nk(m.get('nome')): m for m in ((d.get('parceiros') or {}).get('marcas') or [])}
    out = []
    for o in d.get('ofertas') or []:
        m = lojas.get(_nk(o.get('loja')))
        if not m or m.get('oculto') or not o.get('link') or not isinstance(o.get('preco'), (int, float)): continue
        if not m.get('afiliada') and not o.get('cupom') and m.get('cupom'): o = {**o, 'cupom': m['cupom'], 'cupomAline': True}
        out.append(o)
    return out


def brl(v):
    s = f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return 'R$ ' + s


# ---------- imagem de prévia ----------
def fonte(n, tam): return ImageFont.truetype(str(FONTES / n), tam)
D = lambda t: fonte('Outfit-Bold.ttf', t)
B = lambda t: fonte('Inter-SemiBold.otf', t)
M = lambda t: fonte('Inter-Medium.otf', t)


def quebra(dr, txt, f, larg, maxl):
    pal, lin, cur = txt.split(), [], ''
    for w in pal:
        t = (cur + ' ' + w).strip()
        if dr.textlength(t, font=f) > larg and cur:
            lin.append(cur); cur = w
        else:
            cur = t
    if cur: lin.append(cur)
    if len(lin) > maxl:
        lin = lin[:maxl]
        while dr.textlength(lin[-1] + '…', font=f) > larg and ' ' in lin[-1]:
            lin[-1] = lin[-1].rsplit(' ', 1)[0]
        lin[-1] += '…'
    return lin


def centro(dr, cx, y, txt, f, cor):
    dr.text((cx - dr.textlength(txt, font=f) / 2, y), txt, font=f, fill=cor)


def fundo(W, H):
    paradas = [(0, (187, 227, 229)), (.45, (217, 193, 217)), (.78, (233, 160, 126)), (1, (59, 42, 64))]
    im = Image.new('RGB', (W, H))
    px = im.load()
    for y in range(H):
        t = y / (H - 1)
        for k in range(len(paradas) - 1):
            a, b = paradas[k], paradas[k + 1]
            if a[0] <= t <= b[0]:
                u = (t - a[0]) / (b[0] - a[0])
                cor = tuple(round(a[1][i] + (b[1][i] - a[1][i]) * u) for i in range(3))
                break
        for x in range(W): px[x, y] = cor
    return im


_FUNDO = None


def imagem(item, tipo, perfil, ofertas_em):
    global _FUNDO
    W, H = 1200, 630
    if _FUNDO is None:
        # fundo escuro com anéis do radar e o logo oficial (padrão do Tênis do dia; Leandro, 27/11/2026)
        bg = Image.new('RGB', (W, H), '#1D1220'); g = ImageDraw.Draw(bg)
        for r_, a in [(180, 60), (260, 42), (350, 28), (450, 16)]:
            g.ellipse((215 - r_, 300 - r_, 215 + r_, 300 + r_), outline=(29 + a // 2, 18 + a // 3, 32 + a // 2), width=3)
        lg = Image.open(root / 'src' / 'instagram' / 'logo-radar.png').convert('RGB')
        lw = 330; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
        bg.paste(lg, (215 - lw // 2, 230))
        _FUNDO = bg
    im = _FUNDO.copy()
    dr = ImageDraw.Draw(im)
    cx = 215
    centro(dr, cx, 150, 'PROVA NO RADAR' if tipo == 'prova' else 'ACHADO DO RADAR', B(24), '#DDB9DD')
    centro(dr, cx, 470, 'provas e ofertas de corrida', M(22), (244, 236, 244))
    centro(dr, cx, 504, 'todos os dias', M(22), (244, 236, 244))
    centro(dr, cx, 572, 'radardecorrida.com.br', B(22), '#F28A5B')
    # cartão
    x0, y0, x1, y1 = 430, 40, 1160, 590
    dr.rounded_rectangle((x0, y0, x1, y1), 40, fill='white')
    kx, larg = (x0 + x1) / 2, x1 - x0 - 90
    dr.rounded_rectangle((kx - 130, y0 + 40, kx + 130, y0 + 150), 26, fill='#B28AB1')
    if tipo == 'prova':
        y, m, d = map(int, item['data'].split('-'))
        centro(dr, kx, y0 + 44, '?' if item.get('a_confirmar') else f'{d:02d}', D(72), '#1D1220')
        centro(dr, kx, y0 + 120, MESF[m - 1].upper(), B(20), '#1D1220')
        dow = DOW[datetime.date(y, m, d).weekday()]
        lugar = item.get('cidade') if (item.get('uf') or 'RJ') != 'RJ' and item.get('cidade') else (item.get('regiao') or 'Rio de Janeiro')
        centro(dr, kx, y0 + 172, (f'a confirmar · {lugar}' if item.get('a_confirmar') else f'{dow} · {lugar}').upper(), B(20), '#6B5A6E')
        yy = y0 + 210
        for l in quebra(dr, item['nome'], D(46), larg, 2):
            centro(dr, kx, yy, l, D(46), '#1D1220'); yy += 54
        yy += 14
        info = []
        if item.get('local'): info.append(item['local'])
        hd = ' · '.join(x for x in [item['hora'].replace(':', 'h') if item.get('hora') else None, item.get('distancias')] if x)
        if hd: info.append(hd)
        pr = 'Inscrição gratuita' if item.get('valor') == 0 else ('A partir de ' + brl(item['valor']) if isinstance(item.get('valor'), (int, float)) else None)
        ult = ' · '.join(x for x in [pr, ST.get(item.get('status'), '')] if x)
        if ult: info.append(ult)
        if item.get('cupom'): info.append('Cupom: ' + item['cupom'])
        for linha in info:
            for l in quebra(dr, linha, M(25), larg, 1):
                centro(dr, kx, yy, l, M(25), '#6B5A6E'); yy += 34
            yy += 4
        if False and item.get('aline'):
            dr.rounded_rectangle((kx - 190, y1 - 112, kx + 190, y1 - 66), 23, fill='#B28AB1')
            t = 'A Aline vai correr'; w = dr.textlength(t, font=B(22)) + 30
            sx = kx - w / 2
            pts = []
            for i in range(10):
                rr_ = 11 if i % 2 == 0 else 4.5
                a = (-90 + 36 * i) * 3.14159265 / 180
                pts.append((sx + 10 + rr_ * math.cos(a), y1 - 89 + rr_ * math.sin(a)))
            dr.polygon(pts, fill='#1D1220')
            dr.text((sx + 30, y1 - 103), t, font=B(22), fill='#1D1220')
        centro(dr, kx, y1 - 48, 'Confira a inscrição no radar', M(20), '#6B5A6E')
    else:
        off = round((1 - item['preco'] / item['de']) * 100) if item.get('de') and item['de'] > item['preco'] else 0
        centro(dr, kx, y0 + 50, f'-{off}%' if off else 'Radar indica', D(72) if off else D(44), '#1D1220')
        cab = ' · '.join(dict.fromkeys(x for x in [item.get('genero'), item.get('marca'), item.get('loja')] if x))
        centro(dr, kx, y0 + 172, cab.upper(), B(20), '#6B5A6E')
        yy = y0 + 210
        for l in quebra(dr, item['nome'], D(46), larg, 2):
            centro(dr, kx, yy, l, D(46), '#1D1220'); yy += 54
        yy += 16
        centro(dr, kx, yy, brl(item['preco']), D(70), '#B4501F'); yy += 86
        if off:
            de = 'de ' + brl(item['de']); f = M(28)
            centro(dr, kx, yy, de, f, '#6B5A6E')
            wd, wp = dr.textlength(de, font=f), dr.textlength('de ', font=f)
            dr.line((kx - wd / 2 + wp, yy + 19, kx + wd / 2, yy + 19), fill='#6B5A6E', width=3)
            yy += 46
        cond = ' · '.join(x for x in [('cupom ' + item['cupom']) if item.get('cupom') else None, item.get('condicao')] if x)
        if cond: centro(dr, kx, yy, quebra(dr, cond, B(22), larg, 1)[0], B(22), '#7A4E7D')
        centro(dr, kx, y1 - 48, 'Preço sujeito a alteração: confira na loja', M(19), '#6B5A6E')
    out = io.BytesIO(); im.save(out, 'JPEG', quality=80, optimize=True, progressive=True, subsampling=2)
    return out.getvalue()


# ---------- páginas ----------
CSS = ('*{box-sizing:border-box}body{margin:0;font-family:"Plus Jakarta Sans",system-ui,-apple-system,"Segoe UI",sans-serif;'
       'background:#F6F0F6 linear-gradient(180deg,#BBE3E5 0,#D9C1D9 360px,#F6F0F6 720px) no-repeat;color:#1D1220;padding:24px 16px 40px}'
       '.c{max-width:560px;margin:0 auto;display:flex;flex-direction:column;gap:14px}img{width:100%;height:auto;border-radius:18px;display:block}'
       'h1{font:800 28px/1.1 system-ui,sans-serif;margin:0}p{margin:0;color:#6B5A6E}'
       'a.b{display:block;text-align:center;padding:13px 18px;border-radius:999px;text-decoration:none;font-weight:700}'
       'a.p{background:#B28AB1;color:#1D1220}a.s{background:#fff;color:#7A4E7D;border:1.5px solid #B28AB1}'
       '.x{text-align:center;font-size:14px}.x a{color:#7A4E7D}.n{background:#FFF0DC;color:#9A5B00;padding:10px 14px;border-radius:14px;font-weight:600}')


def pagina(tipo, sl, titulo, desc, img, destino, ext_label, ext_link, ativo, titulo_busca=None, ld=None):
    url = SITE + tipo + '/' + sl + '/'
    e = html.escape
    # Só quem chega por um link compartilhado (?c=1) vai direto para o radar; quem vem do Google vê a página da prova.
    # O redirecionamento leva junto o ?c=1 e as marcações utm_ (o painel de métricas usa para separar links compartilhados e stories).
    redir = (f'<script>if(/[?&]c=1(&|$)/.test(location.search))location.replace("/"+location.search+"#{tipo}={sl}");</script>' if ativo else '')
    # Indexar só provas ativas; tênis (preço muda todo dia) e páginas encerradas ficam fora da busca.
    robots = 'index,follow,max-image-preview:large' if (ativo and tipo == 'prova') else 'noindex,follow'
    ldj = ('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>') if ld else ''
    aviso = '' if ativo else ('<p class="n">' + ('Essa prova já aconteceu ou saiu do radar.' if tipo == 'prova' else 'Essa oferta não está mais no radar. Veja as ofertas de hoje.') + '</p>')
    ext = f'<a class="b s" href="{e(ext_link)}" target="_blank" rel="noopener">{e(ext_label)}</a>' if (ativo and ext_link) else ''
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo_busca or titulo)} · Radar de Corrida</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Radar de Corrida da Aline">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{img}">
<meta property="og:image:secure_url" content="{SITE}{img}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(titulo)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#BBE3E5">
<link rel="icon" type="image/png" href="/favicon.png">
<style>{CSS}</style>
{ldj}
{redir}
</head>
<body>
<main class="c">
{aviso}
<img src="/{img}" alt="{e(titulo)}" width="1200" height="630">
<h1>{e(titulo)}</h1>
<p>{e(desc)}</p>
<a class="b p" href="/{destino}">Ver no Radar de Corrida da Aline</a>
{ext}
<p class="x"><a href="/calculadora-de-pace/">Calcule seu pace e a previsão de tempo para a prova</a></p>
</main>
</body>
</html>
'''


def evento(p, sl, img, desc):
    """Dados estruturados (schema.org SportsEvent) só com o que está no radar."""
    uf = p.get('uf') or 'RJ'
    cidade = p.get('cidade') or ('Rio de Janeiro' if uf == 'RJ' else '')
    end = {'@type': 'PostalAddress', 'addressRegion': uf, 'addressCountry': 'BR'}
    if cidade: end['addressLocality'] = cidade
    if p.get('local'): end['streetAddress'] = p['local']
    lugar = {'@type': 'Place', 'name': p.get('local') or cidade or uf, 'address': end}
    if p.get('lat') is not None and p.get('lng') is not None:
        lugar['geo'] = {'@type': 'GeoCoordinates', 'latitude': p['lat'], 'longitude': p['lng']}
    inicio = p['data'] + (f"T{p['hora']}:00-03:00" if re.fullmatch(r'\d{2}:\d{2}', p.get('hora') or '') else '')
    if p.get('a_confirmar'): inicio = p['data'][:7]  # data a confirmar pelo organizador: só o mês
    ev = {'@context': 'https://schema.org', '@type': 'SportsEvent', 'name': p['nome'], 'startDate': inicio,
          'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
          'eventStatus': 'https://schema.org/EventCancelled' if p.get('status') == 'cancelada' else 'https://schema.org/EventPostponed' if p.get('status') == 'adiada' else 'https://schema.org/EventScheduled',
          'sport': 'Corrida de rua', 'location': lugar, 'image': [SITE + img], 'description': desc, 'url': SITE + 'prova/' + sl + '/'}
    if p.get('link'): ev['offers'] = {'@type': 'Offer', 'url': p['link'], 'availability': 'https://schema.org/SoldOut' if p.get('status') == 'esgotada' else 'https://schema.org/InStock'}
    return ev


def sitemap(provas_ativas, hoje):
    urls = [(SITE, 'daily', '1.0', hoje), (SITE + 'calculadora-de-pace/', 'monthly', '0.9', None), (SITE + 'hyrox/', 'weekly', '0.9', None)]
    urls += [(SITE + 'prova/' + sl + '/', 'weekly', '0.6', None) for sl in sorted(provas_ativas)]
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, f, pr, lm in urls:
        linhas.append(f'  <url><loc>{html.escape(u)}</loc>' + (f'<lastmod>{lm}</lastmod>' if lm else '') + f'<changefreq>{f}</changefreq><priority>{pr}</priority></url>')
    linhas.append('</urlset>')
    (root / 'sitemap.xml').write_text('\n'.join(linhas) + '\n')


def capas_locais(provas, hoje):
    """Guarda no próprio site uma cópia (JPEG, até 1080 px de largura) da capa oficial de cada prova ativa.
    A arte de compartilhar a prova (story) só consegue usar imagens do próprio site; o mapa capas/auto/index.json
    liga o link original (campo "capa") ao arquivo local. Capas que falham ficam de fora (a arte sai sem capa).
    Arquivos de provas que saíram do radar são apagados. Não altera o index.html."""
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor
    pasta = root / 'capas' / 'auto'; pasta.mkdir(parents=True, exist_ok=True)
    mpath = pasta / 'index.json'
    antigo = json.loads(mpath.read_text()) if mpath.exists() else {}
    urls = sorted({p['capa'] for p in provas if p.get('data', '') >= hoje and re.match(r'https?://', p.get('capa') or '')
                   and not re.match(r'https?://(www\.)?radardecorrida\.com\.br/', p['capa'])})

    def baixa(u):
        nome = 'capas/auto/' + hashlib.sha1(u.encode()).hexdigest()[:16] + '.jpg'
        if (root / nome).exists(): return u, nome, False
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (RadarDeCorrida)'}), timeout=20)
            dados = r.read(12_000_000)
            im = Image.open(io.BytesIO(dados))
            im.load()
            if im.mode in ('RGBA', 'LA', 'P'):
                im = im.convert('RGBA'); f = Image.new('RGB', im.size, (255, 255, 255)); f.paste(im, mask=im.split()[-1]); im = f
            else:
                im = im.convert('RGB')
            if im.width < 200 or im.height < 120: return u, None, False
            if im.width > 1080: im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
            im.save(root / nome, 'JPEG', quality=82, optimize=True, progressive=True)
            return u, nome, True
        except Exception:
            return u, None, False

    mapa, novas, falhas = {}, 0, 0
    with ThreadPoolExecutor(8) as ex:
        for u, nome, nova in ex.map(baixa, urls):
            if nome: mapa[u] = nome; novas += nova
            else: falhas += 1
    usados = {pathlib.Path(n).name for n in mapa.values()}
    apagadas = 0
    for f in pasta.glob('*.jpg'):
        if f.name not in usados: f.unlink(); apagadas += 1
    if mapa != antigo or not mpath.exists():
        mpath.write_text(json.dumps(mapa, ensure_ascii=False, indent=0, sort_keys=True))
    print(f'capas: {len(mapa)} no site ({novas} novas, {apagadas} apagadas, {falhas} sem cópia)')


def arte_parceiro(m, cupom):
    """prévia 1200x630 do link do parceiro, no modelo do Kit Parceria v3."""
    import base64, io, urllib.request
    from PIL import ImageDraw, ImageChops, ImageEnhance
    W, H = 1200, 630
    im = Image.new('RGB', (W, H), '#1D1220')
    luz = Image.new('L', (W, H), 0); ImageDraw.Draw(luz).ellipse([-260, -250, 860, 760], fill=255)
    im.paste(Image.new('RGB', (W, H), '#5b3a61'), (0, 0), luz.filter(ImageFilter.GaussianBlur(130)))
    an = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(an)
    for r in range(90, 640, 90): d.ellipse([285 - r, 315 - r, 285 + r, 315 + r], outline=(178, 138, 177, 38), width=2)
    im.paste(an, (0, 0), an)
    aline = Image.open(root / 'hero.jpg').convert('L'); w = 430; k = max(w / aline.width, H / aline.height)
    aline = aline.resize((round(aline.width * k), round(aline.height * k)), Image.LANCZOS)
    x0, y0 = round((aline.width - w) * .6), round((aline.height - H) * .15); aline = aline.crop((x0, y0, x0 + w, y0 + H))
    masc = Image.new('L', (w, H), 0)
    for x in range(w): ImageDraw.Draw(masc).line([x, 0, x, H], fill=int(62 * min(1, x / (w * .6))))
    cor = Image.merge('RGB', [aline.point(lambda v, f=f: min(255, int(v * f))) for f in (1.0, .82, 1.02)])
    im.paste(cor, (W - w, 0), masc)
    d = ImageDraw.Draw(im)
    marca = Image.open(root / 'src' / 'kit-parceiro' / 'logo-horizontal.png').convert('RGBA'); mw = round(marca.width * 76 / marca.height); marca = marca.resize((mw, 76), Image.LANCZOS)
    d.rounded_rectangle([285 - mw // 2 - 30, 34, 285 + mw // 2 + 30, 134], 50, fill='#1D1220', outline='#5f4666', width=3)
    im.paste(marca, (285 - mw // 2, 46), marca)
    var = lambda nome, tam, peso: _var(nome, tam, peso)
    selo = (m.get('selo_kit') or ('NOVO PARCEIRO DO RADAR' if m.get('selo') == 'Novo' else 'PARCEIRO DO RADAR')).replace(' DE CORRIDA', '')
    fs = var('PlusJakartaSans-var.ttf', 22, 800); sw = d.textlength(selo, font=fs) + 76
    d.rounded_rectangle([285 - sw / 2, 156, 285 + sw / 2, 206], 25, fill='#B4501F')
    d.ellipse([285 - sw / 2 + 24, 175, 285 - sw / 2 + 36, 187], fill='#fff'); d.text((285 - sw / 2 + 48, 181), selo, font=fs, fill='#fff', anchor='lm')
    d.ellipse([285 - 176, 410 - 176, 285 + 176, 410 + 176], fill='#6f5175'); d.ellipse([285 - 162, 410 - 162, 285 + 162, 410 + 162], fill='#fff')
    logo = None
    try:
        u = m.get('logo') or ''
        if u.startswith('data:'): logo = Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1])))
        elif u.startswith('http'):
            logo = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read()))
    except Exception as e:
        print(f"logo de {m['nome']}: sem cópia ({e})")
    if logo is not None:
        logo = logo.convert('RGBA')
        if (m.get('logo') or '').startswith('http'): logo.save(root / 'og' / f"logo-{slug(m['nome'])}.png")
        plano = Image.new('RGB', logo.size, 'white'); plano.paste(logo, (0, 0), logo)
        bb = ImageChops.difference(plano, Image.new('RGB', logo.size, 'white')).convert('L').point(lambda v: 255 if v > 18 else 0).getbbox()
        if bb and plano.getpixel((1, 1)) == plano.getpixel((logo.width - 2, logo.height - 2)) and sum(plano.getpixel((1, 1))) > 730: logo = logo.crop(bb)
        p = logo.getpixel((1, 1)) if logo.getpixel((1, 1))[3] > 200 else (255, 255, 255, 0)
        d2 = 324
        disco = Image.new('RGBA', (d2, d2), (255, 255, 255, 255))
        if p[3] > 200 and sum(p[:3]) < 700 and m.get('logo_ajuste') != 'contain': k = max(d2 / logo.width, d2 / logo.height)
        else: k = min(243 / logo.width, 243 / logo.height, 308 / (logo.width ** 2 + logo.height ** 2) ** .5)
        lg = logo.resize((max(1, round(logo.width * k)), max(1, round(logo.height * k))), Image.LANCZOS)
        disco.paste(lg, ((d2 - lg.width) // 2, (d2 - lg.height) // 2), lg)
        mk = Image.new('L', (d2 * 4, d2 * 4), 0); ImageDraw.Draw(mk).ellipse([0, 0, d2 * 4, d2 * 4], fill=255)
        im.paste(disco.convert('RGB'), (285 - d2 // 2, 410 - d2 // 2), mk.resize((d2, d2), Image.LANCZOS))
    else:
        d.text((285, 410), m['nome'][0].upper(), font=var('Urbanist-var.ttf', 150, 800), fill='#7A4E7D', anchor='mm')
    # lado direito
    cx, larg = 830, 560
    tn = 82; f = var('Urbanist-var.ttf', tn, 800)
    while d.textlength(m['nome'], font=f) > larg and tn > 50: tn -= 4; f = var('Urbanist-var.ttf', tn, 800)
    nome = quebra(d, m['nome'], f, larg, 2)
    ff = var('PlusJakartaSans-var.ttf', 30, 600); frase = quebra(d, m.get('descricao') or 'Parceiro do Radar de Corrida', ff, larg, 3)
    pil = ('CUPOM ' + cupom) if cupom else (m.get('beneficio') or '').upper()
    alt = len(nome) * tn * 1.05 + 16 + len(frase) * 42 + (96 if pil else 0) + 70
    y = (H - alt) / 2
    for l in nome: d.text((cx, y), l, font=f, fill='#fff', anchor='ma'); y += tn * 1.05
    y += 16
    for l in frase: d.text((cx, y), l, font=ff, fill='#E9D6E8', anchor='ma'); y += 42
    if pil:
        fp = var('Urbanist-var.ttf', 32, 800); pw = d.textlength(pil, font=fp) + 60; y += 24
        d.rounded_rectangle([cx - pw / 2, y, cx + pw / 2, y + 60], 30, fill='#F7B58F'); d.text((cx, y + 30), pil, font=fp, fill='#1D1220', anchor='mm'); y += 72
    d.text((cx, y + 34), 'radardecorrida.com.br', font=var('PlusJakartaSans-var.ttf', 28, 700), fill='#F7B58F', anchor='ma')
    b = io.BytesIO(); im.save(b, 'JPEG', quality=90); return b.getvalue()


def _var(nome, tam, peso):
    f = ImageFont.truetype(str(FONTES / nome), tam); f.set_variation_by_axes([peso]); return f


def paginas_parceiros(d, man, novos_man):
    """/parceiro/<slug>/ com a prévia de cada parceiro, para o link compartilhado (desde 29/12/2026)."""
    pc = d.get('parceiros') or {}; ativos = set()
    for m in pc.get('marcas') or []:
        if m.get('oculto') or not m.get('link'): continue
        sl = slug(m['nome']); ativos.add(sl); img = f'og/parceiro-{sl}.jpg'
        cupom = (m.get('cupom') if 'cupom' in m else pc.get('cupom')) or next((c.get('cupom') for c in m.get('cupons') or []), '')
        chave = hashlib.sha1(json.dumps([2, m, cupom], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if man.get(img) != chave or not (root / img).exists(): (root / img).write_bytes(arte_parceiro(m, cupom))
        novos_man[img] = chave
        desc = ' · '.join(x for x in [m.get('descricao'), ('Cupom ' + cupom) if cupom else m.get('beneficio')] if x) + ' · Parceiro do Radar de Corrida.'
        pasta = root / 'parceiro' / sl; pasta.mkdir(parents=True, exist_ok=True)
        (pasta / 'index.html').write_text(pagina('parceiro', sl, m['nome'] + ' no Radar de Corrida', desc, img, f'#parceiro={sl}', 'Ir à loja', afil(m['link']), True))
    for pasta in sorted((root / 'parceiro').iterdir()):
        if pasta.name in ativos or not (pasta / 'index.html').exists(): continue
        (pasta / 'index.html').write_text('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=/#parceiros"><a href="/#parceiros">Veja os parceiros do Radar</a>')
    print(f'parceiros: {len(ativos)} páginas')


def main():
    s = (root / 'index.html').read_text()
    d = json.loads(re.search(r'<script id="radar-data" type="application/json">(.*?)</script>', s, re.S).group(1))
    from urllib.parse import urlsplit as _us
    for _m in ((d.get('parceiros') or {}).get('marcas') or []):
        if _m.get('link_param') and _m.get('link'):
            PARAM_SITE[re.sub(r'^www\.', '', _us(_m['link']).hostname or '')] = _m['link_param']
    perfil = d.get('perfil') or {}
    hoje = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).date().isoformat()
    ofertas_em = ''
    if d.get('ofertas_atualizado') or d.get('atualizado'):
        t = datetime.datetime.fromisoformat(d.get('ofertas_atualizado') or d['atualizado'])
        ofertas_em = t.strftime('%d/%m')
    og = root / 'og'; og.mkdir(exist_ok=True)
    manpath = og / 'manifest.json'
    man = json.loads(manpath.read_text()) if manpath.exists() else {}
    novos_man, gravadas, ativos = {}, 0, {'prova': set(), 'tenis': set()}

    provas = d.get('provas') or []
    for _p in provas:  # Ticket Sports só abre /e/<texto>--<id> (02/12/2026)
        _l = _p.get('link') or ''
        if 'ticketsports.com.br' in _l and not re.search(r'--\d{4,7}/?$', _l.split('?')[0]):
            _mm = re.search(r'(\d{4,7})/?(?:[?#].*)?$', _l)
            if _mm: _p['link'] = f"https://www.ticketsports.com.br/e/{slug(_p['nome'])[:60].rstrip('-') or 'evento'}--{_mm.group(1)}"
    ps = slugs(provas, prova_base, prova_extra)
    ofertas = achados_ativos(d)
    ts = slugs(ofertas, tenis_base, tenis_extra)
    itens = [('prova', p, sl) for p, sl in zip(provas, ps) if p['data'] >= hoje] + [('tenis', o, sl) for o, sl in zip(ofertas, ts)]

    for tipo, it, sl in itens:
        ativos[tipo].add(sl)
        img = f'og/{tipo}-{sl}.jpg'
        it_chave = {k: v for k, v in it.items() if k not in CAMPOS_CONTROLE}  # campos de controle não mudam a imagem
        chave = hashlib.sha1(json.dumps([VERSAO, it_chave, perfil.get('instagram'), hashlib.sha1((perfil.get('foto') or '').encode()).hexdigest(), ''], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if man.get(img) != chave or not (root / img).exists():
            (root / img).write_bytes(imagem(it, tipo, perfil, ofertas_em)); gravadas += 1
        novos_man[img] = chave
        if tipo == 'prova':
            y, m, dd = map(int, it['data'].split('-'))
            lugar = it.get('local') or ''
            if (it.get('uf') or 'RJ') != 'RJ': lugar = ', '.join(x for x in [lugar, (it.get('cidade') or '') + ' - ' + it['uf']] if x)
            partes = [it['a_confirmar'] + f' (previsão: {MESF[m - 1].lower()} de {y})' if it.get('a_confirmar') else f'{dd:02d} de {MESF[m - 1]} de {y}', lugar, it.get('distancias'), ST.get(it.get('status'))]
            desc = ' · '.join(x for x in partes if x) + ('. A Aline vai correr!' if it.get('aline') else '.') + ((f" Cupom da Aline na inscrição: {it['cupom']}." if str(it['cupom']).upper().startswith('AMARTINS') else f" Cupom do Radar na inscrição: {it['cupom']}.") if it.get('cupom') else '') + ' Achado no Radar de Corrida da Aline.'
            cidade = it.get('cidade') or ('Rio de Janeiro' if (it.get('uf') or 'RJ') == 'RJ' else '')
            tb = f"{it['nome']} – " + (f"{MESF[m - 1].lower()} de {y}, data a confirmar" if it.get('a_confirmar') else f"{dd} de {MESF[m - 1]} de {y}") + (f", {cidade}" if cidade else '')
            html_ = pagina('prova', sl, it['nome'], desc, img, f'#prova={sl}', 'Ver inscrição', it.get('link'), True, tb, evento(it, sl, img, desc))
        else:
            off = round((1 - it['preco'] / it['de']) * 100) if it.get('de') and it['de'] > it['preco'] else 0
            titulo = f"{it['nome']} por {brl(it['preco'])}" + (f" (-{off}%)" if off else '')
            cond = ' · '.join(x for x in [('cupom ' + it['cupom']) if it.get('cupom') else None, it.get('condicao')] if x)
            desc = ' · '.join(x for x in [it.get('categoria') if it.get('categoria') not in (None, 'Tênis') else None, it.get('genero')] if x) + (f" · de {brl(it['de'])} por {brl(it['preco'])}" if off else f" · {brl(it['preco'])}") + f" na {it['loja']}" + (f' ({cond})' if cond else '') + '. Achado no Radar de Corrida da Aline.'
            html_ = pagina('tenis', sl, titulo, desc, img, f'#tenis={sl}', 'Ver na loja', afil(it.get('link') or ''), True)
        pasta = root / tipo / sl; pasta.mkdir(parents=True, exist_ok=True)
        (pasta / 'index.html').write_text(html_)

    # páginas de itens que saíram do radar: continuam no ar, com aviso e sem redirecionar
    encerradas = 0
    for tipo in ('prova', 'tenis'):
        base = root / tipo
        if not base.exists(): continue
        for pasta in sorted(base.iterdir()):
            if not pasta.is_dir() or pasta.name in ativos[tipo]: continue
            f = pasta / 'index.html'
            if not f.exists(): continue
            atual = f.read_text()
            if 'location.replace' not in atual and 'noindex' in atual: continue  # já encerrada
            img = f'og/{tipo}-{pasta.name}.jpg'
            if (root / img).exists(): novos_man[img] = man.get(img, '')
            tit = html.unescape(re.search(r'<meta property="og:title" content="([^"]*)"', atual).group(1))
            desc = html.unescape(re.search(r'<meta property="og:description" content="([^"]*)"', atual).group(1))
            f.write_text(pagina(tipo, pasta.name, tit, desc, img, f'#{"provas" if tipo == "prova" else "tenis"}', '', None, False))
            encerradas += 1
    for img in man:
        if img not in novos_man and (root / img).exists(): novos_man[img] = man[img]  # imagens de páginas encerradas
    try:
        paginas_parceiros(d, man, novos_man)
    except Exception as e:
        print(f'parceiros: ERRO ({e}); páginas geradas normalmente')
    sitemap(ativos['prova'], hoje)
    manpath.write_text(json.dumps(novos_man, ensure_ascii=False, indent=0, sort_keys=True))
    print(f'páginas: {len(ativos["prova"])} provas, {len(ativos["tenis"])} tênis; imagens novas/alteradas: {gravadas}; encerradas agora: {encerradas}')
    # cópia local das capas das provas (para a arte de compartilhar); um erro aqui não impede o resto
    try:
        capas_locais(provas, hoje)
    except Exception as e:
        print(f'capas: ERRO ({e}); páginas geradas normalmente')
    # carrossel "Provas do fim de semana no Rio" (Modo Aline e e-mail de quinta); um erro aqui não impede o resto
    try:
        import carrossel
        carrossel.main()
    except Exception as e:
        print(f'carrossel: ERRO ({e}); páginas geradas normalmente')
    # carrossel "Provas do mês no Rio e em São Paulo" (Modo Aline; feed e story); um erro aqui não impede o resto
    try:
        import carrossel_mes
        carrossel_mes.main()
    except Exception as e:
        print(f'carrossel: ERRO no carrossel do mês ({e}); páginas geradas normalmente')


if __name__ == '__main__':
    main()
