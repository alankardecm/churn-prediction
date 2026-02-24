# -*- coding: utf-8 -*-
"""
Análise Churn V3 - Versão Simplificada
"""

import pandas as pd
import os
import json
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

DATA_DIR = r"C:\Users\Alan Moreira\Documents\52 - CHURN PREDICTION"

print("=" * 70)
print("ANALISE CHURN V3 - CORRELACAO SIMPLIFICADA")
print("=" * 70)

# 1. Carregar dados
print("\n[1] Carregando dados...")
xl = pd.ExcelFile(os.path.join(DATA_DIR, "CHURN_2025.xlsx"))
all_churns = []
for sheet in xl.sheet_names:
    try:
        df = pd.read_excel(xl, sheet_name=sheet)
        if len(df) > 0:
            df['mes'] = sheet
            all_churns.append(df)
    except:
        pass
churn_df = pd.concat(all_churns, ignore_index=True)
print(f"   Churns carregados: {len(churn_df)}")

base_ativa = pd.read_excel(os.path.join(DATA_DIR, "Base ativa_Alan.xls"))
print(f"   Base ativa carregada: {len(base_ativa)}")

# 2. Normalizar colunas
churn_df.columns = [str(c).strip().lower().replace(' ', '_') for c in churn_df.columns]
base_ativa.columns = [str(c).strip().lower().replace(' ', '_') for c in base_ativa.columns]

print(f"\nColunas churn: {list(churn_df.columns)[:8]}")
print(f"Colunas base: {list(base_ativa.columns)[:8]}")

TOTAL = len(churn_df)

# 3. Analise de motivos (from tipo_desconexao)
print("\n" + "=" * 70)
print("[2] ANALISE DE MOTIVOS DE CANCELAMENTO")
print("=" * 70)

motivo_col = None
for c in churn_df.columns:
    if 'tipo_desconex' in c or 'motivo' in c:
        motivo_col = c
        break

results = {'total': TOTAL, 'motivos': {}, 'lastmile': {}}

if motivo_col:
    print(f"\nUsando coluna: {motivo_col}")
    # Converter para Serie simples
    motivos_serie = churn_df[motivo_col].astype(str).fillna('Nao informado')
    motivos_count = {}
    for val in motivos_serie:
        motivos_count[val] = motivos_count.get(val, 0) + 1
    
    # Ordenar
    sorted_motivos = sorted(motivos_count.items(), key=lambda x: x[1], reverse=True)[:10]
    
    print("\nTOP 10 MOTIVOS:")
    for m, c in sorted_motivos:
        pct = c / TOTAL * 100
        print(f"   {m[:40]:40} {c:5} ({pct:5.1f}%)")
        results['motivos'][m[:40]] = {'count': c, 'pct': round(pct, 2)}

# 4. Analise Last Mile
print("\n" + "=" * 70)
print("[3] ANALISE LAST MILE")
print("=" * 70)

lm_col = None
for c in churn_df.columns:
    if 'last' in c:
        lm_col = c
        break

if lm_col:
    print(f"\nUsando coluna: {lm_col}")
    lm_serie = churn_df[lm_col].astype(str).fillna('Nao informado')
    lm_count = {}
    for val in lm_serie:
        lm_count[val] = lm_count.get(val, 0) + 1
    
    print("\nDistribuicao:")
    for m, c in sorted(lm_count.items(), key=lambda x: x[1], reverse=True):
        pct = c / TOTAL * 100
        print(f"   {m:30} {c:5} ({pct:5.1f}%)")
        results['lastmile'][m] = {'count': c, 'pct': round(pct, 2)}

# 5. Cruzar com base ativa por ID
print("\n" + "=" * 70)
print("[4] CRUZAMENTO COM BASE ATIVA")
print("=" * 70)

# Encontrar coluna ID no churn
churn_id = None
for c in churn_df.columns:
    if c == 'id' or c == 'contrato':
        churn_id = c
        break

base_id = None
for c in base_ativa.columns:
    if 'num_contrato' in c:
        base_id = c
        break

print(f"\nChurn ID: {churn_id}")
print(f"Base ID: {base_id}")

