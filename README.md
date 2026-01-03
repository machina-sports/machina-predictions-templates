# Machina Predictions Templates

Collection of AI-powered soccer prediction templates for the Machina platform.

## Overview

This repository contains **agent templates** for soccer analytics and predictions:
- ⚽ **Soccer Power Ranking** - Team ranking system based on match performance
- 🎯 **Soccer Predictions Analyst** - Match prediction and forecasting
- 📊 **Soccer Kalshi Analyst** - Kalshi market analysis and betting

**Important:** These templates depend on the **API Football** system, which is installed from a separate repository. The API Football agents (`api-football-populate`, `api-football-event-consumer-live`, etc.) must be available in your Machina environment.

### Verify API Football Installation

```python
# Check if API Football populate agent is available
try:
    agent = mcp_machina-client-dev_get_agent_by_name(name="api-football-populate")
    print(f"✅ API Football is installed - Agent ID: {agent['data']['data']['_id']}")
except:
    print("❌ API Football not found - Install from the API Football repository first")
```

---

## Templates

### Soccer Power Ranking

AI-powered team power ranking system using fixture data and statistical performance analysis.

**See:** `agent-templates/soccer-power-ranking/README.md`

**Installation:**

```python
mcp_machina-client-dev_get_local_template(
    template="agent-templates/soccer-power-ranking",
    project_path="/app/machina-predictions-templates/agent-templates/soccer-power-ranking"
)
```

**Quick Start:**

```python
# 1. Setup (creates folders and league config)
setup_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-setup")
mcp_machina-client-dev_execute_agent(
    agent_id=setup_agent['data']['data']['_id'],
    context={"environment": "dev"},
    messages=[{"role": "user", "content": "Setup system"}]
)

# 2. Populate fixtures (syncs data from API Football)
populate_agent = mcp_machina-client-dev_get_agent_by_name(name="api-football-populate")
mcp_machina-client-dev_execute_agent(
    agent_id=populate_agent['data']['data']['_id'],
    context={},
    messages=[{"role": "user", "content": "Populate fixtures"}]
)

# 3. Calculate rankings
ranking_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-progressive")
mcp_machina-client-dev_execute_agent(
    agent_id=ranking_agent['data']['data']['_id'],
    context={"league_id": "71", "date": "2025-04-15", "last_matches": 10},
    messages=[{"role": "user", "content": "Calculate rankings"}]
)
```

---

### Soccer Predictions Analyst

Minimalist soccer prediction agent using power ranking data for backtesting and real-time forecasting.

**See:** `agent-templates/soccer-predictions-analyst/README.md`

**Requirements:**
- `soccer-power-ranking` template installed and configured

**Installation:**

```python
mcp_machina-client-dev_get_local_template(
    template="agent-templates/soccer-predictions-analyst",
    project_path="/app/machina-predictions-templates/agent-templates/soccer-predictions-analyst"
)
```

**Quick Start:**

```python
# 1. Generate prediction for single match
analyst_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-analyst")
mcp_machina-client-dev_execute_agent(
    agent_id=analyst_agent['data']['data']['_id'],
    context={
        "eventCode": "urn:apifootball:sport_event:1234567",
        "generate_rationale": True
    },
    messages=[{"role": "user", "content": "Generate prediction"}]
)

# 2. Simulate entire league (380 matches in one call)
simulator_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-simulator")
mcp_machina-client-dev_execute_agent(
    agent_id=simulator_agent['data']['data']['_id'],
    context={
        "season_name": "Brazil Serie A 2025",
        "generate_rationale": False
    },
    messages=[{"role": "user", "content": "Simulate league"}]
)
```

---

## Prerequisites

### API Football (External Dependency)

The templates in this repository depend on the **API Football** system, which is installed separately from another repository.

**What is API Football?**
- Core data synchronization layer for soccer data
- Fetches fixture data from API-Football API
- Stores data in unified `sport:Event` schema (IPTC)
- Provides agents and workflows for data population

**Key Agent: `api-football-populate`**

This agent syncs fixtures for all configured leagues. It is **not part of this repository** but is available in your Machina environment.

**Usage:**

```python
# Get the populate agent (from external API Football installation)
agent = mcp_machina-client-dev_get_agent_by_name(name="api-football-populate")
agent_id = agent['data']['data']['_id']

# Execute to sync all configured leagues
mcp_machina-client-dev_execute_agent(
    agent_id=agent_id,
    context={},
    messages=[{"role": "user", "content": "Populate fixtures"}]
)
```

