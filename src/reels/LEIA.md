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
