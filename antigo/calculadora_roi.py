"""
CALCULADORA DE ROI - CHURN PREDICTOR
Calcula retorno sobre investimento para apresentar ao cliente
Author: Alan Amaral - AM Consultoria
"""

# ============================================
# CONFIGURAÇÃO - AJUSTAR PARA CADA CLIENTE
# ============================================

# DADOS DO CLIENTE
TOTAL_CLIENTES = 5000
TICKET_MEDIO = 100.00  # R$
CHURN_MENSAL_ATUAL = 3.0  # % (exemplo: 3% = 3.0)

# PREMISSAS DO MODELO
ACURACIA_IDENTIFICACAO = 80  # % dos clientes em risco que conseguimos identificar
TAXA_SALVAMENTO = 30  # % dos identificados que conseguimos reter

# CUSTOS DO PROJETO
SETUP_INICIAL = 20000  # R$ (implementação)
MENSALIDADE = 3000  # R$ (operação recorrente)

# ============================================
# CÁLCULOS
# ============================================

def calcular_roi():
    """
    Calcula ROI completo do projeto
    """
    
    print("="*70)
    print(" 💰 CALCULADORA DE ROI - CHURN PREDICTOR")
    print("="*70)
    
    # 1. SITUAÇÃO ATUAL (SEM O SISTEMA)
    print("\n📊 SITUAÇÃO ATUAL (Sem Churn Predictor)")
    print("-"*70)
    
    mrr = TOTAL_CLIENTES * TICKET_MEDIO
    clientes_perdidos_mes = TOTAL_CLIENTES * (CHURN_MENSAL_ATUAL / 100)
    receita_perdida_mes = clientes_perdidos_mes * TICKET_MEDIO
    receita_perdida_ano = receita_perdida_mes * 12
    
    print(f"Base de clientes: {TOTAL_CLIENTES:,.0f}")
    print(f"Ticket médio: R$ {TICKET_MEDIO:,.2f}")
    print(f"MRR (Receita Recorrente Mensal): R$ {mrr:,.2f}")
    print(f"Taxa de churn mensal: {CHURN_MENSAL_ATUAL:.1f}%")
    print(f"Clientes perdidos/mês: {clientes_perdidos_mes:.0f}")
    print(f"💸 Receita perdida/mês: R$ {receita_perdida_mes:,.2f}")
    print(f"💸 Receita perdida/ano: R$ {receita_perdida_ano:,.2f}")
    
    # 2. SITUAÇÃO COM O SISTEMA
    print("\n🎯 SITUAÇÃO COM CHURN PREDICTOR")
    print("-"*70)
    
    clientes_identificados = clientes_perdidos_mes * (ACURACIA_IDENTIFICACAO / 100)
    clientes_salvos = clientes_identificados * (TAXA_SALVAMENTO / 100)
    receita_salva_mes = clientes_salvos * TICKET_MEDIO
    receita_salva_ano = receita_salva_mes * 12
    
    print(f"Clientes em risco identificados: {clientes_identificados:.0f} ({ACURACIA_IDENTIFICACAO}% de {clientes_perdidos_mes:.0f})")
    print(f"Clientes efetivamente retidos: {clientes_salvos:.0f} ({TAXA_SALVAMENTO}% de {clientes_identificados:.0f})")
    print(f"✅ Receita salva/mês: R$ {receita_salva_mes:,.2f}")
    print(f"✅ Receita salva/ano: R$ {receita_salva_ano:,.2f}")
    
    # 3. REDUÇÃO DE CHURN
    novo_churn = ((clientes_perdidos_mes - clientes_salvos) / TOTAL_CLIENTES) * 100
    reducao_churn_percentual = ((CHURN_MENSAL_ATUAL - novo_churn) / CHURN_MENSAL_ATUAL) * 100
    
    print(f"\n📉 Nova taxa de churn: {novo_churn:.2f}% (era {CHURN_MENSAL_ATUAL:.1f}%)")
    print(f"📉 Redução de churn: {reducao_churn_percentual:.1f}%")
    
    # 4. INVESTIMENTO NO PROJETO
    print("\n💵 INVESTIMENTO NO PROJETO")
    print("-"*70)
    
    custo_ano_1 = SETUP_INICIAL + (MENSALIDADE * 12)
    custo_ano_2_plus = MENSALIDADE * 12
    
    print(f"Setup inicial (uma vez): R$ {SETUP_INICIAL:,.2f}")
    print(f"Mensalidade: R$ {MENSALIDADE:,.2f}")
    print(f"Total Ano 1: R$ {custo_ano_1:,.2f}")
    print(f"Total Ano 2+: R$ {custo_ano_2_plus:,.2f}/ano")
    
    # 5. ROI
    print("\n🎯 RETORNO SOBRE INVESTIMENTO (ROI)")
    print("-"*70)
    
    lucro_ano_1 = receita_salva_ano - custo_ano_1
    roi_ano_1 = (lucro_ano_1 / custo_ano_1) * 100
    payback_meses = custo_ano_1 / receita_salva_mes
    
    lucro_ano_2 = receita_salva_ano - custo_ano_2_plus
    roi_ano_2 = (lucro_ano_2 / custo_ano_2_plus) * 100
    
    print(f"\n📅 ANO 1:")
    print(f"   Receita salva: R$ {receita_salva_ano:,.2f}")
    print(f"   Investimento: R$ {custo_ano_1:,.2f}")
    print(f"   Lucro líquido: R$ {lucro_ano_1:,.2f}")
    print(f"   ROI: {roi_ano_1:,.1f}%")
    print(f"   Payback: {payback_meses:.1f} meses")
    
    print(f"\n📅 ANO 2 em diante:")
    print(f"   Receita salva: R$ {receita_salva_ano:,.2f}")
    print(f"   Investimento: R$ {custo_ano_2_plus:,.2f}")
    print(f"   Lucro líquido: R$ {lucro_ano_2:,.2f}")
    print(f"   ROI: {roi_ano_2:,.1f}%")
    
    # 6. PROJEÇÃO 3 ANOS
    print("\n📈 PROJEÇÃO DE VALOR ACUMULADO (3 ANOS)")
    print("-"*70)
    
    valor_acum_ano1 = lucro_ano_1
    valor_acum_ano2 = valor_acum_ano1 + lucro_ano_2
    valor_acum_ano3 = valor_acum_ano2 + lucro_ano_2
    
    print(f"Ano 1: R$ {valor_acum_ano1:,.2f}")
    print(f"Ano 2: R$ {valor_acum_ano2:,.2f}")
    print(f"Ano 3: R$ {valor_acum_ano3:,.2f}")
    
    # 7. CENÁRIOS (Conservador vs Otimista)
    print("\n📊 ANÁLISE DE CENÁRIOS")
    print("-"*70)
    
    # Cenário conservador (20% de taxa de salvamento)
    clientes_salvos_conservador = clientes_identificados * 0.20
    receita_salva_conservador = clientes_salvos_conservador * TICKET_MEDIO * 12
    lucro_conservador_ano1 = receita_salva_conservador - custo_ano_1
    
    # Cenário otimista (40% de taxa de salvamento)
    clientes_salvos_otimista = clientes_identificados * 0.40
    receita_salva_otimista = clientes_salvos_otimista * TICKET_MEDIO * 12
    lucro_otimista_ano1 = receita_salva_otimista - custo_ano_1
    
    print(f"\n🔻 CONSERVADOR (Taxa salvamento: 20%):")
    print(f"   Clientes retidos/ano: {clientes_salvos_conservador * 12:.0f}")
    print(f"   Receita salva/ano: R$ {receita_salva_conservador:,.2f}")
    print(f"   Lucro Ano 1: R$ {lucro_conservador_ano1:,.2f}")
    
    print(f"\n📊 BASE (Taxa salvamento: {TAXA_SALVAMENTO}%):")
    print(f"   Clientes retidos/ano: {clientes_salvos * 12:.0f}")
    print(f"   Receita salva/ano: R$ {receita_salva_ano:,.2f}")
    print(f"   Lucro Ano 1: R$ {lucro_ano_1:,.2f}")
    
    print(f"\n🔺 OTIMISTA (Taxa salvamento: 40%):")
    print(f"   Clientes retidos/ano: {clientes_salvos_otimista * 12:.0f}")
    print(f"   Receita salva/ano: R$ {receita_salva_otimista:,.2f}")
    print(f"   Lucro Ano 1: R$ {lucro_otimista_ano1:,.2f}")
    
    # 8. BENEFÍCIOS ADICIONAIS (Não quantificados)
    print("\n💡 BENEFÍCIOS ADICIONAIS (NÃO QUANTIFICADOS)")
    print("-"*70)
    print("✅ Melhoria na satisfação dos clientes (contato proativo)")
    print("✅ Insights sobre POR QUE os clientes cancelam")
    print("✅ Melhoria na estratégia comercial e de produto")
    print("✅ Vantagem competitiva (poucos ISPs usam IA)")
    print("✅ Dados estruturados para outras análises")
    
    # 9. RESUMO EXECUTIVO
    print("\n" + "="*70)
    print(" 🎯 RESUMO EXECUTIVO")
    print("="*70)
    
    print(f"\n📌 Investimento Ano 1: R$ {custo_ano_1:,.2f}")
    print(f"📌 Retorno Ano 1: R$ {receita_salva_ano:,.2f}")
    print(f"📌 Lucro Líquido Ano 1: R$ {lucro_ano_1:,.2f}")
    print(f"📌 ROI Ano 1: {roi_ano_1:,.1f}%")
    print(f"📌 Payback: {payback_meses:.1f} meses")
    
    if lucro_ano_1 > 0:
        print(f"\n✅ O PROJETO É VIÁVEL!")
        print(f"✅ A cada R$ 1,00 investido, você ganha R$ {(lucro_ano_1/custo_ano_1) + 1:.2f}")
    else:
        print(f"\n⚠️  O projeto não fecha com estes parâmetros.")
        print(f"💡 Considere:")
        print(f"   - Aumentar taxa de salvamento (melhor abordagem de retenção)")
        print(f"   - Negociar investimento menor")
        print(f"   - Cliente tem churn muito baixo para justificar")
    
    print("\n" + "="*70)
    
    # Retornar dados para uso em apresentação
    return {
        'mrr': mrr,
        'churn_atual': CHURN_MENSAL_ATUAL,
        'receita_perdida_mes': receita_perdida_mes,
        'receita_perdida_ano': receita_perdida_ano,
        'clientes_salvos_mes': clientes_salvos,
        'receita_salva_mes': receita_salva_mes,
        'receita_salva_ano': receita_salva_ano,
        'investimento_ano1': custo_ano_1,
        'lucro_ano1': lucro_ano_1,
        'roi_ano1': roi_ano_1,
        'payback_meses': payback_meses,
        'novo_churn': novo_churn,
        'reducao_churn_pct': reducao_churn_percentual
    }

# ============================================
# EXECUÇÃO
# ============================================

if __name__ == "__main__":
    resultados = calcular_roi()
    
    # Salvar resumo em arquivo
    with open('roi_resumo.txt', 'w', encoding='utf-8') as f:
        f.write("RESUMO ROI - CHURN PREDICTOR\n")
        f.write("="*50 + "\n\n")
        f.write(f"MRR: R$ {resultados['mrr']:,.2f}\n")
        f.write(f"Churn atual: {resultados['churn_atual']:.1f}%\n")
        f.write(f"Receita perdida/ano: R$ {resultados['receita_perdida_ano']:,.2f}\n\n")
        f.write(f"Com Churn Predictor:\n")
        f.write(f"Receita salva/ano: R$ {resultados['receita_salva_ano']:,.2f}\n")
        f.write(f"Investimento ano 1: R$ {resultados['investimento_ano1']:,.2f}\n")
        f.write(f"Lucro ano 1: R$ {resultados['lucro_ano1']:,.2f}\n")
        f.write(f"ROI: {resultados['roi_ano1']:.1f}%\n")
        f.write(f"Payback: {resultados['payback_meses']:.1f} meses\n")
    
    print("\n💾 Resumo salvo em: roi_resumo.txt")
