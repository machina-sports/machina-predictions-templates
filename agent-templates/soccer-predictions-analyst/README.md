# Soccer Predictions Analyst

Minimalist soccer prediction agent using power ranking data for backtesting and real-time forecasting.

## Architecture

```
Event Consumer → Forecast Pipeline → Event Update
                      ↓
    ┌─────────────────┴──────────────────┐
    │  1. Load Event (MongoDB)           │
    │  2. Extract Event Data (Python)    │
    │  3. Search Power Rankings (< date) │
    │  4. Extract Team Rankings (Python) │
    │  5. LLM Forecast (xG + rationale)  │
    │  6. Monte Carlo Simulation (10k)   │
    │  7. Prepare Document (Python)      │
    │  8. Store Prediction (MongoDB)     │
    └────────────────────────────────────┘
```

**Components:**
- 3 workflows (event-consumer, forecast-from-ranking, event-update)
- 1 LLM prompt (forecast-from-ranking-analyst)
- 4 Python scripts (extract-event-data, extract-team-rankings, monte-carlo, prepare-prediction-document)
- 0 intermediate documents (single-pass pipeline)

**Standards:**
- **Files:** kebab-case for ALL (workflows, prompts, Python scripts, connectors)
- **Functions:** snake_case in Python (extract_event_data, run_monte_carlo_simulation)
- **Python:** NO auxiliary functions - all logic inline within main function
- **YAML:** Clean syntax, minimal comments, no unnecessary quotes

## Requirements

**Integrations:**
- `google-genai` connector (Gemini 3.0 Pro via Vertex AI)
- `machina-ai` platform (document storage, workflows, connectors)

**Data Dependencies:**
- `sport:Event` documents (IPTC SportsML schema)
- `power-rankings-progressive` documents (date < match_date for backtesting)

**Environment Variables:**
- `GOOGLE_GENERATIVE_AI_API_KEY` or Vertex AI credentials
- `VERTEX_AI_PROJECT_ID` (for Vertex AI endpoint)

## Installation & Execution

**Install via MCP:**
```python
# Local container path (correct path: /app/machina-predictions-templates/)
mcp_machina-client-dev_get_local_template(
    template="agent-templates/soccer-predictions-analyst",
    project_path="/app/machina-predictions-templates/agent-templates/soccer-predictions-analyst"
)

# Or via Git
mcp_machina-client-dev_import_templates_from_git(
    repositories=[{"repo_url": "your-repo", "template": "agent-templates/soccer-predictions-analyst"}]
)
```

**Setup folders (run after installation):**
```python
# Execute folder configuration workflow to create UI document structure
mcp_machina-client-dev_executor_workflow_name(
    name="soccer-predictions-analyst-folders",
    context={}
)
```

**Document folders created:**
- **Soccer Analytics** (replaces any previous Soccer Rankings folder)
  - 📅 **League Fixtures** → `sport:Event` documents
  - 🏆 **Power Rankings** → `power-rankings-progressive` documents
  - 🎯 **Match Predictions** → `soccer-prediction` documents

**Get agent:**
```python
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-analyst")
# Returns agent_id: "6957f12b1427006732d0505e" (or similar)
```

**Execute prediction:**
```python
# Single event prediction
mcp_machina-client-dev_execute_agent(
    agent_id="6957f12b1427006732d0505e",  # Use actual agent_id from get_agent_by_name
    # generate_rationale defaults to True; set False to skip the LLM rationale generation (saves cost for large batches)
    context={"eventCode": "urn:apifootball:sport_event:1234567", "generate_rationale": False},
    messages=[{"role": "user", "content": "Generate prediction"}]
)

# Batch execution example
events = ["urn:apifootball:sport_event:123", "urn:apifootball:sport_event:456"]
for event_code in events:
    mcp_machina-client-dev_execute_agent(
        agent_id="6957f12b1427006732d0505e",
        context={"eventCode": event_code, "generate_rationale": False},
        messages=[{"role": "user", "content": f"Generate prediction for {event_code}"}]
    )
```

## Technical Details

### Folder Structure (_folders.yml)

