# Dados Coletados - Painel CNJ Estatísticas

## Fonte: https://justica-em-numeros.cnj.jus.br/painel-estatisticas/

### Dados até 30/06/2025:

**Processos Pendentes:**
- Total: 79.090.366 processos
- Suspensos e arquivados prov.: 16.847.631
- Pendentes líquidos: 62.242.735

**Movimentação em 2025:**
- Entradas: 19.180.730 novos processos
- Julgados: 21.398.000 processos
- Saídas: 21.141.314 baixados

**Conclusos em 30/06/2025:**
- Total: 12.014.408 processos
- Para julgamento: 2.746.932
- Outros: 9.267.476
- Há mais de 120 dias: 3.311.214

### Observações:
- Dados disponíveis por Ramo de Justiça, Tribunal, Grau, Órgão Julgador
- Filtros disponíveis: Tipo de processo, Ano, Formato, Originário, Natureza, UF, Município, Classificação da Unidade, Competência Exclusiva
- Visualizações por 1º Grau, Juizado Especial, 2º Grau
- Interface permite análise detalhada por diferentes dimensões

### Potencial para Jurimetria:
- Dados históricos de julgamentos
- Padrões de tempo de tramitação
- Taxa de sucesso por tipo de processo
- Análise de tendências temporais
- Comparação entre diferentes varas e regiões



## API Pública DataJud - TRT 18

### Endpoint TRT 18:
- URL: https://api-publica.datajud.cnj.jus.br/api_publica_trt18/search
- Permite acesso a metadados de processos judiciais do TRT 18
- Dados incluem capas processuais e movimentações
- Respeita critérios da Portaria nº 160 de 09/09/2020
- Protege processos sigilosos e dados das partes

### Potencial para o MVP:
- Acesso a dados históricos de julgamentos do TRT 18
- Informações sobre movimentações processuais
- Metadados que podem alimentar modelo preditivo
- Base para análise de padrões de decisões
- Dados estruturados para machine learning

### Próximos passos:
1. Testar acesso à API
2. Analisar estrutura dos dados retornados
3. Identificar campos relevantes para predição
4. Coletar amostra de dados para treinamento
5. Desenvolver features para o modelo

