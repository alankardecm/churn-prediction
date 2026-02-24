"""
Modelo de Scoring para Predição de Churn
Aplica regras de scoring e gera lista de prioridade de retenção
"""
import pandas as pd
import os
from datetime import datetime

BASE_PATH = r'C:\Users\Alan Moreira\Documents\52 - CHURN PREDICTION'

# Configuração de pesos para scoring
WEIGHTS = {
    'valor': 15,       # Valor do contrato
    'idade': 20,       # Tempo de cliente
    'vencimento': 25,  # Dias para vencimento
    'contrato': 18,    # Tipo/prazo do contrato
    'tipo': 5,         # Cortesia/Permuta
    'cidade': 8,       # Cidade com histórico de churn
    'last_mile': 10    # Indicador Last Mile
}

# Cidades com maior risco de churn (calibrado baseado em análise de dados reais)
# Peso proporcional ao volume de contratos ativos (mais exposição = mais risco)
CIDADES_RISCO = {
    'Campinas': 7,      # 1.521 ativos - maior volume
    'Valinhos': 3,      # 720 ativos
    'Jundiaí': 2,       # 571 ativos
    'São Paulo': 2,     # 527 ativos
    'Piracicaba': 1,    # 281 ativos
    'Vinhedo': 1,       # 193 ativos
    'Sumaré': 1,        # 188 ativos
    'Paulínia': 1,      # 130 ativos
    'Itupeva': 1,       # 121 ativos
    'Hortolândia': 1,   # 81 ativos
    'Indaiatuba': 1,    # 77 ativos
    'Barueri': 1,       # 73 ativos
    'Ribeirão Preto': 1, # 73 ativos
    'Itatiba': 1,       # 72 ativos
    'Sorocaba': 1       # 62 ativos
}

def score_valor(valor):
    """Score baseado no valor do contrato (R$0 = maior risco)"""
    if pd.isna(valor) or valor == 0:
        return 15  # Maior risco - cortesia ou valor zerado
    elif valor < 200:
        return 12
    elif valor < 500:
        return 8
    elif valor < 1000:
        return 5
    elif valor < 2000:
        return 3
    else:
        return 0  # Alto valor = menor risco

def score_idade(tempo_meses):
    """Score baseado no tempo de cliente (novos = maior risco)"""
    if pd.isna(tempo_meses):
        return 10
    elif tempo_meses < 3:
        return 20  # Muito novo
    elif tempo_meses < 6:
        return 15
    elif tempo_meses < 12:
        return 10
    elif tempo_meses < 24:
        return 5
    else:
        return 0  # Cliente antigo = menor risco

def score_vencimento(dias_vencto):
    """Score baseado nos dias para vencimento do contrato"""
    if pd.isna(dias_vencto):
        return 10
    elif dias_vencto < 0:
        return 25  # Já vencido
    elif dias_vencto <= 30:
        return 20  # Vence em 30 dias
    elif dias_vencto <= 60:
        return 15
    elif dias_vencto <= 90:
        return 10
    elif dias_vencto <= 180:
        return 5
    else:
        return 0

def score_contrato(prazo, is_last_mile):
    """Score baseado no tipo/prazo do contrato"""
    score = 0
    
    # Last Mile tem maior risco
    if is_last_mile:
        score += 10
    
    # Contratos curtos = maior risco
    if pd.isna(prazo):
        score += 5
    elif prazo <= 12:
        score += 8
    elif prazo <= 18:
        score += 5
    elif prazo <= 24:
        score += 3
    else:
        score += 0  # Contratos longos = menor risco
    
    return min(score, 18)  # Cap em 18

def score_tipo(is_cortesia, is_permuta):
    """Score para cortesias e permutas"""
    if is_cortesia or is_permuta:
        return 5  # Podem ser menos engajados
    return 0

def score_cidade(cidade):
    """Score baseado na cidade (histórico de churn)"""
    if pd.isna(cidade):
        return 4
    return CIDADES_RISCO.get(cidade.strip(), 2)

def gerar_justificativa(row):
    """Gera justificativa legível para o score"""
    motivos = []
    
    if row['sc_vencimento'] >= 15:
        motivos.append('Vencimento')
    if row['sc_idade'] >= 10:
        motivos.append('Idade')
    if row['sc_valor'] >= 10:
        motivos.append('Valor')
    if row['sc_contrato'] >= 10:
        motivos.append('Contrato')
    if row['sc_cidade'] >= 6:
        motivos.append('Cidade')
    if row['sc_tipo'] >= 5:
        motivos.append('Cortesia/Permuta')
    
    return ', '.join(motivos) if motivos else 'Múltiplos fatores'

def classificar_nivel(score):
    """Classifica o nível de risco baseado no score total"""
    if score >= 60:
        return '1. CRITICO'
    elif score >= 45:
        return '2. ALTO'
    elif score >= 30:
        return '3. MEDIO'
    else:
        return '4. BAIXO'

