-- Painel dos anúncios · consulta do PostHog (ferramenta execute-sql, project 661728).
-- Rodar com truncate=false e salvar a saída de texto INTEIRA (linhas com |, com cabeçalho) em posthog.txt,
-- depois: python3 src/painel_anuncios.py --posthog posthog.txt ...
-- Uma linha por hora (Brasília), campanha (utm_campaign) e evento, nos últimos 3 dias, só nas páginas do vídeo.
-- A campanha vem da própria URL, da URL anterior (referrer, quando o cliente passa da proposta ao formulário)
-- ou do utm_campaign gravado pelo video/metricas.js.
SELECT
  formatDateTime(toStartOfHour(toTimeZone(timestamp, 'America/Sao_Paulo')), '%Y-%m-%d %H:00') AS hora,
  coalesce(
    nullIf(properties.utm_campaign, ''),
    nullIf(extract(coalesce(properties.$current_url, ''), 'utm_campaign=([A-Za-z0-9_-]+)'), ''),
    nullIf(extract(coalesce(properties.$referrer, ''), 'utm_campaign=([A-Za-z0-9_-]+)'), ''),
    ''
  ) AS campanha,
  event AS evento,
  count() AS total,
  uniq(properties.$session_id) AS sessoes
FROM events
WHERE timestamp >= now() - INTERVAL 3 DAY
  AND event IN ('$pageview', 'montar_clique', 'formulario_inicio', 'formulario_envio', 'ida_pagamento')
  AND (
    properties.$pathname LIKE '/corrida/%'
    OR properties.$pathname LIKE '/percurso/%'
    OR properties.$pathname LIKE '/video/%'
  )
GROUP BY hora, campanha, evento
ORDER BY hora, campanha, evento
LIMIT 5000