**Document organization in UI:**
```yaml
Soccer Analytics:
  - League Fixtures (sport:Event) - Match fixtures from API Football
  - Power Rankings (power-rankings-progressive) - Team power rankings
  - Match Predictions (soccer-prediction) - AI-generated predictions
```

**Configuration:**
- Single folder "Soccer Analytics" consolidates all documents used in analysis
- Sorted by date (most recent first)
- List view for all document types

**Note:** This folder replaces any "Soccer Rankings" folder from power-ranking template, consolidating all soccer analytics documents in one place.

### Workflows

**1. event-consumer.yml**
- Queries `sport:Event` documents needing predictions
- Filters: status not FT, not forecasted, power rankings exist
- Triggers `forecast-from-ranking` workflow per event

**2. forecast-from-ranking.yml** (CORE PIPELINE)
```yaml
Tasks:
  1. load-event: Search sport:Event by eventCode
  2. extract-event-data: Python connector → teams, league, date, venue
  3. search-power-rankings: Query power-rankings-progressive (date < match_date)
  4. extract-team-rankings: Python connector → filter home/away from rankings array
  5. forecast-from-ranking-analyst: LLM prompt → xG + confidence + rationale
     - outputs: forecast_output + sim_params (evaluated dict for Monte Carlo)
  6. monte-carlo-simulation: Python connector → probabilities (10k iterations)
     - inputs: sim_params (pre-evaluated numerical values)
  7. prepare-prediction-document: Python connector → final document + metadata
  8. store-prediction: Save soccer-prediction with expanded metadata
```

**Critical patterns:**
- **sim_params preparation**: LLM task outputs an intermediate dict with evaluated numerical values to avoid string-to-float errors in Monte Carlo
- **Metadata expansion**: Document save task requires inline YAML dict, not $.get() reference
- **Date filtering**: Use multiline `|` for dynamic MongoDB filters

**3. event-update.yml**
- Updates `sport:Event` with `forecasted: true` flag
- Marks events as processed

**Duplicate Prevention:**
- `store-prediction` task uses `action: update` with `filters` on `metadata.eventCode`
- If prediction exists for an event → overwrites (no duplicates)
- If prediction doesn't exist → creates new document

### Python Scripts

All scripts follow Machina's pyscript pattern:
- **Input**: `request_data.get('params', request_data)` (workflow inputs are in 'params')
- **Output**: `{"status": True/False, "data": {...}, "message": "..."}`
- SDK automatically extracts `data` key, making fields directly accessible via `$.get()`

**1. extract-event-data.py**
```python
def extract_event_data(request_data):
    params = request_data.get('params', request_data)
    event_document = params.get('event_document')
    # Transforms IPTC sport:Event → clean dict
    # Handles URN parsing: "urn:apifootball:team:130" → "130"
    return {
        "status": True,
        "data": {
            "home_team_id": "...",
            "away_team_id": "...",
            "league_id": "...",
            "match_date": "..."
        },
        "message": "Event data extracted successfully"
    }
```

**2. extract-team-rankings.py**
```python
def extract_team_rankings(request_data):
    params = request_data.get('params', request_data)
    # Extract HOME/AWAY specific rankings from power-rankings-progressive document
    rankings_home = power_rankings_doc.get('value', {}).get('rankings_home', [])
    rankings_away = power_rankings_doc.get('value', {}).get('rankings_away', [])
    rankings_total = power_rankings_doc.get('value', {}).get('rankings_total', [])
    
    # Find home team ranking (from rankings_home - performance at home)
    home_ranking = next((t for t in rankings_home if str(t.get('team_id')) == home_team_id), None)
    # Find away team ranking (from rankings_away - performance away)
    away_ranking = next((t for t in rankings_away if str(t.get('team_id')) == away_team_id), None)
    
    # If team not found, calculate average ranking inline (no auxiliary functions)
    if not home_ranking or not away_ranking:
        numerical_fields = ['attack_strength', 'defense_strength', 'power_rating', ...]
        avg_ranking = {}
        for field_path in numerical_fields:
            values = [get_nested(t, field_path) for t in rankings_total if get_nested(t, field_path)]
            if values:
                avg_ranking[field_path] = sum(values) / len(values)
        
        # Use average for missing teams
        if not home_ranking:
            home_ranking = {'team_id': home_team_id, 'is_average': True, **avg_ranking}
        if not away_ranking:
            away_ranking = {'team_id': away_team_id, 'is_average': True, **avg_ranking}
    
    return {
        "status": True,
        "data": {
            "home_ranking": home_ranking,  # From rankings_home or average
            "away_ranking": away_ranking,  # From rankings_away or average
            "used_average": bool(used_average)
        },
        "message": "Rankings extracted (with average fallback if needed)"
    }
```

