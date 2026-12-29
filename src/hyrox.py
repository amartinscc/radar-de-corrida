# Gera hyrox/index.html (Radar Hyrox) a partir de src/hyrox-template.html, reaproveitando do radar principal
# (src/template.html e index.html): o CSS inteiro, as abas redondas, o mapa dos estados (STATES) e a aba Treine comigo.
# Uso: python3 src/hyrox.py   (rodar de novo quando mudar o visual do radar principal ou a assessoria)
import json, re, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
t = (root / 'src' / 'template.html').read_text()
idx = (root / 'index.html').read_text()
data = json.loads(re.search(r'<script id="radar-data" type="application/json">(.*?)</script>', idx, re.S).group(1))

css = t[t.index('<style>') + len('<style>'):t.index('</style>')]
states = re.search(r'const STATES = (\{.*?\});\n', t).group(1)

def tab(id_):
    return re.search(r'    <button class="tab" role="tab" id="' + id_ + r'".*?</button>\n', t).group(0)
tabs = tab('tab-provas').replace('<span class="lb">Provas</span>', '<span class="lb">Radar</span>')
# 23/11/2026: mesma ordem do radar principal: Radar, Tênis, Parceiros, Achados (vira Black até BLACK_ATE), Treine comigo
tabs += tab('tab-calc')
tabs += tab('tab-roupas')
tabs += tab('tab-tenis')
tabs += tab('tab-black')
tabs += tab('tab-treino')
tabs = re.sub(r'<span class="c" id="c-(provas|tenis|roupas|calc)"></span>', '<span class="c"></span>', tabs)
tabs = tabs.replace('<span class="lb">Parceiros</span>', '<span class="lb">Parceiros</span>')

i = t.index('<section class="tr-soon"')
# até o fim do painel Treine comigo (o bloco de newsletter "treine" saiu do radar principal; antes o corte era nele)
_fim = t.find('<div class="news" data-origem="treine"', i)
if _fim < 0: _fim = t.index('\n  </div>', i)
treino_html = '    ' + t[i:_fim].rstrip() + '\n'
j = t.index('  // assessoria (prévia)')
treino_js = t[j:t.index('  // compartilhar nos stories', j)]

# parceiros do Radar Hyrox (ordem da aba): logo do cadastro do radar principal + texto próprio do Hyrox
PARC_HX = [('Puma', 'Parceira oficial do HYROX', 'Tênis, roupas e acessórios da linha PUMA × HYROX.', 'https://br.puma.com/'),
           ('Amazon', 'Parceira oficial do HYROX', 'Tênis, relógios, suplementos e equipamentos para treinar e competir no HYROX, com entrega rápida.', 'https://www.amazon.com.br/'),
           ('Decathlon', 'Loja parceira', 'Tênis de treino, kettlebell, corda, luvas e roupas para treinar HYROX, com preço de Decathlon.', 'https://www.decathlon.com.br/')]