**How It Works:**
1. Reads `api-football-leagues-config` document (created by setup agent)
2. For each enabled league, calls `api-football-sync-fixtures` workflow
3. Fetches fixtures from API Football API
4. Maps to IPTC sport:Event schema
5. Stores documents in MongoDB

**Configuration:**

The agent reads from `api-football-leagues-config` document. Example:

```json
{
  "name": "api-football-leagues-config",
  "value": {
    "leagues": [
      {
        "enabled": true,
        "league_id": "71",
        "league_name": "Brasileirão",
        "season": "2025"
      },
      {
        "enabled": true,
        "league_id": "39",
        "league_name": "EPL",
        "season": "2025"
      }
    ]
  }
}
```

This configuration is created by the `soccer-power-ranking-setup` agent (see below).

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│         API Football (External - Installed Separately)      │
├─────────────────────────────────────────────────────────────┤
│  api-football-populate (Agent)                              │
│     ├── api-football-load-leagues-config                    │
│     └── api-football-sync-fixtures (foreach league)         │
│            ├── API Football GET /fixtures                   │
│            ├── IPTC Event Mapping                           │
│            └── Save sport:Event documents                   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Document DB (MongoDB)                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                    │
│  │sport:Evt │ │sport:Evt │ │sport:Evt │ ...                │
│  │IPTC schem│ │IPTC schem│ │IPTC schem│                    │
│  └──────────┘ └──────────┘ └──────────┘                    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Soccer Power Ranking (Analytics Layer)         │
├─────────────────────────────────────────────────────────────┤
│  soccer-power-ranking-progressive (Agent)                   │
│     ├── get-league-teams                                    │
│     ├── calculate-team-metrics (foreach team)               │
│     └── aggregate-rankings                                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Soccer Predictions Analyst (ML Layer)          │
├─────────────────────────────────────────────────────────────┤
│  soccer-predictions-analyst (Agent)                         │
│     ├── load-event                                          │
│     ├── extract-event-data                                  │
│     ├── search-power-rankings                               │
│     ├── calculate-forecast-params                           │
│     ├── generate-rationale (LLM)                            │
│     ├── monte-carlo-simulation (50k iterations)             │
│     └── store-prediction                                    │
└─────────────────────────────────────────────────────────────┘
```

## Installation Order

**Prerequisites:**
- ✅ **API Football** must be installed in your Machina environment (external repository)

**This Repository:**
1. **Soccer Power Ranking** (includes setup agent that configures API Football)
2. **Soccer Predictions Analyst** (requires power ranking)

## Environment Variables

```bash
# Required
API_FOOTBALL_KEY=your_api_football_key

# For predictions with LLM rationale
GOOGLE_GENERATIVE_AI_API_KEY=your_google_ai_key
VERTEX_AI_PROJECT_ID=your_vertex_project_id
```

## Repository Structure

```
machina-predictions/               # Main application (this environment)
├── (API Football installed here from external repo)
└── machina-predictions-templates/ # This repository
    └── agent-templates/
        ├── soccer-power-ranking/
        ├── soccer-predictions-analyst/
        └── soccer-kalshi-analyst/
```

**How it works:**
1. **API Football** repository → Installed in Machina environment → Provides `api-football-populate` agent
2. **This repository** → Installed in Machina environment → Provides soccer analytics templates
3. Templates in this repo **consume data** from API Football agents

---

## Common Workflows

### Initial Setup (Fresh Environment)

```python
# 0. Verify API Football is installed (prerequisite)
try:
    populate_agent = mcp_machina-client-dev_get_agent_by_name(name="api-football-populate")
    print(f"✅ API Football is available: {populate_agent['data']['data']['_id']}")
except:
    print("❌ Install API Football repository first!")
    # Stop here if API Football is not available

# 1. Install templates (if not already installed)
mcp_machina-client-dev_get_local_template(
    template="agent-templates/soccer-power-ranking",
    project_path="/app/machina-predictions-templates/agent-templates/soccer-power-ranking"
)

mcp_machina-client-dev_get_local_template(
    template="agent-templates/soccer-predictions-analyst",
    project_path="/app/machina-predictions-templates/agent-templates/soccer-predictions-analyst"
)

