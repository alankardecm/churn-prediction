#!/usr/bin/env python3
import pandas as pd

# Carregar dados completos
df = pd.read_csv('dataset_churn_completo.csv')

# Usar indices numericos para colunas com acentos
IDX_SITUACAO = 13
IDX_STATUS = 14
IDX_CIDADE = 20
IDX_TIPO = 4
IDX_VALOR = 11
IDX_CONEXOES = 25
IDX_DT_CANCEL = 15
IDX_CHURN = 23
IDX_CLIENTE = 1

print('='*100)
print('ANALISE - POR QUE ESSES CLIENTES TEM RISCO 90%+ DE CHURN?')
print('='*100)
print('\nExplicacao: O modelo XGBoost aprendeu que certas combinacoes de fatores')
print('indicam alta probabilidade de cancelamento. Veja os casos:')

# Analisar casos especificos
casos = [
    ('SODEXO DO BRASIL COMERCIAL', 'Sodexo'),
    ('EPI 360 INDUSTRIA', 'EPI 360'),
    ('55 TELECOM COMUNICACAO', '55 Telecom'),
    ('HIT TELECOMUNICACOES', 'Hit Telecom'),
    ('COLORFLEX ESTAMPARIA', 'Colorflex'),
    ('Telefonica Brasil', 'Telefonica'),
    ('ARTFIX INDUSTRIA GRAFICA', 'Artfix'),
    ('ASICS BRASIL DISTRIBUICAO', 'Asics'),
    ('SERVICO NACIONAL DE APRENDIZAGEM', 'SENAI'),
    ('CONTRAIL LOGISTICA', 'Contrail'),
    ('GEOCAL MINERACOES', 'Geocal')
]

for busca, apelido in casos:
    cliente_df = df[df.iloc[:,IDX_CLIENTE].str.contains(busca, case=False, na=False)]
    
    if len(cliente_df) > 0:
        row = cliente_df.iloc[0]
        
        print('\n' + '='*100)
        print(f'CLIENTE: {apelido}')
        print('='*100)
        
        fatores = []
        
        # CIDADE
        cidade = row.iloc[IDX_CIDADE]
        if cidade == 'Ribeirão Preto':
            fatores.append('>>> CIDADE CRITICA: Ribeirao Preto (79.5% churn!)')
        elif cidade == 'São Paulo':
            fatores.append('>>> CIDADE ALTO RISCO: Sao Paulo (22.4% churn)')
        elif cidade == 'Santos':
            fatores.append('CIDADE RISCO: Santos (21.8% churn)')
        
        # TIPO
        tipo = row.iloc[IDX_TIPO]
        if '12 Meses' in tipo:
            if 'Last Mile' in tipo:
                fatores.append('CONTRATO: 12 meses Last Mile (16.9% churn)')
            else:
                fatores.append('CONTRATO: 12 meses (periodo de decisao)')
        elif '24 Meses' in tipo:
            fatores.append('CONTRATO: 24 meses (momento renovacao)')
        
        # CONEXOES
        conexoes = row.iloc[IDX_CONEXOES]
        if pd.notna(conexoes):
            if conexoes > 3:
                fatores.append(f'COMPLEXIDADE: {conexoes:.0f} conexoes (quando sai, leva tudo)')
            elif conexoes == 0:
                fatores.append('ALERTA: 0 conexoes (pode estar em outro provedor)')
        
        # VALOR
        valor = row.iloc[IDX_VALOR]
        if pd.notna(valor) and valor > 1500:
            fatores.append(f'PREMIUM: R$ {valor:,.2f} (alvo da concorrencia)')
        
        # STATUS
        status = row.iloc[IDX_STATUS]
        if status != 'Aprovado':
            fatores.append(f'STATUS: {status}')
        
        # SITUACAO
        situacao = row.iloc[IDX_SITUACAO]
        if situacao == 'Cortesia':
            fatores.append('>>> CORTESIA: Nao gera receita (risco de corte)')
        
        # CANCELAMENTO
        if pd.notna(row.iloc[IDX_DT_CANCEL]):
            fatores.append('HISTORICO: Ja cancelou antes')
        
        # Mostrar dados
        print(f'\nDados:')
        print(f'  Cidade: {cidade}')
        print(f'  Contrato: {tipo}')
        print(f'  Valor: R$ {valor:,.2f}' if pd.notna(valor) else '  Valor: N/A')
        print(f'  Conexoes: {conexoes:.0f}' if pd.notna(conexoes) else '  Conexoes: 0')
        print(f'  Status: {status}')
        print(f'  Situacao: {situacao}')
        
        print(f'\nFatores de Risco ({len(fatores)} encontrados):')
        for i, f in enumerate(fatores, 1):
            print(f'  {i}. {f}')

print('\n' + '='*100)
print('RESUMO - PADROES DE ALTO RISCO')
print('='*100)
print('''
COMBINACOES QUE GERAM RISCO 90%+:

1. RIBEIRAO PRETO + CONTRATO CURTO
   -> Cidade com 79.5% de churn + momento de decisao = RISCO EXTREMO
   
2. SAO PAULO + VALOR ALTO + MULTIPLAS CONEXOES
   -> Mercado competitivo + cliente grande = concorrencia agressiva
   
3. CORTESIA + SEM CONEXOES MAPEADAS
   -> Nao gera receita + possivelmente ja migrou = corte iminente
   
4. 12 MESES LAST MILE + DATA DE TERMINO PROXIMA
   -> Momento natural de troca + historico de insatisfacao
   
5. HISTORICO DE CANCELAMENTO + NOVO CONTRATO CURTO
   -> Cliente ja demonstrou intencao de sair antes

ACAO RECOMENDADA:
-> Clientes em Ribeirao Preto: Contato IMEDIATO e proposta especial
-> Clientes 12 meses em SP: Oferta de upgrade/renovacao antecipada
-> Clientes em cortesia: Decisao rapida (renovar ou cortar)
''')
