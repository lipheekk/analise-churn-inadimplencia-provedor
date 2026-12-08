# Análise de Churn e Inadimplência — Provedor de Internet

Projeto de análise de dados de ponta a ponta com dados **100% fictícios** de um provedor de internet: geração dos dados em Python, modelagem e consultas em PostgreSQL e dashboard no Power BI.

## Perguntas de negócio

- Qual o percentual de cancelamento (churn) de cada coorte de clientes (mês de início do contrato)?
- Qual a taxa de inadimplência por plano e como ela varia mês a mês?

## Tecnologias

Python (pandas, numpy, Faker) · PostgreSQL · Power BI

## Estrutura

| Arquivo | Descrição |
| --- | --- |
| `gerar_dados.py` | Gera `contratos.csv` (1.200 contratos) e `mensalidades.csv`, com seed fixa e validações automáticas |
| `sql/01_schema.sql` | Criação das tabelas `contratos` e `mensalidades` |
| `sql/02_churn_por_coorte.sql` | Churn por mês de início do contrato |
| `sql/03_vw_inadimplencia.sql` | View de inadimplência por plano com variação em pontos percentuais (`LAG`) |
| `requirements.txt` | Dependências Python |

## Como executar

```bash
pip install -r requirements.txt
python gerar_dados.py
```

No `psql`, dentro de um banco vazio:

```sql
\i sql/01_schema.sql
\copy contratos FROM 'contratos.csv' CSV HEADER
\copy mensalidades FROM 'mensalidades.csv' CSV HEADER
\i sql/02_churn_por_coorte.sql
\i sql/03_vw_inadimplencia.sql
```

No Power BI: **Obter dados → Banco de dados PostgreSQL**, carregue `vw_inadimplencia` e `contratos`.

## Decisões e cuidados

- **Reprodutibilidade:** seeds fixas; rodar duas vezes gera exatamente os mesmos dados.
- **Regras de negócio:** cancelamento só após 60 dias do início; mensalidade vence dia 10; clientes prestes a cancelar atrasam mais.
- **Inadimplência:** considera só mensalidades já vencidas e sem pagamento (`data_pagamento IS NULL`).
- **Armadilhas tratadas:** divisão inteira no SQL, comparações com `NULL`, `LAG` com `PARTITION BY plano`, mensalidades após o cancelamento.
- **LGPD:** nenhum dado real de pessoa ou empresa é usado.

## Resultados (dados fictícios)

Churn geral em torno de 23%, com coortes entre 11% e 27%.

## Autor

Felipe Vieira Dal Poz — estudante de Análise e Desenvolvimento de Sistemas (Fatec Presidente Prudente).