# 2. Setup system (creates folders and league config)
setup_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-setup")
mcp_machina-client-dev_execute_agent(
    agent_id=setup_agent['data']['data']['_id'],
    context={"environment": "dev"},
    messages=[{"role": "user", "content": "Setup system"}]
)

# 3. Populate fixtures using API Football agent (external)
# This agent reads the config created in step 2 and syncs fixtures
populate_agent = mcp_machina-client-dev_get_agent_by_name(name="api-football-populate")
mcp_machina-client-dev_execute_agent(
    agent_id=populate_agent['data']['data']['_id'],
    context={},
    messages=[{"role": "user", "content": "Populate fixtures for all configured leagues"}]
)
# This will sync fixtures for Brasileirão 2025 and EPL 2025 (configured in step 2)

# 4. Calculate power rankings
ranking_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-simulator")
mcp_machina-client-dev_execute_agent(
    agent_id=ranking_agent['data']['data']['_id'],
    context={"league_id": "71", "season": "2025", "last_matches": 10},
    messages=[{"role": "user", "content": "Simulate season"}]
)

# 5. Generate predictions
simulator_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-simulator")
mcp_machina-client-dev_execute_agent(
    agent_id=simulator_agent['data']['data']['_id'],
    context={"season_name": "Brazil Serie A 2025", "generate_rationale": False},
    messages=[{"role": "user", "content": "Simulate league"}]
)
```

### Backtesting Historical Season

```python
# 1. Ensure fixtures exist for historical season
# 2. Calculate historical rankings
ranking_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-simulator")
mcp_machina-client-dev_execute_agent(
    agent_id=ranking_agent['data']['data']['_id'],
    context={"league_id": "71", "season": "2024", "last_matches": 10},
    messages=[{"role": "user", "content": "Simulate season"}]
)

# 3. Generate predictions (automatically creates audits for finished matches)
simulator_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-simulator")
mcp_machina-client-dev_execute_agent(
    agent_id=simulator_agent['data']['data']['_id'],
    context={"season_name": "Brazil Serie A 2024", "generate_rationale": False},
    messages=[{"role": "user", "content": "Backtest 2024 season"}]
)

# 4. Query audit results
audits = mcp_machina-client-dev_search_documents(
    filters={"name": "soccer-prediction-audit", "metadata.season": "2024"},
    page_size=150
)
```

## Document Types

| Document Type | Created By | Repository | Description |
|--------------|------------|------------|-------------|
| `sport:Event` | api-football-populate | External | IPTC schema fixture data |
| `football-league` | api-football-sync-leagues | External | League metadata |
| `api-football-leagues-config` | soccer-power-ranking-setup | This repo | API Football configuration |
| `power-rankings-progressive` | soccer-power-ranking-progressive | This repo | Team power rankings |
| `team-progressive-metrics` | soccer-power-ranking-progressive | This repo | Individual team metrics |
| `soccer-prediction` | soccer-predictions-analyst | This repo | Match predictions |
| `soccer-prediction-audit` | soccer-predictions-audit | This repo | Prediction accuracy audits |

## Supported Leagues

Any league supported by API Football. Common examples:

| League | ID |
|--------|-----|
| Brasileirão (Brazil) | 71 |
| Premier League (England) | 39 |
| La Liga (Spain) | 140 |
| Serie A (Italy) | 135 |
| Bundesliga (Germany) | 78 |
| Ligue 1 (France) | 61 |

## Important Notes

### ❌ Do NOT use npm scripts for data population

```bash
# ❌ WRONG - This is not how you populate data in Machina
npm run populate 2024 brasileirao
```

### ✅ Use Machina agents instead

```python
# ✅ CORRECT - Use the api-football-populate agent
agent = mcp_machina-client-dev_get_agent_by_name(name="api-football-populate")
mcp_machina-client-dev_execute_agent(
    agent_id=agent['data']['data']['_id'],
    context={},
    messages=[{"role": "user", "content": "Populate fixtures"}]
)
```

**Why?**
- Machina uses an **agent-based architecture**, not npm scripts
- `api-football-populate` is an **agent** that orchestrates workflows
- The agent reads configuration from MongoDB documents
- It automatically syncs all configured leagues in parallel
- Provides proper error handling, logging, and status tracking

### How Configuration Works

1. **Setup agent creates config:**
   ```python
   soccer-power-ranking-setup → creates api-football-leagues-config document
   ```

2. **Config document specifies leagues:**
   ```json
   {
     "leagues": [
       {"enabled": true, "league_id": "71", "season": "2025"}
     ]
   }
   ```

3. **Populate agent reads config and syncs:**
   ```python
   api-football-populate → reads config → syncs all enabled leagues
   ```

---

## Monitoring Progress

### Check Agent Execution Status

```python
# View recent agent executions
mcp_machina-client-dev_search_agent_executions(
    filters={"agent_id": "YOUR_AGENT_ID"},
    page=1,
    page_size=5
)
```

### Verify Data Population

```python
# Check fixtures count
fixtures = mcp_machina-client-dev_search_documents(
    filters={
        "name": "sport:Event",
        "value.sport:competition.@id": "urn:apifootball:league:71",
        "value.sport:competition.sport:season.sport:year": "2025"
    },
    page=1,
    page_size=1
)
print(f"Total fixtures (Brasileirão 2025): {fixtures['data']['total_documents']}")
# Expected: ~380 fixtures for full season

