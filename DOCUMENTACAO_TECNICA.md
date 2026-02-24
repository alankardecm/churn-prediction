# Documentação Técnica: Sistema de Predição de Churn

## Visão Geral

Sistema de scoring para identificação de clientes em risco de cancelamento (churn) em uma empresa de telecom/ISP. O sistema analisa contratos ativos e gera uma lista priorizada de clientes para ações de retenção.

---

## Arquitetura

```
┌─────────────────────────────────────────────────────────────────┐
│                    FONTES DE DADOS                               │
├─────────────────┬─────────────────┬─────────────────────────────┤
│ Base ativa_Alan │ Conexoes_Alan   │ CHURN_2025.xlsx             │
│ (5.845 contratos)│ (605 conexões) │ (2.483 churns históricos)   │
└────────┬────────┴────────┬────────┴──────────────┬──────────────┘
         │                 │                        │
         ▼                 ▼                        ▼
┌─────────────────────────────────────────────────────────────────┐
│                  consolidate_data.py                             │
│     Padronização de colunas, cálculo de features temporais      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   dataset_consolidado.csv                        │
│                    5.845 registros processados                   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    churn_scoring.py                              │
│          Modelo de scoring com 7 fatores de risco               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              LISTA_PRIORIDADE_RETENCAO.csv                       │
│               140 clientes em risco (Crítico + Alto)            │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   dashboard_retencao.html                        │
│            Interface web para visualização e gestão             │
└─────────────────────────────────────────────────────────────────┘
```

---

## Scripts

### consolidate_data.py

**Propósito:** Consolida dados da Base Ativa com features calculadas.

**Uso:**
```bash
python consolidate_data.py
```

**Entrada:**
- `Base ativa_Alan.xls` - Contratos ativos

**Saída:**
- `dataset_consolidado.csv` - Dataset com features adicionadas

**Features Calculadas:**

| Campo | Descrição | Tipo |
|-------|-----------|------|
| `tempo_meses` | Meses desde cadastro do cliente | float |
| `dias_vencto` | Dias até término do contrato | int |
| `prazo` | Duração do contrato em meses | float |
| `is_last_mile` | Flag para contratos Last Mile | 0/1 |
| `is_cortesia` | Flag para cortesias | 0/1 |
| `is_permuta` | Flag para permutas | 0/1 |

---

### churn_scoring.py

**Propósito:** Aplica modelo de scoring para classificar risco de churn.

**Uso:**
```bash
python churn_scoring.py
```

**Entrada:**
- `dataset_consolidado.csv`

**Saída:**
- `dataset_ml_churn.csv` - Dataset completo com scores
- `LISTA_PRIORIDADE_RETENCAO.csv` - Apenas clientes em risco

---

## Modelo de Scoring

### Fatores de Risco (Score 0-100)

| Fator | Código | Peso Máximo | Descrição |
|-------|--------|-------------|-----------|
| **Vencimento** | `sc_vencimento` | 25 pts | Contrato vencido ou próximo |
| **Idade** | `sc_idade` | 20 pts | Cliente novo (< 6 meses) |
| **Contrato** | `sc_contrato` | 18 pts | Last Mile + prazo curto |
| **Valor** | `sc_valor` | 15 pts | R$0 ou muito baixo |
| **Last Mile** | (incluído em contrato) | 10 pts | Tipo específico de contrato |
| **Cidade** | `sc_cidade` | 8 pts | Cidades com histórico de churn |
| **Tipo** | `sc_tipo` | 5 pts | Cortesia ou Permuta |

### Classificação por Nível

| Nível | Score | Cor | Ação Recomendada |
|-------|-------|-----|------------------|
| 🔴 **CRÍTICO** | ≥ 60 | Vermelho | Contato imediato |
| 🟠 **ALTO** | 45-59 | Laranja | Contato em 7 dias |
| 🟡 **MÉDIO** | 30-44 | Amarelo | Monitorar |
| 🟢 **BAIXO** | < 30 | Verde | Manutenção |

### Regras de Scoring

#### sc_valor (0-15 pontos)
```python
def score_valor(valor):
    if valor == 0:      return 15  # Cortesia - maior risco
    elif valor < 200:   return 12
    elif valor < 500:   return 8
    elif valor < 1000:  return 5
    elif valor < 2000:  return 3
    else:               return 0   # Alto valor - menor risco
```

#### sc_idade (0-20 pontos)
```python
def score_idade(tempo_meses):
    if tempo_meses < 3:   return 20  # Muito novo
    elif tempo_meses < 6:  return 15
    elif tempo_meses < 12: return 10
    elif tempo_meses < 24: return 5
    else:                  return 0   # Cliente antigo
```

