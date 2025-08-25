from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.session import get_db
from app.core.security import get_current_active_user, get_current_admin_user
from app.models.user import User
from app.models.empresa import Empresa, Plano
from app.schemas.empresa import (
    EmpresaCreate, 
    EmpresaUpdate, 
    Empresa as EmpresaSchema,
    Plano as PlanoSchema,
    PlanoCreate,
    PlanoUpdate
)

router = APIRouter(prefix="/empresas", tags=["Empresas"])

@router.post("/", response_model=EmpresaSchema, status_code=status.HTTP_201_CREATED)
async def create_empresa(
    empresa_data: EmpresaCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Criar nova empresa.
    
    **Requer permissões de administrador.**
    
    - **nome**: Nome da empresa
    - **cnpj**: CNPJ da empresa (14 dígitos)
    - **email**: Email da empresa
    - **plano_id**: ID do plano contratado
    - Outros campos opcionais para endereço e informações
    """
    # Verificar se CNPJ já existe
    existing_empresa = db.query(Empresa).filter(Empresa.cnpj == empresa_data.cnpj).first()
    if existing_empresa:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CNPJ já cadastrado"
        )
    
    # Verificar se email já existe
    existing_email = db.query(Empresa).filter(Empresa.email == empresa_data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email já cadastrado"
        )
    
    # Verificar se plano existe
    plano = db.query(Plano).filter(Plano.id == empresa_data.plano_id).first()
    if not plano:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Plano não encontrado"
        )
    
    # Criar empresa
    db_empresa = Empresa(**empresa_data.dict())
    db.add(db_empresa)
    db.commit()
    db.refresh(db_empresa)
    
    return db_empresa

@router.get("/", response_model=List[EmpresaSchema])
async def list_empresas(
    skip: int = Query(0, ge=0, description="Número de registros para pular"),
    limit: int = Query(100, ge=1, le=1000, description="Número máximo de registros"),
    search: Optional[str] = Query(None, description="Buscar por nome ou CNPJ"),
    status_pagamento: Optional[str] = Query(None, description="Filtrar por status de pagamento"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Listar empresas com paginação e filtros.
    
    **Requer permissões de administrador.**
    
    - **skip**: Número de registros para pular (paginação)
    - **limit**: Número máximo de registros (máx: 1000)
    - **search**: Buscar por nome ou CNPJ
    - **status_pagamento**: Filtrar por status (ativo, suspenso, cancelado, trial)
    """
    query = db.query(Empresa)
    
    # Aplicar filtros
    if search:
        query = query.filter(
            (Empresa.nome.ilike(f"%{search}%")) |
            (Empresa.cnpj.ilike(f"%{search}%"))
        )
    
    if status_pagamento:
        query = query.filter(Empresa.status_pagamento == status_pagamento)
    
    # Aplicar paginação
    empresas = query.offset(skip).limit(limit).all()
    
    return empresas

@router.get("/{empresa_id}", response_model=EmpresaSchema)
async def get_empresa(
    empresa_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Obter empresa por ID.
    
    - **empresa_id**: ID da empresa
    
    Usuários podem ver apenas sua própria empresa.
    Administradores podem ver qualquer empresa.
    """
    empresa = db.query(Empresa).filter(Empresa.id == empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )
    
    # Verificar permissões
    if not current_user.is_admin and current_user.empresa_id != empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para acessar esta empresa"
        )
    
    return empresa

@router.put("/{empresa_id}", response_model=EmpresaSchema)
async def update_empresa(
    empresa_id: int,
    empresa_data: EmpresaUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Atualizar empresa.
    
    - **empresa_id**: ID da empresa
    
    Usuários podem atualizar apenas sua própria empresa.
    Administradores podem atualizar qualquer empresa.
    """
    empresa = db.query(Empresa).filter(Empresa.id == empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )
    
    # Verificar permissões
    if not current_user.is_admin and current_user.empresa_id != empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para atualizar esta empresa"
        )
    
    # Atualizar campos fornecidos
    update_data = empresa_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(empresa, field, value)
    
    db.commit()
    db.refresh(empresa)
    
    return empresa

@router.delete("/{empresa_id}")
async def delete_empresa(
    empresa_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Excluir empresa.
    
    **Requer permissões de administrador.**
    
    - **empresa_id**: ID da empresa
    
    ⚠️ **Atenção**: Esta ação é irreversível e excluirá todos os dados relacionados.
    """
    empresa = db.query(Empresa).filter(Empresa.id == empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )
    
    db.delete(empresa)
    db.commit()
    
    return {"message": "Empresa excluída com sucesso"}

@router.get("/{empresa_id}/stats")
async def get_empresa_stats(
    empresa_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Obter estatísticas da empresa.
    
    - **empresa_id**: ID da empresa
    
    Retorna estatísticas como número de usuários, processos analisados, etc.
    """
    empresa = db.query(Empresa).filter(Empresa.id == empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )
    
    # Verificar permissões
    if not current_user.is_admin and current_user.empresa_id != empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para acessar esta empresa"
        )
    
    # Calcular estatísticas
    from app.models.empresa import Processo
    
    total_usuarios = db.query(User).filter(User.empresa_id == empresa_id).count()
    total_processos = db.query(Processo).filter(Processo.empresa_id == empresa_id).count()
    
    # Processos por status
    processos_analisados = db.query(Processo).filter(
        Processo.empresa_id == empresa_id,
        Processo.status == "analisado"
    ).count()
    
    processos_em_andamento = db.query(Processo).filter(
        Processo.empresa_id == empresa_id,
        Processo.status == "em_andamento"
    ).count()
    
    # Valor total estimado
    from sqlalchemy import func as sql_func
    valor_total_estimado = db.query(sql_func.sum(Processo.valor_estimado_medio)).filter(
        Processo.empresa_id == empresa_id
    ).scalar() or 0
    
    return {
        "empresa_id": empresa_id,
        "total_usuarios": total_usuarios,
        "total_processos": total_processos,
        "processos_analisados": processos_analisados,
        "processos_em_andamento": processos_em_andamento,
        "valor_total_estimado": valor_total_estimado,
        "plano": empresa.plano.nome if empresa.plano else None,
        "status_pagamento": empresa.status_pagamento
    }

# Rotas para Planos
@router.get("/planos/", response_model=List[PlanoSchema], tags=["Planos"])
async def list_planos(
    active_only: bool = Query(True, description="Mostrar apenas planos ativos"),
    db: Session = Depends(get_db)
):
    """
    Listar planos disponíveis.
    
    - **active_only**: Mostrar apenas planos ativos (padrão: true)
    
    Esta rota é pública para permitir visualização dos planos antes do cadastro.
    """
    query = db.query(Plano)
    
    if active_only:
        query = query.filter(Plano.is_active == True)
    
    planos = query.order_by(Plano.preco_mensal).all()
    
    return planos

@router.post("/planos/", response_model=PlanoSchema, status_code=status.HTTP_201_CREATED, tags=["Planos"])
async def create_plano(
    plano_data: PlanoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Criar novo plano.
    
    **Requer permissões de administrador.**
    
    - **nome**: Nome do plano
    - **preco_mensal**: Preço mensal em reais
    - **max_usuarios**: Número máximo de usuários
    - **max_processos_mes**: Número máximo de processos por mês
    - Outros campos para recursos e configurações
    """
    db_plano = Plano(**plano_data.dict())
    db.add(db_plano)
    db.commit()
    db.refresh(db_plano)
    
    return db_plano

@router.put("/planos/{plano_id}", response_model=PlanoSchema, tags=["Planos"])
async def update_plano(
    plano_id: int,
    plano_data: PlanoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Atualizar plano.
    
    **Requer permissões de administrador.**
    
    - **plano_id**: ID do plano
    """
    plano = db.query(Plano).filter(Plano.id == plano_id).first()
    if not plano:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plano não encontrado"
        )
    
    # Atualizar campos fornecidos
    update_data = plano_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(plano, field, value)
    
    db.commit()
    db.refresh(plano)
    
    return plano

