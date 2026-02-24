"""
Consolidador de Dados de Churn para Power BI
Extrai dados de CHURN_2025.xlsx e gera CSVs prontos para importação
"""
import pandas as pd
import os
from datetime import datetime

BASE_PATH = r'C:\Users\Alan Moreira\Documents\52 - CHURN PREDICTION'

# Mapeamento de nomes das abas mensais
MESES = [
    'JANEIRO', 'FEVEREIRO', 'MARÇO', 'ABRIL', 'MAIO ', 'JUNHO ',
    'JULHO ', 'AGOSTO', 'SETEMBRO', 'OUTUBRO ', 'NOVEMBRO', 'DEZEMBRO'
]

# Colunas de interesse (normalizadas)
COLUNAS_PADRAO = {
    'Status': 'status',
    'TIPO DESCONEXÃO ': 'tipo_desconexao',
    'Tipo desconexão': 'tipo_desconexao',
    'Data da Retirada': 'data_retirada',
    'Data de Cancelamento e Retirada': 'data_retirada',
    ' Data de Cancelamento e Retirada': 'data_retirada',
    'Ticket': 'ticket',
    'Cliente': 'cliente',
    'CNPJ': 'cnpj',
    'ID': 'id_cliente',
    'Contrato': 'contrato',
    'LAST MILLE': 'last_mile',
    'Last Mille': 'last_mile',
    'Serviço': 'servico',
    'Ticket cancelado ($)': 'valor_cancelado',
    'Tratativa': 'tratativa',
    'TRATATIVA - RETENÇÃO': 'tratativa',
    'Tratativa de RETENÇÃO ': 'tratativa',
    'Motivo resumido ': 'motivo_resumido',
    'Motivo detalhado ': 'motivo_detalhado',
    'Tipo Cliente': 'tipo_cliente',
    'Localidade': 'localidade',
    'Tempo de Base': 'tempo_base',
    'Perda': 'perda',
    'Carteira': 'carteira'
}


def normalizar_colunas(df):
    """Renomeia colunas para padrão consistente"""
    rename_map = {}
    for col in df.columns:
        col_stripped = col.strip() if isinstance(col, str) else col
        if col in COLUNAS_PADRAO:
            rename_map[col] = COLUNAS_PADRAO[col]
        elif col_stripped in COLUNAS_PADRAO:
            rename_map[col] = COLUNAS_PADRAO[col_stripped]
    return df.rename(columns=rename_map)


def extrair_dados_mes(excel_file, sheet_name, mes_num):
    """Extrai dados de uma aba mensal"""
    try:
        df = pd.read_excel(excel_file, sheet_name=sheet_name)
        if df.empty or len(df) < 2:
            return None
        
        # Normalizar colunas
        df = normalizar_colunas(df)
        
        # Adicionar mês de referência
        df['mes_ref'] = mes_num
        df['mes_nome'] = sheet_name.strip()
        
        # Selecionar apenas colunas que existem
        colunas_desejadas = [
            'status', 'tipo_desconexao', 'data_retirada', 'ticket', 'cliente',
            'cnpj', 'id_cliente', 'contrato', 'last_mile', 'servico',
            'valor_cancelado', 'tratativa', 'motivo_resumido', 'motivo_detalhado',
            'tipo_cliente', 'localidade', 'tempo_base', 'perda', 'carteira',
            'mes_ref', 'mes_nome'
        ]
        
        colunas_existentes = [c for c in colunas_desejadas if c in df.columns]
        df = df[colunas_existentes]
        
        # Remover linhas totalmente vazias
        df = df.dropna(how='all')
        
        # Filtrar apenas registros válidos (com cliente preenchido)
        if 'cliente' in df.columns:
            df = df[df['cliente'].notna() & (df['cliente'] != '')]
        
        return df
        
    except Exception as e:
        print(f"  Erro ao processar {sheet_name}: {e}")
        return None


