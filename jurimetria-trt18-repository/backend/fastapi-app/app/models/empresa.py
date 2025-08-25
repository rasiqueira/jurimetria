from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.session import Base

class Empresa(Base):
    __tablename__ = "empresas"
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(255), nullable=False)
    cnpj = Column(String(18), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False)
    telefone = Column(String(20))
    endereco = Column(Text)
    cidade = Column(String(100))
    estado = Column(String(2))
    cep = Column(String(10))
    
    # Informações empresariais
    setor = Column(String(100))
    porte = Column(String(50))  # pequeno, medio, grande
    numero_funcionarios = Column(Integer)
    
    # Plano e pagamento
    plano_id = Column(Integer, ForeignKey("planos.id"), nullable=False)
    status_pagamento = Column(String(50), default="ativo")  # ativo, suspenso, cancelado, trial
    data_vencimento = Column(DateTime(timezone=True))
    stripe_customer_id = Column(String(255))
    stripe_subscription_id = Column(String(255))
    
    # Configurações
    is_active = Column(Boolean, default=True)
    trial_ends_at = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relacionamentos
    usuarios = relationship("User", back_populates="empresa")
    plano = relationship("Plano", back_populates="empresas")
    processos = relationship("Processo", back_populates="empresa")
    
    def __repr__(self):
        return f"<Empresa {self.nome}>"

class Plano(Base):
    __tablename__ = "planos"
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(Text)
    preco_mensal = Column(Float, nullable=False)
    preco_anual = Column(Float)
    
    # Limites do plano
    max_usuarios = Column(Integer, default=1)
    max_processos_mes = Column(Integer, default=100)
    max_processos_total = Column(Integer, default=1000)
    
    # Recursos inclusos
    recursos = Column(JSON)  # Lista de recursos
    api_access = Column(Boolean, default=False)
    priority_support = Column(Boolean, default=False)
    custom_reports = Column(Boolean, default=False)
    
    # Stripe
    stripe_price_id_monthly = Column(String(255))
    stripe_price_id_yearly = Column(String(255))
    
    # Status
    is_active = Column(Boolean, default=True)
    is_popular = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relacionamentos
    empresas = relationship("Empresa", back_populates="plano")
    
    def __repr__(self):
        return f"<Plano {self.nome}>"

class Processo(Base):
    __tablename__ = "processos"
    
    id = Column(Integer, primary_key=True, index=True)
    empresa_id = Column(Integer, ForeignKey("empresas.id"), nullable=False)
    
    # Dados do processo
    numero_processo = Column(String(50), index=True)
    tipo_acao = Column(String(100), nullable=False)
    valor_causa = Column(Float)
    vara = Column(String(100))
    magistrado = Column(String(255))
    
    # Dados das partes
    nome_reclamante = Column(String(255))
    cargo_reclamante = Column(String(100))
    tempo_servico_meses = Column(Integer)
    salario = Column(Float)
    
    # Dados para predição
    porte_empresa = Column(String(50))
    setor_empresa = Column(String(100))
    qualidade_documentacao = Column(String(50))  # alta, media, baixa
    historico_reclamacoes = Column(String(50))  # alto, medio, baixo
    complexidade_caso = Column(String(50))  # alta, media, baixa
    
    # Resultados da predição
    probabilidade_procedencia = Column(Float)
    probabilidade_parcial = Column(Float)
    probabilidade_improcedencia = Column(Float)
    valor_estimado_min = Column(Float)
    valor_estimado_max = Column(Float)
    valor_estimado_medio = Column(Float)
    margem_erro = Column(Float)
    confianca = Column(Float)
    
    # Fatores de influência (JSON com pesos)
    fatores_influencia = Column(JSON)
    
    # Status e observações
    status = Column(String(50), default="analisado")  # analisado, em_andamento, finalizado
    observacoes = Column(Text)
    resultado_real = Column(String(50))  # Para feedback do modelo
    valor_real = Column(Float)  # Para feedback do modelo
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relacionamentos
    empresa = relationship("Empresa", back_populates="processos")
    
    def __repr__(self):
        return f"<Processo {self.numero_processo}>"

