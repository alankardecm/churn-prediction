# 📊 CHURN PREDICTOR - APRESENTAÇÃO GERENCIAL
## AM Consultoria | Dezembro 2025

---

# 📈 VISÃO GERAL

## KPIs PRINCIPAIS

| Métrica | Valor |
|---------|-------|
| **Total Contratos Ativos** | 5.845 |
| **Clientes Únicos** | 2.649 |
| **MRR Total** | R$ 4.736.281 |
| **Ticket Médio** | R$ 810 |
| **Cancelamentos 2025** | 1.680 |
| **MRR Perdido 2025** | R$ 1.651.938 |
| **Taxa Churn 2025** | 28,7% |

---

# 🚨 CONTRATOS EM RISCO

## Análise por Machine Learning

| Nível | Contratos | MRR em Risco | Ticket Médio |
|-------|-----------|--------------|--------------|
| 🔴 **CRÍTICO** | 246 | R$ 184.037 | R$ 748 |
| 🟠 **ALTO** | 241 | R$ 245.297 | R$ 1.018 |
| 🟡 **MÉDIO** | 771 | R$ 869.868 | R$ 1.128 |
| 🟢 **BAIXO** | 4.587 | R$ 3.437.079 | R$ 749 |

**Total em Risco (Crítico + Alto): 487 contratos = R$ 429.334**

---

## Análise Rule-Based (Regras de Negócio)

| Nível | Contratos | MRR em Risco | Ticket Médio |
|-------|-----------|--------------|--------------|
| 🔴 **CRÍTICO** | 205 | R$ 75.443 | R$ 368 |
| 🟠 **ALTO** | 751 | R$ 359.797 | R$ 479 |
| 🟡 **MÉDIO** | 1.331 | R$ 738.973 | R$ 555 |
| 🟢 **BAIXO** | 3.558 | R$ 3.562.068 | R$ 1.001 |

**Total em Risco (Crítico + Alto): 956 contratos = R$ 435.240**

---

# 🎯 PRIORIDADE MÁXIMA

## Contratos identificados por AMBOS os métodos

| Métrica | Valor |
|---------|-------|
| **Contratos** | 76 |
| **MRR em Risco** | R$ 59.534 |
| **Confiança** | ALTA |

> ⚠️ **Ação Imediata Recomendada:** Abordar os 76 contratos de prioridade máxima primeiro.

---

# 📅 CHURN POR MÊS - 2025

| Mês | Cancelamentos | MRR Perdido |
|-----|---------------|-------------|
| Janeiro | 1.096 | - |
| Fevereiro | 51 | R$ 267.309 |
| Abril | 63 | R$ 202.006 |
| Agosto | 118 | R$ 312.786 |
| Setembro | 90 | R$ 360.731 |
| Novembro | 146 | R$ 291.262 |
| Dezembro | 116 | R$ 217.845 |

---

# 🏙️ RISCO POR CIDADE (TOP 10)

| Cidade | Contratos | MRR | Score Médio |
|--------|-----------|-----|-------------|
| Campinas | 1.521 | R$ 1.197.257 | 26.2 |
| São Paulo | 527 | R$ 608.408 | 20.8 |
| Jundiaí | 571 | R$ 342.914 | 18.8 |
| Valinhos | 720 | R$ 316.591 | 29.8 |
| Piracicaba | 281 | R$ 236.622 | 21.9 |
| Vinhedo | 193 | R$ 167.365 | 20.7 |
| Itupeva | 121 | R$ 131.004 | 18.6 |
| Sumaré | 188 | R$ 115.495 | 21.4 |
| Paulínia | 130 | R$ 91.460 | 17.8 |
| Hortolândia | 81 | R$ 77.366 | 20.7 |

> ⚠️ **Valinhos** tem o maior score médio de risco (29.8)

---

# ⏰ RISCO POR PRAZO DE CONTRATO

| Prazo | Contratos | MRR | Score Médio |
|-------|-----------|-----|-------------|
| **12 meses** | 1.207 | R$ 1.062.204 | **34.4** 🔴 |
| 18 meses | 144 | R$ 111.994 | 31.7 |
| 24 meses | 1.667 | R$ 1.302.245 | 22.0 |
| 36 meses | 2.469 | R$ 1.976.726 | 17.3 |
| 48 meses | 288 | R$ 180.680 | 18.8 |
| 60 meses | 70 | R$ 102.433 | 20.1 |

> 📌 **Contratos de 12 meses têm o maior risco (score 34.4)**

---

# 📆 RISCO POR TEMPO DE CASA

| Tempo | Contratos | MRR | Score Médio |
|-------|-----------|-----|-------------|
| **0-3 meses** | 276 | R$ 211.062 | **35.1** 🔴 |
| 3-6 meses | 275 | R$ 209.986 | 30.8 |
| 6-12 meses | 521 | R$ 413.290 | 25.1 |
| 12-24 meses | 1.571 | R$ 1.117.709 | 22.7 |
| 24-36 meses | 1.556 | R$ 1.420.068 | 19.8 |
| 36+ meses | 1.646 | R$ 1.364.167 | 21.0 |

> 📌 **Clientes novos (0-6 meses) têm maior risco de churn**

---

# 📆 SITUAÇÃO DE VENCIMENTO

| Situação | Contratos | MRR | Score Médio |
|----------|-----------|-----|-------------|
| **Já Vencido** | 56 | R$ 33.795 | **52.2** 🔴 |
| Vence em 30 dias | 193 | R$ 172.119 | 40.5 |
| Vence em 60 dias | 170 | R$ 131.647 | 33.6 |
| Vence em 90 dias | 348 | R$ 256.471 | 33.1 |
| Vence em 6 meses | 558 | R$ 376.481 | 27.8 |
| Mais de 6 meses | 4.520 | R$ 3.765.769 | 19.7 |

