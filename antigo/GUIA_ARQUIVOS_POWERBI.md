# 📊 GUIA DE ARQUIVOS PARA POWER BI

## Mapeamento de Arquivos por Página do Dashboard

---

## 📊 PÁGINA 1: VISÃO GERAL

| Componente | Arquivo | Descrição |
|------------|---------|-----------|
| Cards de KPIs | `TABELA_KPIs.csv` | 17 KPIs principais |
| Pizza: Distribuição de Risco ML | `TABELA_RISCO_ML.csv` | 4 níveis de risco |
| Pizza: Distribuição de Risco RB | `TABELA_RISCO_RULEBASED.csv` | 4 níveis de risco |
| Barras: MRR por Nível de Risco | `TABELA_RISCO_ML.csv` | MRR por nível |
| Linha: Churn por Mês | `TABELA_CHURN_POR_MES.csv` | 7 meses com dados |

---

## 📊 PÁGINA 2: ANÁLISE DE RISCO

| Componente | Arquivo | Descrição |
|------------|---------|-----------|
| Barras/Mapa: Risco por Cidade | `TABELA_RISCO_POR_CIDADE.csv` | Top 15 cidades |
| Barras: Risco por Prazo | `TABELA_RISCO_POR_PRAZO.csv` | 12, 18, 24, 36, 48, 60 meses |
| Barras: Risco por Tempo de Casa | `TABELA_RISCO_POR_TEMPO.csv` | 6 faixas de tempo |
| Barras: Risco por Faixa de Valor | `TABELA_RISCO_POR_FAIXA_VALOR.csv` | 6 faixas de valor |
| Barras: Situação de Vencimento | `TABELA_RISCO_POR_VENCIMENTO.csv` | 6 situações |

---

## 📊 PÁGINA 3: AÇÃO DE RETENÇÃO

| Componente | Arquivo | Descrição |
|------------|---------|-----------|
| Tabela: Prioridade Máxima | `LISTA_PRIORIDADE_RETENCAO.csv` | 76 contratos prioritários |
| Tabela: Todos os contratos | `POWERBI_MASTER.csv` | 5.869 contratos com filtros |
| Cards: Resumo | `TABELA_KPIs.csv` | KPIs de risco |

---

## 📊 PÁGINA 4: COMPARATIVO ML vs RULE-BASED

| Componente | Arquivo | Descrição |
|------------|---------|-----------|
| Barras Comparativas | `TABELA_COMPARATIVO_ML_RB.csv` | Lado a lado |
| Tabela ML | `TABELA_RISCO_ML.csv` | Detalhes ML |
| Tabela Rule-Based | `TABELA_RISCO_RULEBASED.csv` | Detalhes RB |

---

## 📊 PÁGINA DETALHADA (DRILL-DOWN)

| Componente | Arquivo | Descrição |
|------------|---------|-----------|
| Tabela completa | `POWERBI_MASTER.csv` | 35 colunas, todos os filtros |

---

## 📁 LISTA COMPLETA DE ARQUIVOS

### Bases Principais (importar primeiro)

| Arquivo | Registros | Colunas | Uso |
|---------|-----------|---------|-----|
| `POWERBI_MASTER.csv` | 5.869 | 35 | Base completa consolidada |
| `POWERBI_CHURN_2025.csv` | 1.680 | 75 | Cancelamentos 2025 |
| `LISTA_PRIORIDADE_RETENCAO.csv` | 76 | 11 | Contratos prioritários |

### Tabelas Resumidas (para gráficos)

| Arquivo | Linhas | Uso |
|---------|--------|-----|
| `TABELA_KPIs.csv` | 17 | Cards de KPIs |
| `TABELA_RESUMO_EXECUTIVO.csv` | 5 | Resumo executivo |
| `TABELA_RISCO_ML.csv` | 4 | Distribuição ML |
| `TABELA_RISCO_RULEBASED.csv` | 4 | Distribuição Rule-Based |
| `TABELA_COMPARATIVO_ML_RB.csv` | 4 | Comparativo |
| `TABELA_CHURN_POR_MES.csv` | 7 | Churn mensal |
| `TABELA_RISCO_POR_CIDADE.csv` | 15 | Por cidade |
| `TABELA_RISCO_POR_PRAZO.csv` | 6 | Por prazo |
| `TABELA_RISCO_POR_TEMPO.csv` | 6 | Por tempo de casa |
| `TABELA_RISCO_POR_VENCIMENTO.csv` | 6 | Por vencimento |
| `TABELA_RISCO_POR_FAIXA_VALOR.csv` | 6 | Por faixa de valor |

