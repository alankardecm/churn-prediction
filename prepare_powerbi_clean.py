"""
Script para preparar dados para Power BI
Limpa o arquivo fato_churn_historico.csv removendo linhas vazias
"""
import pandas as pd
import os

# Diretório de trabalho
DIR = r"C:\Users\Alan Moreira\Documents\52 - CHURN PREDICTION"

def clean_churn_historico():
    """Limpa o arquivo de churn histórico removendo linhas vazias"""
    
    input_file = os.path.join(DIR, "fato_churn_historico.csv")
    output_file = os.path.join(DIR, "fato_churn_historico_limpo.csv")
    
    print(f"Lendo {input_file}...")
    df = pd.read_csv(input_file, encoding='utf-8')
    
    # Contagem original
    original_count = len(df)
    print(f"Registros originais: {original_count}")
    
    # Remover linhas onde cliente é vazio ou NaN
    df_clean = df[df['cliente'].notna() & (df['cliente'].str.strip() != '')]
    
    # Contagem após limpeza
    clean_count = len(df_clean)
    print(f"Registros após limpeza: {clean_count}")
    print(f"Removidos: {original_count - clean_count} linhas vazias")
    
    # Filtrar apenas churns efetivos para análise principal
    df_efetivos = df_clean[df_clean['is_churn_efetivo'] == 1]
    print(f"Churns efetivos: {len(df_efetivos)}")
    
    # Salvar arquivo limpo
    df_clean.to_csv(output_file, index=False, encoding='utf-8')
    print(f"\nArquivo salvo: {output_file}")
    
    # Estatísticas por mês
    print("\n=== Churns Efetivos por Mês ===")
    por_mes = df_efetivos.groupby('mes_nome').size().reset_index(name='quantidade')
    print(por_mes.to_string(index=False))
    
    # Estatísticas por motivo
    print("\n=== Top 10 Motivos de Churn ===")
    por_motivo = df_efetivos.groupby('motivo_resumido').size().reset_index(name='quantidade')
    por_motivo = por_motivo.sort_values('quantidade', ascending=False).head(10)
    print(por_motivo.to_string(index=False))
    
    return df_clean

if __name__ == "__main__":
    clean_churn_historico()
    print("\n✅ Preparação concluída!")
