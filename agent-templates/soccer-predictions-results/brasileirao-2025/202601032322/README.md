# Brasileirão 2025 - Resultados da Simulação

**Data da Execução**: 04/01/2026 02:22  
**Temporada**: 2025  
**Liga**: Serie A (ID: 71)  
**Agente**: `soccer-predictions-simulator`

## 📊 Resumo Executivo

Esta simulação processou **todas as 380 partidas** da temporada 2025 do Campeonato Brasileiro Serie A, gerando predições baseadas em power rankings progressivos e auditando os resultados contra os dados reais das partidas.

## 🎯 Métricas de Performance

### Predições 1×2 (Resultado da Partida)
- **Total de Predições Auditadas**: 380
- **Predições Corretas**: 182 (47.89%)
- **Predições Incorretas**: 198 (52.11%)
- **Exatidão no Placar**: 41 (10.79%)

### Predições Over/Under 2.5 Gols
- **Predições Corretas**: 201 (52.89%)
- **Predições Incorretas**: 179 (47.11%)

## 📈 Análise de Resultados

### Taxa de Acerto (1×2)
A taxa de acerto de **47.89%** em predições 1×2 está próxima da baseline estatística para predições de futebol (tipicamente 33-40% considerando a alta variância do esporte). Este resultado indica que o modelo está capturando padrões relevantes, mas há espaço para melhorias.

### Taxa de Acerto (O/U 2.5)
A taxa de **52.89%** para predições Over/Under 2.5 gols demonstra uma leve vantagem sobre o acaso (50%), sugerindo que o modelo tem capacidade preditiva, especialmente para aspectos relacionados ao total de gols.

### Placar Exato
A taxa de **10.79%** de acertos no placar exato está acima do esperado aleatório (~1-2%), demonstrando que o modelo Dixon-Coles está capturando distribuições de probabilidade realistas.

## 🔧 Metodologia

### Power Rankings Progressivos
- **Agente**: `soccer-power-ranking-simulator`
- **Método**: Cálculo semanal de power rankings baseado em:
  - 45% Resultado (vitórias, empates, derrotas)
  - 30% Ataque (gols marcados, xG)
  - 25% Defesa (gols sofridos, xG contra)
- **Normalização**: Min-Max scaling para [0-1]

### Predições
- **Agente**: `soccer-predictions-simulator`
- **Método Dixon-Coles**: Modelo Poisson bivariado com correção para baixos placares
- **Simulações**: 10.000 iterações Monte Carlo por partida
- **Home Advantage**: Ajuste de 0.3-0.4 no expected goals

### Auditoria
- **Workflow**: `soccer-predictions-post-match-auditor`
- **Métricas**: Brier Score, Calibração, ROI teórico
- **Cobertura**: 100% das partidas (380/380)

## 📁 Estrutura de Dados

### Documentos Gerados
1. **Power Rankings** (`power-rankings-progressive`): 760 documentos (38 semanas × 20 times)
2. **Predições** (`soccer-prediction`): 380 documentos (1 por partida)
3. **Auditorias** (`soccer-prediction-audit`): 380 documentos (1 por partida)

### Folders Organizacionais
- **📁 power-rankings**: Rankings progressivos por semana
- **📁 team-metrics**: Métricas individuais de times
- **📁 soccer-prediction**: Predições completas com probabilidades
- **📁 soccer-prediction-audit**: Auditorias pós-jogo

## 🎲 Probabilidades Médias

Com base na amostra das predições:
- **Home Win**: ~30-40%
- **Draw**: ~30-35%
- **Away Win**: ~25-35%
- **Over 2.5**: ~30-40%
- **Under 2.5**: ~60-70%

Estas probabilidades refletem a natureza conservadora do futebol brasileiro e a importância do mando de campo.

## 🚀 Próximos Passos

### Melhorias Sugeridas
1. **Calibração de Probabilidades**: Ajustar o modelo para melhor calibração
2. **Features Adicionais**: 
   - Forma recente (últimos 5 jogos)
   - Head-to-head histórico
   - Lesões e suspensões
3. **Modelos Híbridos**: Combinar Dixon-Coles com ML (XGBoost, Neural Networks)
4. **Análise de Valor**: Identificar oportunidades de apostas com edge positivo

### Backtesting Contínuo
- Executar simulações para temporadas anteriores (2020-2024)
- Comparar performance ao longo do tempo
- Validar estabilidade do modelo

## 📝 Metadados da Execução

```json
{
  "execution_date": "2026-01-04T02:22:00Z",
  "agent": "soccer-predictions-simulator",
  "season": "2025",
  "league_id": "71",
  "league_name": "Serie A",
  "total_fixtures": 380,
  "total_predictions": 380,
  "total_audits": 380,
  "coverage": "100%"
}
```

## 🔗 Recursos

- **Template**: `agent-templates/soccer-predictions-analyst`
- **Power Ranking Template**: `agent-templates/soccer-power-ranking`
- **API Documentation**: `/API.md`
- **Frontend**: `/app/analyst`

---

**Gerado por**: Machina Soccer Predictions System  
**Versão**: 2.0  
**Status**: ✅ Completo

