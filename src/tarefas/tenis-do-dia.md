# Tarefa diária: Tênis do dia (@radardecorrida)

> **Regra geral (Leandro, 13/12/2026, vale para toda tarefa agendada):** se houver 2 ou mais navegadores com a extensão do Claude conectados ("Browser 1", "Browser 2"...), escolher SEMPRE o **Browser 1** (`select_browser` com o primeiro da lista), sem perguntar e sem parar a tarefa. Se a conta necessária não estiver logada no Browser 1 (ex.: Meta pedindo login), usar o Browser 2 antes de desistir; os nomes "Browser 1/2" podem trocar de ordem entre os dias. A engrenagem não pode parar.


## PRIORIDADE FORA DA AWIN (Leandro, 15/12/2026). Prevalece sobre tudo abaixo onde houver conflito
Motivo: a Awin não registrou nenhuma venda desde 01/11/2026 (92 cliques, zero transações nas 6 lojas; caso 03279575 aberto). Enquanto o caso não for resolvido, o tráfego do Radar vai para as redes que registram: Rakuten (Netshoes, Zattini, New Balance, Fila, Umbro), Amazon e Mercado Livre. Lojas da Awin: Puma, Decathlon, Mizuno, Olympikus, Fut Fanatics e Lauri Esporte.
- STORIES, ACHADO RELÂMPAGO, TÊNIS DO DIA, CANAL DO WHATSAPP e CARTAS AO PAPAI NOEL: só lojas Rakuten, Amazon e Mercado Livre (e patrocinadoras com cupom da Aline). Loja da Awin só entra se o MESMO modelo e gênero não estiver em nenhuma dessas, nem com preço igual ou menor; nesse caso, anote no relatório "Awin por falta de alternativa".
- ACHADOS DO SITE: as lojas da Awin continuam no site e nos achados. Mas, quando o mesmo modelo e gênero estiver numa loja da Awin e numa loja Rakuten/Amazon/Mercado Livre, fique com o item da Rakuten/Amazon/Mercado Livre se ele custar até R$ 10 a mais (preço final com cupom). Diferença maior que R$ 10: fica o mais barato, como antes.
- Busca: antes de usar um tênis das lojas Awin (Mizuno, Olympikus, Puma etc.), procure o mesmo modelo na Netshoes, no Mercado Livre (lojas oficiais) e na Amazon.
- Fim da regra: quando a Awin resolver o rastreamento e as vendas aparecerem, o Leandro avisa e esta seção sai.

Formato desde 27/11/2026 (decisão do Leandro, "opção B / 1 por dia"): 1 tênis por dia (card "TÊNIS DO DIA" com link de compra) + 1 story final chamando para o Canal de ofertas no WhatsApp. Visual centralizado (padrão de qualquer compartilhamento, Leandro 27/11/2026). Não mudar o visual sem nova aprovação.
Roda todo dia depois da atualização dos achados (11h37). Sem impulsionamento, nunca.

## 1. Gerar as artes
1. Clonar/atualizar o repositório `amartinscc/radar-de-corrida` (`git pull`) — os preços do dia já estão no `index.html`.
2. `python3 src/tenis_do_dia.py --um` → `tenis-do-dia/hoje/1.jpg` (o tênis), `2-canal.jpg` (CTA do Canal) e `posts.json`.
   - Se imprimir `"ok": false` (nenhum tênis com desconto de verdade), NÃO postar nada e só registrar o motivo.
   - Antes de postar, abrir o link da loja e conferir que o preço do card ainda vale (regra: nunca publicar oferta sem conferir o preço na hora).
3. Abrir cada imagem (Read) e conferir: foto do tênis aparece, preço legível, nada cortado, logo oficial no rodapé.
   Se o card estiver ruim ou o preço mudou, rodar de novo (o script pega o próximo tênis elegível).
4. `git add tenis-do-dia/historico.json && git commit -m "Tênis do dia: histórico" && git push` (evita repetir tênis em 7 dias).