def aplicar_scoring():
    """Aplica o modelo de scoring ao dataset consolidado"""
    print("="*60)
    print("APLICANDO MODELO DE SCORING DE CHURN")
    print("="*60 + "\n")
    
    # Carregar dataset consolidado
    input_path = os.path.join(BASE_PATH, 'dataset_consolidado.csv')
    if not os.path.exists(input_path):
        print("Erro: Execute consolidate_data.py primeiro!")
        return None
    
    df = pd.read_csv(input_path)
    print(f"Carregados {len(df)} contratos\n")
    
    # Aplicar scores individuais
    df['sc_valor'] = df['valor'].apply(score_valor)
    df['sc_idade'] = df['tempo_meses'].apply(score_idade)
    df['sc_vencimento'] = df['dias_vencto'].apply(score_vencimento)
    df['sc_contrato'] = df.apply(lambda r: score_contrato(r['prazo'], r['is_last_mile']), axis=1)
    df['sc_tipo'] = df.apply(lambda r: score_tipo(r['is_cortesia'], r['is_permuta']), axis=1)
    df['sc_cidade'] = df['cidade'].apply(score_cidade)
    
    # Score total
    df['score_rb'] = (df['sc_valor'] + df['sc_idade'] + df['sc_vencimento'] + 
                      df['sc_contrato'] + df['sc_tipo'] + df['sc_cidade'])
    
    # Gerar justificativa e nível
    df['justificativa'] = df.apply(gerar_justificativa, axis=1)
    df['nivel_rb'] = df['score_rb'].apply(classificar_nivel)
    
    # Ordenar por score (maior primeiro)
    df = df.sort_values('score_rb', ascending=False)
    
    # Estatísticas
    print("DISTRIBUIÇÃO POR NÍVEL DE RISCO:")
    print("-"*40)
    for nivel in ['1. CRITICO', '2. ALTO', '3. MEDIO', '4. BAIXO']:
        count = len(df[df['nivel_rb'] == nivel])
        pct = count / len(df) * 100
        print(f"  {nivel}: {count:,} ({pct:.1f}%)")
    
    # MRR em risco
    mrr_critico = df[df['nivel_rb'] == '1. CRITICO']['valor'].sum()
    mrr_alto = df[df['nivel_rb'] == '2. ALTO']['valor'].sum()
    print(f"\nMRR em Risco (Crítico + Alto): R$ {mrr_critico + mrr_alto:,.2f}")
    
    # Salvar lista completa
    output_full = os.path.join(BASE_PATH, 'dataset_ml_churn.csv')
    df.to_csv(output_full, index=False, encoding='utf-8-sig')
    print(f"\nDataset completo salvo: {output_full}")
    
    # Salvar lista de prioridade (apenas críticos e altos)
    df_prioridade = df[df['nivel_rb'].isin(['1. CRITICO', '2. ALTO'])].copy()
    
    # Selecionar colunas para a lista de prioridade
    cols_prioridade = [
        'cod_cliente', 'cliente', 'num_contrato', 'descricao', 'tipo',
        'dt_cadastro', 'vigencia_de', 'dt_term', 'faturar_de', 'faturar_ate',
        'dia_cobranca', 'valor', 'prox_reajuste', 'situacao', 'status',
        'dt_cancelamento', 'motivo_cancelamento', 'dt_aprovacao', 'dt_criacao',
        'bairro', 'cidade', 'dt_suspensao', 'motivo_suspensao',
        'is_churn_historico', 'tempo_meses', 'dias_vencto', 'prazo',
        'is_last_mile', 'is_cortesia', 'is_permuta',
        'sc_valor', 'sc_idade', 'sc_vencimento', 'sc_contrato', 'sc_tipo', 'sc_cidade',
        'score_rb', 'justificativa', 'nivel_rb'
    ]
    df_prioridade = df_prioridade[[c for c in cols_prioridade if c in df_prioridade.columns]]
    
    output_prioridade = os.path.join(BASE_PATH, 'LISTA_PRIORIDADE_RETENCAO.csv')
    df_prioridade.to_csv(output_prioridade, index=False, encoding='utf-8-sig')
    
    print(f"\n{'='*60}")
    print(f"LISTA DE PRIORIDADE GERADA")
    print(f"{'='*60}")
    print(f"Total na lista: {len(df_prioridade)} contratos")
    print(f"Críticos: {len(df_prioridade[df_prioridade['nivel_rb'] == '1. CRITICO'])}")
    print(f"Altos: {len(df_prioridade[df_prioridade['nivel_rb'] == '2. ALTO'])}")
    print(f"\nArquivo: {output_prioridade}")
    
    return df

if __name__ == '__main__':
    aplicar_scoring()
