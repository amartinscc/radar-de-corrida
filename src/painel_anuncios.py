#!/usr/bin/env python3
"""Painel dos anúncios do Radar (radardecorrida.com.br/painel/anuncios/).

Junta três fontes e grava painel/anuncios/dados.json CIFRADO (AES-GCM, chave tirada da senha por PBKDF2).
O repositório é público: nada sai em texto aberto. A senha e a lista de campanhas ficam só no PC do Leandro
(pasta do robô, painel-anuncios/), nunca no repositório.

Uso:
  python3 src/painel_anuncios.py --campanhas campanhas.json --posthog posthog.txt --vendas vendas.json \
      --senha-arquivo senha.txt [--agora "2026-12-19 05:10"]

  campanhas.json : lista de campanhas com os números do Gerenciador de Anúncios (ver campos em CAMPOS_META).
  posthog.txt    : saída da consulta src/painel_anuncios.sql (texto com |).
  vendas.json    : saída do src/painel_anuncios_vendas.js (sem dados pessoais).
"""
import argparse, base64, json, os, re, secrets, sys
from datetime import datetime, timedelta, timezone
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SAIDA = os.path.join(os.path.dirname(__file__), "..", "painel", "anuncios", "dados.json")
ITER = 210000
EVENTOS = {"$pageview": "visitas", "montar_clique": "montar", "formulario_inicio": "formulario",
           "formulario_envio": "enviou", "ida_pagamento": "pagamento"}
CAMPOS_META = ["status", "gasto", "impressoes", "alcance", "cliques_link", "cpc", "ctr", "atualizado"]
FMT = "%Y-%m-%d %H:%M"


def dt(s):
    s = (s or "").strip()[:16]
    return datetime.strptime(s + (" 00:00" if len(s) == 10 else ""), FMT)


def le_posthog(caminho):
    linhas = []
    for ln in open(caminho, encoding="utf-8"):
        p = [x.strip() for x in ln.rstrip("\n").split("|")]
        if len(p) < 5 or p[0] in ("hora", "") or not re.match(r"\d{4}-\d\d-\d\d \d\d:\d\d", p[0]):
            continue
        linhas.append({"hora": dt(p[0]), "campanha": p[1], "evento": p[2],
                       "total": int(p[3] or 0), "sessoes": int(p[4] or 0)})
    if not linhas:
        print("aviso: posthog.txt sem linhas de dados", file=sys.stderr)
    return linhas


