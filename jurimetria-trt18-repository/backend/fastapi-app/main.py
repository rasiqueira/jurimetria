from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
import os
from app.core.config import settings
from app.database.session import create_tables
from app.api import auth, empresas, processos

# Criar tabelas do banco de dados
create_tables()

# Criar aplicação FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    docs_url=None,  # Desabilitar docs padrão para customizar
    redoc_url=None,
    openapi_url="/api/openapi.json"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers da API
app.include_router(auth.router, prefix="/api")
app.include_router(empresas.router, prefix="/api")
app.include_router(processos.router, prefix="/api")

# Rota customizada para documentação Swagger
@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url="/api/openapi.json",
        title=f"{settings.APP_NAME} - Documentação da API",
        swagger_js_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.9.0/swagger-ui-bundle.js",
        swagger_css_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.9.0/swagger-ui.css",
        swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png"
    )

# Customizar OpenAPI schema
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="""
## 🏛️ API de Jurimetria para TRT 18

### Solução completa de análise preditiva para processos trabalhistas

Esta API oferece funcionalidades avançadas de **inteligência artificial** e **jurimetria** para:

- 🔮 **Predição de resultados** de processos trabalhistas
- 📊 **Análise estatística** baseada em dados históricos do TRT 18
- 💰 **Estimativa de valores** e provisionamento inteligente
- 🏢 **Gestão empresarial** com planos e usuários
- 🔐 **Autenticação segura** com JWT
- 📈 **Dashboard e relatórios** em tempo real

### 🚀 Tecnologias Utilizadas

- **FastAPI** - Framework moderno e de alta performance
- **SQLAlchemy** - ORM robusto para banco de dados
- **Scikit-learn** - Machine Learning para predições
- **JWT** - Autenticação segura
- **Pydantic** - Validação de dados

### 📋 Como Usar

1. **Registre-se** ou faça **login** para obter token de acesso
2. **Crie ou associe-se** a uma empresa
3. **Cadastre processos** para análise
4. **Obtenha predições** automáticas com IA
5. **Visualize relatórios** e estatísticas

### 🔒 Autenticação

Todas as rotas protegidas requerem token JWT no header:
```
Authorization: Bearer <seu_token_aqui>
```

### 📞 Suporte

Para dúvidas ou suporte técnico, entre em contato através dos canais oficiais.

---
*Desenvolvido com ❤️ para revolucionar a gestão jurídica trabalhista*
        """,
        routes=app.routes,
    )
    
    # Adicionar informações de segurança
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Token JWT obtido através do endpoint de login"
        }
    }
    
    # Aplicar segurança globalmente
    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            if method != "get" or "auth" in path:
                openapi_schema["paths"][path][method]["security"] = [{"BearerAuth": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# Rotas da API
@app.get("/api/health")
async def health_check():
    """
    Verificação de saúde da API.
    
    Retorna status da aplicação e informações básicas.
    """
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "API de Jurimetria TRT 18 funcionando perfeitamente!"
    }

@app.get("/api/info")
async def api_info():
    """
    Informações da API.
    
    Retorna informações detalhadas sobre a API e suas funcionalidades.
    """
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": settings.APP_DESCRIPTION,
        "features": [
            "Predição de resultados de processos trabalhistas",
            "Análise estatística baseada em dados do TRT 18",
            "Gestão de empresas e usuários",
            "Sistema de planos e assinaturas",
            "Dashboard com métricas em tempo real",
            "API RESTful completa com documentação Swagger",
            "Autenticação JWT segura",
            "Validação de dados com Pydantic"
        ],
        "endpoints": {
            "auth": "/api/auth/* - Autenticação e gestão de usuários",
            "empresas": "/api/empresas/* - Gestão de empresas e planos",
            "processos": "/api/processos/* - Análise de processos e predições"
        },
        "documentation": "/docs",
        "openapi_schema": "/api/openapi.json"
    }

# Servir arquivos estáticos (frontend)
frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
    
    @app.get("/")
    async def serve_frontend():
        """Servir frontend da aplicação."""
        index_path = os.path.join(frontend_dir, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        else:
            return {"message": "Frontend não encontrado. Acesse /docs para a documentação da API."}
    
    @app.get("/{path:path}")
    async def serve_frontend_routes(path: str):
        """Servir rotas do frontend (SPA)."""
        file_path = os.path.join(frontend_dir, path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        else:
            # Para SPAs, retornar index.html para rotas não encontradas
            index_path = os.path.join(frontend_dir, "index.html")
            if os.path.exists(index_path):
                return FileResponse(index_path)
            else:
                return {"message": f"Arquivo não encontrado: {path}"}
else:
    @app.get("/")
    async def root():
        """Rota raiz quando frontend não está disponível."""
        return {
            "message": "🏛️ API de Jurimetria TRT 18",
            "version": settings.APP_VERSION,
            "documentation": "/docs",
            "health": "/api/health",
            "info": "/api/info"
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )

