"""Versões em inglês e espanhol do vídeo do percurso HYROX (Leandro, 21/12/2026).
Gera /en/ e /es/ (página de venda) e /en/video/ e /es/video/ (formulário) a partir das páginas em português
percurso/proposta/index.html e video/index.html, e o tradutor video/i18n.js (dicionário em src/intl_dic.py).
Rodar de novo sempre que mudar uma das páginas em português: python3 src/intl.py
Preços e checkouts de cada idioma: IDIOMAS abaixo (produtos em USD na Kiwify, com conversão automática de moeda)."""
import json, os, re, sys
AQ = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQ)
sys.path.insert(0, AQ); from intl_dic import D, P, W

IDIOMAS = {
    "en": {"precos": {"individual": ["7noGJqU", 9.9], "dupla": ["MSvZA1y", 14.9], "quarteto": ["DsaRIFX", 19.9]}, "html": "en"},
    # espanhol mais barato (América Latina; Kiwify exige mínimo de US$ 5,00) — Leandro, 21/12/2026
    "es": {"precos": {"individual": ["H7TJExo", 5.0], "dupla": ["z6ME5P2", 7.9], "quarteto": ["ZyYLhev", 9.9]}, "html": "es"},
}
ES = os.environ.get("ES_PRECOS")   # ex.: "COD1:4.9,COD2:7.9,COD3:9.9" (individual, dobles, relevos)
if ES:
    c = [x.split(":") for x in ES.split(",")]
    IDIOMAS["es"] = {"precos": {t: [k, float(v)] for t, (k, v) in zip(("individual", "dupla", "quarteto"), c)}, "html": "es"}

def usd(v): return f"{v:.2f}"

# ---------- tradutor (i18n.js) ----------
dic = {"en": {}, "es": {}}
for pt, en, es in D:
    k = " ".join(pt.split()); dic["en"][k] = en; dic["es"][k] = es
pad = {"en": [[a, b] for a, b, c in P], "es": [[a, c] for a, b, c in P]}
wds = W
js = r"""/* Tradução das páginas do vídeo do percurso (inglês e espanhol). GERADO por src/intl.py: não editar à mão. */
(function () {
  var L = (window.RADAR_LANG || document.documentElement.lang || "pt").slice(0, 2);
  if (L !== "en" && L !== "es") return;
  window.RADAR_MOEDA = "USD";
  var DIC = __DIC__, PAD = __PAD__, WDS = __WDS__;
  var D = DIC[L], P = PAD[L].map(function (p) { return [new RegExp(p[0]), p[1]]; });
  function norm(s) { return String(s).replace(/\s+/g, " ").trim(); }
  function tr(s) {
    var k = norm(s); if (!k) return null;
    if (Object.prototype.hasOwnProperty.call(D, k)) return D[k];
    for (var i = 0; i < P.length; i++) if (P[i][0].test(k)) { var r = k.replace(P[i][0], P[i][1]); if (/camisa/.test(k)) r = r.replace(/[A-Za-zÀ-ú]+/g, function (w) { return WDS[L][w] || w; }); return r; }
    return null;
  }
  function txt(n) {
    if (n.__rt === n.nodeValue) return;
    var v = n.nodeValue, t = tr(v);
    if (t != null && t !== norm(v)) n.nodeValue = v.match(/^\s*/)[0] + t + v.match(/\s*$/)[0];
    n.__rt = n.nodeValue;
  }
  var AT = ["placeholder", "title", "aria-label", "alt"];
  function at(e) { if (!e.getAttribute) return; AT.forEach(function (a) { var v = e.getAttribute(a); if (v) { var t = tr(v); if (t != null && t !== v) e.setAttribute(a, t); } }); }
  function walk(r) {
    if (r.nodeType === 3) return txt(r);
    if (r.nodeType !== 1 || /^(SCRIPT|STYLE|TEXTAREA)$/.test(r.tagName)) return;
    at(r); for (var c = r.firstChild; c; c = c.nextSibling) walk(c);
  }
  new MutationObserver(function (ms) { ms.forEach(function (m) {
    if (m.type === "characterData") txt(m.target); else if (m.type === "attributes") at(m.target); else m.addedNodes.forEach(walk);
  }); }).observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: AT });
  function tudo() { walk(document.body); var t = tr(document.title); if (t) document.title = t; }
  if (document.readyState !== "loading") tudo(); else document.addEventListener("DOMContentLoaded", tudo);
  var al = window.alert; window.alert = function (m) { var t = tr(m); return al.call(window, t != null ? t : m); };
  var fe = window.fetch; window.fetch = function (u, o) {   // o pedido leva o idioma (e-mail e vídeo no idioma do cliente)
    try { if (o && typeof o.body === "string" && o.body.indexOf('"acao":"enviar"') >= 0) { var d = JSON.parse(o.body); d.idioma = L; o = Object.assign({}, o, { body: JSON.stringify(d) }); } } catch (e) {}
    return fe.apply(this, [u, o]);
  };
})();
"""
js = js.replace("__DIC__", json.dumps(dic, ensure_ascii=False)).replace("__PAD__", json.dumps(pad, ensure_ascii=False)).replace("__WDS__", json.dumps(wds, ensure_ascii=False))
open(os.path.join(RAIZ, "video", "i18n.js"), "w", encoding="utf-8").write(js)

