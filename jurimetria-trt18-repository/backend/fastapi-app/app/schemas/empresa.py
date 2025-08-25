from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class PorteEmpresa(str, Enum):
    PEQUENO = "pequeno"
    MEDIO = "medio"
    GRANDE = "grande"

class StatusPagamento(str, Enum):
    ATIVO = "ativo"
    SUSPENSO = "suspenso"
    CANCELADO = "cancelado"
    TRIAL = "trial"

class EmpresaBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=255)
    cnpj: str = Field(..., min_length=14, max_length=18)
    email: EmailStr
    telefone: Optional[str] = Field(None, max_length=20)
    endereco: Optional[str] = None
    cidade: Optional[str] = Field(None, max_length=100)
    estado: Optional[str] = Field(None, min_length=2, max_length=2)
    cep: Optional[str] = Field(None, max_length=10)
    setor: Optional[str] = Field(None, max_length=100)
    porte: Optional[PorteEmpresa] = None
    numero_funcionarios: Optional[int] = Field(None, ge=1)

    @validator('cnpj')
    def validate_cnpj(cls, v):
        # Remove caracteres especiais
        cnpj = ''.join(filter(str.isdigit, v))
        if len(cnpj) != 14:
            raise ValueError('CNPJ deve ter 14 dígitos')
        return cnpj

class EmpresaCreate(EmpresaBase):
    plano_id: int = Field(..., ge=1)

class EmpresaUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=255)
    email: Optional[EmailStr] = None
    telefone: Optional[str] = Field(None, max_length=20)
    endereco: Optional[str] = None
    cidade: Optional[str] = Field(None, max_length=100)
    estado: Optional[str] = Field(None, min_length=2, max_length=2)
    cep: Optional[str] = Field(None, max_length=10)
    setor: Optional[str] = Field(None, max_length=100)
    porte: Optional[PorteEmpresa] = None
    numero_funcionarios: Optional[int] = Field(None, ge=1)

class EmpresaInDB(EmpresaBase):
    id: int
    plano_id: int
    status_pagamento: StatusPagamento
    data_vencimento: Optional[datetime]
    stripe_customer_id: Optional[str]
    stripe_subscription_id: Optional[str]
    is_active: bool
    trial_ends_at: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class Empresa(EmpresaInDB):
    pass

# Plano Schemas
class PlanoBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    descricao: Optional[str] = None
    preco_mensal: float = Field(..., ge=0)
    preco_anual: Optional[float] = Field(None, ge=0)
    max_usuarios: int = Field(default=1, ge=1)
    max_processos_mes: int = Field(default=100, ge=1)
    max_processos_total: int = Field(default=1000, ge=1)
    recursos: Optional[List[str]] = []
    api_access: bool = False
    priority_support: bool = False
    custom_reports: bool = False

class PlanoCreate(PlanoBase):
    stripe_price_id_monthly: Optional[str] = None
    stripe_price_id_yearly: Optional[str] = None

class PlanoUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=100)
    descricao: Optional[str] = None
    preco_mensal: Optional[float] = Field(None, ge=0)
    preco_anual: Optional[float] = Field(None, ge=0)
    max_usuarios: Optional[int] = Field(None, ge=1)
    max_processos_mes: Optional[int] = Field(None, ge=1)
    max_processos_total: Optional[int] = Field(None, ge=1)
    recursos: Optional[List[str]] = None
    api_access: Optional[bool] = None
    priority_support: Optional[bool] = None
    custom_reports: Optional[bool] = None
    is_active: Optional[bool] = None
    is_popular: Optional[bool] = None

class PlanoInDB(PlanoBase):
    id: int
    stripe_price_id_monthly: Optional[str]
    stripe_price_id_yearly: Optional[str]
    is_active: bool
    is_popular: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class Plano(PlanoInDB):
    pass

