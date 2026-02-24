#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para consolidar dados de Churn 2025 e preparar dataset para modelagem
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

def consolidar_churn():
    print('='*80)
    print('CONSOLIDAÇÃO DE DADOS DE CHURN 2025')
    print('='*80)
    
    # ETAPA 1: Ler todas as abas de churn mensal
    print('\n[1/5] Lendo dados de CHURN_2025.xlsx...')
    xl = pd.ExcelFile('CHURN_2025.xlsx')
    
    # Abas principais (excluir VALIDAÇÃO e versões sem DDoS)
    abas_meses = [s for s in xl.sheet_names 
                  if s != 'VALIDAÇÃO DE DADOS' 
                  and 'sem' not in s.lower()]
    
    all_data = []
    resumo_mensal = []
    
    for aba in abas_meses:
        try:
            df = pd.read_excel('CHURN_2025.xlsx', sheet_name=aba, header=0)
            
            # Adicionar coluna de referência
            df['ABA_MES'] = aba
            
            # Identificar coluna de status (geralmente a primeira)
            status_col = df.columns[0]
            df['STATUS_CHURN'] = df[status_col].astype(str).str.strip().str.upper()
            df['STATUS_CHURN'] = df['STATUS_CHURN'].replace({
                'CANCELADO ': 'CANCELADO',
                'CANCELADO  ': 'CANCELADO',
                'REVERTIDO ': 'REVERTIDO'
            })
            
            # Contagens
            cancelados = len(df[df['STATUS_CHURN'] == 'CANCELADO'])
            revertidos = len(df[df['STATUS_CHURN'] == 'REVERTIDO'])
            total = cancelados + revertidos
            
            resumo_mensal.append({
                'Mes': aba,
                'Total_Registros': len(df),
                'Cancelados': cancelados,
                'Revertidos': revertidos,
                'Taxa_Reversao': round(revertidos / total * 100, 1) if total > 0 else 0
            })
            
            # Filtrar apenas registros válidos
            df_validos = df[df['STATUS_CHURN'].isin(['CANCELADO', 'REVERTIDO'])]
            all_data.append(df_validos)
            
        except Exception as e:
            print(f'  Erro na aba {aba}: {e}')
    
    # Consolidar
    churn_consolidado = pd.concat(all_data, ignore_index=True)
    
    print(f'\n  Total de registros válidos (Cancelados + Revertidos): {len(churn_consolidado)}')
    
    # Mostrar resumo mensal
    df_resumo = pd.DataFrame(resumo_mensal)
    print('\n  Resumo Mensal:')
    for _, row in df_resumo.iterrows():
        print(f"    {row['Mes']:20s}: {row['Total_Registros']:4d} registros | "
              f"C={row['Cancelados']:3d} | R={row['Revertidos']:3d} | "
              f"Taxa Rev={row['Taxa_Reversao']:4.1f}%")
    
    return churn_consolidado, df_resumo

def carregar_base_ativa():
    print('\n[2/5] Carregando Base Ativa...')
    
    df_base = pd.read_excel('Base ativa_Alan.xlsx')
    print(f'  Total de contratos na base: {len(df_base):,}')
    print(f'  Clientes únicos: {df_base.iloc[:,1].nunique():,}')  # Coluna Cliente
    print(f'  Contratos únicos: {df_base.iloc[:,2].nunique():,}')  # Coluna Nº Contrato
    
    return df_base

def carregar_conexoes():
    print('\n[3/5] Carregando Conexoes...')
    
    df_conexoes = pd.read_excel('Conexoes_Alan.xlsx')
    print(f'  Total de conexoes: {len(df_conexoes):,}')
    print(f'  Servicos unicos: {df_conexoes.iloc[:,5].nunique()}')  # Coluna Servico
    print(f'  Clientes com conexoes: {df_conexoes.iloc[:,3].nunique():,}')  # Nome do Cliente
    
    return df_conexoes

def criar_dataset_modelagem(churn_df, base_df, conexoes_df):
    print('\n[4/5] Criando dataset para modelagem...')
    
    # Identificar clientes que cancelaram efetivamente (excluir revertidos)
    clientes_cancelados = churn_df[churn_df['STATUS_CHURN'] == 'CANCELADO']
    
    # Marcar na base ativa quem cancelou
    base_df['CHURN'] = 0  # Default: não cancelou
    
    # Tentar fazer o match por nome do cliente (coluna 4 no churn, coluna 1 na base)
    nomes_cancelados = set(clientes_cancelados.iloc[:,4].dropna().astype(str).str.upper().str.strip())
    base_df['CLIENTE_UPPER'] = base_df.iloc[:,1].astype(str).str.upper().str.strip()  # Coluna Cliente
    base_df.loc[base_df['CLIENTE_UPPER'].isin(nomes_cancelados), 'CHURN'] = 1
    
    churn_count = base_df['CHURN'].sum()
    print(f'  Clientes marcados com CHURN=1 na base: {churn_count}')
    
    # Agregar dados de conexoes
    print('\n  Agregando dados de conexoes...')
    
    # Contar conexoes por cliente
    conexoes_agg = conexoes_df.groupby(conexoes_df.iloc[:,3]).agg({  # Nome do Cliente
        conexoes_df.columns[0]: 'count',  # Código da Conexão
        conexoes_df.columns[5]: lambda x: list(x.unique()),  # Serviço
        conexoes_df.columns[16]: 'first',  # Cidade
        conexoes_df.columns[24]: lambda x: (x == 'Sim').sum()  # Ativo
    }).reset_index()
    
    conexoes_agg.columns = ['Cliente', 'Qtd_Conexoes', 'Servicos', 'Cidade_Conexao', 'Conexoes_Ativas']
    
    # Merge com base
    base_com_conexoes = base_df.merge(
        conexoes_agg, 
        left_on='Cliente', 
        right_on='Cliente', 
        how='left'
    )
    
    base_com_conexoes['Qtd_Conexoes'] = base_com_conexoes['Qtd_Conexoes'].fillna(0)
    base_com_conexoes['Conexoes_Ativas'] = base_com_conexoes['Conexoes_Ativas'].fillna(0)
    
    print(f'  Clientes com conexões mapeadas: {(base_com_conexoes["Qtd_Conexoes"] > 0).sum()}')
    
    return base_com_conexoes

