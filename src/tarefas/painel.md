# Tarefa diária: painel de métricas do Radar (00h10)

> **Regra geral (Leandro, 13/12/2026, vale para toda tarefa agendada):** se houver 2 ou mais navegadores com a extensão do Claude conectados ("Browser 1", "Browser 2"...), escolher SEMPRE o **Browser 1** (`select_browser` com o primeiro da lista), sem perguntar e sem parar a tarefa. Se a conta necessária não estiver logada no Browser 1 (ex.: Meta pedindo login), usar o Browser 2 antes de desistir; os nomes "Browser 1/2" podem trocar de ordem entre os dias. A engrenagem não pode parar.


Atualiza a página privada radardecorrida.com.br/painel/rc-5yecuqq3sbbk9h/ com os dados do PostHog até ontem.

1. `git clone --depth 1 https://github.com/amartinscc/radar-de-corrida` e entre na pasta.
2. No PostHog (ferramenta `execute-sql`), rode as TRÊS consultas de `src/painel-consultas.sql`, cada uma separada:
   `[1a]` agregado, períodos curtos; `[1b]` agregado, períodos longos; `[2]` diário.
   Copie o texto da consulta exatamente como está no arquivo (pode juntar as linhas numa linha só; não mude nada).
3. Salve a saída de texto INTEIRA de cada uma (começa no cabeçalho `p|dim|rotulo|visitas|vezes` ou
   `dia|visitas|instagram`), sem cortar nem resumir nenhuma linha, em `/tmp/painel/agregado-a.txt`,
   `/tmp/painel/agregado-b.txt` e `/tmp/painel/diario.txt`. As linhas do período `hoje` podem ser omitidas
   (o script descarta). Use a ferramenta de escrever arquivo com o texto copiado da saída.
4. `python3 src/painel.py /tmp/painel/agregado-a.txt /tmp/painel/agregado-b.txt /tmp/painel/diario.txt`
   - Se ele acusar "dados sem os períodos [...]": a saída de uma consulta foi copiada pela metade. Rode de novo
     a consulta do período que falta ([1a] = ontem, 7, ant7; [1b] = 30, 90, ant30), salve tudo e repita.
     Até 2 tentativas.
5. Confira em `painel/rc-5yecuqq3sbbk9h/dados.json` que `ate` é a data de ontem. Commit
   "Atualiza painel AAAA-MM-DD 00hMM" e push.
6. Se falhar depois das tentativas: não publique dados parciais; registre o motivo numa linha da aba Diário da
   planilha "Agência Radar · Operação" (ID 1e-BkIWNb8mNtEZdtdOLKraAwLUD4gdFmMonlNedhUeU, append em Diário!A1:
   data/hora, "claude-leandro", "painel", "painel-metricas", motivo) e termine dizendo isso.

Por que três consultas: em 06/12/2026 a saída única do agregado passou do tamanho que a ferramenta mostra e
cortou os períodos (Ontem apareceu zerado, e em 07/12 o painel não atualizou).
