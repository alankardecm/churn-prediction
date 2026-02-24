import pandas as pd
import os

base_path = r'C:\Users\Alan Moreira\Documents\52 - CHURN PREDICTION'
output_path = os.path.join(base_path, 'data_analysis_report.txt')

with open(output_path, 'w', encoding='utf-8') as f:
    f.write("="*70 + "\n")
    f.write("ANÁLISE DETALHADA DOS DADOS - CHURN PREDICTION\n")
    f.write("="*70 + "\n\n")

    # 1. CHURN_2025.xlsx
    f.write("="*70 + "\n")
    f.write("1. CHURN_2025.xlsx - Dados de Churn por Mês\n")
    f.write("="*70 + "\n\n")
    
    xl = pd.ExcelFile(os.path.join(base_path, 'CHURN_2025.xlsx'))
    f.write(f"Total de abas: {len(xl.sheet_names)}\n")
    f.write(f"Abas: {xl.sheet_names}\n\n")
    
    total_churn = 0
    for sheet in xl.sheet_names:
        df = pd.read_excel(xl, sheet_name=sheet)
        f.write(f"[{sheet}]: {len(df)} registros, {len(df.columns)} colunas\n")
        f.write(f"  Colunas: {list(df.columns)}\n\n")
        if len(df) > 0 and sheet not in ['VALIDAÇÃO DE DADOS']:
            total_churn += len(df)
    
    f.write(f"\nTOTAL DE CHURNS 2025: {total_churn}\n\n")

    # 2. Conexoes_Alan.xls
    f.write("\n" + "="*70 + "\n")
    f.write("2. Conexoes_Alan.xls - Dados de Conexões\n")
    f.write("="*70 + "\n\n")
    
    df_conexoes = pd.read_excel(os.path.join(base_path, 'Conexoes_Alan.xls'))
    f.write(f"Linhas: {len(df_conexoes)}\n")
    f.write(f"Colunas: {len(df_conexoes.columns)}\n")
    f.write(f"Lista de colunas:\n")
    for col in df_conexoes.columns:
        f.write(f"  - {col}\n")
    f.write(f"\nAmostra (3 primeiras linhas):\n")
    f.write(df_conexoes.head(3).to_string() + "\n")

    # 3. Base ativa_Alan.xls
    f.write("\n" + "="*70 + "\n")
    f.write("3. Base ativa_Alan.xls - Base de Clientes Ativos\n")
    f.write("="*70 + "\n\n")
    
    df_base = pd.read_excel(os.path.join(base_path, 'Base ativa_Alan.xls'))
    f.write(f"Linhas: {len(df_base)}\n")
    f.write(f"Colunas: {len(df_base.columns)}\n")
    f.write(f"Lista de colunas:\n")
    for col in df_base.columns:
        f.write(f"  - {col}\n")
    f.write(f"\nAmostra (3 primeiras linhas):\n")
    f.write(df_base.head(3).to_string() + "\n")
    
    # 4. Análise estatística básica
    f.write("\n" + "="*70 + "\n")
    f.write("4. ESTATÍSTICAS DA BASE ATIVA\n")
    f.write("="*70 + "\n\n")
    
    # Cidades
    if 'Cidade do Cliente' in df_base.columns:
        f.write("Distribuição por Cidade:\n")
        f.write(df_base['Cidade do Cliente'].value_counts().head(10).to_string() + "\n\n")
    
    # Tipos
    if 'Tipo' in df_base.columns:
        f.write("Distribuição por Tipo:\n")
        f.write(df_base['Tipo'].value_counts().to_string() + "\n\n")
    
    # Valores
    valor_cols = [c for c in df_base.columns if 'valor' in c.lower()]
    if valor_cols:
        f.write(f"Análise de Valores ({valor_cols[0]}):\n")
        f.write(df_base[valor_cols[0]].describe().to_string() + "\n\n")

print(f"Relatório gerado em: {output_path}")
