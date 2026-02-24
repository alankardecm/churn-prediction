# 🚀 GUIA PRÁTICO: EXECUTAR PILOTO CHURN PREDICTOR

**Meta:** Validar modelo de churn com cliente atual em 14 dias

---

## 📅 CRONOGRAMA EXECUTIVO (2 SEMANAS)

```
SEMANA 1: Preparação e Análise
├─ Dia 1-2: Apresentar proposta + Coletar dados
├─ Dia 3-4: Análise exploratória + Gráficos
├─ Dia 5-6: Feature engineering + Dados adicionais
└─ Dia 7: Review interna + Ajustes

SEMANA 2: Modelagem e Apresentação
├─ Dia 8-9: Treinar modelo de ML
├─ Dia 10-11: Dashboard Power BI
├─ Dia 12-13: Preparar apresentação
└─ Dia 14: Apresentação dos resultados
```

---

## 🎬 FASE 0: PRÉ-PROPOSTA (HOJE!)

### ✅ Checklist Antes de Falar com o Cliente

**1. Você tem acesso aos dados?**
- [ ] Sistema/banco de dados do cliente (ERP, CRM)
- [ ] Exportação é possível? (CSV, Excel, SQL)
- [ ] Dados sensíveis? (precisa de autorização)

**2. Preparação mental/argumentação:**
- [ ] Conhece a taxa de churn atual? (pergunte casualmente)
- [ ] Já mencionou o problema de churn antes?
- [ ] Cliente confia em você para projeto piloto?

**3. Material pronto:**
- [x] Proposta escrita (proposta_piloto_churn.md)
- [ ] Calculadora de ROI no Excel (criar se precisar)
- [ ] Exemplo de dashboard (mock-up simples)

---

## 📞 FASE 1: ABORDAGEM DO CLIENTE

### Como Iniciar a Conversa

**OPÇÃO A: Casual (Melhor para relações informais)**

> "Ei [nome], estava pensando... vocês perdem quantos clientes por mês mais ou menos? Tipo, churn mesmo, cancelamentos?"
>
> [Cliente responde]
>
> "Pois é, estava estudando IA aplicada a telecom e descobri que dá pra prever QUEM vai cancelar antes de acontecer. Tipo, com 70-80% de acurácia. Toparia fazer um teste com os dados de vocês? Sem custo, só pra validar se funciona."

**OPÇÃO B: Formal (Para relações mais profissionais)**

Envie email/WhatsApp:

```
Assunto: Ideia para reduzir churn - Piloto gratuito

Olá [Nome],

Venho trabalhando em uma solução de IA para ISPs que consegue 
prever quais clientes estão em risco de cancelar (com 70-80% 
de precisão).

Gostaria de fazer um piloto GRATUITO com vocês para validar 
se funciona com os dados de vocês. Leva 2 semanas e você recebe:

✅ Análise completa do churn atual
✅ Modelo que prevê quais clientes vão cancelar
✅ Dashboard com score de risco por cliente

Se não funcionar, não pagam nada. Se funcionar, conversamos 
sobre implementação.

Topam? Preciso de acesso aos dados de clientes (ativos e 
cancelados dos últimos 12 meses).

Podemos agendar 30min pra eu explicar melhor?

Abs,
Alan
```

### Reunião de Kick-off (30-45 min)

**AGENDA:**

1. **Contexto (5min):**
   - Explicar o que é predição de churn
   - Mostrar exemplo de outro ISP (use dados fictícios)

2. **Proposta de Valor (10min):**
   - Calcular impacto financeiro COM OS NÚMEROS DELES
   - "Se vocês têm X clientes, com Y% de churn, vocês perdem Z por mês"
   - "Se reduzirem 10% disso, economizam W"

3. **Como Funciona (10min):**
   - Mostrar proposta_piloto_churn.md
   - Explicar Machine Learning de forma simples
   - Mostrar mock-up de dashboard

4. **Dados Necessários (10min):**
   - Listar dados mínimos
   - Combinar formato de exportação
   - Definir responsável por extrair os dados

5. **Próximos Passos (5min):**
   - Marcar data de entrega dos dados
   - Marcar data de apresentação dos resultados
   - Assinar NDA se necessário

**OBJEÇÕES COMUNS E RESPOSTAS:**

❓ *"Não sei se temos esses dados organizados..."*
✅ "Sem problema! Me passa o que tiver. Posso trabalhar até com planilhas Excel. O importante é ter a lista de quem cancelou."

❓ *"Isso parece complexo demais..."*
✅ "Entendo! Por isso quero fazer um piloto pequeno. Eu cuido de tudo, vocês só fornecem os dados e me dão feedback."

