#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modelo de Machine Learning para Predicao de Churn
Algoritmos: Random Forest, XGBoost, Logistic Regression
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (classification_report, confusion_matrix, roc_auc_score, 
                             roc_curve, precision_recall_curve, f1_score, accuracy_score)
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
import xgboost as xgb
import pickle
from datetime import datetime
import json

print('='*80)
print('MODELO DE MACHINE LEARNING - PREDICAO DE CHURN')
print('='*80)
print(f'Inicio: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')

# ============================================================================
# 1. CARREGAR DADOS
# ============================================================================
print('\n[1/8] Carregando dados...')
df = pd.read_csv('dataset_churn_modelagem.csv')
print(f'  Total de registros: {len(df):,}')
print(f'  Churners: {df["CHURN"].sum():,} ({df["CHURN"].mean()*100:.2f}%)')

# ============================================================================
# 2. PREPARAR FEATURES
# ============================================================================
print('\n[2/8] Preparando features...')

# Selecionar features para o modelo
feature_cols = [
    'Tempo_Base_Meses',
    'Valor_Mensal', 
    'Qtd_Conexoes',
    'Possui_Conexao',
    'Conexoes_Ativas',
    'Prop_Conexoes_Ativas',
    'Tipo_Contrato_Cat',
    'Cidade_Cat',
    'Situacao_Bin',
    'Status_Aprovado',
    'Cancelamento_Previo'
]

# Criar features adicionais
df['Valor_por_Conexao'] = df['Valor_Mensal'] / (df['Qtd_Conexoes'] + 1)
df['Idade_Contrato_Anos'] = df['Tempo_Base_Meses'] / 12
df['Valor_Alto'] = (df['Valor_Mensal'] > df['Valor_Mensal'].quantile(0.75)).astype(int)
df['Multiplas_Conexoes'] = (df['Qtd_Conexoes'] > 1).astype(int)

feature_cols.extend(['Valor_por_Conexao', 'Idade_Contrato_Anos', 'Valor_Alto', 'Multiplas_Conexoes'])

# Adicionar encoding para cidade e tipo (usar top categorias)
# Top cidades por volume
top_cidades = df['Cidade do Cliente'].value_counts().head(20).index.tolist()
for cidade in top_cidades:
    df[f'Cidade_{cidade}'] = (df['Cidade do Cliente'] == cidade).astype(int)
    feature_cols.append(f'Cidade_{cidade}')

# Top tipos de contrato
top_tipos = df['Tipo'].value_counts().head(10).index.tolist()
for tipo in top_tipos:
    df[f'Tipo_{tipo}'] = (df['Tipo'] == tipo).astype(int)
    feature_cols.append(f'Tipo_{tipo}')

# Preparar X e y
X = df[feature_cols].copy()
y = df['CHURN'].copy()

# Tratar missing values
X = X.fillna(X.median())

print(f'  Features selecionadas: {len(feature_cols)}')
print(f'  Shape X: {X.shape}')

# ============================================================================
# 3. DIVIDIR DADOS
# ============================================================================
print('\n[3/8] Dividindo dados em treino/teste...')

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f'  Treino: {len(X_train):,} ({y_train.mean()*100:.2f}% churn)')
print(f'  Teste: {len(X_test):,} ({y_test.mean()*100:.2f}% churn)')

# ============================================================================
# 4. TREINAR MODELOS
# ============================================================================
print('\n[4/8] Treinando modelos...')

resultados = {}

# -----------------------------------------------------------------------------
# Modelo 1: Logistic Regression (Baseline)
# -----------------------------------------------------------------------------
print('\n  -> Logistic Regression (Baseline)...')
pipeline_lr = ImbPipeline([
    ('smote', SMOTE(random_state=42, sampling_strategy=0.3)),
    ('scaler', StandardScaler()),
    ('classifier', LogisticRegression(random_state=42, max_iter=1000, class_weight='balanced'))
])