---

## 🔗 RELACIONAMENTOS SUGERIDOS

```
POWERBI_MASTER (base principal)
    └── cod_cliente → relacionar com outras tabelas se necessário
    └── num_contrato → chave única
    └── cidade → TABELA_RISCO_POR_CIDADE
    └── prazo → TABELA_RISCO_POR_PRAZO
    └── faixa_tempo → TABELA_RISCO_POR_TEMPO
    └── faixa_valor → TABELA_RISCO_POR_FAIXA_VALOR
    └── faixa_vencto → TABELA_RISCO_POR_VENCIMENTO
```

---

## 📊 COLUNAS DO POWERBI_MASTER.csv

### Identificação
- `cod_cliente` - Código do cliente
- `cliente` - Nome do cliente
- `num_contrato` - Número do contrato
- `tipo` - Tipo de contrato

### Valores
- `valor` - Valor mensal (MRR)
- `faixa_valor` - Faixa de valor categorizada

### Datas
- `dt_cadastro` - Data de cadastro
- `dt_term` - Data de término
- `ano_cadastro` - Ano de cadastro
- `mes_cadastro` - Mês de cadastro

### Localização
- `cidade` - Cidade do cliente
- `bairro` - Bairro do cliente

### Status
- `situacao` - Situação do contrato
- `status` - Status do contrato

### Métricas Calculadas
- `tempo_meses` - Tempo de casa em meses
- `dias_vencto` - Dias até vencimento
- `prazo` - Prazo do contrato
- `faixa_tempo` - Faixa de tempo categorizada
- `faixa_vencto` - Situação de vencimento categorizada

### Flags
- `is_last_mile` - É Last Mile (0/1)
- `is_cortesia` - É Cortesia (0/1)
- `is_permuta` - É Permuta (0/1)

### Scores Machine Learning
- `prob_ml` - Probabilidade de churn (0-1)
- `score_ml` - Score ML (0-100)
- `nivel_ml` - Nível de risco ML (CRITICO/ALTO/MEDIO/BAIXO)

### Scores Rule-Based (detalhados)
- `score_valor` - Pontos por valor (0-15)
- `score_tempo` - Pontos por tempo de casa (0-20)
- `score_vencto` - Pontos por vencimento (0-25)
- `score_prazo` - Pontos por prazo (0-18)
- `score_tipo` - Pontos por tipo especial (0-10)
- `score_local` - Pontos por localização (0-12)
- `score_rb` - Score total Rule-Based (0-100)
- `nivel_rb` - Nível de risco RB (CRITICO/ALTO/MEDIO/BAIXO)

### Score Final
- `score_combinado` - Média dos dois scores
- `risco_final` - Classificação final (1.PRIORIDADE MAXIMA / 2.CRITICO / 3.ALTO / 4.MEDIO / 5.BAIXO)

---

## 🎨 CORES SUGERIDAS

| Nível | Cor Hex | RGB |
|-------|---------|-----|
| CRÍTICO | #FF0000 | Vermelho |
| ALTO | #FF8C00 | Laranja |
| MÉDIO | #FFD700 | Amarelo |
| BAIXO | #32CD32 | Verde |
| PRIORIDADE MÁXIMA | #8B0000 | Vermelho escuro |

---

## ✅ CHECKLIST DE IMPORTAÇÃO

- [ ] Importar `POWERBI_MASTER.csv` como base principal
- [ ] Importar `TABELA_KPIs.csv` para cards
- [ ] Importar `TABELA_CHURN_POR_MES.csv` para linha temporal
- [ ] Importar tabelas de risco conforme necessidade
- [ ] Importar `LISTA_PRIORIDADE_RETENCAO.csv` para página de ação
- [ ] Configurar relacionamentos
- [ ] Aplicar formatação de cores por nível de risco

---

*Gerado em 31/12/2025*
