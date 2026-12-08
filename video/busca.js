/* Radar de Corrida · busca do resultado HYROX antes da compra.
   O cliente digita prova + sobrenome (+ nome), vê os resultados reais do site oficial e toca no dele.
   O link da ficha escolhida vai no pedido, e o robô usa exatamente esse resultado. */
(function () {
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  let cssOk = false;
  function css() {
    if (cssOk) return; cssOk = true;
    const st = document.createElement("style");
    st.textContent = `.bx-bt{margin-top:12px;width:100%;padding:13px;border-radius:12px;border:1px solid var(--hot);background:transparent;color:var(--hot);font:700 15px var(--body,inherit);cursor:pointer}
.bx-bt[disabled]{opacity:.6;cursor:wait}
.bx-lista{margin-top:10px;display:flex;flex-direction:column;gap:8px}
.bx-it{text-align:left;border:1px solid var(--line);background:#100E14;color:var(--ink);border-radius:12px;padding:11px 13px;cursor:pointer;font:500 14px var(--body,inherit)}
.bx-it:hover{border-color:var(--hot)}
.bx-it b{display:block;font-size:15px;margin-bottom:3px}
.bx-it span{color:var(--muted);font-size:12.5px}
.bx-ok{margin-top:12px;border:1px solid var(--good,#5FCB94);border-radius:12px;padding:12px 14px;background:rgba(95,203,148,.08)}
.bx-ok>b{color:var(--good,#5FCB94)}
.bx-ok span{display:block;color:var(--muted);font-size:12.5px;margin-top:3px}
.bx-ok div b{display:block;font-size:15px}
.bx-msg{margin-top:10px;font-size:13px;color:var(--muted);line-height:1.5}
.bx-link{background:none;border:0;color:var(--hot);font-weight:700;cursor:pointer;padding:0;font:inherit;text-decoration:underline}`;
    document.head.appendChild(st);
  }
  function linha(it) {
    const p = [it.divisao, it.dia, it.tempo ? "tempo " + it.tempo.replace(/^00:/, "") : "", it.categoria ? "categoria " + it.categoria : ""].filter(Boolean);
    return `<b>${esc(it.nome)}</b><span>${esc(p.join(" · "))}</span>`;
  }
  /* o = { endpoint, dados(): {prova, sobrenome, primeiro, tipo}, estado: {item|null, semLista}, aoMudar(estado) } */
  function montar(el, o) {
    css();
    const est = o.estado || { item: null, semLista: false };
    function salva() { o.aoMudar && o.aoMudar(est); }
    function pinta(html) { el.innerHTML = html; }
    function confirmado() {
      pinta(`<div class="bx-ok"><b>Resultado confirmado ✓</b><div style="margin-top:6px">${linha(est.item)}</div>
        <div style="margin-top:8px"><button type="button" class="bx-link" data-x="trocar">Trocar</button></div></div>`);
      el.querySelector('[data-x="trocar"]').onclick = () => { est.item = null; salva(); inicial(); };
    }
    function inicial(msg) {
      pinta(`<button type="button" class="bx-bt" data-x="buscar">Buscar meu resultado</button>${msg ? `<div class="bx-msg">${msg}</div>` : ""}`);
      el.querySelector('[data-x="buscar"]').onclick = buscar;
    }
    function semLista(txt) {
      est.semLista = true; est.item = null; salva();
      inicial((txt || "Tudo bem: com os dados abaixo a gente acha o seu resultado depois da compra.") +
        ` <button type="button" class="bx-link" data-x="denovo">Buscar de novo</button>`);
      const b = el.querySelector('[data-x="denovo"]'); if (b) b.onclick = buscar;
    }
    async function buscar() {
      const d = o.dados();
      if (!d.prova) return inicial("Escolha o evento.");
      if (!d.sobrenome || d.sobrenome.trim().length < 2) return inicial("Digite o sobrenome do check-in para buscar.");
      pinta(`<button type="button" class="bx-bt" disabled>Buscando no site oficial…</button><div class="bx-msg">Pode levar alguns segundos.</div>`);
      let r;
      try {
        const resp = await fetch(o.endpoint, { method: "POST", headers: { "Content-Type": "text/plain" },
          body: JSON.stringify({ acao: "buscar_hyrox", prova: d.prova, sobrenome: d.sobrenome.trim(), primeiro: (d.primeiro || "").trim(), tipo: d.tipo }) });
        r = await resp.json();
      } catch (e) { r = { ok: false }; }
      if (!r || !r.ok) return semLista("Não consegui consultar o site de resultados agora. Siga com os dados: a gente confere depois da compra.");
      const itens = r.itens || [];
      if (!itens.length) {
        pinta(`<div class="bx-msg">Não achei <b>${esc(d.sobrenome)}</b> nesse evento${d.tipo === "dupla" ? " (duplas)" : d.tipo === "quarteto" ? " (revezamento)" : ""}. Confira o evento e a grafia e busque de novo.</div>
          <button type="button" class="bx-bt" data-x="buscar">Buscar de novo</button>
          <div class="bx-msg"><button type="button" class="bx-link" data-x="sem">Não estou achando · seguir com os dados</button></div>`);
        el.querySelector('[data-x="buscar"]').onclick = buscar;
        el.querySelector('[data-x="sem"]').onclick = () => semLista();
        return;
      }
      pinta(`<div class="bx-msg">${r.aproximado ? "Não achei exatamente esse sobrenome; estes são os mais parecidos. " : ""}Toque no seu resultado:</div>
        <div class="bx-lista">${itens.map((it, i) => `<button type="button" class="bx-it" data-i="${i}">${linha(it)}</button>`).join("")}</div>
        ${r.mais ? `<div class="bx-msg">Muitos resultados: digite também o nome para filtrar.</div>` : ""}
        <div class="bx-msg"><button type="button" class="bx-link" data-x="sem">Não estou na lista · seguir com os dados</button></div>`);
      el.querySelectorAll(".bx-it").forEach(b => b.onclick = () => { est.item = itens[+b.dataset.i]; est.semLista = false; salva(); confirmado(); });
      el.querySelector('[data-x="sem"]').onclick = () => semLista();
    }
    if (est.item) confirmado(); else if (est.semLista) semLista(); else inicial();
    return { estado: est, limpar() { est.item = null; est.semLista = false; salva(); inicial(); } };
  }
  window.RadarBusca = { montar };
})();
