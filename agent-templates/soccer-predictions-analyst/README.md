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
    │  5. Calculate Forecast Params      │
    │  6. Generate Rationale (LLM)       │
    │  7. Monte Carlo Simulation (50k)   │
    │  8. Prepare Document (Python)      │
    │  9. Store Prediction (MongoDB)     │
    └────────────────────────────────────┘
```

**Components:**
- 7 workflows (event-consumer, forecast-from-ranking, event-update, list-league-events, simulate-league, audit-consumer, audit-post-match)
- 3 agents (soccer-predictions-analyst, soccer-predictions-simulator, soccer-predictions-audit)
- 2 LLM prompts (forecast-from-ranking, generate-rationale)
- 6 Python scripts (extract-event-data, extract-team-rankings, calculate-forecast-params, monte-carlo, prepare-prediction-document, audit-calculator)
- 0 intermediate documents (single-pass pipeline)

**Note:** Setup agent (`soccer-power-ranking-setup`) is part of the power-ranking template and must be installed first.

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

**Setup system (run after installation):**
```python
# Option 1: Use setup agent from power-ranking template (recommended)
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-setup")
mcp_machina-client-dev_execute_agent(
    agent_id=agent['data']['data']['_id'],
    context={"environment": "dev"},  # or "prd" for production
    messages=[{"role": "user", "content": "Setup system"}]
)

# This executes 3 workflows:
# 1. soccer-power-ranking-setup-leagues (creates leagues config)
# 2. soccer-power-ranking-folders (creates power ranking folders)
# 3. soccer-predictions-analyst-folders (creates predictions folders)

# Option 2: Execute workflows individually
mcp_machina-client-dev_executor_workflow_name(
    name="soccer-power-ranking-setup-leagues",
    context={"environment": "dev"}
)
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
  - 📊 **Prediction Audits** → `soccer-prediction-audit` documents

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

# Batch execution example (manual list)
events = ["urn:apifootball:sport_event:123", "urn:apifootball:sport_event:456"]
for event_code in events:
    mcp_machina-client-dev_execute_agent(
        agent_id="6957f12b1427006732d0505e",
        context={"eventCode": event_code, "generate_rationale": False},
        messages=[{"role": "user", "content": f"Generate prediction for {event_code}"}]
    )
```

**Batch execution for entire league/season (RECOMMENDED):**
```python
# Option 1: Use simulator agent (foreach loop - single agent call)
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-simulator")
agent_id = agent['data']['data']['_id']

mcp_machina-client-dev_execute_agent(
    agent_id=agent_id,
    context={
        "season_name": "Brazil Serie A 2025",
        "generate_rationale": False  # Cost optimization
    },
    messages=[{"role": "user", "content": "Simulate league"}]
)
# Single call processes all 380 matches using foreach loop

# Option 2: Manual loop (legacy - requires 380 individual agent calls)
result = mcp_machina-client-dev_executor_workflow_name(
    name="soccer-predictions-list-league-events",
    context={"season_name": "Brazil Serie A 2025"}
)
event_codes = result.get('data', {}).get('event_codes', [])

agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-analyst")
agent_id = agent['data']['data']['_id']

for event_code in event_codes:
    mcp_machina-client-dev_execute_agent(
        agent_id=agent_id,
        context={"eventCode": event_code, "generate_rationale": False},
        messages=[{"role": "user", "content": "Generate prediction"}]
    )
```

## Setup Agent

The **setup agent** configures the system on first installation, creating document folders and league configurations.

### Usage

```python
# Get setup agent
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-setup")
agent_id = agent['data']['data']['_id']

# Execute setup
mcp_machina-client-dev_execute_agent(
    agent_id=agent_id,
    context={"environment": "dev"},  # or "prd" for production
    messages=[{"role": "user", "content": "Setup system"}]
)
```

### What It Does

1. **soccer-power-ranking-setup-leagues**: Creates `api-football-leagues-config` document
2. **soccer-power-ranking-folders**: Configures power ranking folders in UI
3. **soccer-predictions-analyst-folders**: Configures predictions + audit folders in UI

### Configuration

- Run once after template installation
- Creates folder structure in Machina UI
- Configures leagues for dev/prd environments
- Status: "inactive" (manual execution only)

## Simulator Agent (Batch Processing)

The **simulator agent** processes an entire league/season in a single agent call using `foreach` loops.

### Benefits

- **Single Agent Call**: Process 380+ matches with one execution
- **Automatic Batching**: Uses `foreach` to iterate over all events
- **Cost Optimized**: Default `generate_rationale: False` for efficiency
- **Progress Tracking**: Returns `total_events` and `processed_events`

### Usage

```python
# Get simulator agent
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-simulator")
agent_id = agent['data']['data']['_id']

