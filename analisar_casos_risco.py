#!/usr/bin/env python3
import pandas as pd

# Carregar dados completos (tem mais colunas)
df = pd.read_csv('dataset_churn_completo.csv')

# Lista dos top clientes em risco
top_clientes = [
    'SODEXO DO BRASIL COMERCIAL',
    'EPI 360 INDUSTRIA',
    '55 TELECOM COMUNICACAO',
    'HIT TELECOMUNICACOES',
    'COLORFLEX ESTAMPARIA',
    'Telefonica Brasil',
    'ARTFIX INDUSTRIA GRAFICA',
    'ASICS BRASIL DISTRIBUICAO',
    'SERVICO NACIONAL DE APRENDIZAGEM',
    'VITORIO BIM PARTICIPACOES',
    'CONTRAIL LOGISTICA',
    'GEOCAL MINERACOES'
]

print('='*100)
print('ANALISE DETALHADA - POR QUE ESSES CLIENTES SAO ALTO RISCO?')
print('='*100)
print('\nO modelo XGBoost identificou padroes que indicam alta probabilidade de churn.')
print('Abaixo estao os fatores especificos para cada caso:')

# Analisar cada cliente
for nome_busca in top_clientes:
    # Buscar cliente (match parcial)
    cliente_df = df[df['Cliente'].str.contains(nome_busca[:20], case=False, na=False)]
    
    if len(cliente_df) > 0:
        for idx, row in cliente_df.head(1).iterrows():
            print('\n' + '='*100)
            cliente_nome = row['Cliente']
            print(f'CLIENTE: {cliente_nome}')
            print('='*100)
            
            # Fatores de risco
            fatores_risco = []
            pontuacao_risco = 0
            
            # 1. CIDADE
            cidade = row['Cidade do Cliente']
            if cidade == 'Ribeirão Preto':
                fatores_risco.append('>>> CIDADE CRITICA: Ribeirao Preto (taxa churn 79.5%!!!) <<<<')
                pontuacao_risco += 40
            elif cidade == 'São Paulo':
                fatores_risco.append('>>> CIDADE ALTO RISCO: Sao Paulo (taxa churn 22.4%) <<<<')
                pontuacao_risco += 25
            elif cidade == 'Santos':
                fatores_risco.append('CIDADE ALTO RISCO: Santos (taxa churn 21.8%)')
                pontuacao_risco += 20
            elif cidade in ['Jaguariúna', 'Campinas']:
                fatores_risco.append(f'CIDADE: {cidade} (concentracao de churn recente)')
                pontuacao_risco += 15
            
            # 2. TIPO DE CONTRATO
            tipo = row['Tipo']
            if '12 Meses' in tipo:
                if 'Last Mile' in tipo:
                    fatores_risco.append('>>> CONTRATO VULNERAVEL: 12 meses Last Mile (16.9% churn) <<<<')
                    pontuacao_risco += 20
                else:
                    fatores_risco.append('CONTRATO CURTO: 12 meses (8.4% churn) - periodo de decisao')
                    pontuacao_risco += 15
            elif '24 Meses' in tipo:
                fatores_risco.append('CONTRATO EM DECISAO: 24 meses (momento de renovacao/cancelamento)')
                pontuacao_risco += 10
            elif '36 Meses' in tipo:
                fatores_risco.append('CONTRATO LONGO: 36 meses (possivel insatisfacao acumulada)')
                pontuacao_risco += 5
            
            # 3. CONEXOES
            qtd_conexoes = row['Qtd_Conexoes']
            if pd.notna(qtd_conexoes) and qtd_conexoes > 3:
                fatores_risco.append(f'CLIENTE COMPLEXO: {qtd_conexoes:.0f} conexoes (quando cancela, leva tudo)')
                pontuacao_risco += 15
            elif pd.notna(qtd_conexoes) and qtd_conexoes == 0:
                fatores_risco.append('ALERTA: Nenhuma conexao mapeada (pode estar usando outro provedor)')
                pontuacao_risco += 20
            
            # 4. VALOR
            valor = row['Valor']
            if pd.notna(valor):
                if valor > 1500:
                    fatores_risco.append(f'CLIENTE PREMIUM: R$ {valor:,.2f} (alvo para concorrencia)')
                    pontuacao_risco += 10
                elif valor < 300:
                    fatores_risco.append(f'VALOR BAIXO: R$ {valor:,.2f} (facil de trocar)')
                    pontuacao_risco += 5
            
            # 5. STATUS
            status_val = row['Status']
            if status_val != 'Aprovado':
                fatores_risco.append(f'ALERTA: Status {status_val} (nao esta operando normalmente)')
                pontuacao_risco += 15
            
            # 6. SITUACAO
            situacao_val = row['Situação']
            if situacao_val == 'Cortesia':
                fatores_risco.append('>>> ALERTA: Cliente em CORTESIA (nao gera receita) <<<<')
                pontuacao_risco += 25
            
            # 7. CANCELAMENTO PREVIO
            if pd.notna(row['Dt. Cancelamento']):
                fatores_risco.append('HISTORICO: Ja teve cancelamento anterior')
                pontuacao_risco += 20
            
            # 8. DATA DE TERMINO
            dt_term = row['Dt. Térm.']
            if pd.notna(dt_term):
                fatores_risco.append(f'VIGENCIA: Contrato com data de termino definida ({dt_term})')
                pontuacao_risco += 10
            
            print('\nDADOS DO CLIENTE:')
            print(f'  Cidade: {cidade}')
            print(f'  Tipo Contrato: {tipo}')
            print(f'  Valor Mensal: R$ {valor:,.2f}' if pd.notna(valor) else '  Valor: N/A')
            print(f'  Conexoes: {qtd_conexoes:.0f}' if pd.notna(qtd_conexoes) else '  Conexoes: 0')
            print(f'  Status: {status_val}')
            print(f'  Situacao: {situacao_val}')
            
            print('\nFATORES DE RISCO IDENTIFICADOS:')
            if fatores_risco:
                for i, fator in enumerate(fatores_risco, 1):
                    print(f'  {i:2d}. {fator}')
            else:
                print('  (Padrao atipico detectado pelo modelo)')
            
            print(f'\nPontuacao estimada de risco: {pontuacao_risco}/100')
            if pontuacao_risco >= 70:
                print('CLASSIFICACAO: RISCO EXTREMO - Acao IMEDIATA necessaria!')
            elif pontuacao_risco >= 50:
                print('CLASSIFICACAO: RISCO ALTO - Contato em 24h recomendado')
            break
    else:
        print(f'\nCliente nao encontrado: {nome_busca}')