def gerar_features(df):
    print('\n[5/5] Gerando features para modelagem...')
    
    # Criar cópia para trabalhar
    df_model = df.copy()
    
    # Feature 1: Tempo de contrato (em meses)
    try:
        df_model['Dt_Cadastro'] = pd.to_datetime(df_model.iloc[:,5], errors='coerce')  # Coluna Dt. Cadastro
        df_model['Tempo_Base_Meses'] = (datetime.now() - df_model['Dt_Cadastro']).dt.days / 30
    except:
        df_model['Tempo_Base_Meses'] = np.nan
    
    # Feature 2: Valor mensal numérico
    df_model['Valor_Mensal'] = pd.to_numeric(df_model.iloc[:,11], errors='coerce')  # Coluna Valor
    
    # Feature 3: Possui conexões
    df_model['Possui_Conexao'] = (df_model['Qtd_Conexoes'] > 0).astype(int)
    
    # Feature 4: Proporção de conexões ativas
    df_model['Prop_Conexoes_Ativas'] = np.where(
        df_model['Qtd_Conexoes'] > 0,
        df_model['Conexoes_Ativas'] / df_model['Qtd_Conexoes'],
        0
    )
    
    # Feature 5: Tipo de contrato categorizado
    df_model['Tipo_Contrato_Cat'] = df_model.iloc[:,4].astype('category').cat.codes  # Coluna Tipo
    
    # Feature 6: Cidade categorizada
    df_model['Cidade_Cat'] = df_model.iloc[:,20].astype('category').cat.codes  # Coluna Cidade do Cliente
    
    # Feature 7: Situação (Normal vs Cortesia)
    df_model['Situacao_Bin'] = (df_model.iloc[:,13] == 'Normal').astype(int)  # Coluna Situação
    
    # Feature 8: Status (Aprovado = 1, outros = 0)
    df_model['Status_Aprovado'] = (df_model.iloc[:,14] == 'Aprovado').astype(int)  # Coluna Status
    
    # Feature 9: Possui data de cancelamento prévia
    df_model['Cancelamento_Previo'] = df_model.iloc[:,15].notna().astype(int)  # Coluna Dt. Cancelamento
    
    # Selecionar colunas finais para modelo
    features_cols = [
        'Cod. Cliente', 'Cliente', 'Nº Contrato',
        'CHURN',  # Target
        'Tempo_Base_Meses',
        'Valor_Mensal',
        'Qtd_Conexoes',
        'Possui_Conexao',
        'Conexoes_Ativas',
        'Prop_Conexoes_Ativas',
        'Tipo_Contrato_Cat',
        'Cidade_Cat',
        'Situacao_Bin',
        'Status_Aprovado',
        'Cancelamento_Previo',
        'Tipo',
        'Cidade do Cliente',
        'Situação',
        'Status'
    ]
    
    df_final = df_model[[col for col in features_cols if col in df_model.columns]]
    
    return df_final

def main():
    print(f'Início: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    
    # Carregar dados
    churn_df, resumo = consolidar_churn()
    base_df = carregar_base_ativa()
    conexoes_df = carregar_conexoes()
    
    # Criar dataset
    df_modelagem = criar_dataset_modelagem(churn_df, base_df, conexoes_df)
    
    # Gerar features
    df_final = gerar_features(df_modelagem)
    
    # Salvar datasets
    print('\n' + '='*80)
    print('SALVANDO DATASETS')
    print('='*80)
    
    # 1. Dataset completo para análise
    df_modelagem.to_csv('dataset_churn_completo.csv', index=False, encoding='utf-8-sig')
    print(f'  [OK] dataset_churn_completo.csv: {len(df_modelagem):,} registros')
    
    # 2. Dataset para modelagem (com features)
    df_final.to_csv('dataset_churn_modelagem.csv', index=False, encoding='utf-8-sig')
    print(f'  [OK] dataset_churn_modelagem.csv: {len(df_final):,} registros')
    
    # 3. Resumo mensal
    resumo.to_csv('resumo_churn_mensal.csv', index=False, encoding='utf-8-sig')
    print(f'  [OK] resumo_churn_mensal.csv: {len(resumo)} meses')
    
    # 4. Lista de cancelados
    cancelados = df_final[df_final['CHURN'] == 1]
    cancelados.to_csv('clientes_churn.csv', index=False, encoding='utf-8-sig')
    print(f'  [OK] clientes_churn.csv: {len(cancelados):,} cancelados')
    
    # Estatísticas finais
    print('\n' + '='*80)
    print('RESUMO FINAL')
    print('='*80)
    print(f'  Total de contratos na base: {len(df_final):,}')
    print(f'  Contratos com CHURN=1: {df_final["CHURN"].sum():,} ({df_final["CHURN"].mean()*100:.2f}%)')
    print(f'  Contratos com CHURN=0: {(df_final["CHURN"] == 0).sum():,} ({(1-df_final["CHURN"].mean())*100:.2f}%)')
    print(f'  Clientes com conexões: {(df_final["Possui_Conexao"] == 1).sum():,}')
    
    print(f'\nFim: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')

if __name__ == '__main__':
    main()