**Context-aware ranking extraction:**
- **Home team** → Uses `rankings_home` (performance when playing at home)
- **Away team** → Uses `rankings_away` (performance when playing away)
- **Fallback** → Uses `rankings_total` average for missing teams
- This provides more accurate predictions by considering home/away performance differences

**Average Fallback Strategy:**
- When a team is NOT found in power rankings (e.g., newly promoted teams, data gaps)
- Calculates the AVERAGE of all numerical ranking fields inline (no auxiliary functions)
- Creates a synthetic ranking with `is_average: True` flag
- Allows predictions to proceed instead of failing
- Typical use cases: Sport Recife, Santos, Mirassol, Ceará (Serie B teams in 2025)
- **Note:** All logic is inline within `extract_team_rankings()` - no helper functions

**3. monte-carlo.py**
```python
def run_monte_carlo_simulation(request_data):
    params = request_data.get('params', request_data)
    sim_params = params.get('simulation_parameters')
    # Dixon-Coles Poisson simulation (10k iterations)
    # Requires pre-evaluated numerical dict (not $.get() strings)
    
    # Calculates exact scoreline probabilities (0-0, 1-1, 1-0, etc.)
    # Finds most_likely_score from exact_scorelines
    # Returns expected_total_goals (home_xG + away_xG)
    
    return {
        "status": True,
        "data": {
            "simulation_results": {
                "home_win_prob": 0.65,
                "draw_prob": 0.20,
                "away_win_prob": 0.15,
                "most_likely_score": "1-1",  # Calculated from exact_scorelines
                "expected_total_goals": 2.7,
                "over_2_5_prob": 0.57,
                "under_2_5_prob": 0.43,
                "exact_scorelines": {
                    "0-0": 0.09, "1-1": 0.18, "1-0": 0.15, ...
                }
            }
        },
        "message": "Monte Carlo simulation completed"
    }
```

**4. prepare-prediction-document.py**
```python
def prepare_prediction_document(request_data):
    params = request_data.get('params', request_data)
    # Assembles final prediction document + metadata
    return {
        "status": True,
        "data": {
            "document": {...},  # Complete prediction object
            "metadata": {...}   # Metadata for document save
        },
        "message": "Prediction document prepared successfully"
    }
```

### LLM Prompt

**forecast-from-ranking.yml**
- Model: `gemini-3-pro-preview` (Vertex AI, global endpoint)
- Structure: `instructions:` + `schema:` (forces structured JSON output)
- Input: matchup, match_date, league, venue, home_power_ranking, away_power_ranking
- Output: home_expected_goals, away_expected_goals, confidence, rationale, tactical_factors, flags

**Prompt pattern (Kalshi-style):**
```yaml
prompt:
  name: forecast-from-ranking-analyst
  instructions: |
    You are an expert soccer forecasting analyst...
  schema:
    type: object
    required: [home_expected_goals, away_expected_goals, confidence]
    properties:
      home_expected_goals:
        type: number
        minimum: 0
```

### MongoDB Filters

**Dynamic date comparison (backtesting):**
```yaml
# Use multiline string (|) to ensure expression evaluation
filters:
  name: "'power-rankings-progressive'"
  metadata.league_id: $.get('league_id')
  metadata.date: |
    {'$lt': $.get('match_date')}
```

**Literal string values:**
```yaml
filters:
  name: "'power-rankings-progressive'"  # Single quotes inside double for string literals
```

