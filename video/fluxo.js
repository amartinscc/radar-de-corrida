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
  const brl = v => window.RADAR_MOEDA === "USD" ? "US$ " + v.toFixed(2) : "R$ " + v.toFixed(2).replace(".", ",");   // inglês/espanhol em dólar (21/12/2026)
  function checkout(cod, email, nome) {
    const u = new URL("https://pay.kiwify.com.br/" + cod);
    if (email) u.searchParams.set("email", email);
    if (nome) u.searchParams.set("name", nome);
    if (cupom) u.searchParams.set("coupon", cupom.toUpperCase());
    try {   // origem do anúncio (gravada pelo video/metricas.js) vai para a Kiwify: TrackingParameters da venda
      const m = JSON.parse(sessionStorage.getItem("radar_utm") || "{}");
      ["utm_source", "utm_medium", "utm_campaign"].forEach(k => { if (m[k] && /^[A-Za-z0-9_.-]{1,60}$/.test(m[k])) u.searchParams.set(k, m[k]); });
    } catch (e) {}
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

  /* Modo "comprou primeiro" (?pago=1, página de obrigado da Kiwify): salva os dados e confirma. O backend libera o pedido
     sozinho quando acha a compra paga com o mesmo e-mail (na hora ou quando o webhook chegar). Nunca manda pagar de novo. */
  async function enviaPago(o) {
    const M = window.RadarMetricas;
    if (M) M.cap("formulario_envio", { produto: /corrida/.test(location.pathname) ? "corrida" : "hyrox", tipo: o.dados && o.dados.tipo, pago_antes: 1 });
    mostraForm(false);
    const p = painel(`<div class="fx-ok">⏳</div><h1 style="text-align:center">Enviando os seus dados…</h1><p class="fx-nota">Não feche esta página.</p>`);
    try {
      const r = await fetch(o.endpoint, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body: JSON.stringify(o.dados) });
      const j = await r.json();
      if (!j.ok) throw new Error(j.erro || "Não foi possível salvar.");
      guardaHist(o.dados, j.id); limpaRascunho();
      try { localStorage.removeItem("radar_prova"); } catch (e) {}
      painel(`<div class="fx-ok">✓</div><div class="tag" style="text-align:center">${j.pago ? "Compra encontrada" : "Dados recebidos"}</div>
        <h1 style="text-align:center">Pronto! Seu vídeo está a caminho.</h1>
        <div class="card"><p class="sub" style="margin:0">Pedido <b>${esc(j.id)}</b>. ${j.pago ? "Encontramos a sua compra." : "Assim que a Kiwify confirmar o pagamento feito com este e-mail, o vídeo entra na fila sozinho."} O vídeo chega no e-mail <b>${esc(o.dados.email)}</b>.</p></div>
        ${j.pago ? "" : `<p class="fx-nota">Pagou com outro e-mail? Fale com a gente pelo @radardecorrida que a gente junta a compra com os seus dados. <b>Não precisa pagar de novo.</b></p>`}
        <p class="fx-nota">${SPAM}</p>`);
    } catch (x) {
      painel(`<div class="fx-ok">⚠️</div><h1 style="text-align:center">Não conseguimos enviar agora.</h1><div class="msg err">${esc(x.message)}</div><button class="go" id="fx-de-novo" type="button">Tentar de novo</button><button class="fx-volta" id="fx-volta" type="button">← Voltar ao formulário</button>`)
        .querySelector("#fx-de-novo").onclick = () => enviaPago(o);
      document.getElementById("fx-volta").onclick = () => mostraForm(true);
    }
  }

  /* opções: { endpoint, dados, linhas:[[rotulo, valor]], fotos:[b64], total, cod, extras:[{rotulo, valor, cod}], prazo } */
  /* Rascunho: guarda o que já foi preenchido no próprio aparelho. No Android, abrir a galeria pode fazer o
     navegador recarregar a página; ao voltar, o formulário é refeito com tudo o que a pessoa já tinha colocado. */
  const RK = "radar_rascunho:" + location.pathname + ":" + ["tipo", "versao", "n"].map(k => q.get(k) || "").join(":");
  function limpaRascunho() { try { localStorage.removeItem(RK); } catch (e) {} }
  function campos() {
    const c = {}; document.querySelectorAll("#f input[id], #f select[id], #f textarea[id]").forEach(el => {
      if (el.type === "file") return; c[el.id] = el.type === "checkbox" ? el.checked : el.value; }); return c;
  }
  function semFotos(v, lim) {
    if (typeof v === "string") return v.startsWith("data:") && v.length > lim ? "" : v;
    if (Array.isArray(v)) return v.map(x => semFotos(x, lim));
    if (v && typeof v === "object") { const o = {}; for (const k in v) o[k] = semFotos(v[k], lim); return o; }
    return v;
  }


  /* Enquadramento da foto pelo próprio cliente: arrasta e dá zoom até o rosto ficar no círculo.
     Devolve dataURL JPEG 720x720 (o robô do PC reconhece 720x720 como "já enquadrada" e não recorta de novo)
     ou null se cancelar. */
  function enquadrar(file) {
    return new Promise(async res => {
      const img = new Image(); img.src = URL.createObjectURL(file);
      try { await img.decode(); } catch (e) { alert("Esse arquivo não abriu como foto. Escolha uma imagem JPG ou PNG (se a foto for de iPhone, um print dela também funciona)."); return res(null); }
      if (!document.getElementById("eq-css")) { const st = document.createElement("style"); st.id = "eq-css";
        st.textContent = `.eq-bg{position:fixed;inset:0;z-index:9999;background:rgba(8,7,10,.97);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:18px;gap:14px;font-family:var(--body,system-ui)}
.eq-bg h3{margin:0;color:#F4ECF4;font:800 19px var(--display,system-ui);text-align:center}.eq-bg p{margin:0;color:#A99BAB;font-size:13px;text-align:center;line-height:1.45;max-width:340px}
.eq-cv{touch-action:none;cursor:grab;border-radius:16px;max-width:100%}.eq-bg input.eq-z{width:min(320px,80vw);accent-color:#F28A5C;padding:0;border:0;background:none;height:28px;outline:none}
.eq-bt{display:flex;gap:10px;width:min(340px,90vw)}.eq-bt button{flex:1;padding:14px;border-radius:999px;font:800 15px var(--display,system-ui);cursor:pointer}
.eq-ok{background:#F28A5C;color:#1D1220;border:0}.eq-no{background:transparent;color:#F4ECF4;border:1px solid #2C2632}`;
        document.head.appendChild(st); }
      const S = Math.min(340, Math.floor(window.innerWidth * 0.86)), R = S * 0.42, DPR = window.devicePixelRatio || 1;
      const bg = document.createElement("div"); bg.className = "eq-bg";
      bg.innerHTML = `<h3>Enquadre o seu rosto no círculo</h3><p>Arraste a foto e use o zoom (ou os dois dedos). Deixe o rosto e um pouco dos ombros dentro do círculo: é exatamente o que aparece no vídeo.</p>
        <canvas class="eq-cv" width="${S * DPR}" height="${S * DPR}" style="width:${S}px;height:${S}px"></canvas>
        <input class="eq-z" type="range" min="1" max="5" step="0.01" value="1" aria-label="Zoom">
        <div class="eq-bt"><button type="button" class="eq-no">Cancelar</button><button type="button" class="eq-ok">Usar esta foto</button></div>`;
      document.body.appendChild(bg); document.body.style.overflow = "hidden";
      const cv = bg.querySelector("canvas"), g = cv.getContext("2d"), zr = bg.querySelector(".eq-z");
      const base = (2 * R) / Math.min(img.width, img.height);   // zoom 1 = o lado menor da foto cobre o círculo
      let z = 1, cx = img.width / 2, cy = img.height / 2;       // centro do círculo, em pixels da foto
      const esc = () => base * z;
      function limita() { const h = R / esc(); cx = Math.min(Math.max(cx, h), img.width - h); cy = Math.min(Math.max(cy, h), img.height - h); }
      function pinta() {
        limita(); const k = esc(); g.setTransform(DPR, 0, 0, DPR, 0, 0); g.fillStyle = "#100E14"; g.fillRect(0, 0, S, S);
        g.drawImage(img, S / 2 - cx * k, S / 2 - cy * k, img.width * k, img.height * k);
        g.fillStyle = "rgba(8,7,10,.62)"; g.beginPath(); g.rect(0, 0, S, S); g.arc(S / 2, S / 2, R, 0, Math.PI * 2, true); g.fill("evenodd");
        g.strokeStyle = "#F28A5C"; g.lineWidth = 3; g.beginPath(); g.arc(S / 2, S / 2, R, 0, Math.PI * 2); g.stroke();
      }
      const pts = new Map(); let d0 = 0, z0 = 1;
      cv.addEventListener("pointerdown", e => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]);
        if (pts.size === 2) { const [a, b] = [...pts.values()]; d0 = Math.hypot(a[0] - b[0], a[1] - b[1]); z0 = z; } });
      cv.addEventListener("pointermove", e => { if (!pts.has(e.pointerId)) return; const ant = pts.get(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]);
        if (pts.size === 1) { cx -= (e.clientX - ant[0]) / esc(); cy -= (e.clientY - ant[1]) / esc(); }
        else if (pts.size === 2 && d0) { const [a, b] = [...pts.values()]; z = Math.min(5, Math.max(1, z0 * Math.hypot(a[0] - b[0], a[1] - b[1]) / d0)); zr.value = z; }
        pinta(); });
      const solta = e => { pts.delete(e.pointerId); if (pts.size < 2) d0 = 0; };
      cv.addEventListener("pointerup", solta); cv.addEventListener("pointercancel", solta);
      cv.addEventListener("wheel", e => { e.preventDefault(); z = Math.min(5, Math.max(1, z * (e.deltaY < 0 ? 1.08 : 0.92))); zr.value = z; pinta(); }, { passive: false });
      zr.oninput = () => { z = +zr.value; pinta(); };
      function fecha(v) { bg.remove(); document.body.style.overflow = ""; URL.revokeObjectURL(img.src); res(v); }
      bg.querySelector(".eq-no").onclick = () => fecha(null);
      bg.querySelector(".eq-ok").onclick = () => { const h = R / esc(), o = document.createElement("canvas"); o.width = o.height = 720;
        const oc = o.getContext("2d"); oc.imageSmoothingQuality = "high"; oc.drawImage(img, cx - h, cy - h, 2 * h, 2 * h, 0, 0, 720, 720);
        fecha(o.toDataURL("image/jpeg", 0.9)); };
      pinta();
    });
  }

  /* E-mail com erro comum de domínio (gmial.com, hotmal.com, gmail.con): sugere o certo abaixo do campo. */
  const DOMS = ["gmail.com", "hotmail.com", "outlook.com", "yahoo.com.br", "yahoo.com", "icloud.com", "live.com", "bol.com.br",
    "uol.com.br", "terra.com.br", "hotmail.com.br", "outlook.com.br", "msn.com", "me.com", "globo.com", "ig.com.br"];
  function lev(a, b) { const m = a.length, n = b.length, d = Array.from({ length: m + 1 }, (_, i) => [i, ...Array(n).fill(0)]);
    for (let j = 1; j <= n; j++) d[0][j] = j;
    for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[m][n]; }
  function sugereEmail(v) {
    const m = String(v || "").trim().toLowerCase().match(/^([^@\s]+)@([^@\s]+)$/); if (!m) return "";
    let dom = m[2].replace(/\.+$/, "");
    if (/^gmail\.com\.br$/.test(dom)) dom = "gmail.com";
    if (DOMS.indexOf(dom) >= 0) return dom === m[2] ? "" : m[1] + "@" + dom;
    let best = "", bd = 9;
    DOMS.forEach(x => { const d = lev(dom, x); if (d < bd) { bd = d; best = x; } });
    return bd > 0 && bd <= 2 ? m[1] + "@" + best : "";
  }
  function vigiaEmail() {
    const el = document.getElementById("email"); if (!el || el.dataset.vigia) return; el.dataset.vigia = "1";
    const dica = document.createElement("div"); dica.className = "fx-emdica"; dica.style.cssText = "display:none;margin-top:8px;font-size:13px;color:#F4ECF4;background:rgba(242,138,92,.12);border:1px solid #F28A5C;border-radius:10px;padding:9px 12px;line-height:1.45";
    el.insertAdjacentElement("afterend", dica);
    const olha = () => { const s = sugereEmail(el.value);
      if (!s) { dica.style.display = "none"; return; }
      dica.innerHTML = `Você quis dizer <b>${esc(s)}</b>? <button type="button" style="background:none;border:0;color:#F28A5C;font:700 13px inherit;text-decoration:underline;cursor:pointer;padding:0;margin-left:4px">Corrigir</button>`;
      dica.style.display = "block";
      dica.querySelector("button").onclick = () => { el.value = s; dica.style.display = "none"; el.dispatchEvent(new Event("input", { bubbles: true })); }; };
    el.addEventListener("blur", olha); el.addEventListener("change", olha);
    el.addEventListener("input", () => { if (dica.style.display !== "none" && !sugereEmail(el.value)) dica.style.display = "none"; });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", vigiaEmail); else setTimeout(vigiaEmail, 0);

  /* Pedidos já enviados neste aparelho (para avisar pedido repetido da mesma prova). */
  const HIST = "radar_hist";
  const normP = t => String(t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
  function repetido(d) { if (!d.prova) return null; let h = []; try { h = JSON.parse(localStorage.getItem(HIST) || "[]"); } catch (e) {}
    return h.find(x => Date.now() - x.t < 86400e3 && x.email === String(d.email).toLowerCase() && x.prova === normP(d.prova)) || null; }
  function guardaHist(d, id) { let h = []; try { h = JSON.parse(localStorage.getItem(HIST) || "[]"); } catch (e) {}
    h = h.filter(x => Date.now() - x.t < 7 * 86400e3); h.push({ t: Date.now(), id, email: String(d.email).toLowerCase(), prova: normP(d.prova) });
    try { localStorage.setItem(HIST, JSON.stringify(h.slice(-20))); } catch (e) {} }
  const SPAM = `O vídeo chega pelo e-mail <b>radardecorrida@gmail.com</b>. Se não aparecer na caixa de entrada, confira o spam e a aba Promoções. 🎵 Ele vem <b>sem música</b>, de propósito: poste com o som que combina com o seu mood.`;
  window.RadarFluxo = {
    sugereEmail,
    enquadrar,
    /* o: { estado(): objeto com o que não está em campos com id (fotos, escolhas), aplica(estado, campos) } */
    rascunho(o) {
      let r = null; try { r = JSON.parse(localStorage.getItem(RK) || "null"); } catch (e) {}
      if (r && Date.now() - r.t < 3 * 86400e3) {
        try {
          o.aplica(r.extra || {}, r.campos || {});
          for (const id in r.campos) { const el = document.getElementById(id); if (!el || el.type === "file") continue;
            if (el.type === "checkbox") el.checked = !!r.campos[id]; else el.value = r.campos[id]; }
          if (o.depois) o.depois();
          css(); const b = document.createElement("div"); b.className = "fx-alerta";
          b.innerHTML = 'Recuperamos o que você já tinha preenchido neste aparelho. <a href="#" style="color:var(--hot);font-weight:700">Começar do zero</a>';
          b.querySelector("a").onclick = e => { e.preventDefault(); limpaRascunho(); location.reload(); };
          const f = document.getElementById("f"); f.insertBefore(b, f.firstChild);
        } catch (e) { limpaRascunho(); }
      }
      let tm = 0;
      const salva = () => { clearTimeout(tm);
        let st; try { st = { t: Date.now(), campos: campos(), extra: o.estado() }; } catch (e) { return; }
        for (const lim of [Infinity, 400000, 0]) {
          try { localStorage.setItem(RK, JSON.stringify(lim === Infinity ? st : semFotos(st, lim))); return; } catch (e) {} }
      };
      const logo = () => { clearTimeout(tm); tm = setTimeout(salva, 700); };
      document.addEventListener("input", logo, true);
      document.addEventListener("change", () => { logo(); setTimeout(salva, 2500); setTimeout(salva, 6000); }, true);
      document.addEventListener("click", logo, true);
      document.addEventListener("visibilitychange", () => { if (document.hidden) salva(); });
      window.addEventListener("pagehide", salva);
      return { salva, limpa: limpaRascunho };
    },
    /* Tempo: a pessoa digita só os números e os dois-pontos entram sozinhos (005412 → 0:54:12, 4246 → 42:46). */
    tempo(el) {
      const fmt = v => { const d = v.replace(/\D/g, "").slice(0, 6); if (d.length <= 2) return d;
        if (d.length <= 4) return d.slice(0, d.length - 2) + ":" + d.slice(-2);
        return String(+d.slice(0, d.length - 4)) + ":" + d.slice(-4, -2) + ":" + d.slice(-2); };
      el.setAttribute("inputmode", "numeric"); el.setAttribute("autocomplete", "off");
      el.addEventListener("input", () => { const n = fmt(el.value); if (n !== el.value) { el.value = n; el.dispatchEvent(new Event("change")); } });
      if (el.value) el.value = fmt(el.value);
    },
    /* Cidade: sugere os municípios do Brasil enquanto a pessoa digita. */
    cidades(el) {   // lista própria (o datalist do Android mostrava as cidades mas não deixava tocar)
      el.setAttribute("autocomplete", "off");
      const box = document.createElement("div"); box.className = "fx-cid";
      box.style.cssText = "display:none;margin-top:6px;border:1px solid #2C2632;border-radius:12px;overflow:hidden;background:#100E14";
      el.insertAdjacentElement("afterend", box);
      const sem = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
      let L = null;
      const carrega = () => new Promise(ok => { if (L) return ok(); if (window.RADAR_CIDADES) { L = window.RADAR_CIDADES.split(";").map(x => { const [n, u] = x.split("|"); return [n + " - " + u, sem(n)]; }); return ok(); }
        const s = document.createElement("script"); s.src = "/video/cidades.js"; s.onload = () => { carrega().then(ok); }; s.onerror = () => ok(); document.head.appendChild(s); });
      const fecha = () => { box.style.display = "none"; box.innerHTML = ""; };
      el.addEventListener("focus", carrega, { once: true });
      el.addEventListener("input", async () => { await carrega(); if (!L) return; const t = sem(el.value.replace(/ - [A-Z]{2}$/, "").trim());
        if (t.length < 2) return fecha();
        const a = [], b = []; for (const [v, n] of L) { if (n.startsWith(t)) a.push(v); else if (n.includes(" " + t)) b.push(v); if (a.length >= 6) break; }
        const lista = a.concat(b).slice(0, 6);
        if (!lista.length || (lista.length === 1 && lista[0] === el.value)) return fecha();
        box.innerHTML = lista.map(v => `<button type="button" data-v="${esc(v)}" style="display:block;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid #2C2632;color:#F4ECF4;font:500 15px inherit;padding:12px 14px;cursor:pointer">${esc(v)}</button>`).join("");
        box.style.display = "block";
        box.querySelectorAll("button").forEach(bt => {
          const escolhe = e => { e.preventDefault(); el.value = bt.dataset.v; fecha(); el.dispatchEvent(new Event("change", { bubbles: true })); };
          bt.addEventListener("pointerdown", escolhe); bt.addEventListener("click", escolhe); });
      });
      el.addEventListener("blur", () => setTimeout(fecha, 250));
    },
    cupom: () => cupom,
    revisar(o) {
      if (q.get("pago") === "1") return enviaPago(o);   /* comprou primeiro (página de venda nova, 27/12/2026): só salva os dados, sem pagamento */
      const M = window.RadarMetricas, mp = () => ({ produto: /corrida/.test(location.pathname) ? "corrida" : "hyrox", tipo: o.dados && o.dados.tipo, versao: (o.dados && o.dados.versao) || new URLSearchParams(location.search).get("versao") || undefined, total: o.total, cupom: cupom ? 1 : 0 });
      if (M) M.cap("formulario_envio", mp());
      mostraForm(false);
      const extras = o.extras || [];
      const tot = o.total + extras.reduce((t, x) => t + x.valor, 0);
      const rep = repetido(o.dados), sug = sugereEmail(o.dados.email);
      const p = painel(`<div class="fx-passos"><div class="on"></div><div class="on"></div></div>
        <div class="tag" style="margin-top:6px">Etapa 2 de 2 · Confira e pague</div>
        <h1 style="margin-bottom:16px">Tudo certo! Falta só o pagamento.</h1>
        <div class="card">${o.linhas.map(([a, b]) => `<div class="fx-lin"><span>${esc(a)}</span><b>${esc(b)}</b></div>`).join("")}
          ${o.fotos && o.fotos.length ? `<div class="fx-lin"><span>Foto${o.fotos.length > 1 ? "s" : ""}</span><b class="fx-fotos">${o.fotos.map(f => `<i style="background-image:url(${f})"></i>`).join("")}</b></div>` : ""}
          <div class="fx-lin"><span>Entrega</span><b>${esc(o.dados.email)}</b></div></div>
        ${extras.length ? `<div class="fx-alerta">Na página de pagamento, <b>marque ${extras.length > 1 ? "os adicionais" : "o adicional"}</b>: ${extras.map(x => `<b>${esc(x.rotulo)}</b> (${brl(x.valor)})`).join(" e ")}. Ele${extras.length > 1 ? "s aparecem" : " aparece"} logo acima do botão de pagar.</div>` : ""}
        ${sug ? `<div class="fx-alerta">Confira o e-mail: <b>${esc(o.dados.email)}</b>. Não seria <b>${esc(sug)}</b>? O vídeo vai para o e-mail escrito aqui. Se estiver errado, toque em "Voltar e corrigir".</div>` : ""}
        ${rep ? `<div class="fx-alerta">Você já fez um pedido dessa prova com este e-mail nas últimas 24 horas${rep.id ? ` (pedido <b>${esc(rep.id)}</b>)` : ""}. Se for outro vídeo (outra pessoa ou outro formato), pode seguir normalmente.</div>` : ""}
        <div class="fx-tot"><span>Total</span><b>${brl(tot)}</b></div>
        ${cupom ? `<p class="fx-nota">Cupom <b>${esc(cupom.toUpperCase())}</b> aplicado no pagamento.</p>` : ""}
        <button class="go" id="fx-pagar" type="button">Ir para o pagamento</button>
        <div class="msg" id="fx-msg"></div>
        <p class="fx-nota">Pix ou cartão, no ambiente seguro da Kiwify, com o seu e-mail já preenchido.<br><b>Use esse mesmo e-mail no pagamento.</b> Assim que o pagamento confirmar, o vídeo entra na fila sozinho.<br>${SPAM}</p>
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
              <div class="card"><p class="sub" style="margin:0">Encontramos a sua compra. Pedido <b>${esc(j.id)}</b>. O vídeo chega no e-mail <b>${esc(o.dados.email)}</b>.</p></div><p class="fx-nota">${SPAM}</p>`);
            guardaHist(o.dados, j.id); return;
          }
          guardaHist(o.dados, j.id);
          try { localStorage.setItem(CHAVE, JSON.stringify({ id: j.id, email: o.dados.email, tipo: o.dados.tipo, t: Date.now(), prazo: o.prazo || "24 horas" })); } catch (e) {}
          limpaRascunho();
          bt.textContent = "Abrindo o pagamento…";
          if (M) M.cap("ida_pagamento", mp(), true);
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
      limpaRascunho(); mostraForm(false);
      const pn = painel(`<div class="fx-ok">✓</div><div class="tag" style="text-align:center">Pagamento recebido</div>
        <h1 style="text-align:center">Pronto! Seu vídeo está a caminho.</h1>
        <div class="card"><p class="sub" style="margin:0">Pedido <b>${esc(p.id)}</b>. Seus dados já estavam salvos, então não precisa preencher nada de novo. O vídeo chega no e-mail <b>${esc(p.email)}</b>.</p></div>
        <p class="fx-nota">${SPAM}</p>
        <p class="fx-nota">Ainda vai pagar ou o pagamento não foi concluído? Volte na aba da Kiwify. Se precisar, fale com a gente pelo @radardecorrida.</p>
        <button class="fx-volta" id="fx-novo" type="button">Montar outro vídeo</button>`);
      pn.querySelector("#fx-novo").onclick = () => { try { localStorage.removeItem(CHAVE); } catch (e) {} mostraForm(true); };
      return true;
    }
  };
})();