❓ *"Quanto vai custar depois?"*
✅ "Primeiro vamos provar que funciona no piloto gratuito. Se funcionar, converso um projeto entre 15-25k + mensalidade de 2-3k. Mas só se você ver valor, sem compromisso."

❓ *"Nossos dados são confidenciais..."*
✅ "Total confidencialidade garantida. Posso assinar NDA sem problemas. Os dados ficam comigo apenas durante o projeto e depois são deletados se quiserem."

---

## 📦 FASE 2: COLETA DE DADOS

### Dados Mínimos Essenciais

**📋 PLANILHA 1: Clientes Cancelados**
```
cliente_id | data_cadastro | data_cancelamento | motivo | plano | valor_mensal | cidade
```

**📋 PLANILHA 2: Clientes Ativos**
```
cliente_id | data_cadastro | plano | valor_mensal | cidade | status
```

### Dados Adicionais (Se Disponível)

**📋 PLANILHA 3: Tickets/Suporte** (Opcional mas MUITO valioso)
```
cliente_id | data_ticket | tipo_problema | tempo_resolucao | status
```

**📋 PLANILHA 4: Pagamentos** (Opcional mas valioso)
```
cliente_id | mes_referencia | valor | data_pagamento | dias_atraso
```

### Template de Email para Solicitar Dados

```
Olá [Nome],

Para iniciar o piloto do Churn Predictor, preciso dos seguintes dados:

ESSENCIAIS:
1. Lista de clientes que CANCELARAM nos últimos 12-24 meses
   Colunas: ID, Data de Cadastro, Data de Cancelamento, Motivo, Plano, Valor, Cidade

2. Lista de clientes ATIVOS atualmente
   Colunas: ID, Data de Cadastro, Plano, Valor, Cidade

OPCIONAIS (mas ajudam muito):
3. Histórico de tickets/suporte por cliente
4. Histórico de pagamentos (para ver inadimplência)

Formato: CSV, Excel, ou acesso direto ao banco de dados

Pode enviar até [data]?

Qualquer dúvida, só chamar!

Abs,
Alan
```

### Quando Receber os Dados

**CHECKLIST DE VALIDAÇÃO:**
- [ ] Arquivo abre sem erros?
- [ ] Tem quantidade razoável de registros? (mínimo 100 cancelamentos)
- [ ] Datas estão em formato legível?
- [ ] Há IDs únicos para cada cliente?
- [ ] Dados sensíveis estão presentes? (cuidado com LGPD!)

---

## 🔬 FASE 3: ANÁLISE EXPLORATÓRIA

### Passo a Passo Técnico

**1. Preparar Ambiente Python**

```bash
# Criar ambiente virtual
python -m venv venv_churn
source venv_churn/bin/activate  # Linux/Mac
# ou
venv_churn\Scripts\activate  # Windows

# Instalar dependências
pip install pandas numpy matplotlib seaborn scikit-learn joblib openpyxl
```

**2. Organizar Arquivos**

```
/home/claude/
├── dados_cliente/
│   ├── clientes_ativos.csv
│   ├── clientes_cancelados.csv
│   ├── tickets.csv (opcional)
│   └── pagamentos.csv (opcional)
├── scripts/
│   ├── churn_analysis_exploratory.py
│   └── churn_model_ml.py
└── outputs/
    └── (gráficos e resultados vão aqui)
```

**3. Adaptar Script de Análise**

Edite `churn_analysis_exploratory.py`:

```python
# CONFIGURAÇÃO - LINHA ~290
filepath_ativos = '/caminho/para/clientes_ativos.csv'
filepath_cancelados = '/caminho/para/clientes_cancelados.csv'

# AJUSTAR NOMES DE COLUNAS se necessário
# Por exemplo, se o cliente usa 'id_cliente' em vez de 'cliente_id'
```

**4. Executar Análise**

```bash
cd /home/claude
python scripts/churn_analysis_exploratory.py
```

**5. Revisar Outputs**

Checar arquivos gerados:
- [ ] `dados_processados_churn.csv` (dados limpos)
- [ ] `churn_por_tempo.png` (gráfico)
- [ ] `churn_por_valor.png` (gráfico)
- [ ] `motivos_cancelamento.png` (gráfico)

**6. Insights Principais a Extrair**

Anote:
- **Taxa de churn atual:** ____%
- **Perda mensal (R$):** R$ _____
- **Tempo médio até cancelamento:** ____ meses
- **Principal motivo de cancelamento:** _____
- **Perfil que mais cancela:** _____

---

## 🤖 FASE 4: MODELO DE MACHINE LEARNING

