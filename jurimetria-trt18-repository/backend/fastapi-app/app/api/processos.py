from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.session import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.empresa import Processo, Empresa
from app.schemas.empresa import (
    ProcessoCreate, 
    ProcessoUpdate, 
    Processo as ProcessoSchema,
    ProcessoPrediction
)
from app.services.ml_service import ml_service

router = APIRouter(prefix="/processos", tags=["Processos"])

@router.post("/", response_model=ProcessoSchema, status_code=status.HTTP_201_CREATED)
async def create_processo(
    processo_data: ProcessoCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Criar novo processo e executar análise preditiva.
    
    - **tipo_acao**: Tipo da ação trabalhista
    - **valor_causa**: Valor da causa (opcional)
    - **tempo_servico_meses**: Tempo de serviço em meses
    - **qualidade_documentacao**: Qualidade da documentação (alta/media/baixa)
    - **historico_reclamacoes**: Histórico de reclamações (alto/medio/baixo)
    - **complexidade_caso**: Complexidade do caso (alta/media/baixa)
    - Outros campos opcionais
    
    A análise preditiva é executada automaticamente após a criação.
    """
    if not current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário deve estar associado a uma empresa"
        )
    
    # Verificar limites do plano
    empresa = db.query(Empresa).filter(Empresa.id == current_user.empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )
    
    # Contar processos do mês atual
    from datetime import datetime, timedelta
    inicio_mes = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    processos_mes = db.query(Processo).filter(
        Processo.empresa_id == current_user.empresa_id,
        Processo.created_at >= inicio_mes
    ).count()
    
    if processos_mes >= empresa.plano.max_processos_mes:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Limite de {empresa.plano.max_processos_mes} processos por mês atingido"
        )
    
    # Criar processo
    db_processo = Processo(
        **processo_data.dict(),
        empresa_id=current_user.empresa_id,
        porte_empresa=empresa.porte,
        setor_empresa=empresa.setor
    )
    
    db.add(db_processo)
    db.commit()
    db.refresh(db_processo)
    
    # Executar predição em background
    background_tasks.add_task(execute_prediction, db_processo.id, db)
    
    return db_processo

async def execute_prediction(processo_id: int, db: Session):
    """Executa predição para um processo em background."""
    try:
        processo = db.query(Processo).filter(Processo.id == processo_id).first()
        if not processo:
            return
        
        empresa = db.query(Empresa).filter(Empresa.id == processo.empresa_id).first()
        if not empresa:
            return
        
        # Preparar dados para predição
        processo_data = ProcessoCreate(
            tipo_acao=processo.tipo_acao,
            valor_causa=processo.valor_causa,
            tempo_servico_meses=processo.tempo_servico_meses,
            qualidade_documentacao=processo.qualidade_documentacao,
            historico_reclamacoes=processo.historico_reclamacoes,
            complexidade_caso=processo.complexidade_caso,
            salario=processo.salario
        )
        
        empresa_data = {
            'porte': empresa.porte,
            'setor': empresa.setor
        }
        
        # Executar predição
        prediction = ml_service.predict(processo_data, empresa_data)
        
        # Atualizar processo com resultados
        processo.probabilidade_procedencia = prediction.probabilidade_procedencia
        processo.probabilidade_parcial = prediction.probabilidade_parcial
        processo.probabilidade_improcedencia = prediction.probabilidade_improcedencia
        processo.valor_estimado_min = prediction.valor_estimado_min
        processo.valor_estimado_max = prediction.valor_estimado_max
        processo.valor_estimado_medio = prediction.valor_estimado_medio
        processo.margem_erro = prediction.margem_erro
        processo.confianca = prediction.confianca
        processo.fatores_influencia = prediction.fatores_influencia
        
        db.commit()
        
    except Exception as e:
        print(f"Erro na predição: {e}")
        # Em caso de erro, manter processo sem predição

@router.get("/", response_model=List[ProcessoSchema])
async def list_processos(
    skip: int = Query(0, ge=0, description="Número de registros para pular"),
    limit: int = Query(100, ge=1, le=1000, description="Número máximo de registros"),
    tipo_acao: Optional[str] = Query(None, description="Filtrar por tipo de ação"),
    status: Optional[str] = Query(None, description="Filtrar por status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Listar processos da empresa do usuário.
    
    - **skip**: Número de registros para pular (paginação)
    - **limit**: Número máximo de registros (máx: 1000)
    - **tipo_acao**: Filtrar por tipo de ação
    - **status**: Filtrar por status (analisado, em_andamento, finalizado)
    
    Usuários veem apenas processos de sua empresa.
    """
    if not current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário deve estar associado a uma empresa"
        )
    
    query = db.query(Processo).filter(Processo.empresa_id == current_user.empresa_id)
    
    # Aplicar filtros
    if tipo_acao:
        query = query.filter(Processo.tipo_acao == tipo_acao)
    
    if status:
        query = query.filter(Processo.status == status)
    
    # Ordenar por data de criação (mais recentes primeiro)
    query = query.order_by(Processo.created_at.desc())
    
    # Aplicar paginação
    processos = query.offset(skip).limit(limit).all()
    
    return processos

