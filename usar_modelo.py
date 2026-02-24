#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para usar o modelo de predicao de churn em novos dados
"""

import pandas as pd
import numpy as np
import pickle
import json
from datetime import datetime

def carregar_modelo():
    """Carrega o modelo, scaler e lista de features"""
    with open('modelo_churn.pkl', 'rb') as f:
        modelo = pickle.load(f)
    with open('scaler.pkl', 'rb') as f:
        scaler = pickle.load(f)
    with open('features.json', 'r') as f:
        features = json.load(f)
    return modelo, scaler, features

def preparar_features(df):
    """Prepara as features para o modelo"""
    # Criar features adicionais (mesmas do treinamento)
    df['Valor_por_Conexao'] = df['Valor_Mensal'] / (df['Qtd_Conexoes'] + 1)
    df['Idade_Contrato_Anos'] = df['Tempo_Base_Meses'] / 12
    df['Valor_Alto'] = (df['Valor_Mensal'] > df['Valor_Mensal'].median()).astype(int)
    df['Multiplas_Conexoes'] = (df['Qtd_Conexoes'] > 1).astype(int)
    
    # Criar dummies para cidades principais
    top_cidades = ['Campinas', 'Jundiaí', 'São Paulo', 'Valinhos', 'Piracicaba', 
                   'Vinhedo', 'Sumaré', 'Paulínia', 'Itupeva', 'Hortolândia',
                   'Ribeirão Preto', 'Santos', 'Jaguariúna']
    for cidade in top_cidades:
        df[f'Cidade_{cidade}'] = (df['Cidade do Cliente'] == cidade).astype(int)
    
    # Criar dummies para tipos de contrato
    top_tipos = ['Contratos BRA (12 Meses)', 'Contratos BRA (24 Meses)', 
                 'Contratos BRA (36 Meses)', 'Contratos BRA (12 Meses) - Last Mile',
                 'Contratos BRA (24 Meses) - Last Mile']
    for tipo in top_tipos:
        col_name = f'Tipo_{tipo}'
        df[col_name] = (df['Tipo'] == tipo).astype(int)
    
    return df

def prever_churn(df, modelo, scaler, features):
    """Faz predicoes de churn para novos dados"""
    # Preparar features
    df = preparar_features(df)
    
    # Selecionar apenas features usadas no treinamento
    X = df[[f for f in features if f in df.columns]].copy()
    
    # Preencher features faltantes com 0
    for f in features:
        if f not in X.columns:
            X[f] = 0
    
    X = X[features]  # Ordenar conforme treinamento
    
    # Tratar missing values
    X = X.fillna(X.median())
    
    # Fazer predicoes
    probabilidades = modelo.predict_proba(X)[:, 1]
    predicoes = modelo.predict(X)
    
    # Categorizar risco
    def categorizar_risco(prob):
        if prob >= 0.7:
            return 'Alto'
        elif prob >= 0.4:
            return 'Medio'
        else:
            return 'Baixo'
    
    return probabilidades, predicoes, [categorizar_risco(p) for p in probabilidades]

def main():
    print('='*80)
    print('SISTEMA DE PREDICAO DE CHURN - USO DO MODELO')
    print('='*80)
    
    # Carregar modelo
    print('\n[1/3] Carregando modelo...')
    modelo, scaler, features = carregar_modelo()
    print(f'  Modelo: XGBoost')
    print(f'  Features: {len(features)}')
    
    # Exemplo 1: Carregar dados existentes
    print('\n[2/3] Carregando dados de exemplo...')
    df = pd.read_csv('clientes_com_score.csv')
    print(f'  Total de clientes: {len(df)}')
    
    # Fazer predicoes
    print('\n[3/3] Fazendo predicoes...')
    proba, pred, risco = prever_churn(df, modelo, scaler, features)
    
    # Adicionar resultados ao DataFrame
    df['Score_Churn'] = proba
    df['Categoria_Risco_Atualizada'] = risco
    
    # Mostrar resumo
    print('\n' + '='*80)
    print('RESULTADOS DAS PREDICOES')
    print('='*80)
    
    print('\nDistribuicao de Risco:')
    print(df['Categoria_Risco_Atualizada'].value_counts())
    
    print('\nTop 10 Clientes em Maior Risco:')
    top10 = df.nlargest(10, 'Score_Churn')[['Cliente', 'Score_Churn', 'Valor_Mensal', 'Cidade do Cliente']]
    for idx, row in top10.iterrows():
        print(f'  {row["Score_Churn"]*100:5.1f}% | {row["Cliente"][:40]:40s} | R$ {row["Valor_Mensal"]:>10,.2f}')
    
    # Salvar resultados
    df.to_csv('predicoes_atualizadas.csv', index=False, encoding='utf-8-sig')
    print('\n[OK] Resultados salvos em: predicoes_atualizadas.csv')
    
    # Exemplo 2: Novo cliente
    print('\n' + '='*80)
    print('EXEMPLO: PREDICAO PARA NOVO CLIENTE')
    print('='*80)
    
    novo_cliente = pd.DataFrame({
        'Cliente': ['NOVO CLIENTE EXEMPLO'],
        'Tempo_Base_Meses': [15],
        'Valor_Mensal': [1500],
        'Qtd_Conexoes': [3],
        'Possui_Conexao': [1],
        'Conexoes_Ativas': [3],
        'Prop_Conexoes_Ativas': [1.0],
        'Tipo_Contrato_Cat': [5],
        'Cidade_Cat': [10],
        'Situacao_Bin': [1],
        'Status_Aprovado': [1],
        'Cancelamento_Previo': [0],
        'Cidade do Cliente': ['São Paulo'],
        'Tipo': ['Contratos BRA (24 Meses)']
    })
    
    proba_novo, pred_novo, risco_novo = prever_churn(novo_cliente, modelo, scaler, features)
    
    print(f'\nNovo Cliente: {novo_cliente["Cliente"].iloc[0]}')
    print(f'  Cidade: {novo_cliente["Cidade do Cliente"].iloc[0]}')
    print(f'  Valor Mensal: R$ {novo_cliente["Valor_Mensal"].iloc[0]:,.2f}')
    print(f'  Tempo na Base: {novo_cliente["Tempo_Base_Meses"].iloc[0]:.0f} meses')
    print(f'\n  Score de Churn: {proba_novo[0]*100:.1f}%')
    print(f'  Categoria: {risco_novo[0]}')
    print(f'  Recomendacao: {"ACAO IMEDIATA" if risco_novo[0] == "Alto" else "Monitoramento" if risco_novo[0] == "Medio" else "Baixo risco"}')

if __name__ == '__main__':
    main()
