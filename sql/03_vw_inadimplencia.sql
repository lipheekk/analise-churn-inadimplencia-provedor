-- View para o Power BI: inadimplência por plano e mês, com variação em pontos percentuais.
-- Inadimplente = mensalidade já vencida e sem data_pagamento.
CREATE OR REPLACE VIEW vw_inadimplencia AS
WITH base AS (
    SELECT
        c.plano,
        m.competencia,
        COUNT(*) AS vencidas,
        COUNT(*) FILTER (WHERE m.data_pagamento IS NULL) AS inadimplentes
    FROM mensalidades m
    JOIN contratos c ON c.contrato_id = m.contrato_id
    WHERE m.vencimento < DATE '2026-12-01'
    GROUP BY c.plano, m.competencia
),
taxa AS (
    SELECT *, 100.0 * inadimplentes / vencidas AS pct
    FROM base
)
SELECT
    plano,
    competencia,
    vencidas,
    inadimplentes,
    ROUND(pct, 2) AS inadimplencia_pct,
    ROUND(pct - LAG(pct) OVER (PARTITION BY plano ORDER BY competencia), 2) AS variacao_pp
FROM taxa;
