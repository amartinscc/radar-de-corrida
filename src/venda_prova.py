#!/usr/bin/env python3
"""Página de venda por prova (Leandro, 27/12/2026): compra primeiro, preenche depois.
Uso: python3 src/venda_prova.py            -> gera corrida/p/<slug>/index.html para cada prova de PROVAS
Cada prova precisa do vídeo de exemplo em corrida/p/<slug>/exemplo.mp4 (+ exemplo.jpg), feito pelo robô com o
mapa daquela prova e as 3 fotos de exemplo da Aline. Só entram provas com mapa no acervo (regra do Leandro)."""
import html, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKOUT = "https://pay.kiwify.com.br/XrkgUgH"   # Corrida individual R$ 9,90 (preço de lançamento sem data de fim)

PROVAS = [
    {"slug": "rio-maravilha-seasons", "acervo": "rio-maravilha-seasons-2026", "nome": "Rio Maravilha Seasons",
     "local": "Aterro do Flamengo · Rio de Janeiro", "pergunta": "Correu a Rio Maravilha?"},
    {"slug": "teatro-amazonas", "acervo": "corrida-do-teatro-amazonas-2026", "nome": "Corrida do Teatro Amazonas",
     "local": "Largo de São Sebastião · Manaus", "pergunta": "Correu no Teatro Amazonas?"},
]

def logo():
    s = open(os.path.join(RAIZ, "corrida/proposta/index.html"), encoding="utf-8").read()
    m = re.search(r'<div class="top"><a href="/"><img src="(data:image/webp;base64,[^"]+)"', s)
    return m.group(1) if m else "/favicon.png"

TPL = open(os.path.join(RAIZ, "src/venda_prova.html"), encoding="utf-8").read()

def gera(p, acervo, lg):
    c = acervo.get(p["acervo"])
    if not c: sys.exit(f"sem mapa no acervo: {p['acervo']}")
    dists = ", ".join(c["provas"])
    rep = {"{{NOME}}": html.escape(p["nome"]), "{{PERGUNTA}}": html.escape(p["pergunta"]), "{{LOCAL}}": html.escape(p["local"]),
           "{{DISTS}}": html.escape(dists), "{{ACERVO}}": p["acervo"], "{{CHECKOUT}}": CHECKOUT, "{{LOGO}}": lg,
           "{{SLUG}}": p["slug"]}
    out = TPL
    for k, v in rep.items(): out = out.replace(k, v)
    d = os.path.join(RAIZ, "corrida/p", p["slug"]); os.makedirs(d, exist_ok=True)
    if not os.path.exists(os.path.join(d, "exemplo.mp4")): print("AVISO: falta exemplo.mp4 em", d)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(out)
    print("ok", d)

if __name__ == "__main__":
    ac = {c["id"]: c for c in json.load(open(os.path.join(RAIZ, "video/acervo.json"), encoding="utf-8"))["corridas"]}
    lg = logo()
    for p in PROVAS: gera(p, ac, lg)
