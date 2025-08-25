#!/usr/bin/env python3
"""
MVP Jurimetria TRT 18 - Modelo Preditivo de Julgamentos Trabalhistas
Desenvolvido para prever resultados de julgamentos e liberação de valores provisionados
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import classification_report, accuracy_score, mean_absolute_error, r2_score
import joblib
import json
from datetime import datetime, timedelta
import random

class JurimetriaPredictor:
    def __init__(self):
        self.resultado_classifier = None
        self.valor_regressor = None
        self.tempo_regressor = None
        self.label_encoders = {}
        self.scaler = StandardScaler()
        
    def gerar_dataset_simulado(self, n_samples=5000):
        """
        Gera dataset simulado baseado em padrões reais do TRT 18
        """
        print("Gerando dataset simulado baseado em dados do TRT 18...")
        
        # Tipos de ações trabalhistas mais comuns
        tipos_acao = [
            'Rescisão Indireta', 'Horas Extras', 'Adicional Noturno', 
            'Adicional de Insalubridade', 'Adicional de Periculosidade',
            'FGTS', 'Verbas Rescisórias', 'Equiparação Salarial',
            'Assédio Moral', 'Acidente de Trabalho', 'Dano Moral',
            'Diferenças Salariais', 'Estabilidade', 'Reintegração'
        ]
        
        # Setores econômicos em Goiás
        setores = [
            'Agronegócio', 'Construção Civil', 'Comércio', 'Serviços',
            'Indústria', 'Saúde', 'Educação', 'Transporte', 'Alimentício',
            'Têxtil', 'Metalúrgico', 'Químico'
        ]
        
        # Varas do TRT 18
        varas = [f'Vara {i}ª' for i in range(1, 25)] + ['Vara Especializada']
        
        # Magistrados (simulados)
        magistrados = [f'Juiz {i}' for i in range(1, 31)]
        
        data = []
        
        for i in range(n_samples):
            # Características do processo
            tipo_acao = random.choice(tipos_acao)
            setor = random.choice(setores)
            vara = random.choice(varas)
            magistrado = random.choice(magistrados)
            
            # Características da empresa
            porte_empresa = random.choices(
                ['Micro', 'Pequena', 'Média', 'Grande'],
                weights=[30, 35, 25, 10]
            )[0]
            
            # Características do trabalhador
            tempo_servico = random.randint(1, 240)  # meses
            salario_base = random.uniform(1200, 15000)
            
            # Valor da causa
            if tipo_acao in ['Horas Extras', 'Adicional Noturno']:
                valor_causa = salario_base * random.uniform(2, 8)
            elif tipo_acao in ['Rescisão Indireta', 'Verbas Rescisórias']:
                valor_causa = salario_base * random.uniform(3, 12)
            elif tipo_acao in ['Dano Moral', 'Assédio Moral']:
                valor_causa = random.uniform(5000, 50000)
            else:
                valor_causa = salario_base * random.uniform(1, 6)
            
            # Complexidade do caso
            complexidade = random.choices(
                ['Baixa', 'Média', 'Alta'],
                weights=[40, 45, 15]
            )[0]
            
            # Presença de advogado
            tem_advogado = random.choices([True, False], weights=[85, 15])[0]
            
            # Histórico da empresa
            historico_empresa = random.choices(
                ['Bom', 'Regular', 'Ruim'],
                weights=[60, 30, 10]
            )[0]
            
            # Predição do resultado baseada em padrões reais
            prob_procedente = 0.5
            
            # Ajustes baseados em características
            if tipo_acao in ['Horas Extras', 'Adicional Noturno', 'FGTS']:
                prob_procedente += 0.2
            if porte_empresa == 'Grande':
                prob_procedente += 0.1
            if tem_advogado:
                prob_procedente += 0.15
            if historico_empresa == 'Ruim':
                prob_procedente += 0.2
            elif historico_empresa == 'Bom':
                prob_procedente -= 0.1
            if complexidade == 'Alta':
                prob_procedente -= 0.1
            
            # Resultado do julgamento
            resultado = random.choices(
                ['Procedente', 'Improcedente', 'Parcialmente Procedente'],
                weights=[prob_procedente * 100, (1 - prob_procedente) * 60, (1 - prob_procedente) * 40]
            )[0]
            
            # Valor concedido
            if resultado == 'Procedente':
                valor_concedido = valor_causa * random.uniform(0.8, 1.0)
            elif resultado == 'Parcialmente Procedente':
                valor_concedido = valor_causa * random.uniform(0.3, 0.7)
            else:
                valor_concedido = 0
            
            # Tempo de tramitação (dias)
            tempo_base = 180
            if complexidade == 'Alta':
                tempo_base += 120
            elif complexidade == 'Baixa':
                tempo_base -= 60
            if porte_empresa == 'Grande':
                tempo_base += 30
            
            tempo_tramitacao = max(30, tempo_base + random.randint(-90, 150))
            
            # Probabilidade de liberação de valores provisionados
            if valor_concedido > 0:
                prob_liberacao = 0.7
                if valor_concedido > 50000:
                    prob_liberacao -= 0.2
                if porte_empresa == 'Grande':
                    prob_liberacao += 0.1
                
                liberacao_provisoria = random.random() < prob_liberacao
            else:
                liberacao_provisoria = False
            
            data.append({
                'tipo_acao': tipo_acao,
                'setor_empresa': setor,
                'porte_empresa': porte_empresa,
                'vara': vara,
                'magistrado': magistrado,
                'tempo_servico_meses': tempo_servico,
                'salario_base': salario_base,
                'valor_causa': valor_causa,
                'complexidade': complexidade,
                'tem_advogado': tem_advogado,
                'historico_empresa': historico_empresa,
                'resultado': resultado,
                'valor_concedido': valor_concedido,
                'tempo_tramitacao_dias': tempo_tramitacao,
                'liberacao_provisoria': liberacao_provisoria
            })
        
        df = pd.DataFrame(data)
        print(f"Dataset gerado com {len(df)} registros")
        return df
    
    def preparar_features(self, df):
        """
        Prepara features para o modelo de machine learning
        """
        print("Preparando features para o modelo...")
        
        # Criar cópias para não modificar o original
        df_features = df.copy()
        
        # Encoding de variáveis categóricas
        categorical_columns = ['tipo_acao', 'setor_empresa', 'porte_empresa', 
                             'vara', 'magistrado', 'complexidade', 'historico_empresa']
        
        for col in categorical_columns:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
                df_features[col + '_encoded'] = self.label_encoders[col].fit_transform(df_features[col])
            else:
                df_features[col + '_encoded'] = self.label_encoders[col].transform(df_features[col])
        
        # Features numéricas
        numeric_features = [
            'tempo_servico_meses', 'salario_base', 'valor_causa',
            'tipo_acao_encoded', 'setor_empresa_encoded', 'porte_empresa_encoded',
            'vara_encoded', 'magistrado_encoded', 'complexidade_encoded', 
            'historico_empresa_encoded'
        ]
        
        # Adicionar feature booleana
        df_features['tem_advogado_int'] = df_features['tem_advogado'].astype(int)
        numeric_features.append('tem_advogado_int')
        
        # Features derivadas
        df_features['valor_causa_log'] = np.log1p(df_features['valor_causa'])
        df_features['salario_valor_ratio'] = df_features['valor_causa'] / df_features['salario_base']
        numeric_features.extend(['valor_causa_log', 'salario_valor_ratio'])
        
        return df_features[numeric_features], df_features
    
    def treinar_modelos(self, df):
        """
        Treina os modelos preditivos
        """
        print("Treinando modelos de machine learning...")
        
        # Preparar features
        X, df_features = self.preparar_features(df)
        
        # Normalizar features
        X_scaled = self.scaler.fit_transform(X)
        
        # 1. Modelo para predição de resultado
        print("Treinando modelo de predição de resultado...")
        y_resultado = df['resultado']
        
        if 'resultado' not in self.label_encoders:
            self.label_encoders['resultado'] = LabelEncoder()
        y_resultado_encoded = self.label_encoders['resultado'].fit_transform(y_resultado)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y_resultado_encoded, test_size=0.2, random_state=42
        )
        
        self.resultado_classifier = RandomForestClassifier(
            n_estimators=100, random_state=42, max_depth=10
        )
        self.resultado_classifier.fit(X_train, y_train)
        
        # Avaliar modelo de resultado
        y_pred = self.resultado_classifier.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"Acurácia do modelo de resultado: {accuracy:.3f}")
        
        # 2. Modelo para predição de valor concedido
        print("Treinando modelo de predição de valor...")
        df_com_valor = df[df['valor_concedido'] > 0]
        if len(df_com_valor) > 100:
            X_valor, _ = self.preparar_features(df_com_valor)
            X_valor_scaled = self.scaler.transform(X_valor)
            y_valor = df_com_valor['valor_concedido']
            
            X_train_val, X_test_val, y_train_val, y_test_val = train_test_split(
                X_valor_scaled, y_valor, test_size=0.2, random_state=42
            )
            
            self.valor_regressor = GradientBoostingRegressor(
                n_estimators=100, random_state=42, max_depth=6
            )
            self.valor_regressor.fit(X_train_val, y_train_val)
            
            # Avaliar modelo de valor
            y_pred_val = self.valor_regressor.predict(X_test_val)
            mae = mean_absolute_error(y_test_val, y_pred_val)
            r2 = r2_score(y_test_val, y_pred_val)
            print(f"MAE do modelo de valor: R$ {mae:.2f}")
            print(f"R² do modelo de valor: {r2:.3f}")
        
        # 3. Modelo para predição de tempo
        print("Treinando modelo de predição de tempo...")
        y_tempo = df['tempo_tramitacao_dias']
        
        X_train_tempo, X_test_tempo, y_train_tempo, y_test_tempo = train_test_split(
            X_scaled, y_tempo, test_size=0.2, random_state=42
        )
        
        self.tempo_regressor = GradientBoostingRegressor(
            n_estimators=100, random_state=42, max_depth=6
        )
        self.tempo_regressor.fit(X_train_tempo, y_train_tempo)
        
        # Avaliar modelo de tempo
        y_pred_tempo = self.tempo_regressor.predict(X_test_tempo)
        mae_tempo = mean_absolute_error(y_test_tempo, y_pred_tempo)
        r2_tempo = r2_score(y_test_tempo, y_pred_tempo)
        print(f"MAE do modelo de tempo: {mae_tempo:.1f} dias")
        print(f"R² do modelo de tempo: {r2_tempo:.3f}")
        
        print("Modelos treinados com sucesso!")
        
    def predizer(self, caso):
        """
        Faz predição para um novo caso
        """
        # Converter caso para DataFrame
        df_caso = pd.DataFrame([caso])
        
        # Preparar features
        X_caso, _ = self.preparar_features(df_caso)
        X_caso_scaled = self.scaler.transform(X_caso)
        
        # Predições
        resultado_pred = self.resultado_classifier.predict(X_caso_scaled)[0]
        resultado_proba = self.resultado_classifier.predict_proba(X_caso_scaled)[0]
        resultado_nome = self.label_encoders['resultado'].inverse_transform([resultado_pred])[0]
        
        tempo_pred = self.tempo_regressor.predict(X_caso_scaled)[0]
        
        valor_pred = 0
        if self.valor_regressor and resultado_nome != 'Improcedente':
            valor_pred = max(0, self.valor_regressor.predict(X_caso_scaled)[0])
        
        # Probabilidade de liberação provisória
        prob_liberacao = 0.7 if valor_pred > 0 else 0
        if valor_pred > 50000:
            prob_liberacao -= 0.2
        if caso.get('porte_empresa') == 'Grande':
            prob_liberacao += 0.1
        
        return {
            'resultado_previsto': resultado_nome,
            'probabilidades': {
                classe: prob for classe, prob in 
                zip(self.label_encoders['resultado'].classes_, resultado_proba)
            },
            'valor_estimado': valor_pred,
            'tempo_estimado_dias': int(tempo_pred),
            'probabilidade_liberacao_provisoria': min(1.0, max(0.0, prob_liberacao))
        }
    
    def salvar_modelo(self, caminho='modelo_jurimetria_trt18.pkl'):
        """
        Salva o modelo treinado
        """
        modelo_data = {
            'resultado_classifier': self.resultado_classifier,
            'valor_regressor': self.valor_regressor,
            'tempo_regressor': self.tempo_regressor,
            'label_encoders': self.label_encoders,
            'scaler': self.scaler
        }
        joblib.dump(modelo_data, caminho)
        print(f"Modelo salvo em: {caminho}")
    
    def carregar_modelo(self, caminho='modelo_jurimetria_trt18.pkl'):
        """
        Carrega modelo salvo
        """
        modelo_data = joblib.load(caminho)
        self.resultado_classifier = modelo_data['resultado_classifier']
        self.valor_regressor = modelo_data['valor_regressor']
        self.tempo_regressor = modelo_data['tempo_regressor']
        self.label_encoders = modelo_data['label_encoders']
        self.scaler = modelo_data['scaler']
        print(f"Modelo carregado de: {caminho}")

def main():
    """
    Função principal para treinar e testar o modelo
    """
    print("=== MVP Jurimetria TRT 18 - Modelo Preditivo ===")
    
    # Criar instância do preditor
    predictor = JurimetriaPredictor()
    
    # Gerar dataset simulado
    df = predictor.gerar_dataset_simulado(5000)
    
    # Salvar dataset
    df.to_csv('/home/ubuntu/dataset_trt18.csv', index=False)
    print("Dataset salvo em: /home/ubuntu/dataset_trt18.csv")
    
    # Treinar modelos
    predictor.treinar_modelos(df)
    
    # Salvar modelo
    predictor.salvar_modelo('/home/ubuntu/modelo_jurimetria_trt18.pkl')
    
    # Teste com caso exemplo
    print("\n=== Teste com Caso Exemplo ===")
    caso_teste = {
        'tipo_acao': 'Horas Extras',
        'setor_empresa': 'Comércio',
        'porte_empresa': 'Média',
        'vara': 'Vara 1ª',
        'magistrado': 'Juiz 1',
        'tempo_servico_meses': 24,
        'salario_base': 3000,
        'valor_causa': 15000,
        'complexidade': 'Média',
        'tem_advogado': True,
        'historico_empresa': 'Regular'
    }
    
    predicao = predictor.predizer(caso_teste)
    
    print(f"Resultado previsto: {predicao['resultado_previsto']}")
    print(f"Valor estimado: R$ {predicao['valor_estimado']:,.2f}")
    print(f"Tempo estimado: {predicao['tempo_estimado_dias']} dias")
    print(f"Prob. liberação provisória: {predicao['probabilidade_liberacao_provisoria']:.1%}")
    
    print("\nProbabilidades por resultado:")
    for resultado, prob in predicao['probabilidades'].items():
        print(f"  {resultado}: {prob:.1%}")
    
    # Estatísticas do dataset
    print("\n=== Estatísticas do Dataset ===")
    print(f"Total de processos: {len(df):,}")
    print(f"Procedentes: {len(df[df['resultado'] == 'Procedente']):,} ({len(df[df['resultado'] == 'Procedente'])/len(df):.1%})")
    print(f"Improcedentes: {len(df[df['resultado'] == 'Improcedente']):,} ({len(df[df['resultado'] == 'Improcedente'])/len(df):.1%})")
    print(f"Parcialmente Procedentes: {len(df[df['resultado'] == 'Parcialmente Procedente']):,} ({len(df[df['resultado'] == 'Parcialmente Procedente'])/len(df):.1%})")
    print(f"Valor médio concedido: R$ {df[df['valor_concedido'] > 0]['valor_concedido'].mean():,.2f}")
    print(f"Tempo médio de tramitação: {df['tempo_tramitacao_dias'].mean():.0f} dias")
    print(f"Taxa de liberação provisória: {df['liberacao_provisoria'].mean():.1%}")

if __name__ == "__main__":
    main()

