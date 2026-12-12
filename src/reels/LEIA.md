# Reels animados (regra do Leandro, 07/12/2026)

Conteúdo de HYROX e de técnica de corrida sai como **Reels animado** sempre que houver animação aprovada da personagem.
A primeira tela tem de prender a atenção nos 3 primeiros segundos: animação já em movimento desde o quadro 1.

- Animações aprovadas: Drive `1- Projeto Aline/Radar de Corrida/Agência Radar · Base compartilhada/Animações aprovadas/`
  (cópia de `C:\Projeto mini aline\04 Aprovadas\Animacoes` + CrossFit). Fundo verde: o script recorta (chromakey 0x2BC03A).
  Nunca usar `H08-wallball-loop-v6` (alvo masculino = no rep).
- Uso: `ANIM_DIR=<pasta das animações> R06=<R06-comemorando.png> OUT=/tmp/x python3 src/reels/reel_animado.py <nome> <cenas.json>`
  Cada cena: `t` (título), `p` (texto), `tag`/`num`/`pg` opcionais, `clip` (arquivo da animação ou `R06`), `ss` (início), `d` (duração), `h` (altura), opcional `crop`, `w`, `x`, `y`.
  Exemplos: `exemplo-sled-push.json`, `exemplo-wallball.json`. Música própria do Radar (`midia/bomdia/musica.mp3`).
- Variar as poses: não repetir sempre as mesmas imagens; usar também Reações (R02, R05, R07–R10), Bastidores e CrossFit.
- As artes da personagem NUNCA vão para este repositório (é público).

## Pancadão no final de TODO vídeo (Regra 15, Leandro, 12/12/2026)
Todo vídeo da agência (Reels, story em vídeo, vídeos de página e de anúncio) fecha com o pancadão trazendo a logo do Radar: é a marca dos nossos vídeos. Não depende de pedido.
O formato NÃO é congelado: pode ser parte da arte (a logo entrando de golpe dentro da última cena) ou uma tela final, como já fizemos; variar para não cansar.
Sempre: impacto sonoro (`python3 src/reels/pancadao.py hit.wav <duração> <segundo da batida>` ou equivalente, música baixando ~0,6 s antes) + golpe visual na logo (entrada rápida, flash e/ou tremida).
Logo Radar de Corrida (`src/instagram/logo-radar.png`) em corrida/geral; Radar HYROX (prata metálico) em HYROX. Sem pancadão, não vai para aprovação.
