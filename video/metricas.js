/* Radar de Corrida · métricas do vídeo do percurso (PostHog, sem cookies e sem gravação de sessão).
   Eventos: montar_clique (páginas /corrida e /percurso), formulario_inicio, formulario_envio, ida_pagamento.
   Carregado pelas páginas de venda e pelos formulários. Não altera layout. */
(function(){
if(!window.posthog||!window.posthog.__SV){
!function(t,e){var o,n,p,r;e.__SV||(window.posthog && window.posthog.__loaded)||(window.posthog=e,e._i=[],e.init=function(i,s,a){function g(t,e){var o=e.split(".");2==o.length&&(t=t[o[0]],e=o[1]),t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}}p||((p=t.createElement("script")).type="text/javascript",p.crossOrigin="anonymous",p.async=!0,p.src=s.api_host.replace(".i.posthog.com","-assets.i.posthog.com")+"/static/array.js",p.onerror=function(){p=null},(r=t.getElementsByTagName("script")[0]).parentNode.insertBefore(p,r));var u=e;for(void 0!==a?u=e[a]=[]:a="posthog",u.people=u.people||[],Object.defineProperty(u,"toString",{configurable:!0,enumerable:!0,writable:!0,value:function(t){var e="posthog";return"posthog"!==a&&(e+="."+a),t||(e+=" (stub)"),e}}),Object.defineProperty(u.people,"toString",{configurable:!0,enumerable:!0,writable:!0,value:function(){return u.toString(1)+".people (stub)"}}),o="init capture register register_once unregister identify reset opt_in_capturing opt_out_capturing set_config get_distinct_id get_session_id".split(" "),n=0;n<o.length;n++)g(u,o[n]);e._i.push([i,s,a])},e.__SV=1)}(document,window.posthog||[]);
posthog.init('phc_zsQnmLquCtXeJS3KPduebmDL5uGw4Qd5XLUnYRgL7dzk',{api_host:'https://us.i.posthog.com',defaults:'2026-05-30',person_profiles:'identified_only',persistence:'memory',disable_session_recording:true});
}
var path=location.pathname;
var produto=/\/corrida\//.test(path)?'corrida':'hyrox';
var q=new URLSearchParams(location.search);
/* Origem do anúncio: guardada na aba (sessionStorage) para valer também no formulário e na Kiwify (desde 19/12/2026) */
var utm={};try{if(q.get('utm_source')||q.get('utm_campaign')){utm={utm_source:q.get('utm_source')||'',utm_medium:q.get('utm_medium')||'',utm_campaign:q.get('utm_campaign')||''};sessionStorage.setItem('radar_utm',JSON.stringify(utm));}else{utm=JSON.parse(sessionStorage.getItem('radar_utm')||'{}');}}catch(e){utm={};}
var origem={utm_source:q.get('utm_source')||utm.utm_source||undefined,utm_campaign:q.get('utm_campaign')||utm.utm_campaign||undefined,ref:document.referrer?new URL(document.referrer).hostname:undefined};
function cap(n,p,beacon){try{var o={};for(var k in origem)if(origem[k])o[k]=origem[k];for(var k2 in p)o[k2]=p[k2];o.pagina=path;posthog.capture(n,o,beacon?{transport:'sendBeacon'}:undefined);}catch(e){}}
/* Pixel da Meta (conjunto de dados "Radar de Corrida · Site", ID 3007672509597005, desde 19/12/2026).
   Só liga depois do OK no aviso de cookies (LGPD). Eventos: PageView, ViewContent (páginas de venda),
   Lead (formulario_inicio), InitiateCheckout (ida_pagamento). A compra (Purchase) vem da Kiwify. */
var PIXEL='3007672509597005',CK='radar_cookies',pxOn=false,pxFila=[];
function pxLiga(){if(pxOn)return;pxOn=true;
  !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
  fbq('init',PIXEL);fbq('track','PageView');
  if(!FORMP.test(path))fbq('track','ViewContent',{content_category:produto,content_name:path});
  pxFila.forEach(function(a){fbq('track',a[0],a[1]);});pxFila=[];}
function px(ev,d){if(pxOn&&window.fbq)fbq('track',ev,d);else pxFila.push([ev,d]);}
var FORMP=/^\/(corrida\/enviar|video)\//;
var consent=null;try{consent=localStorage.getItem(CK);}catch(e){}
if(consent==='ok')pxLiga();
else if(consent!=='nao'){
  var mostra=function(){if(document.getElementById('radar-ck'))return;
    var b=document.createElement('div');b.id='radar-ck';
    b.setAttribute('style','position:fixed;left:10px;right:10px;bottom:10px;z-index:99999;max-width:520px;margin:0 auto;background:#1d1720;color:#eee;border:1px solid rgba(255,255,255,.15);border-radius:14px;padding:10px 12px;display:flex;gap:10px;align-items:center;font:13px/1.35 "Plus Jakarta Sans",system-ui,sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.35)');
    b.innerHTML='<span style="flex:1">Usamos cookies para medir e melhorar os nossos anúncios. <a href="/privacidade/#cookies" style="color:#F08A5D">Saiba mais</a></span><button data-r="nao" style="background:none;border:0;color:#aaa;font:inherit;cursor:pointer;padding:6px">Agora não</button><button data-r="ok" style="background:#F08A5D;color:#1d1720;border:0;border-radius:20px;font:700 13px inherit;font-family:inherit;padding:7px 16px;cursor:pointer">OK</button>';
    b.addEventListener('click',function(e){var r=e.target.getAttribute&&e.target.getAttribute('data-r');if(!r)return;try{localStorage.setItem(CK,r);}catch(x){}b.remove();if(r==='ok')pxLiga();});
    document.body.appendChild(b);};
  if(document.body)mostra();else document.addEventListener('DOMContentLoaded',mostra);
}
var capPosthog=cap;
cap=function(n,p,beacon){capPosthog(n,p,beacon);try{
  if(n==='formulario_inicio')px('Lead',{content_category:p&&p.produto});
  else if(n==='ida_pagamento')px('InitiateCheckout',{content_category:p&&p.produto,value:p&&p.total,currency:'BRL'});
}catch(e){}};
window.RadarMetricas={cap:function(n,p,b){cap(n,p,b);},produto:produto};
/* Páginas de venda: toque em qualquer botão "Montar" (link para formulário) */
function secao(a){var h=null;[].forEach.call(document.querySelectorAll('h1,h2'),function(x){if(x.compareDocumentPosition(a)&4)h=x;});return h?(h.textContent||'').trim().slice(0,40):'topo';}
var FORM=/^\/(corrida\/enviar|video)\//;
document.addEventListener('click',function(ev){
  var a=ev.target.closest&&ev.target.closest('a[href]');if(!a)return;
  var u;try{u=new URL(a.href,location.href);}catch(e){return;}
  if(u.host!==location.host||!FORM.test(u.pathname)||FORM.test(path))return;
  var todos=[].slice.call(document.querySelectorAll('a[href]')).filter(function(x){try{var v=new URL(x.href,location.href);return v.host===location.host&&FORM.test(v.pathname);}catch(e){return false;}});
  var sec=a.closest('[data-pos]')||a.closest('section[id],div[id]');
  cap('montar_clique',{produto:produto,plano:a.dataset.plano||u.searchParams.get('tipo')||'amigos',versao:u.searchParams.get('versao')||(produto==='corrida'?'mapa':undefined),posicao_botao:(a.dataset.pos||(sec&&sec.dataset&&sec.dataset.pos)||secao(a)),ordem:todos.indexOf(a)+1,texto:(a.textContent||'').trim().slice(0,40),y_pct:Math.round(100*(a.getBoundingClientRect().top+scrollY)/document.documentElement.scrollHeight)},true);
},true);
/* Formulários: primeiro toque/digitação = início */
if(FORM.test(path)){
  var iniciou=false;
  function ini(ev){if(iniciou)return;var f=ev.target.closest&&ev.target.closest('form');if(!f)return;iniciou=true;
    cap('formulario_inicio',{produto:/corrida/.test(path)?'corrida':'hyrox',tipo:q.get('tipo')||(/amigos/.test(path)?'amigos':undefined),versao:q.get('versao')||undefined});}
  document.addEventListener('input',ini,true);document.addEventListener('change',ini,true);
}
})();