pipeline_lr.fit(X_train, y_train)
y_pred_lr = pipeline_lr.predict(X_test)
y_proba_lr = pipeline_lr.predict_proba(X_test)[:, 1]

resultados['Logistic Regression'] = {
    'accuracy': accuracy_score(y_test, y_pred_lr),
    'f1': f1_score(y_test, y_pred_lr),
    'roc_auc': roc_auc_score(y_test, y_proba_lr),
    'modelo': pipeline_lr,
    'proba': y_proba_lr
}

print(f'     Acuracia: {resultados["Logistic Regression"]["accuracy"]:.4f}')
print(f'     F1-Score: {resultados["Logistic Regression"]["f1"]:.4f}')
print(f'     ROC-AUC: {resultados["Logistic Regression"]["roc_auc"]:.4f}')

# -----------------------------------------------------------------------------
# Modelo 2: Random Forest
# -----------------------------------------------------------------------------
print('\n  -> Random Forest...')
pipeline_rf = ImbPipeline([
    ('smote', SMOTE(random_state=42, sampling_strategy=0.3)),
    ('classifier', RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=10,
        min_samples_leaf=5,
        class_weight='balanced',
        random_state=42,
        n_jobs=-1
    ))
])

pipeline_rf.fit(X_train, y_train)
y_pred_rf = pipeline_rf.predict(X_test)
y_proba_rf = pipeline_rf.predict_proba(X_test)[:, 1]

resultados['Random Forest'] = {
    'accuracy': accuracy_score(y_test, y_pred_rf),
    'f1': f1_score(y_test, y_pred_rf),
    'roc_auc': roc_auc_score(y_test, y_proba_rf),
    'modelo': pipeline_rf,
    'proba': y_proba_rf
}

print(f'     Acuracia: {resultados["Random Forest"]["accuracy"]:.4f}')
print(f'     F1-Score: {resultados["Random Forest"]["f1"]:.4f}')
print(f'     ROC-AUC: {resultados["Random Forest"]["roc_auc"]:.4f}')

# -----------------------------------------------------------------------------
# Modelo 3: XGBoost
# -----------------------------------------------------------------------------
print('\n  -> XGBoost...')

# Calcular scale_pos_weight para desbalanceamento
scale_pos_weight = len(y_train[y_train == 0]) / len(y_train[y_train == 1])
print(f'     Scale pos weight: {scale_pos_weight:.2f}')

pipeline_xgb = ImbPipeline([
    ('smote', SMOTE(random_state=42, sampling_strategy=0.3)),
    ('classifier', xgb.XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        eval_metric='logloss'
    ))
])

pipeline_xgb.fit(X_train, y_train)
y_pred_xgb = pipeline_xgb.predict(X_test)
y_proba_xgb = pipeline_xgb.predict_proba(X_test)[:, 1]

resultados['XGBoost'] = {
    'accuracy': accuracy_score(y_test, y_pred_xgb),
    'f1': f1_score(y_test, y_pred_xgb),
    'roc_auc': roc_auc_score(y_test, y_proba_xgb),
    'modelo': pipeline_xgb,
    'proba': y_proba_xgb
}

print(f'     Acuracia: {resultados["XGBoost"]["accuracy"]:.4f}')
print(f'     F1-Score: {resultados["XGBoost"]["f1"]:.4f}')
print(f'     ROC-AUC: {resultados["XGBoost"]["roc_auc"]:.4f}')

# ============================================================================
# 5. COMPARAR MODELOS
# ============================================================================
print('\n[5/8] Comparando modelos...')
print('\n' + '-'*60)
print(f'{"Modelo":<20} | {"Acuracia":>10} | {"F1-Score":>10} | {"ROC-AUC":>10}')
print('-'*60)

for nome, res in resultados.items():
    print(f'{nome:<20} | {res["accuracy"]:>10.4f} | {res["f1"]:>10.4f} | {res["roc_auc"]:>10.4f}')

