"""Gerador de dados fictícios de um provedor de internet (Presidente Prudente).

Gera contratos.csv e mensalidades.csv para análise de churn e inadimplência.
Todos os dados são fictícios (Faker + sorteios com seed fixa): resultado reproduzível.
"""

import random
from datetime import date, timedelta

import numpy as np
import pandas as pd
from faker import Faker

HOJE = date(2026, 12, 1)           # data de referência do projeto
INICIO_BASE = date(2023, 1, 1)     # primeiro contrato possível
N_CONTRATOS = 1200

PLANOS = {"100MB": 79.90, "300MB": 99.90, "500MB": 119.90, "1GB": 149.90}
PROB_CHURN = {"100MB": 0.32, "300MB": 0.25, "500MB": 0.20, "1GB": 0.12}
BAIRROS = ["Centro", "Jardim Bongiovani", "Vila Marcondes",
           "Jardim Aviação", "Vila Formosa", "Jardim Paulista"]


# ---------- Geração ----------
def gerar_contratos(n: int = N_CONTRATOS) -> pd.DataFrame:
    Faker.seed(42)
    rng = random.Random(42)
    fake = Faker("pt_BR")
    linhas = []
    for contrato_id in range(1, n + 1):
        plano = rng.choice(list(PLANOS))
        inicio = fake.date_between(start_date=INICIO_BASE, end_date=HOJE - timedelta(days=30))
        primeiro_cancelamento_possivel = inicio + timedelta(days=60)
        cancelamento = None
        if primeiro_cancelamento_possivel < HOJE and rng.random() < PROB_CHURN[plano]:
            cancelamento = fake.date_between(start_date=primeiro_cancelamento_possivel, end_date=HOJE)
        linhas.append({
            "contrato_id": contrato_id,
            "cliente_id": 10_000 + contrato_id,
            "nome": fake.name(),
            "bairro": rng.choice(BAIRROS),
            "plano": plano,
            "valor_mensal": PLANOS[plano],
            "data_inicio": inicio,
            "data_cancelamento": cancelamento,
        })
    return pd.DataFrame(linhas)


def gerar_mensalidades(contratos: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    linhas = []
    mensalidade_id = 1
    for c in contratos.itertuples(index=False):
        cancelado = pd.notna(c.data_cancelamento)
        inicio = pd.Timestamp(c.data_inicio).replace(day=1)
        fim = pd.Timestamp(c.data_cancelamento if cancelado else HOJE).replace(day=1)
        competencias = pd.date_range(inicio, fim, freq="MS")
        for i, competencia in enumerate(competencias):
            vencimento = competencia + pd.Timedelta(days=9)
            reta_final = cancelado and i >= len(competencias) - 2
            p_nao_paga = 0.30 if reta_final else 0.05
            pagamento = vencimento + pd.Timedelta(days=int(rng.choice([0, 0, 0, 1, 2, 3, 5, 8])))
            if rng.random() < p_nao_paga or pagamento > pd.Timestamp(HOJE):
                pagamento = pd.NaT
            linhas.append({
                "mensalidade_id": mensalidade_id,
                "contrato_id": c.contrato_id,
                "competencia": competencia.date(),
                "vencimento": vencimento.date(),
                "valor": c.valor_mensal,
                "data_pagamento": None if pd.isna(pagamento) else pagamento.date(),
            })
            mensalidade_id += 1
    return pd.DataFrame(linhas)


# ---------- Validações ----------
def checar_contratos(df):
    ini, can = pd.to_datetime(df.data_inicio), pd.to_datetime(df.data_cancelamento)
    assert df.contrato_id.is_unique, "contrato_id repetido"
    assert (can.dropna() >= ini[can.notna()]).all(), "cancelamento antes do início"
    assert (df.valor_mensal == df.plano.map(PLANOS)).all(), "valor não bate com o plano"
    assert df.equals(gerar_contratos()), "o resultado muda a cada execução"
    print("ok | churn:", round(100 * can.notna().mean(), 1), "%")


def checar_mensalidades(m, contratos):
    mes = lambda s: pd.to_datetime(s).dt.to_period("M").dt.to_timestamp()
    x = m.merge(contratos, on="contrato_id")
    assert not m.duplicated(["contrato_id", "competencia"]).any(), "mês repetido"
    assert (x.valor == x.valor_mensal).all(), "valor diferente do contrato"
    primeira = pd.to_datetime(m.groupby("contrato_id").competencia.min())
    esperada = mes(contratos.set_index("contrato_id").data_inicio).reindex(primeira.index)
    assert (primeira == esperada).all(), "primeira mensalidade no mês errado"
    canc = x[x.data_cancelamento.notna()]
    assert (pd.to_datetime(canc.competencia) <= mes(canc.data_cancelamento)).all(), "mensalidade depois do cancelamento"
    print("ok |", len(m), "mensalidades")


if __name__ == "__main__":
    contratos = gerar_contratos()
    mensalidades = gerar_mensalidades(contratos)
    checar_contratos(contratos)
    checar_mensalidades(mensalidades, contratos)
    contratos.to_csv("contratos.csv", index=False)
    mensalidades.to_csv("mensalidades.csv", index=False)
    print("Arquivos gerados: contratos.csv e mensalidades.csv")
