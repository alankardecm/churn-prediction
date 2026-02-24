# Guia Rápido: Importação no Power BI

## Passo 1: Importar Arquivos

No Power BI Desktop:
1. **Home → Get Data → Text/CSV**
2. Importar nesta ordem:

| # | Arquivo | Renomear para |
|---|---------|---------------|
| 1 | `dim_nivel_risco.csv` | dim_nivel_risco |
| 2 | `dim_cidade.csv` | dim_cidade |
| 3 | `dim_calendario.csv` | dim_calendario |
| 4 | `dataset_ml_churn.csv` | fato_contratos |
| 5 | `fato_churn_historico_limpo.csv` | fato_churn |

> ⚠️ Execute `python prepare_powerbi_clean.py` antes para gerar o arquivo limpo

---

## Passo 2: Criar Relacionamentos

**Model View → Arrastar campos**:

```
fato_contratos[nivel_rb]  →  dim_nivel_risco[nivel]
fato_contratos[cidade]    →  dim_cidade[cidade]
fato_churn[mes_nome]      →  dim_calendario[mes_nome]
```

---

## Passo 3: Medidas DAX

Criar nova medida (Home → New Measure):

### KPIs Principais

```dax
MRR Total = SUM(fato_contratos[valor])
```

```dax
Clientes Em Risco = 
CALCULATE(
    DISTINCTCOUNT(fato_contratos[cod_cliente]),
    fato_contratos[nivel_rb] IN {"1. CRITICO", "2. ALTO"}
)
```

```dax
MRR Em Risco = 
CALCULATE(
    SUM(fato_contratos[valor]),
    fato_contratos[nivel_rb] IN {"1. CRITICO", "2. ALTO"}
)
```

```dax
Taxa de Risco = 
DIVIDE([Clientes Em Risco], DISTINCTCOUNT(fato_contratos[cod_cliente]), 0)
```

```dax
Vencendo 30d = 
CALCULATE(
    COUNT(fato_contratos[num_contrato]),
    fato_contratos[dias_vencto] >= 0 && fato_contratos[dias_vencto] <= 30
)
```

---

## Passo 4: Primeira Visualização

1. Criar página "Executive Overview"
2. Adicionar 6 Cards:
   - Total Contratos: `COUNT(fato_contratos[num_contrato])`
   - MRR Total: `[MRR Total]`
   - Clientes em Risco: `[Clientes Em Risco]`
   - MRR em Risco: `[MRR Em Risco]`
   - Taxa de Risco: `[Taxa de Risco]`
   - Vencendo 30d: `[Vencendo 30d]`

3. Adicionar Donut Chart:
   - Legend: `nivel_rb`
   - Values: `COUNT(num_contrato)`

---

## Validação

Valores esperados:
- Total Contratos: **5.845**
- Clientes em Risco: **~112**
- MRR em Risco: **~R$ 42.537**
