"""
CHURN PREDICTOR - SETUP INICIAL
Cria database inicial com dados históricos
Author: Alan Amaral - AM Consultoria
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os

# ============================================
# CONFIGURAÇÃO
# ============================================

# Caminhos dos arquivos de entrada
CANCELADOS_FILE = 'dados_cliente/clientes_cancelados_historico.csv'
ATIVOS_FILE = 'dados_cliente/clientes_ativos_historico.csv'
TICKETS_FILE = 'dados_cliente/tickets_historico.csv'  # Opcional
PAGAMENTOS_FILE = 'dados_cliente/pagamentos_historico.csv'  # Opcional

# Caminho do database que será criado
DATABASE_FILE = 'database_churn.csv'

# ============================================
# FUNÇÕES
# ============================================

def load_and_validate_data(filepath, required_columns):
    """
    Carrega arquivo e valida colunas obrigatórias
    """
    if not os.path.exists(filepath):
        print(f"⚠️  Arquivo não encontrado: {filepath}")
        return None
    
    df = pd.read_csv(filepath)
    
    # Validar colunas
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        print(f"⚠️  Colunas faltando em {filepath}: {missing}")
        return None
    
    print(f"✅ {filepath}: {len(df)} registros carregados")
    return df

def process_cancelados(df):
    """
    Processa dados de clientes cancelados
    """
    df = df.copy()
    
    # Garantir que tem as colunas essenciais
    df['churned'] = 1
    df['data_cancelamento'] = pd.to_datetime(df['data_cancelamento'])
    df['data_cadastro'] = pd.to_datetime(df['data_cadastro'])
    
    # Calcular tempo até cancelamento
    df['dias_ate_cancelamento'] = (df['data_cancelamento'] - df['data_cadastro']).dt.days
    df['meses_ate_cancelamento'] = df['dias_ate_cancelamento'] / 30
    
    return df

def process_ativos(df):
    """
    Processa dados de clientes ativos
    """
    df = df.copy()
    
    df['churned'] = 0
    df['data_cadastro'] = pd.to_datetime(df['data_cadastro'])
    df['data_cancelamento'] = pd.NaT  # Não cancelaram
    df['dias_ate_cancelamento'] = np.nan
    df['meses_ate_cancelamento'] = np.nan
    
    return df

def merge_tickets(df_clientes, df_tickets):
    """
    Agrega dados de tickets por cliente
    """
    if df_tickets is None:
        df_clientes['qtd_tickets'] = 0
        df_clientes['tempo_medio_resolucao'] = 0
        return df_clientes
    
    # Converter data
    df_tickets['data_ticket'] = pd.to_datetime(df_tickets['data_ticket'])
    
    # Agregar por cliente
    tickets_agg = df_tickets.groupby('cliente_id').agg({
        'data_ticket': 'count',
        'tempo_resolucao': 'mean'
    }).reset_index()
    
    tickets_agg.columns = ['cliente_id', 'qtd_tickets', 'tempo_medio_resolucao']
    
    # Merge
    df_clientes = df_clientes.merge(tickets_agg, on='cliente_id', how='left')
    df_clientes['qtd_tickets'] = df_clientes['qtd_tickets'].fillna(0)
    df_clientes['tempo_medio_resolucao'] = df_clientes['tempo_medio_resolucao'].fillna(0)
    
    return df_clientes

def merge_pagamentos(df_clientes, df_pagamentos):
    """
    Agrega dados de inadimplência por cliente
    """
    if df_pagamentos is None:
        df_clientes['dias_atraso_medio'] = 0
        df_clientes['qtd_atrasos'] = 0
        return df_clientes
    
    # Calcular atrasos
    df_pagamentos['data_vencimento'] = pd.to_datetime(df_pagamentos['data_vencimento'])
    df_pagamentos['data_pagamento'] = pd.to_datetime(df_pagamentos['data_pagamento'])
    df_pagamentos['dias_atraso'] = (df_pagamentos['data_pagamento'] - df_pagamentos['data_vencimento']).dt.days
    df_pagamentos['teve_atraso'] = df_pagamentos['dias_atraso'] > 0
    
    # Agregar
    pag_agg = df_pagamentos.groupby('cliente_id').agg({
        'dias_atraso': 'mean',
        'teve_atraso': 'sum'
    }).reset_index()
    
    pag_agg.columns = ['cliente_id', 'dias_atraso_medio', 'qtd_atrasos']
    
    # Merge
    df_clientes = df_clientes.merge(pag_agg, on='cliente_id', how='left')
    df_clientes['dias_atraso_medio'] = df_clientes['dias_atraso_medio'].fillna(0)
    df_clientes['qtd_atrasos'] = df_clientes['qtd_atrasos'].fillna(0)
    
    return df_clientes

def create_features(df):
    """
    Cria features derivadas
    """
    df = df.copy()
    
    # Tempo de casa
    hoje = pd.Timestamp.now()
    df['tempo_casa_dias'] = (hoje - df['data_cadastro']).dt.days
    df['tempo_casa_meses'] = df['tempo_casa_dias'] / 30
    
    # Faixa de valor
    df['faixa_valor'] = pd.cut(
        df['valor_mensal'], 
        bins=[0, 50, 100, 150, 200, 10000],
        labels=['Até_50', '50-100', '100-150', '150-200', 'Acima_200']
    )
    
    # Valor por Mbps (se tiver)
    if 'velocidade_mbps' in df.columns:
        df['valor_por_mbps'] = df['valor_mensal'] / df['velocidade_mbps']
    
    # Categoria de risco baseado em tempo de casa
    df['categoria_tempo'] = pd.cut(
        df['tempo_casa_meses'],
        bins=[0, 3, 6, 12, 24, 999],
        labels=['0-3m', '3-6m', '6-12m', '12-24m', '24m+']
    )
    
    return df

# ============================================
# FUNÇÃO PRINCIPAL
# ============================================

def main():
    """
    Executa setup inicial completo
    """
    print("\n" + "="*60)
    print("🚀 CHURN PREDICTOR - SETUP INICIAL")
    print("="*60 + "\n")
    
    # 1. Carregar dados de cancelados
    print("📁 Carregando dados de clientes cancelados...")
    df_cancelados = load_and_validate_data(
        CANCELADOS_FILE, 
        ['cliente_id', 'data_cadastro', 'data_cancelamento', 'plano', 'valor_mensal']
    )
    
    if df_cancelados is None:
        print("❌ Erro ao carregar cancelados. Abortando.")
        return
    
    df_cancelados = process_cancelados(df_cancelados)
    
    # 2. Carregar dados de ativos
    print("\n📁 Carregando dados de clientes ativos...")
    df_ativos = load_and_validate_data(
        ATIVOS_FILE,
        ['cliente_id', 'data_cadastro', 'plano', 'valor_mensal']
    )
    
    if df_ativos is None:
        print("❌ Erro ao carregar ativos. Abortando.")
        return
    
    df_ativos = process_ativos(df_ativos)
    
    # 3. Combinar cancelados e ativos
    print("\n🔗 Combinando dados...")
    df_full = pd.concat([df_cancelados, df_ativos], ignore_index=True)
    
    # 4. Carregar e merge tickets (opcional)
    print("\n📁 Carregando dados de tickets (opcional)...")
    df_tickets = load_and_validate_data(
        TICKETS_FILE,
        ['cliente_id', 'data_ticket', 'tempo_resolucao']
    )
    df_full = merge_tickets(df_full, df_tickets)
    
    # 5. Carregar e merge pagamentos (opcional)
    print("\n📁 Carregando dados de pagamentos (opcional)...")
    df_pagamentos = load_and_validate_data(
        PAGAMENTOS_FILE,
        ['cliente_id', 'data_vencimento', 'data_pagamento']
    )
    df_full = merge_pagamentos(df_full, df_pagamentos)
    
    # 6. Criar features derivadas
    print("\n🔧 Criando features...")
    df_full = create_features(df_full)
    
    # 7. Estatísticas finais
    print("\n" + "="*60)
    print("📊 ESTATÍSTICAS DO DATABASE")
    print("="*60)
    print(f"Total de registros: {len(df_full):,}")
    print(f"Clientes cancelados: {df_full['churned'].sum():,}")
    print(f"Clientes ativos: {(df_full['churned'] == 0).sum():,}")
    print(f"Taxa de churn: {df_full['churned'].mean()*100:.2f}%")
    print(f"Colunas disponíveis: {len(df_full.columns)}")
    print("\nColunas criadas:")
    for col in df_full.columns:
        print(f"  - {col}")
    
    # 8. Salvar database
    print("\n💾 Salvando database...")
    df_full.to_csv(DATABASE_FILE, index=False)
    print(f"✅ Database salvo em: {DATABASE_FILE}")
    
    # 9. Estatísticas descritivas
    print("\n" + "="*60)
    print("📈 ESTATÍSTICAS DESCRITIVAS")
    print("="*60)
    print(f"\nValor mensal médio: R$ {df_full['valor_mensal'].mean():.2f}")
    print(f"Tempo médio de casa: {df_full['tempo_casa_meses'].mean():.1f} meses")
    if 'qtd_tickets' in df_full.columns:
        print(f"Média de tickets: {df_full['qtd_tickets'].mean():.1f}")
    
    print("\nChurn por faixa de valor:")
    if 'faixa_valor' in df_full.columns:
        churn_valor = df_full.groupby('faixa_valor')['churned'].mean() * 100
        print(churn_valor.to_string())
    
    print("\n" + "="*60)
    print("✅ SETUP INICIAL COMPLETO!")
    print("="*60)
    print("\n🚀 PRÓXIMOS PASSOS:")
    print("1. Revisar arquivo: database_churn.csv")
    print("2. Executar: python 02_analise_exploratoria.py")
    print("3. Executar: python 03_treinar_modelo.py")
    
    return df_full

if __name__ == "__main__":
    df = main()