# Execute for entire league (380 matches)
mcp_machina-client-dev_execute_agent(
    agent_id=agent_id,
    context={
        "season_name": "Brazil Serie A 2025",
        "generate_rationale": False  # Cost optimization
    },
    messages=[{"role": "user", "content": "Simulate league"}]
)

# Other leagues
mcp_machina-client-dev_execute_agent(
    agent_id=agent_id,
    context={"season_name": "England Premier League 2024/2025"},
    messages=[{"role": "user", "content": "Simulate league"}]
)
```

### How It Works

1. **List Events**: Searches for all `sport:Event` documents matching the season
2. **Foreach Loop**: Iterates over each `eventCode` from the list
3. **Execute Forecast**: Calls `forecast-from-ranking` workflow for each event
4. **Return Summary**: Returns total and processed event counts

### Configuration

- `season_name`: League season filter (default: "Brazil Serie A 2025")
- `generate_rationale`: Enable/disable LLM rationale (default: False)
- `config-frequency`: 0 (manual execution only)
- `status`: "inactive" (execute on-demand)

## Audit System

The predictions-analyst includes an automated audit system to validate prediction accuracy and track model performance over time.

### Overview

- **Agent:** `soccer-predictions-audit` (runs every 30 minutes)
- **Purpose:** Compare predictions against actual match results
- **Metrics:** Brier score, calibration, accuracy
- **Documents:** `soccer-prediction-audit`

### How It Works

1. **Automated Monitoring** - Agent runs every 30 minutes
2. **Find Finished Matches** - Identifies matches from last 48 hours with status FT/AET/PEN that haven't been audited
3. **Load Prediction** - Retrieves the prediction document for the match
4. **Calculate Metrics** - Compares prediction probabilities to actual outcome
5. **Store Results** - Saves audit document with Brier score and calibration data
6. **Mark Audited** - Updates event's version_control to prevent re-processing

### Audit Metrics

**Brier Score** (Lower is better)
- Measures accuracy of probabilistic forecasts
- Formula: `(predicted_prob - actual_outcome)^2`
- Range: 0.0 (perfect) to 1.0 (worst)
- Baseline (random): 0.25
- Target: < 0.23

**Calibration**
- Compares predicted probabilities to actual success rates
- Groups predictions into 10 bins (0-10%, 10-20%, ..., 90-100%)
- Well-calibrated: If you predict 70% probability, you should be correct ~70% of the time
- Target calibration error: < 5%

**Accuracy**
- Simple percentage of correct predictions (home/draw/away)
- Exact score accuracy (most_likely_score matches actual score)

### Audit Agent Setup

**Get audit agent:**
```python
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-audit")
# Returns agent_id for audit agent
```

**Activate automated auditing:**
```python
# Update agent status to "active" to enable scheduled execution every 30 minutes
mcp_machina-client-dev_update_agent(
    item_id="<audit_agent_id>",
    config={"context": {"status": "active"}}
)
```

**Manual audit execution:**
```python
# Audit specific match (useful for re-processing or testing)
mcp_machina-client-dev_execute_agent(
    agent_id="<audit_agent_id>",
    context={"fixture_id": "urn:apifootball:sport_event:1234567"},
    messages=[{"role": "user", "content": "Audit match"}]
)
```

**Query audit results:**
```python
# Get recent audits
audits = mcp_machina-client-dev_search_documents(
    filters={"name": "soccer-prediction-audit"},
    page=1,
    page_size=20,
    sorters=["created", -1]
)