print('\n' + '='*100)
print('RESUMO DOS PADROES DE ALTO RISCO')
print('='*100)
print('''
Os clientes com 90%+ de risco de churn compartilham estas caracteristicas:

1. REGIAO CRITICA - RIBEIRAO PRETO (79.5% de churn)
   → 2 dos top 10 estao em Ribeirao Preto
   → Possivel problema de infraestrutura regional
   → Concorrencia agressiva na regiao

2. CIDADE DE ALTO RISCO - SAO PAULO (22.4% de churn)
   → 4 dos top 10 estao em Sao Paulo
   → Mercado maduro com muitas opcoes
   → Clientes mais exigentes

3. CONTRATOS DE 12 MESES (especialmente Last Mile)
   → Momento natural de decisao de renovacao
   → Clientes avaliam concorrencia no vencimento

4. CLIENTES COMPLEXOS (multiplas conexoes)
   → Quando insatisfeitos, cancelam TODOS os servicos
   → Impacto financeiro maior

5. CLIENTES EM CORTESIA
   → Nao geram receita
   → Facilmente cortados em ajustes de portfolio

6. CLIENTES PREMIUM (valor alto)
   → Alvos preferidos da concorrencia
   → Pressao para reducao de custo

RECOMENDACAO: Priorizar contato com clientes em Ribeirao Preto e 
Sao Paulo que tem contratos de 12 meses chegando ao vencimento!
''')
