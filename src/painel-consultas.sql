-- Consultas do painel de métricas (PostHog, ferramenta execute-sql). Rode as TRÊS ([1a], [1b], [2]) e salve a saída
-- de texto INTEIRA de cada uma (linhas separadas por |, com a linha de cabeçalho) num arquivo, depois:
-- python3 src/painel.py agregado-a.txt agregado-b.txt diario.txt
-- O agregado é dividido em dois (períodos curtos e longos) para a saída não ser cortada; se o painel.py
-- acusar período faltando, a saída de uma consulta veio cortada: rode de novo e salve tudo.
-- Os períodos ontem/7/30/90 terminam no dia anterior (dias completos). O dia atual vem como 'hoje' e no diário,
-- mas o painel.py só o mantém com --hoje (atualização feita durante o dia, a pedido).

-- [1a] agregado: períodos curtos
WITH base AS (
  SELECT
    toDate(toTimeZone(timestamp, 'America/Sao_Paulo')) AS dia,
    toDate(toTimeZone(now(), 'America/Sao_Paulo')) AS hoje,
    event,
    properties.$session_id AS sid,
    multiIf(
      session.$entry_utm_content = 'link_in_bio', 'ig_bio',
      lower(coalesce(session.$entry_utm_medium, '')) IN ('stories', 'story', 'storie'), concat('ig_stories:', coalesce(session.$entry_utm_campaign, '')),
      extract(coalesce(session.$entry_current_url, ''), '[?&]q=([a-z0-9]+)') != '',
        concat('quem:', extract(session.$entry_current_url, '[?&]q=([a-z0-9]+)'), ':',
               if(position(coalesce(session.$entry_referring_domain, ''), 'instagram') > 0, 'instagram',
                  extract(session.$entry_current_url, '[?&]o=([a-z]+)'))),
      extract(coalesce(session.$entry_current_url, ''), '[?&]o=([a-z]+)') != '',
        concat('compartilhado:', if(position(coalesce(session.$entry_referring_domain, ''), 'instagram') > 0, 'instagram',
               extract(session.$entry_current_url, '[?&]o=([a-z]+)'))),
      match(coalesce(session.$entry_current_url, ''), '[?&]c=1(&|#|$)'), 'compartilhado',
      coalesce(session.$entry_utm_source, '') != '', concat('utm:', session.$entry_utm_source, '/', coalesce(session.$entry_utm_medium, ''), '/', coalesce(session.$entry_utm_campaign, '')),
      position(coalesce(session.$entry_referring_domain, ''), 'instagram') > 0, 'ig_outros',
      coalesce(session.$entry_referring_domain, '$direct')) AS origem,
    coalesce(properties.$device_type, '?') AS disp,
    concat(coalesce(properties.$geoip_city_name, '?'), ' - ', coalesce(properties.$geoip_subdivision_1_code, '')) AS cidade,
    coalesce(multiIf(
      event = 'aba_aberta', properties.aba,
      event = 'clique_prova', properties.prova,
      event = 'compartilhar_prova', properties.prova,
      event IN ('clique_parceiro', 'cupom_copiado'), properties.parceiro,
      event = 'clique_loja', properties.detalhe,
      event = 'seguir_instagram', properties.botao,
      event = 'compartilhar_link', properties.canal,
      event = 'calc_calculo', properties.modo,
      event = 'estado_escolhido', properties.estado,
      event = 'clique_calculadora', properties.origem,
      event = '$pageview', properties.$pathname,
      ''), '') AS chave
  FROM events
  WHERE timestamp >= now() - INTERVAL 92 DAY
    AND event IN ('$pageview', 'aba_aberta', 'clique_prova', 'compartilhar_prova', 'clique_parceiro', 'cupom_copiado',
                  'clique_loja', 'seguir_instagram', 'compartilhar_link', 'compartilhar_imagem', 'compartilhar_oferta',
                  'calc_calculo', 'estado_escolhido', 'clique_calculadora', 'abriu_link_compartilhado')
)
SELECT tupleElement(x, 1) AS p, tupleElement(x, 2) AS dim, tupleElement(x, 3) AS rotulo,
       uniq(sid) AS visitas, count() AS vezes
FROM (
  SELECT sid, arrayJoin(arrayFlatten(arrayMap(q -> arrayMap(t -> (q, tupleElement(t, 1), tupleElement(t, 2)),
             if(startsWith(q, 'ant'), [('evento', event)],
                if(event = '$pageview',
                   [('evento', event), ('origem', origem), ('disp', disp), ('cidade', cidade), ('pagina', chave)],
                   [('evento', event), (event, chave)]))),
           arrayFilter(q -> (q = 'hoje' AND dia = hoje)
                         OR (q = 'ontem' AND dia = hoje - 1)
                         OR (q = '7' AND dia < hoje AND dia >= hoje - 7)
                         OR (q = '30' AND dia < hoje AND dia >= hoje - 30)
                         OR (q = '90' AND dia < hoje AND dia >= hoje - 90)
                         OR (q = 'ant7' AND dia < hoje - 7 AND dia >= hoje - 14)
                         OR (q = 'ant30' AND dia < hoje - 30 AND dia >= hoje - 60),
                       ['hoje', 'ontem', '7', 'ant7'])))) AS x
  FROM base
)
GROUP BY p, dim, rotulo
ORDER BY p, dim, visitas DESC, vezes DESC
LIMIT 20 BY p, dim
LIMIT 3000