# Processo Schemas
class TipoAcao(str, Enum):
    HORAS_EXTRAS = "horas_extras"
    VERBAS_RESCISÓRIAS = "verbas_rescisórias"
    FGTS = "fgts"
    DANO_MORAL = "dano_moral"
    ADICIONAL_INSALUBRIDADE = "adicional_insalubridade"
    ADICIONAL_PERICULOSIDADE = "adicional_periculosidade"
    EQUIPARACAO_SALARIAL = "equiparacao_salarial"
    RECONHECIMENTO_VINCULO = "reconhecimento_vinculo"
    OUTROS = "outros"

class QualidadeDocumentacao(str, Enum):
    ALTA = "alta"
    MEDIA = "media"
    BAIXA = "baixa"

class HistoricoReclamacoes(str, Enum):
    ALTO = "alto"
    MEDIO = "medio"
    BAIXO = "baixo"

class ComplexidadeCaso(str, Enum):
    ALTA = "alta"
    MEDIA = "media"
    BAIXA = "baixa"

class ProcessoBase(BaseModel):
    numero_processo: Optional[str] = Field(None, max_length=50)
    tipo_acao: TipoAcao
    valor_causa: Optional[float] = Field(None, ge=0)
    vara: Optional[str] = Field(None, max_length=100)
    magistrado: Optional[str] = Field(None, max_length=255)
    nome_reclamante: Optional[str] = Field(None, max_length=255)
    cargo_reclamante: Optional[str] = Field(None, max_length=100)
    tempo_servico_meses: Optional[int] = Field(None, ge=0)
    salario: Optional[float] = Field(None, ge=0)
    qualidade_documentacao: QualidadeDocumentacao = QualidadeDocumentacao.MEDIA
    historico_reclamacoes: HistoricoReclamacoes = HistoricoReclamacoes.MEDIO
    complexidade_caso: ComplexidadeCaso = ComplexidadeCaso.MEDIA
    observacoes: Optional[str] = None

class ProcessoCreate(ProcessoBase):
    pass

class ProcessoUpdate(BaseModel):
    numero_processo: Optional[str] = Field(None, max_length=50)
    tipo_acao: Optional[TipoAcao] = None
    valor_causa: Optional[float] = Field(None, ge=0)
    vara: Optional[str] = Field(None, max_length=100)
    magistrado: Optional[str] = Field(None, max_length=255)
    nome_reclamante: Optional[str] = Field(None, max_length=255)
    cargo_reclamante: Optional[str] = Field(None, max_length=100)
    tempo_servico_meses: Optional[int] = Field(None, ge=0)
    salario: Optional[float] = Field(None, ge=0)
    qualidade_documentacao: Optional[QualidadeDocumentacao] = None
    historico_reclamacoes: Optional[HistoricoReclamacoes] = None
    complexidade_caso: Optional[ComplexidadeCaso] = None
    observacoes: Optional[str] = None
    status: Optional[str] = None
    resultado_real: Optional[str] = None
    valor_real: Optional[float] = Field(None, ge=0)

class ProcessoInDB(ProcessoBase):
    id: int
    empresa_id: int
    porte_empresa: Optional[str]
    setor_empresa: Optional[str]
    probabilidade_procedencia: Optional[float]
    probabilidade_parcial: Optional[float]
    probabilidade_improcedencia: Optional[float]
    valor_estimado_min: Optional[float]
    valor_estimado_max: Optional[float]
    valor_estimado_medio: Optional[float]
    margem_erro: Optional[float]
    confianca: Optional[float]
    fatores_influencia: Optional[Dict[str, Any]]
    status: str
    resultado_real: Optional[str]
    valor_real: Optional[float]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class Processo(ProcessoInDB):
    pass

class ProcessoPrediction(BaseModel):
    probabilidade_procedencia: float = Field(..., ge=0, le=1)
    probabilidade_parcial: float = Field(..., ge=0, le=1)
    probabilidade_improcedencia: float = Field(..., ge=0, le=1)
    valor_estimado_min: float = Field(..., ge=0)
    valor_estimado_max: float = Field(..., ge=0)
    valor_estimado_medio: float = Field(..., ge=0)
    margem_erro: float = Field(..., ge=0, le=1)
    confianca: float = Field(..., ge=0, le=1)
    fatores_influencia: Dict[str, float]
    recomendacoes: List[str]

