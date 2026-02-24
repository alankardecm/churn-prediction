# -*- coding: utf-8 -*-
"""
RULE-BASED CHURN SCORING
Sistema de pontuação baseado em regras para predição de churn
Sem data leakage - usa apenas características atuais dos clientes ativos
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

print('='*70)
print('RULE-BASED CHURN SCORING - SISTEMA COMPLETO')
print('='*70)

# Carregar dados
df = pd.read_excel('Base ativa_Alan.xlsx')
print(f'Total contratos carregados: {len(df)}')

# Renomear colunas
df.columns = ['cod_cliente', 'cliente', 'num_contrato', 'descricao', 'tipo', 
              'dt_cadastro', 'vigencia_de', 'dt_term', 'faturar_de', 'faturar_ate',
              'dia_cobranca', 'valor', 'prox_reajuste', 'situacao', 'status',
              'dt_cancelamento', 'motivo_cancelamento', 'dt_aprovacao', 'dt_criacao',
              'bairro', 'cidade', 'dt_suspensao', 'motivo_suspensao']

# Converter datas
df['dt_cadastro'] = pd.to_datetime(df['dt_cadastro'], errors='coerce')
df['dt_term'] = pd.to_datetime(df['dt_term'], errors='coerce')

# Calcular variaveis
hoje = pd.Timestamp.now()
df['tempo_dias'] = (hoje - df['dt_cadastro']).dt.days
df['tempo_meses'] = df['tempo_dias'] / 30
df['dias_vencto'] = (df['dt_term'] - hoje).dt.days

# Extrair prazo do tipo
def extrair_prazo(tipo):
    if pd.isna(tipo):
        return 24
    tipo = str(tipo)
    if '12 Meses' in tipo: return 12
    elif '18 Meses' in tipo: return 18
    elif '24 Meses' in tipo: return 24
    elif '36 Meses' in tipo: return 36
    elif '48 Meses' in tipo: return 48
    elif '60 Meses' in tipo: return 60
    return 24

df['prazo'] = df['tipo'].apply(extrair_prazo)
df['is_last_mile'] = df['tipo'].str.contains('Last Mile', case=False, na=False).astype(int)
df['is_cortesia'] = df['tipo'].str.contains('Cortesia', case=False, na=False).astype(int)
df['is_permuta'] = df['tipo'].str.contains('Permuta', case=False, na=False).astype(int)

print('\n' + '='*70)
print('DEFINICAO DAS REGRAS DE SCORING')
print('='*70)

# ==========================================================================
# FATOR 1: VALOR DO CONTRATO (0-15 pontos)
# Contratos de menor valor tem maior risco
# ==========================================================================
def score_valor(valor):
    if pd.isna(valor): return 10
    if valor < 150: return 15      # Muito baixo - alto risco
    elif valor < 300: return 12    # Baixo
    elif valor < 500: return 8     # Abaixo da media
    elif valor < 800: return 5     # Medio
    elif valor < 1500: return 3    # Acima da media
    else: return 0                 # Alto valor - baixo risco

print('FATOR 1 - VALOR (0-15 pts)')
print('  Menor que R$150: +15 pts')
print('  R$150 a R$300: +12 pts')
print('  R$300 a R$500: +8 pts')
print('  R$500 a R$800: +5 pts')
print('  R$800 a R$1500: +3 pts')
print('  Acima de R$1500: +0 pts')

# ==========================================================================
# FATOR 2: TEMPO DE CASA (0-20 pontos)
# Clientes novos tem maior risco
# ==========================================================================
def score_tempo(meses):
    if pd.isna(meses): return 10
    if meses < 3: return 20        # Muito novo - altissimo risco
    elif meses < 6: return 15      # Novo - alto risco
    elif meses < 12: return 10     # Recente
    elif meses < 24: return 5      # Estabilizando
    else: return 0                 # Cliente fiel

print('\nFATOR 2 - TEMPO DE CASA (0-20 pts)')
print('  Menos de 3 meses: +20 pts')
print('  3 a 6 meses: +15 pts')
print('  6 a 12 meses: +10 pts')
print('  12 a 24 meses: +5 pts')
print('  Mais de 24 meses: +0 pts')

# ==========================================================================
# FATOR 3: VENCIMENTO DO CONTRATO (0-25 pontos)
# Contratos proximos do vencimento tem maior risco
# ==========================================================================
def score_vencimento(dias):
    if pd.isna(dias): return 10
    if dias < 0: return 25         # Ja vencido - critico
    elif dias <= 30: return 20     # Vence em 30 dias
    elif dias <= 60: return 15     # Vence em 60 dias
    elif dias <= 90: return 10     # Vence em 90 dias
    elif dias <= 180: return 5     # Vence em 6 meses
    else: return 0                 # Longe de vencer

print('\nFATOR 3 - VENCIMENTO (0-25 pts)')
print('  Ja vencido: +25 pts')
print('  Vence em 0-30 dias: +20 pts')
print('  Vence em 31-60 dias: +15 pts')
print('  Vence em 61-90 dias: +10 pts')
print('  Vence em 91-180 dias: +5 pts')
print('  Mais de 180 dias: +0 pts')

# ==========================================================================
# FATOR 4: PRAZO DO CONTRATO (0-18 pontos)
# Contratos curtos tem maior risco
# ==========================================================================
def score_prazo(prazo, is_last_mile):
    base = 0
    if prazo == 12: base = 15      # 12 meses - alto risco
    elif prazo == 18: base = 10    # 18 meses
    elif prazo == 24: base = 5     # 24 meses
    elif prazo >= 36: base = 0     # 36+ meses - fidelizado
    
    # Last Mile adiciona risco (cliente pode trocar facilmente)
    if is_last_mile:
        base += 3
    
    return min(base, 18)

print('\nFATOR 4 - PRAZO + LAST MILE (0-18 pts)')
print('  Prazo 12 meses: +15 pts')
print('  Prazo 18 meses: +10 pts')
print('  Prazo 24 meses: +5 pts')
print('  Prazo 36+ meses: +0 pts')
print('  Last Mile: +3 pts adicionais')

# ==========================================================================
# FATOR 5: TIPO ESPECIAL (0-10 pontos)
# Cortesia e Permuta tem caracteristicas diferentes
# ==========================================================================
def score_tipo_especial(is_cortesia, is_permuta):
    score = 0
    if is_cortesia: score += 5     # Cortesia pode virar churn se cobrar
    if is_permuta: score += 5      # Permuta tem relacionamento comercial diferente
    return score

print('\nFATOR 5 - TIPO ESPECIAL (0-10 pts)')
print('  Cortesia: +5 pts')
print('  Permuta: +5 pts')

# ==========================================================================
# FATOR 6: LOCALIZACAO (0-12 pontos)
# Diferentes cidades tem diferentes niveis de competicao
# ==========================================================================
cidades_principais = ['Campinas', 'Valinhos', 'Jundiai', 'Sao Paulo', 'Piracicaba', 
                      'Vinhedo', 'Sumare', 'Paulinia', 'Itupeva', 'Hortolandia']

def normalizar_cidade(cidade):
    if pd.isna(cidade): return ''
    cidade = str(cidade).upper().strip()
    # Remover acentos
    acentos = {'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
               'Ã': 'A', 'Õ': 'O', 'Â': 'A', 'Ê': 'E', 'Ô': 'O', 'Ç': 'C'}
    for ac, sem in acentos.items():
        cidade = cidade.replace(ac, sem)
    return cidade

def score_localizacao(cidade):
    cidade_norm = normalizar_cidade(cidade)
    
    # Cidades maiores - mais competicao = mais risco
    if 'SAO PAULO' in cidade_norm:
        return 10  # Muita competicao
    elif 'CAMPINAS' in cidade_norm:
        return 8   # Alta competicao
    elif any(c.upper() in cidade_norm for c in ['JUNDIAI', 'PIRACICABA']):
        return 6   # Competicao moderada
    elif any(c.upper() in cidade_norm for c in ['VALINHOS', 'VINHEDO', 'SUMARE']):
        return 4   # Pouca competicao
    else:
        return 2   # Interior - menos opcoes

print('\nFATOR 6 - LOCALIZACAO (0-12 pts)')
print('  Sao Paulo: +10 pts (muita competicao)')
print('  Campinas: +8 pts')
print('  Jundiai/Piracicaba: +6 pts')
print('  Valinhos/Vinhedo/Sumare: +4 pts')
print('  Outras cidades: +2 pts')

print('\n' + '='*70)
print('SCORE MAXIMO POSSIVEL: 100 pontos')
print('='*70)

# Aplicar todas as regras
print('\nCalculando scores...')
df['score_valor'] = df['valor'].apply(score_valor)
df['score_tempo'] = df['tempo_meses'].apply(score_tempo)
df['score_vencto'] = df['dias_vencto'].apply(score_vencimento)
df['score_prazo'] = df.apply(lambda x: score_prazo(x['prazo'], x['is_last_mile']), axis=1)
df['score_tipo'] = df.apply(lambda x: score_tipo_especial(x['is_cortesia'], x['is_permuta']), axis=1)
df['score_local'] = df['cidade'].apply(score_localizacao)

# Score total
df['score_total'] = (df['score_valor'] + df['score_tempo'] + df['score_vencto'] + 
                     df['score_prazo'] + df['score_tipo'] + df['score_local'])

# Score de risco (0-100)
df['score_risco'] = df['score_total']

# Classificar nivel de risco
# Thresholds ajustados baseados na distribuicao real dos scores
# Top 5% = CRITICO, Top 15% = ALTO, Top 40% = MEDIO
def classificar_risco(score):
    if score >= 45: return 'CRITICO'    # Ajustado para ~top 5%
    elif score >= 35: return 'ALTO'      # Ajustado para ~top 10%
    elif score >= 25: return 'MEDIO'     # Ajustado para ~top 35%
    else: return 'BAIXO'

df['nivel_risco'] = df['score_risco'].apply(classificar_risco)

print('Scores calculados com sucesso!')

# ==========================================================================
# RESULTADOS
# ==========================================================================
print('\n' + '='*70)
print('DISTRIBUICAO DE RISCO')
print('='*70)
for nivel in ['CRITICO', 'ALTO', 'MEDIO', 'BAIXO']:
    subset = df[df['nivel_risco'] == nivel]
    qtd = len(subset)
    pct = qtd / len(df) * 100
    mrr = subset['valor'].sum()
    print(f'{nivel}: {qtd} contratos ({pct:.1f}%) | MRR: R$ {mrr:,.2f}')

# Estatisticas dos scores
print('\n' + '='*70)
print('ESTATISTICAS DOS SCORES')
print('='*70)
print(f'Score medio: {df["score_risco"].mean():.1f}')
print(f'Score mediano: {df["score_risco"].median():.1f}')
print(f'Score minimo: {df["score_risco"].min():.0f}')
print(f'Score maximo: {df["score_risco"].max():.0f}')

# Contribuicao de cada fator
print('\n' + '='*70)
print('CONTRIBUICAO MEDIA DE CADA FATOR')
print('='*70)
print(f'Valor: {df["score_valor"].mean():.1f} pts (max 15)')
print(f'Tempo de casa: {df["score_tempo"].mean():.1f} pts (max 20)')
print(f'Vencimento: {df["score_vencto"].mean():.1f} pts (max 25)')
print(f'Prazo/Last Mile: {df["score_prazo"].mean():.1f} pts (max 18)')
print(f'Tipo especial: {df["score_tipo"].mean():.1f} pts (max 10)')
print(f'Localizacao: {df["score_local"].mean():.1f} pts (max 12)')

# Salvar resultado
print('\n' + '='*70)
print('SALVANDO RESULTADO')
print('='*70)
output_cols = ['cod_cliente', 'cliente', 'num_contrato', 'valor', 'cidade',
               'tempo_meses', 'dias_vencto', 'prazo', 'is_last_mile', 'is_cortesia', 'is_permuta',
               'score_valor', 'score_tempo', 'score_vencto', 'score_prazo', 
               'score_tipo', 'score_local', 'score_risco', 'nivel_risco']

# Arredondar valores
df['tempo_meses'] = df['tempo_meses'].round(1)
df['dias_vencto'] = df['dias_vencto'].round(0)

df[output_cols].to_csv('predicoes_rule_based.csv', index=False, encoding='utf-8-sig')
print('Arquivo salvo: predicoes_rule_based.csv')

# Top 20 maior risco
print('\n' + '='*70)
print('TOP 20 CONTRATOS COM MAIOR RISCO')
print('='*70)
top = df.nlargest(20, 'score_risco')[['cliente', 'valor', 'cidade', 'tempo_meses', 'dias_vencto', 'score_risco', 'nivel_risco']]
top['tempo_meses'] = top['tempo_meses'].round(1)
top['dias_vencto'] = top['dias_vencto'].round(0)
print(top.to_string(index=False))

# Comparativo com ML
print('\n' + '='*70)
print('RESUMO FINAL')
print('='*70)
criticos = len(df[df['nivel_risco'] == 'CRITICO'])
altos = len(df[df['nivel_risco'] == 'ALTO'])
mrr_critico = df[df['nivel_risco'] == 'CRITICO']['valor'].sum()
mrr_alto = df[df['nivel_risco'] == 'ALTO']['valor'].sum()

print(f'Contratos em risco (CRITICO + ALTO): {criticos + altos}')
print(f'MRR em risco: R$ {mrr_critico + mrr_alto:,.2f}')
print('\nArquivo gerado: predicoes_rule_based.csv')
print('='*70)
