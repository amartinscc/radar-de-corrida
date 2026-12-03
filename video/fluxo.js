/* Radar de Corrida · fluxo "preencha, confira e pague" usado pelos formulários do vídeo do percurso.
   Etapa 1: o formulário. Etapa 2: resumo para conferir + total + botão que salva os dados e abre a Kiwify
   com nome, e-mail (e cupom, se houver) já preenchidos. Ao voltar da Kiwify, mostra a confirmação. */
(function () {
  const CHAVE = "radar_pedido";
  const q = new URLSearchParams(location.search);
  let cupom = q.get("cupom") || "";
  try { if (cupom) sessionStorage.setItem("radar_cupom", cupom); else cupom = sessionStorage.getItem("radar_cupom") || ""; } catch (e) {}
  if (!/^[A-Za-z0-9_-]{3,30}$/.test(cupom)) cupom = "";
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const brl = v => "R$ " + v.toFixed(2).replace(".", ",");
  function checkout(cod, email, nome) {
    const u = new URL("https://pay.kiwify.com.br/" + cod);
    if (email) u.searchParams.set("email", email);
    if (nome) u.searchParams.set("name", nome);
    if (cupom) u.searchParams.set("coupon", cupom.toUpperCase());
    return u.toString();
  }
  function css() {
    if (document.getElementById("fluxo-css")) return;
    const s = document.createElement("style"); s.id = "fluxo-css";
    s.textContent = `.fx-passos{display:flex;gap:6px;margin:4px 0 14px}.fx-passos div{flex:1;height:5px;border-radius:9px;background:var(--line)}.fx-passos div.on{background:var(--hot)}
.fx-lin{display:flex;justify-content:space-between;gap:14px;font-size:14px;padding:9px 0;border-top:1px solid var(--line)}.fx-lin:first-child{border-top:0}
.fx-lin span{color:var(--muted);flex:none}.fx-lin b{text-align:right;word-break:break-word}
.fx-fotos{display:flex;gap:6px;justify-content:flex-end;flex-wrap:wrap}.fx-fotos i{width:44px;height:44px;border-radius:50%;border:2px solid var(--hot);background:#2a2230 center/cover;display:block}
.fx-tot{display:flex;justify-content:space-between;align-items:baseline;margin:8px 0 2px}.fx-tot span{color:var(--muted)}.fx-tot b{font:700 34px Outfit,sans-serif}
.fx-nota{font-size:12.5px;color:var(--muted);line-height:1.55;margin:10px 0 0;text-align:center}.fx-nota b{color:var(--ink)}
.fx-alerta{background:#2a1d14;border:1px solid #6b4128;border-radius:14px;padding:12px 14px;font-size:13px;line-height:1.5;margin:0 0 12px}
.fx-volta{display:block;width:100%;background:none;border:0;color:var(--muted);font:600 13px "Plus Jakarta Sans",sans-serif;margin-top:14px;cursor:pointer;text-decoration:underline}
.fx-ok{font-size:44px;text-align:center;margin:4px 0}`;
    document.head.appendChild(s);
  }
  function painel(html) {
    css();
    let p = document.getElementById("fx-painel");
    if (!p) { p = document.createElement("div"); p.id = "fx-painel"; document.getElementById("f").after(p); }
    p.innerHTML = html; p.classList.remove("hide");
    window.scrollTo({ top: 0, behavior: "smooth" });
    return p;
  }
  function mostraForm(sim) {
    document.getElementById("f").classList.toggle("hide", !sim);
    document.querySelectorAll("[data-fx-topo]").forEach(e => e.classList.toggle("hide", !sim));
    if (sim) { const p = document.getElementById("fx-painel"); if (p) p.classList.add("hide"); }
  }

  /* opções: { endpoint, dados, linhas:[[rotulo, valor]], fotos:[b64], total, cod, extras:[{rotulo, valor, cod}], prazo } */
  window.RadarFluxo = {
    cupom: () => cupom,
    revisar(o) {
      mostraForm(false);
      const extras = o.extras || [];
      const tot = o.total + extras.reduce((t, x) => t + x.valor, 0);
      const p = painel(`<div class="fx-passos"><div class="on"></div><div class="on"></div></div>
        <div class="tag" style="margin-top:6px">Etapa 2 de 2 · Confira e pague</div>
        <h1 style="margin-bottom:16px">Tudo certo! Falta só o pagamento.</h1>
        <div class="card">${o.linhas.map(([a, b]) => `<div class="fx-lin"><span>${esc(a)}</span><b>${esc(b)}</b></div>`).join("")}
          ${o.fotos && o.fotos.length ? `<div class="fx-lin"><span>Foto${o.fotos.length > 1 ? "s" : ""}</span><b class="fx-fotos">${o.fotos.map(f => `<i style="background-image:url(${f})"></i>`).join("")}</b></div>` : ""}
          <div class="fx-lin"><span>Entrega</span><b>${esc(o.dados.email)} · até ${esc(o.prazo || "48 horas")}</b></div></div>
        ${extras.length ? `<div class="fx-alerta">Na página de pagamento, <b>marque ${extras.length > 1 ? "os adicionais" : "o adicional"}</b>: ${extras.map(x => `<b>${esc(x.rotulo)}</b> (${brl(x.valor)})`).join(" e ")}. Ele${extras.length > 1 ? "s aparecem" : " aparece"} logo acima do botão de pagar.</div>` : ""}
        <div class="fx-tot"><span>Total</span><b>${brl(tot)}</b></div>
        ${cupom ? `<p class="fx-nota">Cupom <b>${esc(cupom.toUpperCase())}</b> aplicado no pagamento.</p>` : ""}
        <button class="go" id="fx-pagar" type="button">Ir para o pagamento</button>
        <div class="msg" id="fx-msg"></div>
        <p class="fx-nota">Pix ou cartão, no ambiente seguro da Kiwify, com o seu e-mail já preenchido.<br><b>Use esse mesmo e-mail no pagamento.</b> Assim que o pagamento confirmar, o vídeo entra na fila sozinho.</p>
        <button class="fx-volta" id="fx-volta" type="button">← Voltar e corrigir algum dado</button>`);
      p.querySelector("#fx-volta").onclick = () => mostraForm(true);
      const bt = p.querySelector("#fx-pagar"), msg = p.querySelector("#fx-msg");
      bt.onclick = async () => {
        bt.disabled = true; bt.textContent = "Salvando seus dados…"; msg.className = "msg"; msg.textContent = "";
        try {
          const r = await fetch(o.endpoint, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body: JSON.stringify(o.dados) });
          const j = await r.json();
          if (!j.ok) throw new Error(j.erro || "Não foi possível salvar.");
          if (j.pago && !j.falta) {   // já havia uma compra paga com este e-mail
            painel(`<div class="fx-ok">✓</div><h1 style="text-align:center">Recebemos tudo!</h1>
              <div class="card"><p class="sub" style="margin:0">Encontramos a sua compra. Pedido <b>${esc(j.id)}</b>. O vídeo chega no e-mail <b>${esc(o.dados.email)}</b> em até ${esc(o.prazo || "48 horas")}.</p></div>`);
            return;
          }
          try { localStorage.setItem(CHAVE, JSON.stringify({ id: j.id, email: o.dados.email, tipo: o.dados.tipo, t: Date.now(), prazo: o.prazo || "48 horas" })); } catch (e) {}
          bt.textContent = "Abrindo o pagamento…";
          location.href = checkout(o.cod, o.dados.email, o.dados.nome);
        } catch (x) {
          msg.className = "msg err"; msg.textContent = x.message + " Tente de novo em instantes.";
          bt.disabled = false; bt.textContent = "Ir para o pagamento";
        }
      };
    },
    /* Ao voltar da Kiwify (página de obrigado aponta para o formulário), mostra a confirmação em vez do formulário. */
    retorno(tipos) {
      let p = null; try { p = JSON.parse(localStorage.getItem(CHAVE) || "null"); } catch (e) {}
      if (!p || Date.now() - p.t > 6 * 3600e3 || (tipos && tipos.indexOf(p.tipo) < 0)) return false;
      const vindoDaKiwify = !q.has("inicio") && (/kiwify/i.test(document.referrer) || q.has("tipo"));
      if (!vindoDaKiwify) return false;
      mostraForm(false);
      const pn = painel(`<div class="fx-ok">✓</div><div class="tag" style="text-align:center">Pagamento recebido</div>
        <h1 style="text-align:center">Pronto! Seu vídeo está a caminho.</h1>
        <div class="card"><p class="sub" style="margin:0">Pedido <b>${esc(p.id)}</b>. Seus dados já estavam salvos, então não precisa preencher nada de novo. O vídeo chega no e-mail <b>${esc(p.email)}</b> em até ${esc(p.prazo)}.</p></div>
        <p class="fx-nota">Ainda vai pagar ou o pagamento não foi concluído? Volte na aba da Kiwify. Se precisar, fale com a gente pelo @radardecorrida.</p>
        <button class="fx-volta" id="fx-novo" type="button">Montar outro vídeo</button>`);
      pn.querySelector("#fx-novo").onclick = () => { try { localStorage.removeItem(CHAVE); } catch (e) {} mostraForm(true); };
      return true;
    }
  };
})();
