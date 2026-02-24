# -*- coding: utf-8 -*-
"""
CONSOLIDATE DATA - CHURN PREDICTOR
Consolida bases brutas, aplica scoring e gera relatórios para Power BI
Author: Alan Amaral - AM Consultoria
"""

import pandas as pd
import numpy as np
import os
import warnings
from datetime import datetime

warnings.filterwarnings('ignore')

# Configurações
BASE_ATIVA = 'Base ativa_Alan.xlsx'
BASE_CHURN = 'CHURN_2025.xlsx'
HOJE = pd.Timestamp.now()

print("="*70)
print("🚀 INICIANDO CONSOLIDAÇÃO DE DADOS")
print("="*70)

# 1. CARREGAR DADOS
print("\n📁 Carregando bases brutas...")
if not os.path.exists(BASE_ATIVA):
    print(f"❌ Erro: Arquivo {BASE_ATIVA} não encontrado.")
    exit()

df_ativa = pd.read_excel(BASE_ATIVA)
print(f"✅ Base ativa carregada: {len(df_ativa)} contratos")

# Renomear colunas da base ativa
df_ativa.columns = ['cod_cliente', 'cliente', 'num_contrato', 'descricao', 'tipo', 
                    'dt_cadastro', 'vigencia_de', 'dt_term', 'faturar_de', 'faturar_ate',
                    'dia_cobranca', 'valor', 'prox_reajuste', 'situacao', 'status',
                    'dt_cancelamento', 'motivo_cancelamento', 'dt_aprovacao', 'dt_criacao',
                    'bairro', 'cidade', 'dt_suspensao', 'motivo_suspensao']

# 2. CONSOLIDAR CHURN 2025
print("\n📁 Processando histórico de churn 2025...")
if not os.path.exists(BASE_CHURN):
    print(f"⚠️ Aviso: Arquivo {BASE_CHURN} não encontrado. Prosseguindo sem dados de match histórico.")
    df_churn_full = pd.DataFrame(columns=['Cliente', 'Status'])
else:
    xls_churn = pd.ExcelFile(BASE_CHURN)
    churn_sheets = [s for s in xls_churn.sheet_names if s not in ['VALIDAÇÃO DE DADOS', 'VALIDACAO']]
    
    all_churn_data = []
    for sheet in churn_sheets:
        temp_df = pd.read_excel(BASE_CHURN, sheet_name=sheet)
        # Garantir colunas mínimas
        if 'Cliente' in temp_df.columns:
            all_churn_data.append(temp_df)
    
    df_churn_full = pd.concat(all_churn_data, ignore_index=True)
    print(f"✅ Churn consolidado: {len(df_churn_full)} registros de 2025")

# 3. NORMALIZAÇÃO E MATCH
def normalizar(s):
    if pd.isna(s): return ''
    return str(s).upper().strip()

print("\n🔗 Realizando match de churn...")
clientes_churn = set(df_churn_full[df_churn_full['Status'] == 'CANCELADO']['Cliente'].apply(normalizar).unique())
df_ativa['is_churn_historico'] = df_ativa['cliente'].apply(normalizar).isin(clientes_churn).astype(int)
print(f"✅ Match concluído: {df_ativa['is_churn_historico'].sum()} contratos identificados no histórico de churn")

# 4. FEATURE ENGINEERING
print("\n🔧 Criando features...")
df_ativa['dt_cadastro'] = pd.to_datetime(df_ativa['dt_cadastro'], errors='coerce')
df_ativa['dt_term'] = pd.to_datetime(df_ativa['dt_term'], errors='coerce')
df_ativa['tempo_meses'] = (HOJE - df_ativa['dt_cadastro']).dt.days / 30
df_ativa['dias_vencto'] = (df_ativa['dt_term'] - HOJE).dt.days

def extrair_prazo(tipo):
    tipo = str(tipo)
    if '12 Meses' in tipo: return 12
    elif '18 Meses' in tipo: return 18
    elif '24 Meses' in tipo: return 24
    elif '36 Meses' in tipo: return 36
    elif '48 Meses' in tipo: return 48
    elif '60 Meses' in tipo: return 60
    return 24

df_ativa['prazo'] = df_ativa['tipo'].apply(extrair_prazo)
df_ativa['is_last_mile'] = df_ativa['tipo'].str.contains('Last Mile', case=False, na=False).astype(int)
df_ativa['is_cortesia'] = df_ativa['tipo'].str.contains('Cortesia', case=False, na=False).astype(int)
df_ativa['is_permuta'] = df_ativa['tipo'].str.contains('Permuta', case=False, na=False).astype(int)