if churn_id and base_id:
    # Converter para string
    churn_ids = set(churn_df[churn_id].astype(str).unique())
    base_ids = set(base_ativa[base_id].astype(str).unique())
    
    # Clientes que estao em ambos
    em_ambos = churn_ids.intersection(base_ids)
    
    print(f"\n   IDs unicos no churn: {len(churn_ids)}")
    print(f"   IDs unicos na base: {len(base_ids)}")
    print(f"   IDs em ambos (retornaram?): {len(em_ambos)}")
    
    results['cruzamento'] = {
        'churns_unicos': len(churn_ids),
        'ativos_unicos': len(base_ids),
        'em_ambos': len(em_ambos)
    }

# 6. Taxa de churn por cidade (da base ativa apenas)
print("\n" + "=" * 70)
print("[5] TAXA CHURN ESTIMADA POR CIDADE")
print("=" * 70)

cidade_base = None
for c in base_ativa.columns:
    if 'cidade' in c:
        cidade_base = c
        break

pesos_cidade = {}
if cidade_base:
    print(f"\nUsando coluna: {cidade_base}")
    
    # Contar ativos por cidade
    ativos_cidade = {}
    for val in base_ativa[cidade_base].astype(str):
        ativos_cidade[val] = ativos_cidade.get(val, 0) + 1
    
    # Se tiver merge, contar churns por cidade
    # Por enquanto, usar proporcao nacional como baseline
    taxa_nacional = TOTAL / (TOTAL + len(base_ativa)) * 100
    print(f"\nTaxa nacional de churn: {taxa_nacional:.1f}%")
    
    # Top cidades por volume de ativos (as grandes provavelmente tem mais problemas)
    sorted_cidades = sorted(ativos_cidade.items(), key=lambda x: x[1], reverse=True)[:15]
    
    print("\nTOP 15 CIDADES POR VOLUME (base ativa):")
    results['cidades'] = {}
    for cidade, ativos in sorted_cidades:
        # Estimar peso baseado no volume (cidades maiores = mais exposicao)
        peso = min(10, max(1, ativos // 200))  # 1 ponto por 200 ativos
        pesos_cidade[cidade] = peso
        print(f"   {cidade:30} {ativos:5} ativos -> Peso: {peso}")
        results['cidades'][cidade] = {'ativos': ativos, 'peso': peso}

# 7. Definir pesos calibrados
print("\n" + "=" * 70)
print("[6] PESOS CALIBRADOS FINAIS")
print("=" * 70)

pesos = {
    'cidade': pesos_cidade,
    'valor': {
        'zero': 15,
        'ate_500': 12,
        'ate_1000': 8,
        'ate_2000': 4,
        'acima_2000': 0
    },
    'idade': {
        'ate_3m': 20,
        'ate_6m': 15,
        'ate_12m': 10,
        'ate_24m': 5,
        'acima_24m': 0
    },
    'vencimento': {
        'vencido': 25,
        'ate_30d': 20,
        'ate_60d': 15,
        'ate_90d': 10,
        'ate_180d': 5,
        'acima_180d': 0
    },
    'last_mile': 10,
    'contrato_curto': 8
}

# Ajustar baseado nos insights
insatisfacao = results['motivos'].get('INSATISFACAO COM SERVICO', {}).get('pct', 0)
custo = results['motivos'].get('REDUCAO DE CUSTO', {}).get('pct', 0)

print(f"\nInsights dos motivos:")
print(f"   Insatisfacao: {insatisfacao:.1f}%")
print(f"   Reducao de custo: {custo:.1f}%")

# Se reducao de custo e alto, aumentar peso de valor baixo
if custo > 10:
    pesos['valor']['ate_500'] = 15
    print("   -> Aumentando peso para contratos de baixo valor")

print("\nPesos finais:")
print(json.dumps(pesos, indent=2, ensure_ascii=False))

# 8. Salvar
pesos_path = os.path.join(DATA_DIR, "pesos_calibrados.json")
with open(pesos_path, 'w', encoding='utf-8') as f:
    json.dump(pesos, f, indent=2, ensure_ascii=False)
print(f"\nSalvo: {pesos_path}")

results_path = os.path.join(DATA_DIR, "analise_churn_completa.json")
with open(results_path, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print(f"Salvo: {results_path}")

print("\n" + "=" * 70)
print("ANALISE V3 CONCLUIDA!")
print("=" * 70)