# Check power rankings count
rankings = mcp_machina-client-dev_search_documents(
    filters={"name": "power-rankings-progressive"},
    page=1,
    page_size=1
)
print(f"Total power rankings: {rankings['data']['total_documents']}")
# Expected: 38 documents (one per week) for simulator

# Check predictions count
predictions = mcp_machina-client-dev_search_documents(
    filters={"name": "soccer-prediction"},
    page=1,
    page_size=1
)
print(f"Total predictions: {predictions['data']['total_documents']}")
# Expected: ~380 predictions for full season
```

---

## Common Issues

### Issue: "Agent not found"

**Problem:** `api-football-populate` agent doesn't exist

**Solution:** Install the API Football repository first (external dependency)

```python
# Verify installation
agent = mcp_machina-client-dev_get_agent_by_name(name="api-football-populate")
```

### Issue: "No fixtures synced"

**Problem:** Fixtures count is 0 after running populate

**Possible causes:**
1. **No leagues configured:** Run setup agent first
2. **Invalid API key:** Check `API_FOOTBALL_KEY` environment variable
3. **Wrong season:** API Football only has data for certain seasons

**Solution:**

```python
# 1. Check league configuration
config = mcp_machina-client-dev_search_documents(
    filters={"name": "api-football-leagues-config"},
    page=1,
    page_size=1
)
print(config['data']['data'][0]['value'])

# 2. Verify leagues are enabled
# Should show: {"enabled": true, "league_id": "71", "season": "2025"}

# 3. Check workflow execution logs
executions = mcp_machina-client-dev_search_workflow_executions(
    filters={"name": "api-football-sync-fixtures"},
    page=1,
    page_size=5
)
```

### Issue: "Power ranking simulator taking too long"

**Expected behavior:** The simulator processes **760 combinations** (20 teams × 38 weeks) for a full season. This can take **5-15 minutes** depending on system load.

**Monitor progress:**

```python
# Check how many team metrics have been created
metrics = mcp_machina-client-dev_search_documents(
    filters={"name": "team-progressive-metrics"},
    page=1,
    page_size=1
)
print(f"Progress: {metrics['data']['total_documents']} / 760 combinations")
```

### Issue: "Predictions without power rankings"

**Problem:** Predictions fail because no rankings exist for match date

**Solution:** Ensure power rankings are calculated BEFORE generating predictions

**Correct order:**
1. ✅ Populate fixtures (`api-football-populate`)
2. ✅ Calculate rankings (`soccer-power-ranking-simulator`)
3. ✅ Generate predictions (`soccer-predictions-simulator`)

```python
# Verify rankings exist for your date range
rankings = mcp_machina-client-dev_search_documents(
    filters={
        "name": "power-rankings-progressive",
        "metadata.league_id": "71",
        "metadata.season": "2025"
    },
    page=1,
    page_size=5,
    sorters=["metadata.date", -1]
)
print(f"Latest ranking date: {rankings['data']['data'][0]['metadata']['date']}")
```

---

## Standards

- **Files:** kebab-case for ALL (workflows, configs, Python scripts)
- **Functions:** snake_case in Python
- **YAML:** Clean syntax, minimal comments, no unnecessary quotes
- **Schema:** IPTC SportsML for all fixture data
- **Architecture:** Agent-based (not npm scripts)
