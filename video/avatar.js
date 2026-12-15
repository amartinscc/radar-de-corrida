/* Radar de Corrida · escolha do avatar no formulário do vídeo do percurso (visual com avatares, 14/12/2026).
   Uso: RadarAvatar.html(chave, escolha, {hyrox, usadas})  -> HTML do bloco de uma pessoa
        RadarAvatar.liga(raiz, () => lista de escolhas, (chave, escolha) => {...})
        RadarAvatar.padrao(i, n, hyrox)  -> escolha inicial da pessoa i
        RadarAvatar.valor(escolha)       -> {avatar, cor, pele, cabelo} para mandar no pedido
   Regras: camisa diferente para cada pessoa do mesmo vídeo; no HYROX não há camisa preta (cabelo liberado no HYROX em 15/12/2026). */
(function () {
  const CORES = { violeta: "#5B2EE0", laranja: "#FF5A1F", azul: "#2F6BFF", verde: "#12B76A", rosa: "#F0338F", preta: "#26262A" };
  const NOMES_COR = { violeta: "Violeta", laranja: "Laranja", azul: "Azul", verde: "Verde", rosa: "Rosa", preta: "Preta" };
  /* tons de pele sem rótulos (clara/média/escura): só "Tom 1" a "Tom 6" — inclusão, 15/12/2026 */
  const PELE = { tom1: "#FBE5D6", tom2: "#F2C6A5", tom3: "#DDA87B", tom4: "#B5784B", tom5: "#7C4A2D", tom6: "#452617" };
  const NOMES_PELE = { tom1: "Tom 1", tom2: "Tom 2", tom3: "Tom 3", tom4: "Tom 4", tom5: "Tom 5", tom6: "Tom 6" };
  const CABELO = { preto: "#1B1A1D", castanho: "#5A3418", loiro: "#D9A94E", ruivo: "#A9461E", branco: "#ECEDEF", grisalho: "#A9ABB0" };
  const NOMES_CAB = { preto: "Preto", castanho: "Castanho", loiro: "Loiro", ruivo: "Ruivo", branco: "Branco", grisalho: "Grisalho" };
  const ORDEM_RUA = ["violeta", "laranja", "azul", "verde", "rosa", "preta"];
  const ORDEM_HYROX = ["laranja", "azul", "verde", "rosa", "violeta"];
  const css = `.av{display:flex;gap:14px;align-items:flex-start;margin-top:6px}
.av .fig{width:74px;height:124px;flex:none;border-radius:12px;background:#100E14 center bottom/contain no-repeat;border:1px solid var(--line)}
.av .ops{flex:1;min-width:0}
.av .lin{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:0 0 10px}
.av .lin span.r{font-size:12px;color:var(--muted);width:100%;flex:none}
.av .sx{border:1px solid var(--line);background:#100E14;color:var(--muted);border-radius:999px;padding:7px 12px;font:600 12px var(--body);cursor:pointer}
.av .sx.on{background:var(--ink);color:#1D1220;border-color:var(--ink)}
.av .bo{width:28px;height:28px;border-radius:50%;border:2px solid transparent;cursor:pointer;padding:0;box-shadow:0 0 0 1px rgba(255,255,255,.18) inset}
.av .bo.on{border-color:var(--ink);transform:scale(1.12)}
.av .bo:disabled{opacity:.25;cursor:not-allowed;background-image:linear-gradient(135deg,transparent 45%,#F4ECF4 46%,#F4ECF4 54%,transparent 55%)!important}
.av .nm{font-size:12px;color:var(--ink);margin-left:4px}`;
  if (!document.getElementById("radar-av-css")) { const s = document.createElement("style"); s.id = "radar-av-css"; s.textContent = css; document.head.appendChild(s); }

  function img(e, hyrox) {
    if (!e.avatar) return "";
    return `/video/av/${e.avatar}-${e.cor}-${PELE[e.pele] ? e.pele : "tom4"}-${CABELO[e.cabelo] ? e.cabelo : "preto"}.webp`;
  }
  function padrao(i, n, hyrox) {
    const cor = hyrox ? (n === 1 ? "violeta" : ORDEM_HYROX[i % ORDEM_HYROX.length]) : ORDEM_RUA[i % ORDEM_RUA.length];
    return { avatar: "", cor, pele: "tom4", cabelo: "preto" };
  }
  function html(chave, e, o) {
    o = o || {}; const hy = !!o.hyrox, usadas = o.usadas || [];
    const cores = hy ? ORDEM_HYROX.concat([]).sort((a, b) => ORDEM_RUA.indexOf(a) - ORDEM_RUA.indexOf(b)) : ORDEM_RUA;
    const bola = (grupo, v, cor, nome, on, dis) =>
      `<button type="button" class="bo${on ? " on" : ""}" data-av="${chave}" data-g="${grupo}" data-v="${v}" title="${dis ? nome + " (já escolhida por outra pessoa)" : nome}" aria-label="${nome}" style="background:${cor}"${dis ? " disabled" : ""}></button>`;
    return `<label>Seu avatar no vídeo</label><div class="av">
      <div class="fig" id="avfig-${chave}" style="${e.avatar ? `background-image:url(${img(e, hy)})` : ""}"></div>
      <div class="ops">
        <div class="lin"><span class="r">Avatar</span>
          <button type="button" class="sx${e.avatar === "F" ? " on" : ""}" data-av="${chave}" data-g="avatar" data-v="F">Feminino</button>
          <button type="button" class="sx${e.avatar === "M" ? " on" : ""}" data-av="${chave}" data-g="avatar" data-v="M">Masculino</button></div>
        <div class="lin"><span class="r">Camisa</span>${cores.map(c => bola("cor", c, CORES[c], NOMES_COR[c], e.cor === c, c !== e.cor && usadas.indexOf(c) >= 0)).join("")}<span class="nm">${NOMES_COR[e.cor] || ""}</span></div>
        <div class="lin"><span class="r">Tom de pele</span>${Object.keys(PELE).map(c => bola("pele", c, PELE[c], NOMES_PELE[c], e.pele === c)).join("")}<span class="nm">${NOMES_PELE[e.pele] || ""}</span></div>
        <div class="lin"><span class="r">Cabelo</span>${Object.keys(CABELO).map(c => bola("cabelo", c, CABELO[c], NOMES_CAB[c], e.cabelo === c)).join("")}<span class="nm">${NOMES_CAB[e.cabelo] || ""}</span></div>
      </div></div>`;
  }
  /* raiz: onde estão os blocos; pega(chave) -> objeto da escolha; muda(chave) -> redesenhar */
  function liga(raiz, pega, muda) {
    raiz.querySelectorAll("[data-av]").forEach(b => b.onclick = () => {
      const e = pega(b.dataset.av); if (!e) return;
      e[b.dataset.g] = b.dataset.v; muda(b.dataset.av, e);
    });
  }
  function valor(e) { return { avatar: e.avatar || "", cor: e.cor || "violeta", pele: PELE[e.pele] ? e.pele : "tom4", cabelo: e.cabelo || "preto" }; }
  /* ninguém repete camisa: quem chegou depois troca para a próxima cor livre */
  function unicas(lista, hyrox) {
    const ordem = hyrox ? ORDEM_HYROX : ORDEM_RUA, usadas = [];
    lista.forEach(e => { if (usadas.indexOf(e.cor) >= 0) e.cor = ordem.find(c => usadas.indexOf(c) < 0) || e.cor; usadas.push(e.cor); });
    return lista;
  }
  window.RadarAvatar = { html, liga, padrao, valor, unicas, img, CORES, NOMES_PELE };
})();