# Get audit for specific match
audit = mcp_machina-client-dev_search_documents(
    filters={
        "name": "soccer-prediction-audit",
        "metadata.fixture_id": "urn:apifootball:sport_event:1234567"
    }
)
```

### Audit Document Schema

```json
{
  "fixture_id": "urn:apifootball:sport_event:1234567",
  "matchup": "Team A vs Team B",
  "match_date": "2025-04-17",
  
  "actual_result": {
    "home_goals": 2,
    "away_goals": 1,
    "total_goals": 3,
    "outcome": "home"
  },
  
  "predicted_probabilities": {
    "home_win": 0.6500,
    "draw": 0.2000,
    "away_win": 0.1500,
    "over_2_5": 0.5700,
    "under_2_5": 0.4300
  },
  
  "brier_scores": {
    "home_win": 0.1225,
    "draw": 0.0400,
    "away_win": 0.7225,
    "over_2_5": 0.1849,
    "under_2_5": 0.3249,
    "combined_1x2": 0.2950
  },
  
  "calibration": {
    "predicted_outcome": "home",
    "predicted_probability": 0.6500,
    "actual_outcome": "home",
    "prediction_correct": true,
    "calibration_bin": 6,
    "calibration_bin_label": "60-70%",
    "most_likely_score": "2-1",
    "actual_score": "2-1",
    "exact_score_correct": true
  },
  
  "confidence": 0.78,
  "audit_timestamp": "2025-04-18T10:30:00Z"
}
```

### Backtesting Reports

The audit system includes an aggregation function to generate backtesting reports across multiple predictions:

```python
# Get all audits
audits = mcp_machina-client-dev_search_documents(
    filters={"name": "soccer-prediction-audit"},
    page_size=500
)

# Aggregate metrics (manually using audit_calculator)
# This would be part of a separate workflow or manual analysis
```

**Backtesting Report Includes:**
- Overall Brier score (avg across all predictions)
- Accuracy percentage
- Calibration curve (predicted vs actual by bin)
- Sample size and statistical significance
- Recommendation based on performance thresholds

## Technical Details

### Folder Structure (_folders.yml)

**Document organization in UI:**
```yaml
Soccer Analytics:
  - League Fixtures (sport:Event) - Match fixtures from API Football
  - Power Rankings (power-rankings-progressive) - Team power rankings
  - Match Predictions (soccer-prediction) - AI-generated predictions
  - Prediction Audits (soccer-prediction-audit) - Post-match audit results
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
  5. calculate-forecast-params: Python connector → xG calculation with opponent defense
  6. generate-rationale: LLM prompt → rationale (optional, controlled by generate_rationale flag)
  7. monte-carlo-simulation: Python connector → probabilities (50k iterations, Dixon-Coles rho=-0.12)
     - inputs: simulation_parameters (pre-evaluated numerical dict)
  8. prepare-prediction-document: Python connector → final document + metadata
  9. store-prediction: Save soccer-prediction with expanded metadata (upsert pattern)
```

**Critical patterns:**
- **sim_params preparation**: LLM task outputs an intermediate dict with evaluated numerical values to avoid string-to-float errors in Monte Carlo
- **Metadata expansion**: Document save task requires inline YAML dict, not $.get() reference
- **Date filtering**: Use multiline `|` for dynamic MongoDB filters

**Model Configuration:**
- **Dixon-Coles correlation**: `rho = -0.12` (adjusts for low-scoring game correlations)
- **Monte Carlo iterations**: 50,000 (high precision for probability estimation)
- **xG calculation**: Factors opponent defense strength: `attack_score × (1.0 - opponent_defense_score × 0.4)`
- **Brier score target**: < 0.23 (probabilistic forecast accuracy)

**3. event-update.yml**
- Updates `sport:Event` with `forecasted: true` flag
- Marks events as processed

**4. list-league-events.yml**
```yaml
Tasks:
  1. load-league-events: Search sport:Event by season name
     - filters: name = 'sport:Event', value.sport:competition.sport:season.name = season_name
     - search-limit: 500 (covers full league seasons)
     - outputs: event_codes (array), total_events (count)
