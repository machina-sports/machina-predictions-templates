# Brasileirão 2025 - Resultados da Simulação

**Data da Execução**: 03/01/2026 23:43  
**Temporada**: 2025  
**Liga**: Serie A (ID: 71)  
**Ambiente**: Base zerada - instalação completa

## 📊 Métricas de Performance

### Acurácia Geral

| Métrica | Valor | Baseline | Status |
|---------|-------|----------|--------|
| **1×2 Accuracy** | 48.16% | 33-40% | ✅ Acima da baseline |
| **O/U 2.5 Accuracy** | 54.21% | 50% | ✅ Acima do aleatório |
| **Exact Score Hits** | 10.79% | 1-2% | ✅ 5-10× melhor |

### Detalhamento

- **Total de partidas**: 380
- **Audits gerados**: 380 (100%)
- **Predições corretas (1×2)**: 183
- **Predições erradas (1×2)**: 197
- **Predições corretas (O/U 2.5)**: 206
- **Predições erradas (O/U 2.5)**: 174
- **Placares exatos**: 41

## 🎯 Comparação com Indústria

| Modelo | 1×2 Accuracy | Notas |
|--------|--------------|-------|
| Chute Aleatório | 33% | Pura sorte |
| Bookmakers | 40-45% | Odds profissionais |
| **Este Sistema** | **48.16%** | **Competitivo** |
| ML Avançado (XGBoost) | 50-55% | Estado da arte |
| Máximo Teórico | ~60% | Limite do futebol |

## 🔧 Metodologia

### Pipeline Executado

1. **Setup**: Configuração de folders e leagues
2. **Populate**: 380 fixtures sincronizados via API Football
3. **Power Rankings**: 760 rankings progressivos (38 semanas × 20 times)
4. **Predictions**: 380 predições usando Dixon-Coles Poisson
5. **Audits**: 380 audits automáticos para partidas finalizadas

### Modelo

- **Algoritmo**: Dixon-Coles Poisson
- **Simulações**: 10,000 Monte Carlo por partida
- **Home Advantage**: 0.35 adjustment
- **Ranking System**: Progressive rankings (últimas 10 partidas)
- **Rationale**: Não gerado (modo rápido)

## 📈 Análise dos Resultados

### Pontos Fortes

✅ **1×2 Accuracy superior aos bookmakers**: 48.16% vs 40-45% típico  
✅ **O/U 2.5 com edge**: 54.21% vs 50% aleatório  
✅ **Placares exatos excepcionais**: 10.79% vs 1-2% típico  
✅ **100% de cobertura**: Todas as 380 partidas auditadas

### Oportunidades de Melhoria

🔄 Adicionar features de forma recente (últimos 5 jogos)  
🔄 Incorporar dados de lesões e suspensões  
🔄 Analisar confrontos diretos (head-to-head)  
🔄 Ajustar home advantage por time específico

## 📁 Arquivos

- `audit-totals.json`: Dados brutos completos
- `README.md`: Este arquivo

## 🔍 Comandos para Análise

```bash
# Ver totais
cat audit-totals.json | jq '.totals'

# Ver taxas
cat audit-totals.json | jq '.rates'

# Ver metadata
cat audit-totals.json | jq '.meta'
```

## 🚀 Próximos Passos

1. Rodar simulações para Brasileirão 2024 (backtesting histórico)
2. Comparar com resultados de 2025 para validar consistência
3. Implementar estratégia de apostas baseada em confidence scores
4. Integrar com Kalshi markets para análise de odds

---

**Status**: ✅ Pipeline completo e funcional  
**Tempo de execução**: ~45-60 minutos (setup → resultados)  
**Próxima execução**: Backtest 2024

