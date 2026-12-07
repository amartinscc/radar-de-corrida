# Gera os dados do painel de métricas (página privada painel/<PAINEL>/), a partir das duas consultas
# de src/painel-consultas.sql rodadas no PostHog (saída em texto, colunas separadas por |, com cabeçalho).
# Uso: python3 src/painel.py agregado-a.txt [agregado-b.txt ...] diario.txt [--hoje]  (o último arquivo é o diário)
# Grava painel/<PAINEL>/dados.json. Não mexe em mais nada do site.
# Sem --hoje (atualização diária das 00h10): o painel mostra só dias completos (Ontem, 7, 30, 90 dias, até ontem).
# Com --hoje (atualização a pedido durante o dia): inclui também o período Hoje e o dia atual no gráfico.
import datetime, json, pathlib, sys

PAINEL = 'rc-5yecuqq3sbbk9h'  # endereço secreto: radardecorrida.com.br/painel/<PAINEL>/
root = pathlib.Path(__file__).resolve().parent.parent
BRT = datetime.timezone(datetime.timedelta(hours=-3))


def linhas(caminho, colunas):
    txt = pathlib.Path(caminho).read_text(encoding='utf-8')
    out, cab = [], None
    for ln in txt.splitlines():
        ln = ln.rstrip('\r')
        if not ln.strip() or ln.startswith('<') or ln.startswith('- '):
            continue
        partes = ln.split('|')
        if cab is None:
            if partes[:len(colunas)] == colunas:
                cab = partes
            continue
        if len(partes) != len(cab):
            # rótulo com | dentro: junta o excesso no campo de texto
            extra = len(partes) - len(cab)
            if extra > 0 and 'rotulo' in cab:
                i = cab.index('rotulo')
                partes = partes[:i] + ['|'.join(partes[i:i + extra + 1])] + partes[i + extra + 1:]
            else:
                raise SystemExit(f'linha com colunas erradas em {caminho}: {ln!r}')
        out.append(dict(zip(cab, partes)))
    if cab is None:
        raise SystemExit(f'cabeçalho {"|".join(colunas)} não encontrado em {caminho}')
    return out


def main():
    args = sys.argv[1:]
    com_hoje = '--hoje' in args
    args = [a for a in args if a != '--hoje']
    if len(args) < 2:
        raise SystemExit('uso: python3 src/painel.py agregado-a.txt [agregado-b.txt ...] diario.txt [--hoje]')
    ag = [r for a in args[:-1] for r in linhas(a, ['p', 'dim', 'rotulo', 'visitas', 'vezes'])]
    di = linhas(args[-1], ['dia', 'visitas', 'instagram'])
    agora = datetime.datetime.now(BRT)
    hoje = agora.strftime('%Y-%m-%d')
    if not com_hoje:
        ag = [r for r in ag if r['p'] != 'hoje']
        di = [r for r in di if r['dia'] < hoje]
    periodos = {}
    for r in ag:
        p = periodos.setdefault(r['p'], {})
        rot = r['rotulo']
        if rot == '(null)':
            rot = ''
        p.setdefault(r['dim'], []).append([rot, int(r['visitas']), int(r['vezes'])])
    if '7' not in periodos or 'evento' not in periodos['7']:
        raise SystemExit('dados sem o período de 7 dias: confira a saída da consulta [1]')
    faltam = [q for q in ('ontem', '7', '30', '90', 'ant7', 'ant30') if q not in periodos]
    if faltam:
        raise SystemExit(f'dados sem os períodos {faltam}: a consulta [1] veio cortada (LIMIT); confira a saída inteira')
    dados = {
        'gerado': agora.strftime('%Y-%m-%dT%H:%M:%S-03:00'),
        'ate': hoje if com_hoje else (agora - datetime.timedelta(days=1)).strftime('%Y-%m-%d'),
        'periodos': periodos,
        'diario': [[r['dia'], int(r['visitas']), int(r['instagram'])] for r in di],
    }
    destino = root / 'painel' / PAINEL / 'dados.json'
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(dados, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    v7 = dict((x[0], x[1]) for x in periodos['7']['evento']).get('$pageview', 0)
    print(f'painel: {len(ag)} linhas agregadas, {len(di)} dias, {v7} visitas em 7 dias -> {destino.relative_to(root)}')


if __name__ == '__main__':
    main()
