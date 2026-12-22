# Vídeo do percurso · contato com o cliente (aprovado pelo Leandro em 18/12/2026)

Vale para TODAS as tarefas e scripts que falam com quem comprou o vídeo (corrida no mapa, linha do tempo, HYROX, grupo de amigos).

## Regras gerais
- Desde 22/12/2026 (decisão do Leandro) as páginas e formulários NÃO mostram prazo: só "Receba no seu e-mail". A meta interna continua entregar em até 24 horas; nos e-mails ao cliente só citar prazo quando o caso pedir (atraso, conferência).
- Canal: **e-mail primeiro**, sempre pelo radardecorrida@gmail.com (ação `avisar_cliente` do back-end).
  **WhatsApp da agência só como reforço**: 24 h depois de um e-mail sem resposta, ou quando o e-mail voltou (mailer-daemon). Nunca pelo e-mail ou WhatsApp pessoais do Leandro.
- Assinatura: "Equipe Radar de Corrida". Português simples, cordial, sem jargão técnico.
- Os campos entre colchetes são preenchidos com os dados do pedido. Não mude o resto do texto.
- Pedido-teste (e-mail radardecorrida@gmail.com) nunca gera contato.
- **Pedido em inglês ou espanhol (desde 21/12/2026):** a aba Pedidos tem a coluna `idioma` (`en` ou `es`; vazio = português) e `pendentes`/`pendentes_conferir` devolvem `idioma`. Para esses pedidos, TODO contato vai no idioma do cliente: traduza o texto do caso fielmente (mesmo conteúdo, mesmo tom), assinatura "Radar de Corrida Team" (en) ou "Equipo Radar de Corrida" (es). Links de formulário nesses idiomas: radardecorrida.com.br/en/video/?tipo=individual|dupla|quarteto&inicio=1 e /es/video/?... Compras na aba Kiwify cujo produto é "HYROX Race Video · ..." (inglês) ou "Video del recorrido HYROX · ..." (espanhol) também usam esse idioma e esses links no caso 9. Só existe HYROX (individual, dupla/doubles/dobles, quarteto/relay/relevos) em inglês e espanhol; grupo de amigos e corrida seguem só em português.
- Todo contato enviado: linha no Diário da planilha "Agência Radar · Operação" ("contato-cliente", id do pedido, caso nº) e `marcar_avisado`.
- Um mesmo caso não é enviado duas vezes ao mesmo pedido (conferir a coluna `avisado` / o Diário).

## AUTOMÁTICOS (enviar sem esperar o Leandro; depois, push curto a ele: "📩 Cliente avisada: <id> · caso N")

### Caso 1 · Certificado ilegível ou sem tempo
Assunto: Seu vídeo do Radar · precisamos de um novo print
> Oi, [Nome]! Recebemos seu pedido do vídeo da [prova] 🏃‍♀️
> O print do certificado que chegou não deu para ler direito (o tempo não aparece com clareza).
> Pode responder este e-mail com um novo print, de preferência da página de resultado ou do certificado inteiro?
> Assim que chegar, seu vídeo entra na fila na hora.
> Equipe Radar de Corrida

### Caso 2 · Prova sem mapa no acervo e sem arquivo do relógio
Assunto: Seu vídeo do Radar · falta o percurso
> Oi, [Nome]! Ainda não encontramos o mapa oficial da [prova] para montar o seu vídeo.
> Se você correu com relógio ou app (Garmin, Strava, Apple, Polar…), responda este e-mail com o arquivo GPX ou o link da atividade. Se tiver o link do mapa oficial da prova, também serve.
> Enquanto isso, seguimos procurando o mapa por aqui.
> Equipe Radar de Corrida
(Continue procurando o mapa oficial; se achar antes da resposta, monte e entregue.)

### Caso 3 · HYROX: resultado não encontrado
Assunto: Seu vídeo HYROX · precisamos do seu resultado
> Oi, [Nome]! Não achamos o seu resultado da [prova] no site oficial do HYROX (às vezes o nome sai diferente ou o resultado demora a ser publicado).
> Pode responder este e-mail com um print do seu resultado, com os tempos das estações?
> Equipe Radar de Corrida
(Se a prova ainda não publicou resultados, o robô espera até 48 h antes deste aviso, como já faz.)

### Caso 4 · Fotos com problema (escura, rosto cortado, sem rosto)
Assunto: Seu vídeo do Radar · quer trocar alguma foto?
> Oi, [Nome]! A foto [nº] que você mandou ficou [escura / com o rosto cortado] e pode não aparecer bem no vídeo.
> Se quiser trocar, responda com outra foto em até 24 h. Se não der, seguimos com as fotos que temos, sem problema.
> Equipe Radar de Corrida
(Sem resposta em 24 h: entregar com as fotos boas que houver. A foto da bolinha sem rosto continua indo para conferência.)

### Caso 9 · Pagou e não preencheu o formulário
Assunto: Falta só um passo para o seu vídeo 🏁
> Oi, [Nome]! Seu pagamento foi confirmado, mas ainda falta preencher os dados do vídeo: prova, tempo, avatar e fotos.
> É por aqui: [link do formulário]
> Assim que você enviar, seu vídeo entra na produção.
> Equipe Radar de Corrida
(Enviar 6 h depois da compra sem pedido e de novo com 48 h. Depois disso, só o reforço no WhatsApp.)

### Reforço no WhatsApp da agência (24 h sem resposta ao e-mail, ou e-mail devolvido)
> Oi, [Nome]! Aqui é a equipe do Radar de Corrida 🏃‍♀️ Te mandamos um e-mail sobre o seu vídeo da [prova]: precisamos de [o que falta]. Pode dar uma olhada? Se preferir, pode mandar por aqui mesmo.
Só com o telefone que a própria cliente informou (Kiwify/formulário). Pela central do WhatsApp da agência (projeto "radar"). Um reforço por pedido.

## SÓ COM O OK DO LEANDRO (montar o rascunho e o vídeo refeito, mandar push ao Leandro com o rascunho e esperar o "pode" dele no app; nunca enviar antes)

### Caso 5 · Correção pedida pela cliente (nome, tempo, dado digitado errado)
> Oi, [Nome]! Claro, corrigimos sim. Segue o vídeo com [o ajuste]: [link]. Qualquer outro detalhe, é só falar.

### Caso 6 · Erro nosso (visual, avatar, tempo ou foto errados)
> Oi, [Nome]! Pedimos desculpas: seu vídeo saiu com [o erro], uma falha nossa. Já refizemos e o vídeo correto está aqui: [link]. Obrigado pela paciência!

### Caso 7 · Atraso acima de 24 h
> Oi, [Nome]! Seu vídeo da [prova] está levando mais tempo do que o normal. Pedimos desculpas pela demora: ele chega até [nova data/hora].

### Caso 8 · E-mail não chegou: reenvio do link
> Oi, [Nome]! Seu vídeo está pronto. Reenviamos o link por aqui: [link]. Dá uma olhada também na caixa de spam/promoções, porque às vezes ele vai parar lá.

### Caso 10 · Pedido de reembolso
> Oi, [Nome]! Sentimos muito que o vídeo não tenha ficado como você esperava. Se nos disser o que não gostou, refazemos sem custo, geralmente no mesmo dia. Se mesmo assim preferir o reembolso, ele é feito normalmente pela Kiwify.
(Reembolso em até 7 dias é obrigatório por lei e a Kiwify faz sozinha se a cliente insistir. Nunca negar nem dificultar.)