# 5. RULE-BASED SCORING (Lógica detalhada)
def detailed_score_rb(row):
    scores = {}
    
    # Valor
    v = row['valor']
    if v < 150: scores['Valor'] = 15
    elif v < 300: scores['Valor'] = 12
    elif v < 500: scores['Valor'] = 8
    elif v < 800: scores['Valor'] = 5
    elif v < 1500: scores['Valor'] = 3
    else: scores['Valor'] = 0
    
    # Tempo
    t = row['tempo_meses']
    if t < 3: scores['Idade'] = 20
    elif t < 6: scores['Idade'] = 15
    elif t < 12: scores['Idade'] = 10
    elif t < 24: scores['Idade'] = 5
    else: scores['Idade'] = 0
    
    # Vencimento
    d = row['dias_vencto']
    if pd.isna(d): scores['Vencimento'] = 10
    elif d < 0: scores['Vencimento'] = 25
    elif d <= 30: scores['Vencimento'] = 20
    elif d <= 60: scores['Vencimento'] = 15
    elif d <= 90: scores['Vencimento'] = 10
    elif d <= 180: scores['Vencimento'] = 5
    else: scores['Vencimento'] = 0
    
    # Prazo
    p = row['prazo']
    p_score = 0
    if p == 12: p_score += 15
    elif p == 18: p_score += 10
    elif p == 24: p_score += 5
    if row['is_last_mile']: p_score += 3
    scores['Contrato'] = min(p_score, 18)
    
    # Tipos
    t_score = 0
    if row['is_cortesia']: t_score += 5
    if row['is_permuta']: t_score += 5
    scores['Tipo'] = t_score
    
    # Localização
    cid = normalizar(row['cidade'])
    if 'SAO PAULO' in cid: scores['Cidade'] = 10
    elif 'CAMPINAS' in cid: scores['Cidade'] = 8
    elif any(x in cid for x in ['JUNDIAI', 'PIRACICABA']): scores['Cidade'] = 6
    elif any(x in cid for x in ['VALINHOS', 'VINHEDO', 'SUMARE']): scores['Cidade'] = 4
    else: scores['Cidade'] = 2
    
    total = sum(scores.values())
    
    # Justificativa (fatores com mais pontos)
    sorted_factors = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    reasons = [f"{k}" for k, v in sorted_factors if v > 5]
    justificativa = ", ".join(reasons[:3]) if reasons else "Risco Baixo"
    
    return pd.Series([
        scores['Valor'], scores['Idade'], scores['Vencimento'], 
        scores['Contrato'], scores['Tipo'], scores['Cidade'], 
        min(total, 100), justificativa
    ])

print("\n⚖️ Calculando Scoring Detalhado...")
score_cols = ['sc_valor', 'sc_idade', 'sc_vencimento', 'sc_contrato', 'sc_tipo', 'sc_cidade', 'score_rb', 'justificativa']
df_ativa[score_cols] = df_ativa.apply(detailed_score_rb, axis=1)

def classificar_risco(s):
    if s >= 45: return '1. CRITICO'
    elif s >= 35: return '2. ALTO'
    elif s >= 25: return '3. MEDIO'
    else: return '4. BAIXO'

df_ativa['nivel_rb'] = df_ativa['score_rb'].apply(classificar_risco)

# 6. GERAÇÃO DE ARQUIVOS POWER BI
print("\n💾 Gerando arquivos CSV para Power BI...")

# Colunas selecionadas para relatórios mais limpos
cols_relatorio = [
    'cod_cliente', 'cliente', 'num_contrato', 'valor', 'cidade', 
    'tempo_meses', 'dias_vencto', 'prazo', 'is_last_mile', 'is_cortesia',
    'score_rb', 'nivel_rb', 'justificativa',
    'sc_valor', 'sc_idade', 'sc_vencimento', 'sc_contrato', 'sc_tipo', 'sc_cidade'
]

# POWERBI_MASTER.csv
df_ativa.to_csv('POWERBI_MASTER.csv', index=False, encoding='utf-8-sig')

# LISTA_PRIORIDADE_RETENCAO.csv (Ordenada por criticidade)
prioridade = df_ativa[df_ativa['score_rb'] >= 35].sort_values(by='score_rb', ascending=False)
prioridade[cols_relatorio].to_csv('LISTA_PRIORIDADE_RETENCAO.csv', index=False, encoding='utf-8-sig')

# TABELA_KPIs.csv (Exemplo simplificado)
kpis = {
    'Métrica': ['Total Contratos', 'MRR Total', 'Contratos Risco Crítico', 'MRR em Risco Crítico'],
    'Valor': [
        len(df_ativa),
        df_ativa['valor'].sum(),
        len(df_ativa[df_ativa['nivel_rb'] == 'CRITICO']),
        df_ativa[df_ativa['nivel_rb'] == 'CRITICO']['valor'].sum()
    ]
}
pd.DataFrame(kpis).to_csv('TABELA_KPIs.csv', index=False, encoding='utf-8-sig')

# TABELA_RISCO_RULEBASED.csv
risco_rb = df_ativa.groupby('nivel_rb').agg({'num_contrato': 'count', 'valor': 'sum'}).reset_index()
risco_rb.columns = ['Nível', 'Qtd', 'MRR']
risco_rb.to_csv('TABELA_RISCO_RULEBASED.csv', index=False, encoding='utf-8-sig')

# LISTA_PRIORIDADE_RETENCAO.csv (Score RB >= 45)
prioridade = df_ativa[df_ativa['score_rb'] >= 45].sort_values(by='score_rb', ascending=False)
prioridade.to_csv('LISTA_PRIORIDADE_RETENCAO.csv', index=False, encoding='utf-8-sig')

# TABELA_RISCO_POR_CIDADE.csv
cidade_risco = df_ativa.groupby('cidade').agg({'score_rb': 'mean', 'num_contrato': 'count'}).nlargest(15, 'num_contrato').reset_index()
cidade_risco.to_csv('TABELA_RISCO_POR_CIDADE.csv', index=False, encoding='utf-8-sig')

# CHURN HISTORICO PARA POWERBI
df_churn_full.to_csv('POWERBI_CHURN_2025.csv', index=False, encoding='utf-8-sig')

print("\n" + "="*70)
print("✅ CONSOLIDAÇÃO CONCLUÍDA COM SUCESSO!")
print("Arquivos gerados: POWERBI_MASTER, TABELA_KPIs, TABELA_RISCO_RULEBASED, LISTA_PRIORIDADE_RETENCAO, etc.")
print("="*70)
