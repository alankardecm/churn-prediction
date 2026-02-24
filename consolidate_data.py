"""
Consolidação de Dados para Predição de Churn
Combina Base Ativa com features calculadas
"""
import pandas as pd
import os
from datetime import datetime

BASE_PATH = r'C:\Users\Alan Moreira\Documents\52 - CHURN PREDICTION'

def consolidar_dados():
    """Consolida dados da base ativa com features para scoring"""
    print("="*60)
    print("CONSOLIDANDO DADOS PARA PREDIÇÃO DE CHURN")
    print("="*60 + "\n")
    
    # Carregar base ativa
    df = pd.read_excel(os.path.join(BASE_PATH, 'Base ativa_Alan.xls'))
    print(f"Base Ativa: {len(df)} contratos carregados")
    
    # Mapear colunas (lidar com encoding)
    col_map = {}
    for col in df.columns:
        col_clean = col.strip()
        if 'Cod' in col and 'Cliente' in col:
            col_map[col] = 'cod_cliente'
        elif col_clean == 'Cliente':
            col_map[col] = 'cliente'
        elif 'Contrato' in col:
            col_map[col] = 'num_contrato'
        elif 'Descri' in col:
            col_map[col] = 'descricao'
        elif col_clean == 'Tipo':
            col_map[col] = 'tipo'
        elif 'Cadastro' in col:
            col_map[col] = 'dt_cadastro'
        elif 'Vig' in col and 'de' in col.lower():
            col_map[col] = 'vigencia_de'
        elif 'rm' in col:
            col_map[col] = 'dt_term'
        elif 'Faturar de' in col:
            col_map[col] = 'faturar_de'
        elif 'Faturar at' in col:
            col_map[col] = 'faturar_ate'
        elif 'Cobran' in col:
            col_map[col] = 'dia_cobranca'
        elif col_clean == 'Valor':
            col_map[col] = 'valor'
        elif 'Reajuste' in col:
            col_map[col] = 'prox_reajuste'
        elif 'Situa' in col:
            col_map[col] = 'situacao'
        elif col_clean == 'Status':
            col_map[col] = 'status'
        elif 'Cancelamento' in col and 'Dt' in col:
            col_map[col] = 'dt_cancelamento'
        elif 'Motivo' in col and 'Cancelamento' in col:
            col_map[col] = 'motivo_cancelamento'
        elif 'Aprova' in col:
            col_map[col] = 'dt_aprovacao'
        elif 'Cria' in col:
            col_map[col] = 'dt_criacao'
        elif 'Bairro' in col:
            col_map[col] = 'bairro'
        elif 'Cidade' in col:
            col_map[col] = 'cidade'
        elif 'Suspens' in col and 'Dt' in col:
            col_map[col] = 'dt_suspensao'
        elif 'Motivo' in col and 'Suspens' in col:
            col_map[col] = 'motivo_suspensao'
    
    df = df.rename(columns=col_map)
    
    # Calcular features temporais
    hoje = datetime.now()
    
    # Tempo de cliente (meses desde cadastro)
    df['dt_cadastro'] = pd.to_datetime(df['dt_cadastro'], errors='coerce')
    df['tempo_meses'] = ((hoje - df['dt_cadastro']).dt.days / 30).round(1)
    
    # Dias para vencimento do contrato
    df['dt_term'] = pd.to_datetime(df['dt_term'], errors='coerce')
    df['dias_vencto'] = (df['dt_term'] - hoje).dt.days
    
    # Prazo do contrato (extrair meses do tipo)
    if 'tipo' in df.columns:
        df['prazo'] = df['tipo'].astype(str).str.extract(r'(\d+)\s*Meses')[0].astype(float).fillna(12)
    else:
        df['prazo'] = 12
    
    # Flags de tipo
    if 'tipo' in df.columns:
        df['is_last_mile'] = df['tipo'].str.contains('Last Mile', case=False, na=False).astype(int)
        df['is_permuta'] = df['tipo'].str.contains('Permuta', case=False, na=False).astype(int)
    else:
        df['is_last_mile'] = 0
        df['is_permuta'] = 0
    
    if 'situacao' in df.columns:
        df['is_cortesia'] = df['situacao'].str.contains('Cortesia', case=False, na=False).astype(int)
    else:
        df['is_cortesia'] = 0
    
    # Placeholder para histórico de churn
    df['is_churn_historico'] = 0
    
    # Salvar
    output_path = os.path.join(BASE_PATH, 'dataset_consolidado.csv')
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    
    print(f"\n{'='*60}")
    print(f"DATASET CONSOLIDADO GERADO")
    print(f"{'='*60}")
    print(f"Total de contratos: {len(df)}")
    print(f"Last Mile: {df['is_last_mile'].sum()}")
    print(f"Cortesias: {df['is_cortesia'].sum()}")
    print(f"Permutas: {df['is_permuta'].sum()}")
    print(f"\nColunas: {list(df.columns)}")
    print(f"\nArquivo salvo: {output_path}")
    
    return df

if __name__ == '__main__':
    consolidar_dados()
