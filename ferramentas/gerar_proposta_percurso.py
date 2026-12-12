"""Gera /corrida/proposta/ e /percurso/proposta/ (cópias de teste, noindex) a partir das páginas no ar,
aplicando a proposta de PAGINAS-DE-VENDA-E-DIVULGACAO.md (11/12/2026). Preços não mudam."""
import re, sys
CFG = {
 'corrida': dict(lead="Seu boneco corre o trajeto da prova na sua cor, com o seu tempo oficial e a sua foto. Vertical, pronto para postar.",
                 preco="24,90", link="/corrida/enviar/?tipo=individual&amp;inicio=1", abaixo="Dupla e grupo: veja abaixo",
                 opcoes='<h2 class="sec">Versão no mapa da prova</h2>'),
 'percurso': dict(lead="Seu resultado oficial vira vídeo: as 8 corridas e as 8 estações, com o seu tempo e a sua colocação em cada uma.",
                 preco="29,90", link="/video/?tipo=individual&inicio=1", abaixo="Dupla, quarteto e amigos: veja abaixo",
                 opcoes='<h2 class="sec">Escolha o seu vídeo</h2>'),
}
CSS = """
.prod.top{border:2px solid var(--hot);grid-template-columns:150px 1fr;margin-top:22px;padding:14px}
.prod.top .pv{border:0}.prod.top .de{font-size:11px;letter-spacing:3px;color:var(--muted);font-weight:700;text-transform:uppercase}
.prod.top .pr{font-size:40px;margin:2px 0 10px}.prod.top ul.ok{gap:7px;margin-bottom:6px}.prod.top ul.ok li{font-size:13.5px;padding-left:22px}
.prod.top ul.ok li:before{width:12px;height:12px}.prod.top ul.ok li:first-child{color:var(--ink);font-weight:700}
.prod.top .mini{margin-top:8px}
.precisa+.precisa{margin-top:16px!important}
.barra{position:fixed;left:0;right:0;bottom:0;z-index:20;background:rgba(12,11,15,.94);backdrop-filter:blur(8px);border-top:1px solid var(--line);transform:translateY(110%);transition:transform .25s}
.barra.on{transform:none}.barra>div{max-width:560px;margin:0 auto;padding:10px 18px calc(10px + env(safe-area-inset-bottom));display:flex;align-items:center;gap:14px}
.barra small{display:block;font-size:10px;letter-spacing:2px;color:var(--muted);font-weight:700;text-transform:uppercase}
.barra b{font:700 26px Outfit,sans-serif}.barra b sup{font-size:12px;margin-right:2px}.barra .btn{margin:0;flex:1;padding:14px;text-decoration:none;font-size:16px}
body{padding-bottom:84px}
.risco{border-color:#3a3040}.risco ul.ok li:before{border-radius:50%}
"""
def card(c):
    return f'''<div class="prod top" data-pos="cartao-topo"><div><div class="pv"><video src="topo.mp4" poster="topo.jpg" autoplay muted loop playsinline></video></div></div>
<div><div class="de">A partir de</div><div class="pr"><sup>R$</sup>{c['preco']}</div><ul class="ok"><li>Entrega em até 48 h</li><li>Pix ou cartão</li><li>Paga só no final</li></ul>
<a class="btn" href="{c['link']}" data-plano="individual">Montar meu vídeo</a><div class="mini">{c['abaixo']}</div></div></div>
'''
def gera(nome):
    c = CFG[nome]; s = open(f'{nome}/index.html', encoding='utf-8').read()
    s = s.replace('src="v/', 'src="../v/').replace('poster="v/', 'poster="../v/').replace('href="v/', 'href="../v/')
    s = s.replace('<meta name="robots" content="noindex">', '<meta name="robots" content="noindex,nofollow">')
    if 'noindex' not in s: s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">', 1)
    s = s.replace('</style>', CSS + '</style>', 1)
    # 1. texto do topo
    s, n = re.subn(r'<p class="lead">.*?</p>', f'<p class="lead">{c["lead"]}</p>', s, count=1); assert n
    # 3. fluxo + precisa (recortados) ; 4. reels sai ; 6. como funciona em 1 minuto (recortado)
    m = re.search(r'\n<div class="fluxo">.*?(?=\n<div class="hero"><video id="hv")', s, re.S); assert m
    fluxo = m.group(0).replace(' style="margin-top:-6px"', ''); s = s.replace(m.group(0), '', 1)
    m = re.search(r'\n<div class="hero"><video id="hv".*?</div>', s, re.S); assert m; s = s.replace(m.group(0), '', 1)
    m = re.search(r'\n<h2 class="sec">Como funciona, em 1 minuto</h2>\n<div class="hero".*?</div>', s, re.S); assert m
    umin = m.group(0); s = s.replace(umin, '', 1)
    # 2. cartão de compra logo abaixo do texto, depois fluxo/precisa ; 5. opções logo depois (já são as próximas)
    lead_end = s.index('</p>', s.index('<p class="lead">')) + 4
    s = s[:lead_end] + '\n' + card(c) + fluxo.strip() + '\n' + s[lead_end:]
    # 6. "Como funciona, em 1 minuto" junto do cartão "Como funciona"
    i = s.index('<div class="card"><h2>Como funciona</h2>'); j = s.index('</ul></div>', i) + len('</ul></div>')
    s = s[:j] + umin.replace('<h2 class="sec">', '<h2 class="sec" style="margin-top:6px">', 1) + s[j:]
    # 8. Sem risco antes das dúvidas
    risco = '''<div class="card risco"><h2>Sem risco</h2><ul class="ok">
<li><b>Tempo e colocação vêm do resultado oficial</b>: os números do vídeo são os da prova.</li>
<li><b>Algum dado saiu errado por falha nossa? A gente corrige e reenvia sem custo.</b></li>
<li><b>Feito pelo Radar de Corrida</b>, que acompanha as provas do Brasil todo dia.</li>
</ul></div>

'''
    s = s.replace('<div class="card"><h2>Dúvidas</h2>', risco + '<div class="card"><h2>Dúvidas</h2>', 1)
    # hidratação (corrida)
    s = s.replace(', com largada, retorno, placas de quilômetro e postos de hidratação', ', com largada, retorno e placas de quilômetro')
    s = s.replace('com o retorno e os postos de hidratação', 'com o retorno e as placas de quilômetro')
    assert 'hidrata' not in s.lower(), 'sobrou hidratação'
    # 7. barra fixa
    barra = f'''<div class="barra" id="barra"><div><div><small>A partir de</small><b><sup>R$</sup>{c['preco']}</b></div><a class="btn" href="{c['link']}" data-plano="individual" data-pos="barra-fixa">Montar meu vídeo</a></div></div>
<script>(function(){{var t=document.querySelector('.prod.top'),b=document.getElementById('barra');new IntersectionObserver(function(e){{b.classList.toggle('on',!e[0].isIntersecting&&e[0].boundingClientRect.top<0);}}).observe(t);}})();</script>
'''
    s = s.replace('<script src="/video/metricas.js', barra + '<script src="/video/metricas.js', 1)
    # script do som do reels (hv) não existe mais
    s = re.sub(r'<script>\nconst hv=document.getElementById\("hv"\).*?</script>\n', '<script>document.querySelectorAll(".pv video[controls]").forEach(v=>v.addEventListener("play",()=>document.querySelectorAll("video[controls]").forEach(o=>{if(o!==v)o.pause();})));</script>\n', s, count=1, flags=re.S)
    assert 'getElementById("hv")' not in s
    open(f'{nome}/proposta/index.html', 'w', encoding='utf-8').write(s)
    print(nome, 'ok', len(s))
for n in (sys.argv[1:] or CFG): gera(n)
