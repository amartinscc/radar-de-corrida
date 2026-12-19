/* Radar · escolha de onde vem a foto ou o print (desde 19/12/2026, pedido do Leandro).
   Em alguns celulares (navegador do WhatsApp/Instagram, alguns Android) tocar em "Escolher foto" abria direto o
   Google Drive, sem dar opção. Agora o botão abre uma caixa com lista: Galeria, Tirar foto agora, Arquivos ou Drive.
   Cada opção ajusta o accept/capture do MESMO input e chama input.click() dentro do toque (gesto do usuário),
   então o resto da página continua ouvindo o "change" do input de sempre.
   Vale para todo label.pick ligado a um input type=file, menos o arquivo do relógio (ftatv), que é GPX/FIT. */
(function () {
  if (window.__radarEscolher) return; window.__radarEscolher = 1;
  var css = document.createElement("style");
  css.textContent =
    ".esc-cx{position:relative;display:inline-block}" +
    ".pick.esc-on:after{content:' \\25BE'}" +
    ".esc-menu{position:absolute;z-index:50;left:0;top:calc(100% + 8px);min-width:250px;background:var(--surface,#17141C);" +
    "border:1px solid var(--line,#2C2632);border-radius:16px;padding:6px;box-shadow:0 14px 40px rgba(0,0,0,.45)}" +
    ".esc-menu button{display:flex;gap:12px;align-items:center;width:100%;text-align:left;background:none;border:0;" +
    "color:var(--ink,#F4ECF4);font:600 15px var(--body,system-ui);padding:12px 12px;border-radius:11px;cursor:pointer}" +
    ".esc-menu button:active,.esc-menu button:hover{background:rgba(255,255,255,.06)}" +
    ".esc-menu button span{font-size:19px;width:24px;text-align:center}" +
    ".esc-menu small{display:block;font:400 12px var(--body,system-ui);color:var(--muted,#A99BAB);margin-top:2px}" +
    ".esc-tit{font:700 11px var(--body,system-ui);letter-spacing:2px;text-transform:uppercase;color:var(--muted,#A99BAB);padding:8px 12px 4px}";
  document.head.appendChild(css);

  var aberto = null;
  function fecha() { if (aberto) { aberto.remove(); aberto = null; } }
  document.addEventListener("click", function (e) {
    if (aberto && !aberto.contains(e.target) && !(e.target.closest && e.target.closest("label.pick"))) fecha();
  }, true);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") fecha(); });

  function opcoes(inp) {
    var selfie = /^ft(\d|[a-z0-9_-]+$)/i.test(inp.id) && inp.id !== "ftmapa" && inp.id !== "ftprint";
    var pdf = /pdf/.test(inp.getAttribute("data-accept-orig") || "");
    var l = [
      { ic: "🖼️", t: "Galeria de fotos", s: selfie ? "Uma foto sua de frente" : "O print que você já tirou", accept: "image/*", cap: null },
      { ic: "📷", t: "Tirar foto agora", s: "Abre a câmera do celular", accept: "image/*", cap: selfie ? "user" : "environment" },
      { ic: "📁", t: "Arquivos ou Google Drive", s: pdf ? "Imagem ou PDF salvo no celular ou na nuvem" : "Imagem salva no celular ou na nuvem", accept: pdf ? "image/*,application/pdf" : "image/*", cap: null, arq: true }
    ];
    return l;
  }

  document.addEventListener("click", function (e) {
    var lb = e.target.closest && e.target.closest("label.pick");
    if (!lb) return;
    var inp = document.getElementById(lb.getAttribute("for") || "");
    if (!inp || inp.type !== "file" || inp.id === "ftatv") return;
    e.preventDefault();
    if (aberto && aberto.__lb === lb) { fecha(); return; }
    fecha();
    if (!inp.hasAttribute("data-accept-orig")) inp.setAttribute("data-accept-orig", inp.getAttribute("accept") || "");
    var m = document.createElement("div");
    m.className = "esc-menu"; m.__lb = lb; m.setAttribute("role", "menu");
    m.innerHTML = '<div class="esc-tit">De onde vem a imagem?</div>';
    opcoes(inp).forEach(function (o) {
      var b = document.createElement("button");
      b.type = "button"; b.setAttribute("role", "menuitem");
      b.innerHTML = "<span>" + o.ic + "</span><div>" + o.t + "<small>" + o.s + "</small></div>";
      b.addEventListener("click", function (ev) {
        ev.preventDefault(); ev.stopPropagation();
        if (o.arq) inp.removeAttribute("accept"); else inp.setAttribute("accept", o.accept);
        if (o.cap) inp.setAttribute("capture", o.cap); else inp.removeAttribute("capture");
        fecha();
        inp.click();
        setTimeout(function () { var a = inp.getAttribute("data-accept-orig"); if (a) inp.setAttribute("accept", a); }, 1500);
      });
      m.appendChild(b);
    });
    var cx = lb.parentElement;
    if (getComputedStyle(cx).position === "static") cx.style.position = "relative";
    lb.insertAdjacentElement("afterend", m);
    m.style.left = lb.offsetLeft + "px"; m.style.top = (lb.offsetTop + lb.offsetHeight + 8) + "px";
    aberto = m;
    var r = m.getBoundingClientRect();
    if (r.right > window.innerWidth - 8) m.style.left = Math.max(0, lb.offsetLeft - (r.right - window.innerWidth + 12)) + "px";
    if (r.bottom > window.innerHeight) m.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }, true);

  function marca() { document.querySelectorAll("label.pick").forEach(function (lb) { if (lb.getAttribute("for") !== "ftatv") lb.classList.add("esc-on"); }); }
  marca(); new MutationObserver(marca).observe(document.body, { childList: true, subtree: true });
})();