### Executar Modelo

**1. Verificar Dados Processados**
```bash
# Checar se análise anterior funcionou
ls -lh dados_processados_churn.csv
```

**2. Rodar Modelo de ML**
```bash
python scripts/churn_model_ml.py
```

**3. Avaliar Performance**

Métricas para reportar ao cliente:
- **AUC Score:** >0.70 = bom, >0.80 = excelente
- **Precisão:** % de acerto nas predições
- **Recall:** % de clientes em risco que identificamos

**Interpretação Simples:**
```
AUC = 0.75
→ "O modelo acerta 75% das vezes quem vai cancelar"

Recall = 0.80 em churn = Alto Risco
→ "Conseguimos identificar 80% dos clientes que vão cancelar"
```

**4. Gerar Lista de Clientes em Risco**

Arquivo `predicoes_churn.csv` terá:
```
cliente_id | churn_score | churn_risk | valor_mensal | tempo_casa_meses
12345      | 85.3        | Alto       | 120.00       | 3.5
67890      | 72.1        | Alto       | 89.00        | 6.2
...
```

---

## 📊 FASE 5: DASHBOARD POWER BI

### Estrutura do Dashboard

**PÁGINA 1: Visão Geral**
- KPI: Taxa de Churn Atual
- KPI: Perda Mensal (R$)
- KPI: Clientes em Alto Risco
- Gráfico: Evolução do Churn (mês a mês)

**PÁGINA 2: Análise de Risco**
- Tabela: Top 50 Clientes em Alto Risco (ordenado por score)
- Gráfico de Barras: Distribuição de Risco (Alto/Médio/Baixo)
- Filtros: Por Cidade, Por Plano, Por Valor

**PÁGINA 3: Insights**
- Principais Motivos de Cancelamento
- Churn por Tempo de Casa
- Churn por Faixa de Valor
- Impacto Financeiro

### Passo a Passo

**1. Importar Dados no Power BI**
- Arquivo: `predicoes_churn.csv`
- Conectar também: `dados_processados_churn.csv`

**2. Criar Medidas DAX**

```dax
Taxa_Churn = 
DIVIDE(
    COUNTROWS(FILTER('Dados', 'Dados'[churned] = 1)),
    COUNTROWS('Dados')
) * 100

Perda_Mensal = 
SUMX(
    FILTER('Predicoes', 'Predicoes'[churn_risk] = "Alto"),
    'Predicoes'[valor_mensal]
)

Clientes_Alto_Risco = 
COUNTROWS(FILTER('Predicoes', 'Predicoes'[churn_risk] = "Alto"))
```

**3. Formatar Visualizações**
- Usar cores: Verde (Baixo), Amarelo (Médio), Vermelho (Alto)
- Fonte: Segoe UI, tamanhos 10-14pt
- Tema: Clean e profissional

---

## 🎤 FASE 6: APRESENTAÇÃO DOS RESULTADOS

### Estrutura da Apresentação (20-30 min)

**SLIDE 1: Recap da Proposta (2min)**
- O que propusemos fazer
- O que foi feito
- Dados utilizados

**SLIDE 2: Situação Atual (5min)**
- Taxa de churn atual: X%
- Perda mensal: R$ Y
- Perda anual: R$ Z
- Principais motivos de cancelamento

**SLIDE 3: O Modelo (5min)**
- Como funciona (explicação simples)
- Performance: "Conseguimos prever X% dos cancelamentos"
- AUC Score: X.XX (interpretação simples)

**SLIDE 4: Clientes em Risco AGORA (10min)**
- Mostrar dashboard ao vivo
- Lista dos Top 10-20 em alto risco
- Score de cada um
- "Esses são os que vocês deveriam ligar HOJE"

**SLIDE 5: Impacto Financeiro (5min)**
- Se reduzirmos 10% do churn: Economia de R$ X/mês
- Se reduzirmos 20% do churn: Economia de R$ Y/mês
- ROI do projeto completo

**SLIDE 6: Próximos Passos (3min)**
- Implementação completa
- Integração com sistemas
- Automação de alertas
- Investimento e cronograma

### Script de Apresentação

**ABERTURA:**
> "Há duas semanas vocês me deram acesso aos dados. Prometi que ia tentar prever quem vai cancelar. E... funcionou! Deixa eu mostrar."

**MOSTRANDO O DASHBOARD:**
> "Esse é o dashboard. Aqui vocês veem em tempo real todos os clientes e o score de risco de cada um. Vermelho = alto risco, precisa de ação imediata.
>
> Por exemplo, esse cliente aqui [apontar um] tem 87% de chance de cancelar nos próximos 30 dias. Se você ligar pra ele HOJE e oferecer um desconto ou resolver algum problema, você provavelmente salva ele."