# Selecionar melhor modelo (maior F1-Score)
melhor_modelo_nome = max(resultados, key=lambda x: resultados[x]['f1'])
melhor_modelo = resultados[melhor_modelo_nome]['modelo']
melhor_proba = resultados[melhor_modelo_nome]['proba']

print('\n' + '='*60)
print(f'MELHOR MODELO: {melhor_modelo_nome}')
print(f'F1-Score: {resultados[melhor_modelo_nome]["f1"]:.4f}')
print('='*60)

# ============================================================================
# 6. AVALIACAO DETALHADA DO MELHOR MODELO
# ============================================================================
print('\n[6/8] Avaliacao detalhada do melhor modelo...')

y_pred_best = melhor_modelo.predict(X_test)

print('\nClassification Report:')
print(classification_report(y_test, y_pred_best, target_names=['Retido', 'Churn']))

print('\nMatriz de Confusao:')
cm = confusion_matrix(y_test, y_pred_best)
print(f'                 Predito')
print(f'                 Retido  Churn')
print(f'Real   Retido    {cm[0,0]:6d}  {cm[0,1]:5d}')
print(f'       Churn     {cm[1,0]:6d}  {cm[1,1]:5d}')

# Calcular metricas adicionais
tn, fp, fn, tp = cm.ravel()
precision = tp / (tp + fp) if (tp + fp) > 0 else 0
recall = tp / (tp + fn) if (tp + fn) > 0 else 0
specificity = tn / (tn + fp) if (tn + fp) > 0 else 0

print(f'\nMetricas:')
print(f'  Precision (Churn): {precision:.4f}')
print(f'  Recall (Churn):    {recall:.4f}')
print(f'  Specificity:       {specificity:.4f}')

# ============================================================================
# 7. IMPORTANCIA DAS FEATURES
# ============================================================================
print('\n[7/8] Importancia das features...')

# Obter importancia das features
if melhor_modelo_nome == 'Random Forest':
    importancias = melhor_modelo.named_steps['classifier'].feature_importances_
elif melhor_modelo_nome == 'XGBoost':
    importancias = melhor_modelo.named_steps['classifier'].feature_importances_
else:
    # Para Logistic Regression, usar coeficientes absolutos
    importancias = np.abs(melhor_modelo.named_steps['classifier'].coef_[0])

# Criar DataFrame de importancia
feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': importancias
}).sort_values('importance', ascending=False)

print('\nTop 15 Features mais importantes:')
for i, row in feature_importance.head(15).iterrows():
    print(f'  {row["feature"]:35s}: {row["importance"]:.4f}')

# Salvar importancia
feature_importance.to_csv('feature_importance.csv', index=False)

# ============================================================================
# 8. GERAR SCORES DE RISCO PARA TODOS OS CLIENTES
# ============================================================================
print('\n[8/8] Gerando scores de risco...')

# Prever probabilidades para todos os clientes
df['Risco_Churn'] = melhor_modelo.predict_proba(X)[:, 1]

# Categorizar risco
def categorizar_risco(prob):
    if prob >= 0.7:
        return 'Alto'
    elif prob >= 0.4:
        return 'Medio'
    else:
        return 'Baixo'

df['Categoria_Risco'] = df['Risco_Churn'].apply(categorizar_risco)

# Resumo de risco
print('\nDistribuicao de Risco:')
print(df['Categoria_Risco'].value_counts())

print('\nTaxa de Churn Real por Categoria:')
risco_stats = df.groupby('Categoria_Risco')['CHURN'].agg(['count', 'sum', 'mean']).round(4)
risco_stats.columns = ['Total', 'Churners', 'Taxa_Real']
print(risco_stats)