@router.get("/{processo_id}", response_model=ProcessoSchema)
async def get_processo(
    processo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Obter processo por ID.
    
    - **processo_id**: ID do processo
    
    Usuários podem ver apenas processos de sua empresa.
    """
    processo = db.query(Processo).filter(Processo.id == processo_id).first()
    if not processo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processo não encontrado"
        )
    
    # Verificar permissões
    if not current_user.is_admin and current_user.empresa_id != processo.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para acessar este processo"
        )
    
    return processo

@router.put("/{processo_id}", response_model=ProcessoSchema)
async def update_processo(
    processo_id: int,
    processo_data: ProcessoUpdate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Atualizar processo.
    
    - **processo_id**: ID do processo
    
    Se dados relevantes para predição forem alterados, uma nova análise será executada.
    """
    processo = db.query(Processo).filter(Processo.id == processo_id).first()
    if not processo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processo não encontrado"
        )
    
    # Verificar permissões
    if not current_user.is_admin and current_user.empresa_id != processo.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para atualizar este processo"
        )
    
    # Verificar se campos relevantes para predição foram alterados
    prediction_fields = [
        'tipo_acao', 'valor_causa', 'tempo_servico_meses', 
        'qualidade_documentacao', 'historico_reclamacoes', 
        'complexidade_caso', 'salario'
    ]
    
    update_data = processo_data.dict(exclude_unset=True)
    needs_reprediction = any(field in update_data for field in prediction_fields)
    
    # Atualizar campos fornecidos
    for field, value in update_data.items():
        setattr(processo, field, value)
    
    db.commit()
    db.refresh(processo)
    
    # Re-executar predição se necessário
    if needs_reprediction:
        background_tasks.add_task(execute_prediction, processo.id, db)
    
    return processo

@router.delete("/{processo_id}")
async def delete_processo(
    processo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Excluir processo.
    
    - **processo_id**: ID do processo
    
    Usuários podem excluir apenas processos de sua empresa.
    """
    processo = db.query(Processo).filter(Processo.id == processo_id).first()
    if not processo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processo não encontrado"
        )
    
    # Verificar permissões
    if not current_user.is_admin and current_user.empresa_id != processo.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para excluir este processo"
        )
    
    db.delete(processo)
    db.commit()
    
    return {"message": "Processo excluído com sucesso"}

@router.post("/{processo_id}/predict", response_model=ProcessoPrediction)
async def predict_processo(
    processo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Executar nova predição para um processo existente.
    
    - **processo_id**: ID do processo
    
    Força uma nova análise preditiva com os dados atuais do processo.
    """
    processo = db.query(Processo).filter(Processo.id == processo_id).first()
    if not processo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processo não encontrado"
        )
    
    # Verificar permissões
    if not current_user.is_admin and current_user.empresa_id != processo.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sem permissão para analisar este processo"
        )
    
    empresa = db.query(Empresa).filter(Empresa.id == processo.empresa_id).first()
    if not empresa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa não encontrada"
        )
    
    # Preparar dados para predição
    processo_data = ProcessoCreate(
        tipo_acao=processo.tipo_acao,
        valor_causa=processo.valor_causa,
        tempo_servico_meses=processo.tempo_servico_meses,
        qualidade_documentacao=processo.qualidade_documentacao,
        historico_reclamacoes=processo.historico_reclamacoes,
        complexidade_caso=processo.complexidade_caso,
        salario=processo.salario
    )
    
    empresa_data = {
        'porte': empresa.porte,
        'setor': empresa.setor
    }
    
    # Executar predição
    prediction = ml_service.predict(processo_data, empresa_data)
    
    # Atualizar processo com resultados
    processo.probabilidade_procedencia = prediction.probabilidade_procedencia
    processo.probabilidade_parcial = prediction.probabilidade_parcial
    processo.probabilidade_improcedencia = prediction.probabilidade_improcedencia
    processo.valor_estimado_min = prediction.valor_estimado_min
    processo.valor_estimado_max = prediction.valor_estimado_max
    processo.valor_estimado_medio = prediction.valor_estimado_medio
    processo.margem_erro = prediction.margem_erro
    processo.confianca = prediction.confianca
    processo.fatores_influencia = prediction.fatores_influencia
    
    db.commit()
    
    return prediction

@router.get("/stats/dashboard")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Obter estatísticas para dashboard da empresa.
    
    Retorna métricas agregadas dos processos da empresa do usuário.
    """
    if not current_user.empresa_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário deve estar associado a uma empresa"
        )
    
    from sqlalchemy import func as sql_func
    from datetime import datetime, timedelta
    
    # Estatísticas gerais
    total_processos = db.query(Processo).filter(
        Processo.empresa_id == current_user.empresa_id
    ).count()
    
    # Processos por status
    stats_status = db.query(
        Processo.status,
        sql_func.count(Processo.id).label('count')
    ).filter(
        Processo.empresa_id == current_user.empresa_id
    ).group_by(Processo.status).all()
    
    # Processos por tipo de ação
    stats_tipo = db.query(
        Processo.tipo_acao,
        sql_func.count(Processo.id).label('count')
    ).filter(
        Processo.empresa_id == current_user.empresa_id
    ).group_by(Processo.tipo_acao).all()
    
    # Valor total estimado
    valor_total = db.query(sql_func.sum(Processo.valor_estimado_medio)).filter(
        Processo.empresa_id == current_user.empresa_id
    ).scalar() or 0
    
    # Probabilidade média de procedência
    prob_media = db.query(sql_func.avg(Processo.probabilidade_procedencia)).filter(
        Processo.empresa_id == current_user.empresa_id,
        Processo.probabilidade_procedencia.isnot(None)
    ).scalar() or 0
    
    # Processos dos últimos 30 dias
    data_limite = datetime.now() - timedelta(days=30)
    processos_recentes = db.query(Processo).filter(
        Processo.empresa_id == current_user.empresa_id,
        Processo.created_at >= data_limite
    ).count()
    
    return {
        "total_processos": total_processos,
        "processos_recentes": processos_recentes,
        "valor_total_estimado": valor_total,
        "probabilidade_media_procedencia": prob_media,
        "stats_por_status": {item.status: item.count for item in stats_status},
        "stats_por_tipo": {item.tipo_acao: item.count for item in stats_tipo}
    }

