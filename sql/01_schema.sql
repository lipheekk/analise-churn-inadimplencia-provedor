-- Esquema do banco (PostgreSQL): contratos e mensalidades.
DROP TABLE IF EXISTS mensalidades;
DROP TABLE IF EXISTS contratos;

CREATE TABLE contratos (
    contrato_id       INTEGER PRIMARY KEY,
    cliente_id        INTEGER NOT NULL,
    nome              TEXT NOT NULL,
    bairro            TEXT NOT NULL,
    plano             TEXT NOT NULL,
    valor_mensal      NUMERIC(8,2) NOT NULL,
    data_inicio       DATE NOT NULL,
    data_cancelamento DATE
);

CREATE TABLE mensalidades (
    mensalidade_id  INTEGER PRIMARY KEY,
    contrato_id     INTEGER NOT NULL REFERENCES contratos (contrato_id),
    competencia     DATE NOT NULL,
    vencimento      DATE NOT NULL,
    valor           NUMERIC(8,2) NOT NULL,
    data_pagamento  DATE
);