> ⚠️ **249 contratos (R$ 205.914) vencem nos próximos 30 dias ou já venceram!**

---

# 💰 DISTRIBUIÇÃO POR FAIXA DE VALOR

| Faixa | Contratos | MRR | Score Médio |
|-------|-----------|-----|-------------|
| Até R$ 150 | 696 | R$ 33.343 | **31.3** 🔴 |
| R$ 150-300 | 865 | R$ 185.071 | 28.0 |
| R$ 300-500 | 1.313 | R$ 538.184 | 23.9 |
| R$ 500-800 | 1.265 | R$ 800.389 | 20.6 |
| R$ 800-1.500 | 1.008 | R$ 1.062.097 | 18.6 |
| Acima R$ 1.500 | 698 | R$ 2.117.197 | 14.6 |

> 📌 **Contratos de menor valor têm maior risco de churn**

---

# 🔍 FATORES DE RISCO (Rule-Based)

| Fator | Peso Máximo | Contribuição Média |
|-------|-------------|-------------------|
| **Vencimento** | 25 pts | 2.4 pts |
| **Tempo de Casa** | 20 pts | 3.9 pts |
| **Prazo** | 18 pts | 5.1 pts |
| **Valor** | 15 pts | 7.0 pts |
| **Localização** | 12 pts | 4.1 pts |
| **Tipo Especial** | 10 pts | 0.3 pts |

> O **valor do contrato** é o fator que mais contribui para o score de risco atualmente.

---

# ✅ RECOMENDAÇÕES

## Ações Imediatas

1. **Abordar os 76 contratos de PRIORIDADE MÁXIMA**
   - Identificados por ambos os métodos (ML + Rule-Based)
   - MRR em risco: R$ 59.534

2. **Foco nos contratos vencidos ou próximos do vencimento**
   - 249 contratos vencem em até 30 dias
   - MRR: R$ 205.914

3. **Atenção especial aos clientes novos (0-6 meses)**
   - 551 clientes com maior risco de churn
   - MRR: R$ 421.048

## Ações de Médio Prazo

4. **Renegociar contratos de 12 meses para prazos maiores**
   - 1.207 contratos com alto risco
   - Aumentar fidelização

5. **Programa de upsell para tickets baixos**
   - Contratos abaixo de R$ 300 têm maior risco
   - 1.561 contratos elegíveis

---

# 📁 ARQUIVOS PARA POWER BI

## Arquivos Principais

| Arquivo | Descrição | Registros |
|---------|-----------|-----------|
| `POWERBI_MASTER.csv` | Base completa consolidada | 5.869 |
| `POWERBI_CHURN_2025.csv` | Cancelamentos 2025 | 1.680 |
| `LISTA_PRIORIDADE_RETENCAO.csv` | Contratos prioritários | 76 |

## Tabelas Resumidas

| Arquivo | Descrição |
|---------|-----------|
| `TABELA_KPIs.csv` | KPIs principais |
| `TABELA_RESUMO_EXECUTIVO.csv` | Resumo executivo |
| `TABELA_RISCO_ML.csv` | Distribuição ML |
| `TABELA_RISCO_RULEBASED.csv` | Distribuição Rule-Based |
| `TABELA_COMPARATIVO_ML_RB.csv` | Comparativo |
| `TABELA_CHURN_POR_MES.csv` | Churn mensal |
| `TABELA_RISCO_POR_CIDADE.csv` | Por cidade |
| `TABELA_RISCO_POR_PRAZO.csv` | Por prazo |
| `TABELA_RISCO_POR_TEMPO.csv` | Por tempo de casa |
| `TABELA_RISCO_POR_VENCIMENTO.csv` | Por vencimento |
| `TABELA_RISCO_POR_FAIXA_VALOR.csv` | Por faixa de valor |

---

# 📊 ESTRUTURA DO POWERBI_MASTER.csv

## Campos Disponíveis (35 colunas)

### Identificação
- `cod_cliente`, `cliente`, `num_contrato`, `tipo`

### Valores
- `valor`, `faixa_valor`

### Datas
- `dt_cadastro`, `dt_term`, `ano_cadastro`, `mes_cadastro`

### Localização
- `cidade`, `bairro`

### Status
- `situacao`, `status`

### Métricas Calculadas
- `tempo_meses`, `dias_vencto`, `prazo`
- `faixa_tempo`, `faixa_vencto`

### Flags
- `is_last_mile`, `is_cortesia`, `is_permuta`

### Scores ML
- `prob_ml`, `score_ml`, `nivel_ml`

### Scores Rule-Based
- `score_valor`, `score_tempo`, `score_vencto`
- `score_prazo`, `score_tipo`, `score_local`
- `score_rb`, `nivel_rb`

### Score Final
- `score_combinado`, `risco_final`

---

# 🎨 SUGESTÕES PARA DASHBOARD

## Página 1: Visão Geral
- KPIs principais (cards)
- Gráfico de pizza: Distribuição por nível de risco
- Gráfico de barras: MRR por nível de risco
- Linha do tempo: Churn por mês

## Página 2: Análise de Risco
- Mapa de calor: Risco por cidade
- Barras: Risco por prazo de contrato
- Barras: Risco por tempo de casa
- Filtros: Cidade, Prazo, Nível de Risco

## Página 3: Ação de Retenção
- Tabela: Lista de prioridade máxima (76 contratos)
- Tabela: Contratos vencendo em 30 dias
- Cards: MRR em risco por categoria

## Página 4: Comparativo ML vs Rule-Based
- Barras comparativas: Contratos por nível
- Barras comparativas: MRR por nível
- Diagrama de Venn: Overlap entre métodos

---

**Gerado em 31/12/2025 por GitHub Copilot**