_mk = {m['nome']: m for m in data['parceiros']['marcas']}
_cg = data['parceiros'].get('cupom') or ''
def _arte(n, tx):
    m = _mk[n]; cup = m.get('cupom', _cg) if 'cupom' in m else _cg
    return {'slug': re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-'), 'nome': n, 'frase': tx, 'logo': m.get('logo', ''), 'ajuste': m.get('logo_ajuste'), 'cupom': 'CUPOM ' + cup if cup else '', 'selo': 'PARCEIRO DO RADAR'}
arte_parc = t[t.index('  // [arte-parceiro]'):t.index('  // [/arte-parceiro]')]
parc_hx = [{'nome': n, 'arte': _arte(n, tx), 'selo': sl, 'texto': tx, 'loja': lj, 'logo': _mk[n].get('logo', '')} for n, sl, tx, lj in PARC_HX if n in _mk and not _mk[n].get('oculto')]
# vitrine "Melhores do momento" da aba Tênis: os modelos HYROX e CrossFit do ranking do radar principal (campo manual ranking_tenis)
_rk = data.get('ranking_tenis') or {}
_rk_mod = [m for m in (_rk.get('modelos') or []) if m.get('modalidade') in ('HYROX', 'CrossFit')]
_rk_fontes = [f for f in (_rk.get('fontes') or []) if any(m.get('fonte') == f.get('id') for m in _rk_mod)]
# (sem copiar ofertas do radar principal: o preço ficaria velho; a vitrine usa só os tênis do hyrox/achados.json, atualizados pela tarefa do Radar Hyrox)
dados = {'perfil': {'instagram': (data.get('perfil') or {}).get('instagram', 'amartinscc')},
         'assessoria': data.get('assessoria') or {}, 'treino_em_breve': data.get('treino_em_breve'),
         'ranking': {'fontes': _rk_fontes, 'modelos': _rk_mod}}

h = (root / 'src' / 'hyrox-template.html').read_text()

# links de afiliada, Modo Aline (senha) e "Meus links de loja": os mesmos do radar principal
ai = t.index('  const AFIL = {amazon'); aj = t.index('  const temAfil', ai)
afil_js = re.sub(r"  const PARAM_SITE = .*?\n", "  const PARAM_SITE = {};\n", t[ai:aj]).rstrip()
adm_hash = re.search(r"const ADM_HASH = '([0-9a-f]{64})';", t).group(1)
di = t.index('  // == destaques: carrossel (início)'); destaques_js = t[di:t.index('  // == destaques: carrossel (fim) ==', di)].rstrip()
li = t.index('  // Meus links de loja'); tela_links = t[li:t.index('  function menuAdm(){', li)].rstrip()

# SEO: dados estruturados gerados do FAQ visível (perguntas e respostas sempre iguais às da página)
import html as _html
def _txt(x): return _html.unescape(re.sub(r'<[^>]+>', '', x)).strip()
faq = [{'@type': 'Question', 'name': _txt(q), 'acceptedAnswer': {'@type': 'Answer', 'text': _txt(r)}}
       for q, r in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', h[h.index('id="o-que-e-hyrox"'):], re.S)]
assert len(faq) >= 8, 'FAQ do Hyrox não encontrado'
URL = 'https://radardecorrida.com.br/hyrox/'
ld = {'@context': 'https://schema.org', '@graph': [
    {'@type': 'WebPage', '@id': URL, 'url': URL, 'name': 'Radar Hyrox da Aline', 'inLanguage': 'pt-BR',
     'description': 'O que é HYROX, as 8 estações, categorias e pesos, provas oficiais, simulados e aulões no Brasil e onde treinar.',
     'about': {'@type': 'Thing', 'name': 'HYROX'}, 'image': URL + 'og.jpg',
     'author': {'@type': 'Person', 'name': 'Aline Martins', 'url': 'https://www.instagram.com/amartinscc/'},
     'isPartOf': {'@type': 'WebSite', 'name': 'Radar de Corrida', 'url': 'https://radardecorrida.com.br/'}},
    {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Radar de Corrida', 'item': 'https://radardecorrida.com.br/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Radar Hyrox', 'item': URL}]},
    {'@type': 'FAQPage', 'mainEntity': faq}]}
jsonld = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>'
for k, v in {'__MAIN_CSS__': css, '__TABS__': tabs.rstrip('\n'), '__TREINO_HTML__': treino_html.rstrip('\n'),
             '__TREINO_JS__': treino_js.rstrip('\n'), '__ARTE_PARCEIRO__': arte_parc.rstrip('\n'), '__STATES__': states,
             '__DATA__': json.dumps(dados, ensure_ascii=False), '__JSONLD__': jsonld, '__AFIL_JS__': afil_js, '__ADM_HASH__': adm_hash, '__TELA_LINKS__': tela_links, '__DESTAQUES_JS__': destaques_js, '__PARC_HYROX__': json.dumps(parc_hx, ensure_ascii=False).replace('</', '<\\/')}.items():
    assert k in h, k
    h = h.replace(k, v)
(root / 'hyrox' / 'index.html').write_text(h)
print('hyrox/index.html:', len(h), 'bytes')
