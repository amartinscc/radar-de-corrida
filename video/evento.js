/* Fotos do evento (até 3, opcionais) para o vídeo do percurso — 14/12/2026.
   Uso: <div id="evento"></div> + RadarEvento.liga(document.getElementById("evento"), "corrida"|"hyrox"); no envio: fotos_evento: RadarEvento.valor() */
(function () {
  const FOTOS = [null, null, null];
  const ROT = ["Início", "Meio", "Fim"];
  function reduz(f, max, q) {
    return new Promise(res => {
      const u = URL.createObjectURL(f), im = new Image();
      im.onload = () => {
        const k = Math.min(1, max / Math.max(im.width, im.height)), c = document.createElement("canvas");
        c.width = Math.round(im.width * k); c.height = Math.round(im.height * k);
        c.getContext("2d").drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(u); res(c.toDataURL("image/jpeg", q));
      };
      im.onerror = () => { URL.revokeObjectURL(u); res(null); };
      im.src = u;
    });
  }
  function css() {
    if (document.getElementById("ev-css")) return;
    const s = document.createElement("style"); s.id = "ev-css";
    s.textContent = `.ev-grade{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:6px}
.ev-slot{position:relative;aspect-ratio:4/5;border:1.5px dashed var(--line,#444);border-radius:14px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;cursor:pointer;overflow:hidden;background:rgba(255,255,255,.03);color:var(--muted,#999);font:600 12.5px var(--body,system-ui)}
.ev-slot img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.ev-slot .ev-mais{font-size:26px;line-height:1;color:var(--hot,#F28A5C)}
.ev-slot .ev-tira{position:absolute;top:6px;right:6px;width:26px;height:26px;border-radius:50%;border:0;background:rgba(0,0,0,.65);color:#fff;font:700 15px system-ui;cursor:pointer;z-index:2}
.ev-slot .ev-rot{position:absolute;left:0;right:0;bottom:0;padding:5px;background:rgba(0,0,0,.55);color:#fff;font:700 11.5px var(--body,system-ui);text-align:center;z-index:1}`;
    document.head.appendChild(s);
  }
  function pinta(el) {
    el.querySelector(".ev-grade").innerHTML = FOTOS.map((f, i) => `<label class="ev-slot" for="ev-in${i}">
      ${f ? `<img src="${f}" alt=""><button type="button" class="ev-tira" data-tira="${i}" aria-label="Tirar foto">×</button><span class="ev-rot">${ROT[i]}</span>`
          : `<span class="ev-mais">+</span><span>${ROT[i]} do vídeo</span>`}
      <input id="ev-in${i}" data-ev="${i}" type="file" accept="image/*" style="display:none"></label>`).join("");
    el.querySelectorAll("[data-ev]").forEach(inp => inp.onchange = async () => {
      const f = inp.files[0]; inp.value = ""; if (!f) return;
      const b = await reduz(f, 1600, 0.85); if (!b) return alert("Não consegui abrir essa foto. Tente outra (JPG ou PNG).");
      FOTOS[+inp.dataset.ev] = b; pinta(el);
    });
    el.querySelectorAll("[data-tira]").forEach(b => b.onclick = e => { e.preventDefault(); e.stopPropagation(); FOTOS[+b.dataset.tira] = null; pinta(el); });
  }
  function liga(el, tipo) {
    if (!el) return; css();
    const ex = tipo === "hyrox" ? "o túnel de largada, uma estação, a área de chegada ou a medalha" : "a largada, o percurso, a chegada ou a medalha";
    el.innerHTML = `<h2>Fotos do evento <span style="font-weight:600;color:var(--muted);font-size:13px">(opcional)</span></h2>
      <p class="sub">Até 3 fotos da prova para aparecer no vídeo: uma no início, uma no meio e uma no fim, numa moldura, por 1,5 segundo cada. Mande fotos do evento: ${ex}. Fotos na horizontal ou na vertical servem.</p>
      <div class="ev-grade"></div>
      <p class="hint">Sem fotos do evento, o vídeo sai normalmente, só com a foto de cada pessoa na bolinha.</p>`;
    pinta(el);
  }
  window.RadarEvento = { liga, valor: () => FOTOS.some(Boolean) ? FOTOS.map(f => f || "") : [], quantas: () => FOTOS.filter(Boolean).length };
})();