**Multiple conditions:**
```yaml
filters:
  value.schema:startDate:
    $gt: $.get('start_date') + T00:00:00+00:00
    $lt: $.get('end_date') + T23:59:59+00:00
```

## Output Schema

**Document:** `soccer-prediction`
```json
{
  "fixture_id": "urn:apifootball:sport_event:1234567",
  "matchup": "Team A vs Team B",
  "prediction": {
    "home_win_probability": 0.65,
    "draw_probability": 0.20,
    "away_win_probability": 0.15,
    "confidence": 0.78
  },
  "analysis_components": {
    "statistical_baseline": {...},
    "ranking_adjustment": {...}
  }
}
```

**Metadata:**
```json
{
  "eventCode": "urn:apifootball:sport_event:1234567",
  "match_date": "2024-04-17",
  "confidence": 0.78,
  "document_type": "prediction"
}
```

## Installation Verification

**Check installed components:**
```python
# 1. Verify agent exists
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-analyst")
print(f"Agent ID: {agent['data']['data']['_id']}")
print(f"Status: {agent['data']['data']['status']}")

# 2. Check workflows
print(f"Workflows: {len(agent['data']['data']['workflows'])}")
# Expected: 3 workflows (event-consumer, forecast-from-ranking, event-update)

# 3. Search for existing predictions
predictions = mcp_machina-client-dev_search_documents(
    filters={"name": "soccer-prediction"},
    page=1,
    page_size=5,
    sorters=["metadata.match_date", -1]
)
```

## YAML Style Guide

**Workflow syntax:**
```yaml
# ✅ CORRECT - Clean, minimal quotes
- type: connector
  name: extract-event-data
  condition: $.get('event_document') is not None
  connector:
    name: soccer-extract-event-data
    command: extract_event_data
  inputs:
    event_document: $.get('event_document')
  outputs:
    home_team_id: $.get('home_team_id')

# ❌ WRONG - Unnecessary quotes on expressions
- type: connector
  name: "extract-event-data"
  condition: "$.get('event_document') is not None"
  inputs:
    event_document: "$.get('event_document')"

# ✅ CORRECT - Literal string in filter
filters:
  name: "'power-rankings-progressive'"

# ✅ CORRECT - Multiline for dict evaluation
metadata.date: |
  {'$lt': $.get('match_date')}
```

## Common Patterns

### Creating Connectors

1. Write Python script: `scripts/your-script.py`
2. Create connector YAML: `scripts/your-connector.yml`
3. Register in `_install.yml`: `- type: connector, path: scripts/your-connector.yml`
4. Use in workflow: `connector: {name: your-connector, command: your_function}`

**Connector YAML format:**
```yaml
connector:
  name: your-connector-name
  description: What it does
  filename: your-script.py
  filetype: pyscript
  commands:
    - name: Command Display Name
      value: function_name
```

### SDK Data Access

```yaml
# SDK abstracts 'data' key from {status, data, message}
outputs:
  field: $.get('field')  # NOT $.get('data').get('field')
  
# Conditional expressions
outputs:
  doc: $.get('documents')[0] if len($.get('documents', [])) > 0 else None
```

### Preparing Numerical Inputs for Connectors

```yaml
# Problem: Nested dicts with $.get() are passed as strings to Python
# Solution: Use intermediate outputs with multiline evaluation

- type: prompt
  name: forecast-from-ranking-analyst
  outputs:
    forecast_output: $
    sim_params: |
      {
        'home_expected_goals': $.get('forecast_output', {}).get('home_expected_goals', 1.5),
        'away_expected_goals': $.get('forecast_output', {}).get('away_expected_goals', 1.5),
        'variance_multiplier': $.get('forecast_output', {}).get('variance_multiplier', 1.0)
      }

- type: connector
  name: monte-carlo-simulation
  inputs:
    simulation_parameters: $.get('sim_params')  # Now receives evaluated dict
```

### Document Save with Metadata (Upsert Pattern)

