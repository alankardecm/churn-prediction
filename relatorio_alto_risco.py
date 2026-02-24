#!/usr/bin/env python3
import pandas as pd

# Carregar dados com scores
df = pd.read_csv('clientes_com_score.csv')
alto_risco = pd.read_csv('clientes_alto_risco.csv')

print('='*80)
print('RELATORIO DE CLIENTES EM ALTO RISCO')
print('='*80)

print(f'\nTotal de clientes em ALTO RISCO: {len(alto_risco)}')
print(f'Valor mensal total em risco: R$ {alto_risco["Valor_Mensal"].sum():,.2f}')
print(f'Valor medio por cliente: R$ {alto_risco["Valor_Mensal"].mean():,.2f}')

print('\n--- TOP 10 CLIENTES EM MAIOR RISCO ---')
top10 = alto_risco.nlargest(10, 'Risco_Churn')[['Cliente', 'Risco_Churn', 'Valor_Mensal', 'Cidade do Cliente', 'Tipo']]
for idx, row in top10.iterrows():
    risco_pct = row['Risco_Churn'] * 100
    print(f'  {row["Cliente"][:40]:40s} | Risco: {risco_pct:5.1f}% | Valor: R$ {row["Valor_Mensal"]:>10,.2f} | {row["Cidade do Cliente"]}')

print('\n--- DISTRIBUICAO POR CIDADE (Alto Risco) ---')
cidade_risco = alto_risco['Cidade do Cliente'].value_counts().head(10)
for cidade, count in cidade_risco.items():
    valor = alto_risco[alto_risco['Cidade do Cliente'] == cidade]['Valor_Mensal'].sum()
    print(f'  {cidade:25s}: {count:3d} clientes | Valor: R$ {valor:>12,.2f}')

print('\n--- DISTRIBUICAO POR TIPO DE CONTRATO (Alto Risco) ---')
tipo_risco = alto_risco['Tipo'].value_counts().head(10)
for tipo, count in tipo_risco.items():
    print(f'  {tipo:40s}: {count:3d} clientes')

# Salvar resumo em arquivo
with open('relatorio_alto_risco.txt', 'w') as f:
    f.write('='*80 + '\n')
    f.write('RELATORIO DE CLIENTES EM ALTO RISCO DE CHURN\n')
    f.write('='*80 + '\n\n')
    
    f.write(f'Total de clientes em ALTO RISCO: {len(alto_risco)}\n')
    f.write(f'Valor mensal total em risco: R$ {alto_risco["Valor_Mensal"].sum():,.2f}\n')
    f.write(f'Valor medio por cliente: R$ {alto_risco["Valor_Mensal"].mean():,.2f}\n\n')
    
    f.write('--- TOP 20 CLIENTES EM MAIOR RISCO ---\n')
    top20 = alto_risco.nlargest(20, 'Risco_Churn')[['Cliente', 'Risco_Churn', 'Valor_Mensal', 'Cidade do Cliente', 'Tipo', 'Qtd_Conexoes']]
    for idx, row in top20.iterrows():
        risco_pct = row['Risco_Churn'] * 100
        f.write(f'Risco: {risco_pct:5.1f}% | {row["Cliente"][:45]:45s} | R$ {row["Valor_Mensal"]:>10,.2f} | {row["Cidade do Cliente"]}\n')
    
    f.write('\n--- DISTRIBUICAO POR CIDADE ---\n')
    for cidade, count in cidade_risco.items():
        valor = alto_risco[alto_risco['Cidade do Cliente'] == cidade]['Valor_Mensal'].sum()
        f.write(f'{cidade:25s}: {count:3d} clientes | Valor: R$ {valor:>12,.2f}\n')

print('\n[OK] Relatorio salvo em: relatorio_alto_risco.txt')
