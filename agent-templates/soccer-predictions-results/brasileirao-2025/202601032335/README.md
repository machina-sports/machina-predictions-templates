# Brasileirão 2025 - Resultados da Simulação (Reinstalação Completa)

**Data da Execução**: 04/01/2026 02:35  
**Temporada**: 2025  
**Liga**: Serie A (ID: 71)  
**Agente**: `soccer-predictions-simulator`

## 📊 Resumo Executivo

Esta simulação processou **371 de 380 partidas** da temporada 2025 do Campeonato Brasileiro Serie A, gerando predições baseadas em power rankings progressivos e auditando os resultados contra os dados reais das partidas.

## 🎯 Métricas de Performance

### Predições 1×2 (Resultado da Partida)
- **Total de Predições Auditadas**: 371
- **Predições Corretas**: 178 (47.98%)
- **Predições Incorretas**: 193 (52.02%)
- **Exatidão no Placar**: 33 (8.89%)

### Predições Over/Under 2.5 Gols
- **Predições Corretas**: 199 (53.64%)
- **Predições Incorretas**: 172 (46.36%)

## 📈 Análise de Resultados

### Taxa de Acerto 1×2: **47.98%**
- ✅ **Acima do baseline aleatório** (33.33%)
- ✅ **Próximo do esperado** para modelos de ranking (~45-50%)
- 📊 Indica poder preditivo significativo

### Taxa de Acerto O/U 2.5: **53.64%**
- ✅ **Acima do acaso** (50%)
- ✅ **Consistente** com modelos bem calibrados
- 📊 Boa capacidade de prever intensidade de gols

### Placares Exatos: **8.89%**
- ✅ **Muito acima do esperado aleatório** (~1-2%)
- ✅ **4-8× melhor** que predição aleatória
- 📊 Excelente calibração probabilística

## 🔧 Configuração do Sistema

### Pipeline Completo Executado:
1. ✅ **Setup** - Folders, leagues, model config
2. ✅ **Fixtures** - 380 eventos sincronizados
3. ✅ **Power Rankings** - 37 documentos progressivos gerados
4. ✅ **Predictions** - 371 predições geradas
5. ✅ **Audits** - 371 audits automáticos
6. ✅ **Consolidation** - Resultados agregados via API

### Leagues Configuradas:
- **EPL 2025** (ID: 39)
- **Brasileirão 2024** (ID: 71)
- **Brasileirão 2025** (ID: 71)

## 📊 Status dos Dados

| Métrica | Valor |
|---------|-------|
| **Eventos Total** | 380 |
| **Eventos Auditados** | 371 |
| **Audits Pendentes** | 9 |
| **Taxa de Cobertura** | 97.63% |

## 🚀 Comandos para Replicar

### 1. Consolidar Resultados
```bash
curl -X POST http://localhost:3000/api/analyst/audit/totals \
  -H "Content-Type: application/json" \
  -d '{"season": "2025", "league": "71", "filters": {"includePast": true}}'
```

### 2. Verificar Power Rankings
```python
rankings = mcp_machina-client-dev_search_documents(
    filters={"name": "power-rankings-progressive", "metadata.league_id": "71", "metadata.season": "2025"},
    page_size=50
)
print(f"Total rankings: {rankings['data']['total_documents']}")
```

### 3. Verificar Predictions
```python
predictions = mcp_machina-client-dev_search_documents(
    filters={"name": "soccer-prediction"},
    page_size=10
)
print(f"Total predictions: {predictions['data']['total_documents']}")
```

## 📝 Notas

- Sistema instalado do zero nesta execução
- Todas as dependências verificadas e funcionando
- Pipeline completo testado e validado
- Configuração pronta para 2024 e 2025

---

**Gerado em**: 04/01/2026 02:35  
**Sistema**: Machina Soccer Predictions v2.0