```
- Queries all `sport:Event` documents for a given league/season
- Returns array of event codes for batch processing
- Default season: "Brazil Serie A 2025"
- Useful for generating predictions for entire competitions (e.g., all 380 matches)
- Example output: `["urn:apifootball:sport_event:1351091", "urn:apifootball:sport_event:1478047", ...]`

**5. audit-consumer.yml** (Audit System)
```yaml
Tasks:
  1. load-event-by-id: Load specific event if fixture_id provided (manual execution)
  2. load-next-finished-event: Find next finished event from last 48 hours that hasn't been audited
     - filters: status = 'FT/AET/PEN', audited != True, forecasted = True
  3. load-prediction: Load corresponding prediction for the event
  4. mark-event-auditing: Mark event as "auditing" to prevent duplicate processing
```
- Finds finished matches with predictions that need auditing
- Supports both automatic (scheduled) and manual (fixture_id) execution
- Prevents duplicate processing with version_control flags

**6. audit-post-match.yml** (Audit System)
```yaml
Tasks:
  1. load-event: Get actual match result from sport:Event
  2. load-prediction: Get prediction document
  3. calculate-audit: Calculate Brier score and calibration metrics
  4. store-audit: Save audit result as soccer-prediction-audit document
  5. mark-event-audited: Mark event as audited in version_control
```
- Compares predictions to actual results
- Calculates Brier score (accuracy metric for probabilistic forecasts)
- Tracks calibration (predicted probability vs actual success rate)
- Stores audit results in `soccer-prediction-audit` documents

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
    # Dixon-Coles Poisson simulation (50k iterations, rho=-0.12)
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

**5. audit-calculator.py**
```python
def calculate_audit_metrics(request_data):
    params = request_data.get('params', request_data)
    prediction = params.get('prediction')
    actual_result = params.get('actual_result')
    
    # Calculate Brier scores
    # Brier score = (predicted_prob - actual_outcome)^2
    brier_home = (home_win_prob - actual_home_win) ** 2
    brier_draw = (draw_prob - actual_draw) ** 2
    brier_away = (away_win_prob - actual_away_win) ** 2
    brier_1x2 = (brier_home + brier_draw + brier_away) / 3
    
    # Determine prediction correctness
    predicted_outcome = max(probs, key=probs.get)
    prediction_correct = predicted_outcome == actual_outcome
    
    # Calibration bin (0-10%, 10-20%, ..., 90-100%)
    calibration_bin = min(int(predicted_prob * 10), 9)
    
    return {
        "status": True,
        "data": {
            "audit_result": {
                "brier_scores": {...},
                "calibration": {...},
                "actual_result": {...}
            }
        },
        "message": "Audit metrics calculated successfully"
    }

def aggregate_audit_metrics(request_data):
    params = request_data.get('params', request_data)
    audit_results = params.get('audit_results', [])
    
    # Aggregate Brier scores
    avg_brier_1x2 = sum(brier_scores_1x2) / len(brier_scores_1x2)
    
    # Build calibration curve
    # For each bin: avg predicted probability vs actual success rate
    
    # Calculate overall accuracy
    accuracy = correct_predictions / total_predictions
    
    # Generate recommendation
    # Target: Brier < 0.23, Calibration error < 5%, Sample size >= 50
    
    return {
        "status": True,
        "data": {
            "backtesting_report": {
                "brier_scores": {...},
                "accuracy": {...},
                "calibration": {...},
                "recommendation": "..."
            }
        },
        "message": "Aggregated metrics into backtesting report"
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
# Expected: 4 workflows (event-consumer, forecast-from-ranking, event-update, list-league-events)

# 3. Verify audit agent exists
audit_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-predictions-audit")
print(f"Audit Agent ID: {audit_agent['data']['data']['_id']}")
print(f"Audit Workflows: {len(audit_agent['data']['data']['workflows'])}")
# Expected: 2 workflows (audit-consumer, post-match-auditor)

# 4. Search for existing predictions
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

# Check audit results
audits = mcp_machina-client-dev_search_documents(
    filters={"name": "soccer-prediction-audit"},
    page=1,
    page_size=10,
    sorters=["created", -1]
)
print(f"Total audits: {audits.get('data', {}).get('total', 0)}")
```

**Common issues:**
- **"str object has no attribute items"**: Metadata not expanded inline in document save
- **"could not convert string to float"**: Nested dict passed as string to Python connector (use intermediate output)
- **"invalid syntax"**: Inline Python logic in YAML (use Python connector instead)
- **Empty power rankings**: Date filter not evaluated (use multiline `|` for dynamic expressions)

## License

MIT