# Clientes em alto risco que ainda nao churnaram
clientes_alto_risco = df[(df['Categoria_Risco'] == 'Alto') & (df['CHURN'] == 0)]
print(f'\nClientes em ALTO RISCO para churn: {len(clientes_alto_risco)}')

# ============================================================================
# 9. SALVAR RESULTADOS
# ============================================================================
print('\n[9/9] Salvando resultados...')

# Salvar modelo
with open('modelo_churn.pkl', 'wb') as f:
    pickle.dump(melhor_modelo, f)
print('  [OK] modelo_churn.pkl')

# Salvar scaler separado (para uso em novos dados)
scaler = StandardScaler()
scaler.fit(X_train)
with open('scaler.pkl', 'wb') as f:
    pickle.dump(scaler, f)
print('  [OK] scaler.pkl')

# Salvar lista de features
with open('features.json', 'w') as f:
    json.dump(feature_cols, f)
print('  [OK] features.json')

# Salvar dataset com scores
df_export = df[['Cliente', 'CHURN', 'Risco_Churn', 'Categoria_Risco', 
                'Tempo_Base_Meses', 'Valor_Mensal', 'Qtd_Conexoes', 
                'Cidade do Cliente', 'Tipo']].copy()
df_export.to_csv('clientes_com_score.csv', index=False, encoding='utf-8-sig')
print('  [OK] clientes_com_score.csv')

# Salvar lista de clientes em alto risco
clientes_alto_risco_export = clientes_alto_risco[['Cliente', 'Risco_Churn', 
                                                   'Valor_Mensal', 'Qtd_Conexoes',
                                                   'Cidade do Cliente', 'Tipo']].copy()
clientes_alto_risco_export = clientes_alto_risco_export.sort_values('Risco_Churn', ascending=False)
clientes_alto_risco_export.to_csv('clientes_alto_risco.csv', index=False, encoding='utf-8-sig')
print('  [OK] clientes_alto_risco.csv')

# Salvar relatorio de modelo
relatorio = {
    'data_treinamento': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'melhor_modelo': melhor_modelo_nome,
    'metricas': {
        'accuracy': float(resultados[melhor_modelo_nome]['accuracy']),
        'f1_score': float(resultados[melhor_modelo_nome]['f1']),
        'roc_auc': float(resultados[melhor_modelo_nome]['roc_auc']),
        'precision': float(precision),
        'recall': float(recall),
        'specificity': float(specificity)
    },
    'total_clientes': len(df),
    'clientes_churn': int(df['CHURN'].sum()),
    'clientes_alto_risco': len(clientes_alto_risco),
    'top_features': feature_importance.head(10)['feature'].tolist()
}

with open('relatorio_modelo.json', 'w') as f:
    json.dump(relatorio, f, indent=2)
print('  [OK] relatorio_modelo.json')

# ============================================================================
# RESUMO FINAL
# ============================================================================
print('\n' + '='*80)
print('RESUMO FINAL')
print('='*80)
print(f'Modelo selecionado: {melhor_modelo_nome}')
print(f'F1-Score: {resultados[melhor_modelo_nome]["f1"]:.4f}')
print(f'ROC-AUC: {resultados[melhor_modelo_nome]["roc_auc"]:.4f}')
print(f'\nClientes em ALTO RISCO: {len(clientes_alto_risco)}')
print(f'  - Acao recomendada: Contato prioritario para retencao')
print(f'\nClientes em RISCO MEDIO: {len(df[df["Categoria_Risco"] == "Medio"])}')
print(f'  - Acao recomendada: Oferta de beneficios/melhorias')
print(f'\nArquivos gerados:')
print(f'  - modelo_churn.pkl (modelo treinado)')
print(f'  - clientes_com_score.csv (todos os clientes com score)')
print(f'  - clientes_alto_risco.csv (lista prioritária)')
print(f'  - feature_importance.csv (importancia das features)')
print(f'  - relatorio_modelo.json (métricas completas)')

print(f'\nFim: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
print('='*80)