def consolidar_churn():
    """Consolida todas as abas de churn em um único CSV"""
    print("=" * 60)
    print("CONSOLIDANDO DADOS DE CHURN 2025 PARA POWER BI")
    print("=" * 60 + "\n")
    
    excel_path = os.path.join(BASE_PATH, 'CHURN_2025.xlsx')
    
    if not os.path.exists(excel_path):
        print(f"Erro: Arquivo não encontrado: {excel_path}")
        return None
    
    # Carregar Excel
    excel_file = pd.ExcelFile(excel_path)
    print(f"Abas encontradas: {len(excel_file.sheet_names)}")
    
    todos_dados = []
    
    for i, mes in enumerate(MESES, 1):
        print(f"Processando {mes.strip()}...", end=" ")
        
        # Tentar encontrar a aba (com variações de nome)
        sheet_found = None
        for sheet in excel_file.sheet_names:
            if mes.strip().upper() == sheet.strip().upper():
                sheet_found = sheet
                break
        
        if sheet_found:
            df_mes = extrair_dados_mes(excel_file, sheet_found, i)
            if df_mes is not None and len(df_mes) > 0:
                todos_dados.append(df_mes)
                print(f"{len(df_mes)} registros")
            else:
                print("0 registros válidos")
        else:
            print("Aba não encontrada")
    
    if not todos_dados:
        print("\nNenhum dado válido encontrado!")
        return None
    
    # Consolidar
    df_consolidado = pd.concat(todos_dados, ignore_index=True)
    
    # Limpar e formatar
    if 'data_retirada' in df_consolidado.columns:
        df_consolidado['data_retirada'] = pd.to_datetime(
            df_consolidado['data_retirada'], errors='coerce'
        )
    
    if 'valor_cancelado' in df_consolidado.columns:
        df_consolidado['valor_cancelado'] = pd.to_numeric(
            df_consolidado['valor_cancelado'], errors='coerce'
        ).fillna(0)
    
    # Classificar status
    if 'status' in df_consolidado.columns:
        df_consolidado['is_churn_efetivo'] = df_consolidado['status'].apply(
            lambda x: 1 if str(x).upper().strip() in ['CHURN', 'CANCELADO', 'DESCONECTADO'] else 0
        )
    
    # Salvar CSV
    output_path = os.path.join(BASE_PATH, 'fato_churn_historico.csv')
    df_consolidado.to_csv(output_path, index=False, encoding='utf-8-sig')
    
    print("\n" + "=" * 60)
    print("RESUMO DA CONSOLIDAÇÃO")
    print("=" * 60)
    print(f"Total de registros: {len(df_consolidado)}")
    print(f"Colunas: {list(df_consolidado.columns)}")
    
    if 'status' in df_consolidado.columns:
        print(f"\nDistribuição por Status:")
        print(df_consolidado['status'].value_counts().head(10))
    
    if 'motivo_resumido' in df_consolidado.columns:
        print(f"\nTop Motivos de Churn:")
        print(df_consolidado['motivo_resumido'].value_counts().head(10))
    
    print(f"\nArquivo salvo: {output_path}")
    
    return df_consolidado


def criar_dimensao_nivel_risco():
    """Cria tabela dimensão para níveis de risco"""
    dim_nivel = pd.DataFrame({
        'nivel': ['1. CRITICO', '2. ALTO', '3. MEDIO', '4. BAIXO'],
        'nivel_nome': ['Crítico', 'Alto', 'Médio', 'Baixo'],
        'cor_hex': ['#FF4444', '#FF8C00', '#FFD700', '#4CAF50'],
        'ordem': [1, 2, 3, 4],
        'acao_recomendada': [
            'Contato imediato',
            'Contato em 7 dias',
            'Monitorar mensalmente',
            'Manutenção preventiva'
        ],
        'sla_dias': [1, 7, 30, 90]
    })
    
    output_path = os.path.join(BASE_PATH, 'dim_nivel_risco.csv')
    dim_nivel.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"\nDimensão Nível de Risco salva: {output_path}")
    
    return dim_nivel


if __name__ == '__main__':
    # Consolidar churn histórico
    df_churn = consolidar_churn()
    
    # Criar dimensão de risco
    criar_dimensao_nivel_risco()
    
    print("\n" + "=" * 60)
    print("ARQUIVOS PRONTOS PARA POWER BI:")
    print("=" * 60)
    print("1. dataset_ml_churn.csv      - Contratos ativos com scores")
    print("2. fato_churn_historico.csv  - Histórico de churns 2025")
    print("3. dim_nivel_risco.csv       - Dimensão níveis de risco")