## 2. Instagram — stories com figurinha de link (Chrome do Leandro)
Usar SOMENTE as ferramentas claude-in-chrome (Chrome do Leandro, logado no @radardecorrida). Nunca o navegador interno (claudionario).
Para cada imagem, na ordem do `posts.json` (1.jpg com figurinha "VER OFERTA" e link da loja; depois 2-canal.jpg com figurinha "ENTRAR NO CANAL" e o link do Canal):
1. Nova aba: `https://business.facebook.com/latest/story_composer?business_id=3217118888498289&asset_id=1549184344937343`
2. Desmarcar a Página do Facebook (publicar só no Instagram).
3. Upload: rodar no console `HTMLInputElement.prototype.click=function(){if(this.type==='file'&&!this.isConnected){document.body.appendChild(this)}}` (evita a janela nativa e mantém o input na página), clicar em "Adicionar foto/vídeo", achar o file-input (find) e usar file_upload. O file_upload só aceita arquivo que a sessão pode ler: se a imagem estiver no PC, primeiro device_stage_files e usar o stagedPath (/mnt/user-data/uploads/...).
4. Editar → Mais figurinhas → **Link**: URL = campo `link` do posts.json; texto da figurinha = campo `figurinha` (até 25 caracteres).
   A figurinha entra sozinha no CENTRO da imagem (o Business Suite não deixa arrastar). As artes (`card()` e `canal_cta()`) reservam a faixa do meio (y ≈ 860–1080 de 1920) para ela: nada de texto ali. Não mover nem aumentar a figurinha. Antes de postar, abrir a imagem e conferir que as fontes saíram certas (Urbanist, sem serifa); se aparecer fonte com serifa (Times), NÃO postar e avisar o Leandro.
   Dica: se a janela do Chrome estiver baixa, o editor corta a imagem; não precisa ver a figurinha inteira, só confirmar que foi aplicada.
5. Publicar (Compartilhar agora). Conferir que o story apareceu no perfil.
Se o Business Suite pedir login, CAPTCHA ou verificação: parar e avisar o Leandro (SendUserMessage), sem tentar contornar.

## 3. Distribuição automática (conteúdo já aprovado)
- **TikTok @radar.de.corrida** (Chrome): `https://www.tiktok.com/tiktokstudio/upload?tab=photo` → subir só o `1.jpg` (o story do Canal é só do Instagram) →
  título "Tênis do dia · <dia/mês>" → descrição = `legenda_outras_redes` do posts.json (máx. 5 hashtags, já incluídas) →
  Som: buscar "workout energy" e usar um da biblioteca → Programar para **19:00 do mesmo dia**. Se a pré-verificação de conteúdo travar por mais de 10 min, desligar só a pré-verificação desse post e agendar.
- **Threads @radardecorrida** (Chrome, `https://www.threads.com`): novo post com o `1.jpg` e o texto `legenda_outras_redes`.
- Strava: NÃO (o clube recebe só provas).

## 4. Fechar
- Fechar as abas abertas.
- Registrar na planilha de posts (se acessível): data, "Tênis do dia", tênis, redes.
- Resumo curto ao final (sem mensagem ao Leandro se deu tudo certo). Se algo falhou, avisar o Leandro com o que ficou pendente.

## Regras fixas
- Nunca impulsionar, seguir, curtir, comentar ou responder DMs.
- Nunca postar tênis com desconto falso: o script já exige ≥20% real ou cupom; na dúvida, retirar o card.
- Sem collab nesses posts.

## OPERAÇÃO COMPARTILHADA (desde 28/11/2026)
Antes de começar, leia `C:\zap-claude\dados\radar\OPERACAO.md`, o `cronograma.json` e as últimas 40 linhas do `diario.jsonl` (mesma pasta, no PC). No fim, acrescente ao `diario.jsonl` uma linha por publicação ou falha (`{"quando","quem":"agencia","tipo":"publicacao|falha|aviso","item","texto"}`), com o link do que foi ao ar. Publicação no feed/stories do Instagram só de item "aprovada" do cronograma, com a trava `em_execucao`.