def funil(linhas, filtro):
    f = {v: 0 for v in EVENTOS.values()}
    for l in linhas:
        if filtro(l) and l["evento"] in EVENTOS:
            # visitas contam sessões (pessoas); os demais, sessões também (1 por pessoa)
            f[EVENTOS[l["evento"]]] += l["sessoes"]
    return f


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("--campanhas", required=True)
    ap.add_argument("--posthog", required=True)
    ap.add_argument("--vendas", required=True)
    ap.add_argument("--senha-arquivo", required=True)
    ap.add_argument("--agora", default="")
    ap.add_argument("--saida", default=SAIDA)
    ap.add_argument("--aberto", default="", help="(teste) grava também o JSON em texto aberto neste caminho, fora do repositório")
    a = ap.parse_args()

    agora = dt(a.agora) if a.agora else datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=3)
    hoje = agora.date()
    campanhas = json.load(open(a.campanhas, encoding="utf-8"))
    ph = le_posthog(a.posthog)
    vendas = json.load(open(a.vendas, encoding="utf-8"))
    senha = open(a.senha_arquivo, encoding="utf-8").read().strip()
    if len(senha) < 8:
        sys.exit("senha curta demais")

    # vendas: só aprovadas; reembolso/estorno marca a venda
    pagas, canceladas = [], set()
    for v in vendas:
        st = (v.get("status") or "").lower()
        ev = (v.get("evento") or "").lower()
        if st in ("refunded", "chargedback") or "refund" in ev or "chargeback" in ev:
            canceladas.add(v.get("pedido"))
    vistos = set()
    for v in vendas:
        if (v.get("status") or "").lower() != "paid" or v.get("pedido") in vistos:
            continue
        vistos.add(v.get("pedido"))
        v = dict(v)
        v["dt"] = dt(v["t"])
        v["cancelada"] = v.get("pedido") in canceladas
        pagas.append(v)

    def resumo_venda(v):
        prod = v.get("produto", "")
        prod = prod.replace("Vídeo do seu percurso · ", "").replace("Vídeo da sua prova · ", "")
        return {"hora": v["dt"].strftime("%d/%m %H:%M"), "produto": prod, "prova": v.get("prova", ""),
                "valor": round(v.get("valor", 0) / 100, 2), "liquido": round(v.get("liquido", 0) / 100, 2),
                "pagamento": {"pix": "Pix", "credit_card": "Cartão", "boleto": "Boleto"}.get(v.get("pagamento"), v.get("pagamento", "")),
                "origem": v.get("utm_campaign") or "", "teste": bool(v.get("teste")), "cancelada": v["cancelada"]}

    saida_camp = []
    for c in campanhas:
        ini, fim = dt(c["inicio"]), dt(c["fim"])
        janela_fim = fim + timedelta(hours=6)   # quem viu o anúncio pode comprar algumas horas depois
        cid = c["id"]
        f = funil(ph, lambda l: l["campanha"] == cid and ini - timedelta(minutes=59) <= l["hora"] <= janela_fim)
        vs = [v for v in pagas if v.get("utm_campaign") == cid and not v.get("teste") and not v["cancelada"]]
        chave = c.get("prova_chave")
        provaveis = [v for v in pagas if chave and not v.get("utm_campaign") and not v.get("teste") and not v["cancelada"]
                     and ini <= v["dt"] <= janela_fim + timedelta(hours=18) and re.search(chave, v.get("prova", ""), re.I)]
        meta = {k: c.get("meta", {}).get(k) for k in CAMPOS_META}
        gasto = meta.get("gasto") or 0
        n_v = len(vs) + len(provaveis)
        if agora < ini:
            situacao = "programado"
        elif agora <= fim:
            situacao = "no_ar"
        else:
            situacao = "encerrado"
        saida_camp.append({
            "id": cid, "nome": c["nome"], "cidade": c.get("cidade", ""), "raio_km": c.get("raio_km"),
            "inicio": ini.strftime(FMT), "fim": fim.strftime(FMT), "verba": c.get("verba"),
            "situacao": situacao, "meta": meta, "funil": f,
            "vendas": len(vs), "vendas_provaveis": len(provaveis),
            "valor": round(sum(v.get("valor", 0) for v in vs + provaveis) / 100, 2),
            "liquido": round(sum(v.get("liquido", 0) for v in vs + provaveis) / 100, 2),
            "custo_por_venda": round(gasto / n_v, 2) if n_v and gasto else None,
            "custo_por_visita": round(gasto / f["visitas"], 2) if f["visitas"] and gasto else None,
        })

    reais = [v for v in pagas if not v.get("teste") and not v["cancelada"]]
    dias = []
    for i in range(6, -1, -1):
        d = hoje - timedelta(days=i)
        ds = [v for v in reais if v["dt"].date() == d]
        fd = funil(ph, lambda l, d=d: l["hora"].date() == d)
        dias.append({"dia": d.strftime("%d/%m"), "vendas": len(ds),
                     "valor": round(sum(v.get("valor", 0) for v in ds) / 100, 2),
                     "visitas": fd["visitas"], "formulario": fd["formulario"]})
    hoje_v = [v for v in reais if v["dt"].date() == hoje]
    dados = {
        "atualizado": agora.strftime("%d/%m/%Y %H:%M"),
        "campanhas": saida_camp,
        "hoje": {"vendas": len(hoje_v), "valor": round(sum(v.get("valor", 0) for v in hoje_v) / 100, 2),
                 "liquido": round(sum(v.get("liquido", 0) for v in hoje_v) / 100, 2),
                 "funil": funil(ph, lambda l: l["hora"].date() == hoje),
                 "gasto_anuncios": round(sum((c["meta"].get("gasto") or 0) for c in saida_camp
                                             if c["inicio"][:10] == hoje.strftime("%Y-%m-%d")), 2)},
        "dias": dias,
        "ultimas_vendas": [resumo_venda(v) for v in sorted(pagas, key=lambda v: v["dt"], reverse=True)[:20]],
    }

    bruto = json.dumps(dados, ensure_ascii=False).encode("utf-8")
    sal, iv = secrets.token_bytes(16), secrets.token_bytes(12)
    chave = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=sal, iterations=ITER).derive(senha.encode("utf-8"))
    ct = AESGCM(chave).encrypt(iv, bruto, None)
    b64 = lambda b: base64.b64encode(b).decode()
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    json.dump({"v": 1, "it": ITER, "sal": b64(sal), "iv": b64(iv), "dados": b64(ct)}, open(a.saida, "w"), separators=(",", ":"))
    if a.aberto:
        json.dump(dados, open(a.aberto, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ok: {len(saida_camp)} campanha(s), {len(hoje_v)} venda(s) hoje, atualizado {dados['atualizado']}")


if __name__ == "__main__":
    principal()