**IMPACTO:**
> "Vocês perdem R$ X por mês com churn. Se conseguirem reter apenas 10% a mais, economizam R$ Y. O sistema se paga em Z meses."

**FECHAMENTO:**
> "Então, qual o próximo passo? Implementamos isso pra valer?"

---

## ✅ CHECKLIST FINAL PRÉ-APRESENTAÇÃO

**TÉCNICO:**
- [ ] Modelo treinado e validado (AUC > 0.70)
- [ ] Dashboard funcional no Power BI
- [ ] Lista de clientes em risco exportada
- [ ] Gráficos salvos em alta resolução

**COMERCIAL:**
- [ ] Calculadora de ROI atualizada com números reais
- [ ] Proposta comercial para fase de implementação
- [ ] Cronograma de implementação
- [ ] Termos contratuais (se necessário)

**APRESENTAÇÃO:**
- [ ] Slides prontos (PowerPoint ou Google Slides)
- [ ] Demo do dashboard testada (internet, projetor, etc)
- [ ] Perguntas & objeções antecipadas
- [ ] Próximos passos claros

---

## 🎯 APÓS A APRESENTAÇÃO

### Se a Resposta for SIM ✅

**1. Formalizar Escopo**
- [ ] Enviar proposta comercial por escrito
- [ ] Definir cronograma detalhado
- [ ] Assinar contrato/ordem de serviço
- [ ] Receber sinal/entrada (se aplicável)

**2. Iniciar Implementação**
- [ ] Acessos a sistemas (APIs, bancos de dados)
- [ ] Reunião de kick-off técnico
- [ ] Definir integrações necessárias

### Se a Resposta for "VAMOS PENSAR" 🤔

**1. Entender Objeções**
- Preço? → Oferecer parcelamento ou desconto
- Timing? → Flexibilizar cronograma
- Dúvidas técnicas? → Oferecer mais demos/testes

**2. Follow-up Estruturado**
```
Dia 3: Email com resumo do que foi apresentado
Dia 7: Ligação para tirar dúvidas
Dia 14: Proposta revisada (se aplicável)
```

### Se a Resposta for NÃO ❌

**1. Pedir Feedback**
- "O que faltou para convencer?"
- "Em que situação faria sentido?"

**2. Aproveitar o Aprendizado**
- Documentar o que deu certo/errado
- Melhorar proposta para próximo cliente
- Manter relacionamento para futuro

**3. Usar como Case Anyway**
- "Piloto realizado para ISP com X clientes"
- Resultados alcançados (sem mencionar nome)
- Usar em marketing para outros ISPs

---

## 📚 RECURSOS EXTRAS

### Leituras Recomendadas
- [ ] Artigos sobre churn em telecom (buscar no Google Scholar)
- [ ] Cases de sucesso de outros ISPs
- [ ] Benchmark de churn no setor (média é 2-5%/mês)

### Ferramentas Úteis
- Jupyter Notebook (para exploração interativa)
- Streamlit (para criar demo web rápido)
- n8n (para automações futuras)

---

## 💡 DICAS DE OURO

**1. Simplicidade é Rei**
- Cliente não precisa entender "Random Forest" ou "AUC"
- Fale em: "O sistema prevê X% das vezes corretamente"

**2. Mostre, Não Conte**
- Dashboard ao vivo > slides explicativos
- Lista real de clientes em risco > teorias

**3. Foco no Dinheiro**
- Todo argumento volta para: "Isso economiza R$ X"
- ROI concreto e calculado

**4. Antecipe Objeções**
- "E se o modelo errar?" → Mesmo errando 30%, você salva 70%
- "Muito caro" → Calcule custo por cliente salvo
- "Muito complexo" → "Eu cuido de tudo, vocês só usam"

**5. Tenha Plano B**
- Se dados forem ruins, seja honesto
- "Com esses dados não dá, mas se conseguirmos X e Y, aí sim"

---

## 🚀 BORA PRA AÇÃO!

**PRÓXIMO PASSO IMEDIATO:**
1. [ ] Revisar esta checklist toda
2. [ ] Adaptar proposta_piloto_churn.md com seus dados
3. [ ] Agendar conversa com o cliente
4. [ ] Executar!

**LEMBRE-SE:**
- Piloto é grátis = zero risco pra você e pro cliente
- Pior caso: aprendizado valioso
- Melhor caso: primeiro cliente pagante de um produto escalável

**Boa sorte! 🍀**

---

*"Você não precisa de permissão para testar. Você precisa de coragem para mostrar."*