def cabeca(h, lang):
    h = re.sub(r'<html lang="[^"]*"', f'<html lang="{lang}"', h, count=1)
    return h.replace("<head>", f'<head><script>window.RADAR_LANG="{lang}";</script><script src="/video/i18n.js?v=20261221"></script>', 1)

for lang, cfg in IDIOMAS.items():
    pr = cfg["precos"]
    # ---------- página de venda ----------
    h = open(os.path.join(RAIZ, "percurso", "proposta", "index.html"), encoding="utf-8").read()
    h = cabeca(h, lang)
    if lang == "es":   # Espanha recebe a versão em inglês (regra do Leandro, 21/12/2026): o preço menor do espanhol é para a América Latina
        h = h.replace("<head>", '<head><script>try{if(/^(Europe\\/Madrid|Atlantic\\/Canary|Africa\\/Ceuta)$/.test(Intl.DateTimeFormat().resolvedOptions().timeZone))location.replace("/en/"+location.search+location.hash);}catch(e){}</script>', 1)
    for ex in ("individual", "dupla", "quarteto"):   # vídeos de exemplo gerados no idioma (percurso/v/av-<tipo>-<idioma>.mp4)
        h = h.replace(f'src="../v/av-{ex}.mp4" poster="../v/av-{ex}.jpg"', f'src="/percurso/v/av-{ex}-{lang}.mp4" poster="/percurso/v/av-{ex}-{lang}.jpg"')
    h = h.replace('<video src="topo.mp4" poster="topo.jpg"', f'<video src="/percurso/v/av-individual-{lang}.mp4" poster="/percurso/v/av-individual-{lang}.jpg"')
    h = re.sub(r'<h2 class="sec"[^>]*>Como funciona, em 1 minuto</h2>\n<div class="hero"[^\n]*</div>\n', "", h)   # vídeo explicativo só em português
    assert "em 1 minuto" not in h and "topo.mp4" not in h, lang + ": sobrou vídeo em português"
    h = h.replace('src="../v/', 'src="/percurso/v/').replace('poster="../v/', 'poster="/percurso/v/')
    h = h.replace("../v/avatares.webp", "/percurso/v/avatares.webp")
    i0 = h.index('<h2 class="sec">Grupo de amigos</h2>'); i1 = h.index('<div class="card"><h2>O que vem no seu vídeo</h2>')
    h = h[:i0] + "\n" + h[i1:]                                   # grupo de amigos: só em português por enquanto
    h = re.sub(r'<details open><summary>Fiz individual e também dupla ou quarteto\. Dá para juntar\?</summary>.*?</details>\n?', "", h, flags=re.S)
    for t, nome in (("individual", "Individual"), ("dupla", "Dupla"), ("quarteto", "Quarteto")):
        h = re.sub(r'(<h3>' + nome + r'</h3><div class="pr">)<s class="antes">R\$ [\d,]+</s><sup>R\$</sup>[\d,]+', r'\1<sup>US$</sup>' + usd(pr[t][1]), h)
    h = h.replace('<b><sup>R$</sup>9,90</b>', '<b><sup>US$</sup>' + usd(pr["individual"][1]) + '</b>')
    h = re.sub(r'<div class="pr"><sup>R\$</sup>[\d,]+</div>', '<div class="pr"><sup>US$</sup>' + usd(pr["individual"][1]) + '</div>', h)
    h = h.replace('href="/video/?', f'href="/{lang}/video/?')
    assert "R$" not in re.sub(r"<script[\s\S]*?</script>", "", h), lang + ": sobrou R$ na página de venda"
    os.makedirs(os.path.join(RAIZ, lang), exist_ok=True)
    open(os.path.join(RAIZ, lang, "index.html"), "w", encoding="utf-8").write(h)
    # ---------- formulário ----------
    v = open(os.path.join(RAIZ, "video", "index.html"), encoding="utf-8").read()
    v = cabeca(v, lang)
    a = re.search(r'const PRECO = \{ individual: \["\w+", [\d.]+, "Individual"\], dupla: \["\w+", [\d.]+, "Dupla"\], quarteto: \["\w+", [\d.]+, "Quarteto"\] \}\[tipo\];', v)
    assert a, "PRECO não encontrado no formulário"
    v = v.replace(a.group(0), 'const PRECO = { individual: ["%s", %s, "Individual"], dupla: ["%s", %s, "Dupla"], quarteto: ["%s", %s, "Quarteto"] }[tipo];' % (
        pr["individual"][0], pr["individual"][1], pr["dupla"][0], pr["dupla"][1], pr["quarteto"][0], pr["quarteto"][1]))
    v = v.replace('href="/percurso/', f'href="/{lang}/').replace('href="/percurso"', f'href="/{lang}/"')
    os.makedirs(os.path.join(RAIZ, lang, "video"), exist_ok=True)
    open(os.path.join(RAIZ, lang, "video", "index.html"), "w", encoding="utf-8").write(v)
    print(lang, "ok")