```yaml
# Metadata MUST be expanded inline (YAML dict), not $.get() reference
# Uses action: update with filters to prevent duplicates (upsert)
- type: document
  name: store-prediction
  config:
    action: update
    force-update: true
  filters:
    name: soccer-prediction
    metadata.eventCode: $.get('eventCode')
  documents:
    soccer-prediction: $.get('prediction_document')
  metadata:
    eventCode: $.get('prediction_metadata').get('eventCode')
    home_team: $.get('prediction_metadata').get('home_team')
    away_team: $.get('prediction_metadata').get('away_team')
    league: $.get('prediction_metadata').get('league')
    season: $.get('prediction_metadata').get('season')
    match_date: $.get('prediction_metadata').get('match_date')
    confidence: $.get('prediction_metadata').get('confidence')
  outputs:
    prediction_document_id: $.get('documents')[0].get('_id')
```

**Note:** This pattern ensures no duplicate predictions for the same event. If a prediction exists, it's overwritten; otherwise, a new one is created.

## Debugging & Verification

**Check execution status:**
```python
# Get recent workflow executions
executions = mcp_machina-client-dev_search_workflow_executions(
    filters={"name": "soccer-predictions-forecast-from-ranking"},
    page=1,
    page_size=5,
    expanded=True  # Include task details
)

# Check specific execution
execution = mcp_machina-client-dev_get_workflow_execution(
    workflow_id="<workflow_run_id>"
)
```

**Verify predictions:**
```python
# Search recent predictions
predictions = mcp_machina-client-dev_search_documents(
    filters={"name": "soccer-prediction"},
    page=1,
    page_size=10,
    sorters=["created", -1]
)

# Check specific event
prediction = mcp_machina-client-dev_search_documents(
    filters={
        "name": "soccer-prediction",
        "metadata.eventCode": "urn:apifootball:sport_event:1234567"
    }
)
```

**Common issues:**
- **"str object has no attribute items"**: Metadata not expanded inline in document save
- **"could not convert string to float"**: Nested dict passed as string to Python connector (use intermediate output)
- **"invalid syntax"**: Inline Python logic in YAML (use Python connector instead)
- **Empty power rankings**: Date filter not evaluated (use multiline `|` for dynamic expressions)

## Production Test Results

**Test Set:** 10 matches from March 2025 (Serie A)

### Key Features Validated

✅ **Home/Away Ranking Context**
- Successfully uses `rankings_home` for home teams
- Successfully uses `rankings_away` for away teams  
- Example: Vasco DA Gama (home power: 0.52) vs Santos (away power: 0.43)

✅ **Correct Score Prediction**
- Monte Carlo now calculates `most_likely_score` from `exact_scorelines`
- All predictions include `expected_total_goals`
- Example scores: "1-1" (most common), "2-1", "1-0"

✅ **Average Fallback Strategy**
- Successfully handles missing teams (Sport Recife, Santos, Mirassol, Ceará)
- Uses average of numerical ranking fields from `rankings_total`
- Flags predictions with `is_average: true` for transparency

✅ **Upsert Pattern (No Duplicates)**
- `action: update` with `filters` on `metadata.eventCode`
- Re-running predictions overwrites existing documents
- `created` timestamp preserved, `updated` timestamp refreshed

### Sample Predictions

**1. Fortaleza EC vs Fluminense** (Home Rank 1, Away Rank 7)
- `most_likely_score`: "1-1"
- `home_win_probability`: 0.3733
- `expected_total_goals`: 3.0
- Used home advantage (0.799 power score at home)

**2. Palmeiras vs Botafogo** (Rank 4 vs Rank 1)
- `most_likely_score`: "1-1"  
- `away_win_probability`: 0.3806 (higher)
- Botafogo's superior away ranking (0.7567) reflected in forecast

**3. Bahia vs Corinthians** (Rank 12 vs Rank 3)
- `most_likely_score`: "1-1"
- `away_win_probability`: 0.376
- Corinthians' elite attack score (0.78) drove high away xG (2.29)

### Execution Summary

- **Total Matches:** 10
- **Successful Predictions:** 10/10
- **Average Confidence:** 0.90
- **Predictions with Fallback:** 4 (Sport Recife, Santos x2, Mirassol, Ceará)
- **No Duplicates:** Upsert pattern working correctly

## License

MIT