#### sc_vencimento (0-25 pontos)
```python
def score_vencimento(dias_vencto):
    if dias_vencto < 0:    return 25  # Já vencido
    elif dias_vencto <= 30: return 20  # Vence em 30 dias
    elif dias_vencto <= 60: return 15
    elif dias_vencto <= 90: return 10
    elif dias_vencto <= 180: return 5
    else:                   return 0
```

#### sc_cidade (0-8 pontos)
```python
CIDADES_RISCO = {
    'Campinas': 8,      # Maior volume = maior churn
    'Valinhos': 6,
    'Piracicaba': 6,
    'Jundiaí': 4,
    'São Paulo': 2
}
```

---

## Estrutura de Dados

### LISTA_PRIORIDADE_RETENCAO.csv

| Campo | Tipo | Descrição | Exemplo |
|-------|------|-----------|---------|
| `cod_cliente` | int | ID do cliente | 12759 |
| `cliente` | string | Nome do cliente | "EMPRESA XYZ" |
| `num_contrato` | int | Número do contrato | 7853 |
| `valor` | float | Valor mensal (R$) | 500.00 |
| `cidade` | string | Cidade do cliente | "Campinas" |
| `tipo` | string | Tipo de contrato | "Contratos BRA (36 Meses)" |
| `dt_term` | date | Data término | "2026-01-15" |
| `tempo_meses` | float | Meses desde cadastro | 12.5 |
| `dias_vencto` | int | Dias até vencimento | -30 |
| `sc_valor` | int | Score valor | 15 |
| `sc_idade` | int | Score idade | 10 |
| `sc_vencimento` | int | Score vencimento | 25 |
| `sc_contrato` | int | Score contrato | 8 |
| `sc_tipo` | int | Score tipo | 5 |
| `sc_cidade` | int | Score cidade | 8 |
| `score_rb` | int | **Score Total** | 71 |
| `justificativa` | string | Motivos principais | "Vencimento, Idade, Valor" |
| `nivel_rb` | string | Nível de risco | "1. CRITICO" |

---

## Dashboard

### Arquivo: dashboard_retencao.html

Interface web standalone que carrega `dados_retencao.csv` via JavaScript.

### Funcionalidades

| Funcionalidade | Descrição |
|----------------|-----------|
| **KPIs** | Contagem de Críticos, Altos, MRR em risco, Vencendo 30d |
| **Filtros** | Busca por cliente, cidade, nível, valor mínimo |
| **Tabela** | Ordenável por qualquer coluna |
| **Paginação** | 20 itens por página |
| **Modal de Detalhes** | Breakdown do score com barras visuais |
| **Exportação** | Download CSV filtrado |

### Como Usar

1. Gere os dados:
```bash
python consolidate_data.py
python churn_scoring.py
```

2. Copie para o dashboard:
```bash
copy LISTA_PRIORIDADE_RETENCAO.csv dados_retencao.csv
```

3. Abra o dashboard:
```bash
start dashboard_retencao.html
```

---

## Resultados

### Métricas Atuais (28/01/2026)

| Métrica | Valor |
|---------|-------|
| Total de Contratos | 5.845 |
| Clientes em Risco | 140 |
| → Críticos | 10 (0.2%) |
| → Alto Risco | 130 (2.2%) |
| MRR em Risco | R$ 42.537,97 |

### Top Cidades por Risco

| Cidade | Total Contratos | Em Risco | % Risco |
|--------|-----------------|----------|---------|
| Campinas | 1.521 | ~35 | 2.3% |
| Valinhos | 720 | ~28 | 3.9% |
| São Paulo | 527 | ~15 | 2.8% |

---

## Manutenção

### Atualização Periódica

```bash
# 1. Atualizar Base ativa_Alan.xls com novos dados

# 2. Reprocessar
python consolidate_data.py
python churn_scoring.py

# 3. Atualizar dashboard
copy LISTA_PRIORIDADE_RETENCAO.csv dados_retencao.csv
```

### Ajuste de Pesos

Para ajustar os pesos do modelo, edite as constantes em `churn_scoring.py`:

```python
WEIGHTS = {
    'valor': 15,       # Peso máximo para valor
    'idade': 20,       # Peso máximo para idade
    'vencimento': 25,  # Peso máximo para vencimento
    'contrato': 18,    # Peso máximo para tipo contrato
    'tipo': 5,         # Peso para cortesia/permuta
    'cidade': 8,       # Peso para cidade de risco
}
```

---

## Dependências

- Python 3.8+
- pandas
- openpyxl (para leitura de Excel)

```bash
pip install pandas openpyxl
```

---

## Contato

**Desenvolvido por:** AI Assistant  
**Data:** Janeiro 2026  
**Versão:** 1.0