-- [1b] agregado: períodos longos
WITH base AS (
  SELECT
    toDate(toTimeZone(timestamp, 'America/Sao_Paulo')) AS dia,
    toDate(toTimeZone(now(), 'America/Sao_Paulo')) AS hoje,
    event,
    properties.$session_id AS sid,
    multiIf(
      session.$entry_utm_content = 'link_in_bio', 'ig_bio',
      lower(coalesce(session.$entry_utm_medium, '')) IN ('stories', 'story', 'storie'), concat('ig_stories:', coalesce(session.$entry_utm_campaign, '')),
      extract(coalesce(session.$entry_current_url, ''), '[?&]q=([a-z0-9]+)') != '',
        concat('quem:', extract(session.$entry_current_url, '[?&]q=([a-z0-9]+)'), ':',
               if(position(coalesce(session.$entry_referring_domain, ''), 'instagram') > 0, 'instagram',
                  extract(session.$entry_current_url, '[?&]o=([a-z]+)'))),
      extract(coalesce(session.$entry_current_url, ''), '[?&]o=([a-z]+)') != '',
        concat('compartilhado:', if(position(coalesce(session.$entry_referring_domain, ''), 'instagram') > 0, 'instagram',
               extract(session.$entry_current_url, '[?&]o=([a-z]+)'))),
      match(coalesce(session.$entry_current_url, ''), '[?&]c=1(&|#|$)'), 'compartilhado',
      coalesce(session.$entry_utm_source, '') != '', concat('utm:', session.$entry_utm_source, '/', coalesce(session.$entry_utm_medium, ''), '/', coalesce(session.$entry_utm_campaign, '')),
      position(coalesce(session.$entry_referring_domain, ''), 'instagram') > 0, 'ig_outros',
      coalesce(session.$entry_referring_domain, '$direct')) AS origem,
    coalesce(properties.$device_type, '?') AS disp,
    concat(coalesce(properties.$geoip_city_name, '?'), ' - ', coalesce(properties.$geoip_subdivision_1_code, '')) AS cidade,
    coalesce(multiIf(
      event = 'aba_aberta', properties.aba,
      event = 'clique_prova', properties.prova,
      event = 'compartilhar_prova', properties.prova,
      event IN ('clique_parceiro', 'cupom_copiado'), properties.parceiro,
      event = 'clique_loja', properties.detalhe,
      event = 'seguir_instagram', properties.botao,
      event = 'compartilhar_link', properties.canal,
      event = 'calc_calculo', properties.modo,
      event = 'estado_escolhido', properties.estado,
      event = 'clique_calculadora', properties.origem,
      event = '$pageview', properties.$pathname,
      ''), '') AS chave
  FROM events
  WHERE timestamp >= now() - INTERVAL 92 DAY
    AND event IN ('$pageview', 'aba_aberta', 'clique_prova', 'compartilhar_prova', 'clique_parceiro', 'cupom_copiado',
                  'clique_loja', 'seguir_instagram', 'compartilhar_link', 'compartilhar_imagem', 'compartilhar_oferta',
                  'calc_calculo', 'estado_escolhido', 'clique_calculadora', 'abriu_link_compartilhado')
)
SELECT tupleElement(x, 1) AS p, tupleElement(x, 2) AS dim, tupleElement(x, 3) AS rotulo,
       uniq(sid) AS visitas, count() AS vezes
FROM (
  SELECT sid, arrayJoin(arrayFlatten(arrayMap(q -> arrayMap(t -> (q, tupleElement(t, 1), tupleElement(t, 2)),
             if(startsWith(q, 'ant'), [('evento', event)],
                if(event = '$pageview',
                   [('evento', event), ('origem', origem), ('disp', disp), ('cidade', cidade), ('pagina', chave)],
                   [('evento', event), (event, chave)]))),
           arrayFilter(q -> (q = 'hoje' AND dia = hoje)
                         OR (q = 'ontem' AND dia = hoje - 1)
                         OR (q = '7' AND dia < hoje AND dia >= hoje - 7)
                         OR (q = '30' AND dia < hoje AND dia >= hoje - 30)
                         OR (q = '90' AND dia < hoje AND dia >= hoje - 90)
                         OR (q = 'ant7' AND dia < hoje - 7 AND dia >= hoje - 14)
                         OR (q = 'ant30' AND dia < hoje - 30 AND dia >= hoje - 60),
                       ['30', '90', 'ant30'])))) AS x
  FROM base
)
GROUP BY p, dim, rotulo
ORDER BY p, dim, visitas DESC, vezes DESC
LIMIT 20 BY p, dim
LIMIT 3000

-- [2] diario
SELECT toDate(toTimeZone(timestamp, 'America/Sao_Paulo')) AS dia, uniq(properties.$session_id) AS visitas, uniqIf(properties.$session_id, coalesce(nullIf(session.$entry_utm_source, ''), session.$entry_referring_domain, '') IN ('ig', 'l.instagram.com', 'instagram.com', 'www.instagram.com')) AS instagram FROM events WHERE timestamp >= now() - INTERVAL 92 DAY AND event = '$pageview' GROUP BY dia ORDER BY dia LIMIT 100
