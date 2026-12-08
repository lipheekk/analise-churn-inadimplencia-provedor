-- Churn por coorte: contratos, cancelados e % de churn por mês de início.
SELECT
    DATE_TRUNC('month', data_inicio)::date AS coorte,
    COUNT(*) AS contratos,
    COUNT(*) FILTER (WHERE data_cancelamento IS NOT NULL) AS cancelados,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE data_cancelamento IS NOT NULL) / COUNT(*),
        1
    ) AS churn_pct
FROM contratos
GROUP BY 1
ORDER BY 1;
