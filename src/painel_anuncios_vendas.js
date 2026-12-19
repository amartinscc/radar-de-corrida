/* Painel dos anúncios · leitura das vendas SEM dados pessoais.
   Rodar o arquivo inteiro (javascript_tool do Chrome; começa com await) numa aba aberta em docs.google.com, com a conta do Leandro.
   Lê as abas Kiwify e Pedidos da planilha de pedidos e devolve só: hora, status, produto, valor,
   líquido, origem (utm) e prova. Nunca devolve nome, e-mail, telefone, CPF ou o JSON bruto.
   Saída: guarda o texto JSON (lista) em window.__vendas e devolve o tamanho; a ferramenta corta respostas
   longas, então ler em partes de 900 caracteres com window.__vendas.slice(...). Juntar as partes, para salvar como vendas.json e passar ao src/painel_anuncios.py. */
await (async () => {
  const PLAN = "1YW6W13uWU2ONA-HIFdgipfoIDOEF1VFQcZF8Ptfvaes";
  const base = `/spreadsheets/u/1/d/${PLAN}/gviz/tq?tqx=out:csv&sheet=`;
  function parse(t) {
    const rows = []; let r = [], f = "", q = false;
    for (let i = 0; i < t.length; i++) {
      const c = t[i];
      if (q) { if (c == '"') { if (t[i + 1] == '"') { f += '"'; i++; } else q = false; } else f += c; }
      else if (c == '"') q = true;
      else if (c == ",") { r.push(f); f = ""; }
      else if (c == "\n") { r.push(f); rows.push(r); r = []; f = ""; }
      else f += c;
    }
    if (f || r.length) { r.push(f); rows.push(r); }
    return rows;
  }
  const kiw = parse(await (await fetch(base + "Kiwify")).text());
  const ped = parse(await (await fetch(base + "Pedidos")).text());
  const hp = ped[0], iOrd = hp.indexOf("order_id"), iProva = hp.indexOf("prova"), iTipo = hp.indexOf("tipo");
  const prova = {};
  for (const r of ped.slice(1)) if (r[iOrd]) prova[r[iOrd]] = { prova: (r[iProva] || "").slice(0, 80), tipo: r[iTipo] || "" };
  const hk = kiw[0], iT = hk.indexOf("recebido_em"), iO = hk.indexOf("order_id"), iE = hk.indexOf("evento"), iB = hk.indexOf("bruto");
  const limite = Date.now() - 8 * 864e5;
  const saida = [];
  for (const r of kiw.slice(1)) {
    let j = {}; try { j = JSON.parse(r[iB]); } catch (e) { continue; }
    const t = (j.approved_date || r[iT] || "").slice(0, 16);
    if (new Date(t.replace(" ", "T") + ":00-03:00").getTime() < limite) continue;
    const tp = j.TrackingParameters || {}, cm = j.Commissions || {};
    const p = prova[r[iO]] || {};
    saida.push({
      t, evento: r[iE] || j.webhook_event_type || "", status: j.order_status || "",
      produto: ((j.Product || {}).product_name || "").replace(/ · Radar de Corrida$/, "").slice(0, 90),
      valor: cm.charge_amount || 0, liquido: cm.my_commission || 0,
      pagamento: j.payment_method || "",
      utm_source: tp.utm_source || "", utm_campaign: tp.utm_campaign || "",
      cupom: ((j.Discount || {}).code || (j.Discount || {}).coupon_code || "").toString().slice(0, 30),
      prova: p.prova || "", teste: /RADARTESTE/i.test(JSON.stringify(j.Discount || {})),
      pedido: (r[iO] || "").slice(0, 8)
    });
  }
  window.__vendas = JSON.stringify(saida);
  return window.__vendas.length;   // depois ler em partes: window.__vendas.slice(0, 900), slice(900, 1800)...
})();
