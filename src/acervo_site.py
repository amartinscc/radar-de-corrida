# Publica no site a lista de corridas com MAPA CONFIRMADO no acervo do robô (rua/acervo/indice.json do PC).
# O formulário da corrida no mapa (corrida/enviar) usa video/acervo.json para mostrar "Mapa confirmado ✓".
# Só entram corridas com traçado utilizável (status do traçado ou da corrida: aprovado ou oficial).
# Uso: python3 src/acervo_site.py CAMINHO/indice.json   (grava video/acervo.json)
import json, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
idx = json.load(open(sys.argv[1], encoding="utf-8"))
tr = idx.get("traçados", {})
out = []
for k, c in idx.get("corridas", {}).items():
    t = tr.get(c.get("traçado"), {})
    st = c.get("status") or t.get("status") or ""
    if st not in ("aprovado", "oficial") or not c.get("provas"):
        continue
    out.append({"id": k, "nome": c["nome"], "apelidos": c.get("apelidos", []), "cidade": c.get("cidade", ""),
                "uf": c.get("uf", ""), "data": c.get("data", ""), "local": c.get("local", ""), "provas": c["provas"]})
out.sort(key=lambda x: (x["data"] or "0000"), reverse=True)
dest = root / "video" / "acervo.json"
dest.write_text(json.dumps({"corridas": out}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(out), "corridas com mapa confirmado ->", dest)
