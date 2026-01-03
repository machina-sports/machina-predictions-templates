# Soccer Power Ranking

AI-powered team power ranking system for soccer leagues using fixture data and statistical performance analysis.

## Architecture

Uses the **unified `sport:Event` schema (IPTC)** for all fixture data, ensuring cross-system compatibility.

```
┌─────────────────────────────────────────────────────────────┐
│              Sync Layer (uses api-football-sync-fixtures)   │
├─────────────────────────────────────────────────────────────┤
│  sync-league-fixtures (Agent)                               │
│     └── api-football-sync-fixtures (Workflow)               │
│            ├── API Football GET /fixtures                   │
│            ├── IPTC Event Mapping                           │
│            └── Save 380 docs (sport:Event)                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Document DB (380 sport:Event per season)       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                    │
│  │sport:Evt │ │sport:Evt │ │sport:Evt │ ...                │
│  │IPTC schem│ │IPTC schem│ │IPTC schem│                    │
│  │competitors│ │competitors│ │competitors│                  │
│  └──────────┘ └──────────┘ └──────────┘                    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Ranking Layer (N simulations, 0 API calls)     │
├─────────────────────────────────────────────────────────────┤
│  soccer-power-ranking-progressive (Agent)                   │
│     ├── get-league-teams (1x)                               │
│     ├── calculate-team-metrics (foreach team)               │
│     │      ├── filter sport:Event by team URN               │
│     │      └── save team-progressive-metrics                │
│     └── aggregate-rankings (1x)                             │
│            └── normalize & rank                             │
└─────────────────────────────────────────────────────────────┘
```

**Components:**
- 3 agents (setup, progressive, simulator)
- 6 workflows (setup-leagues, calculate-rankings, simulate-season, get-league-teams, consolidate-week-teams, calculate-team-metrics)
- 4 Python scripts (calculate-team-metrics, aggregate-rankings, generate-weekly-dates, consolidate-week-teams)
- 3 document types (sport:Event, team-progressive-metrics, power-rankings-progressive)

**Standards:**
- **Files:** kebab-case for ALL (workflows, configs, Python scripts)
- **Functions:** snake_case in Python
- **YAML:** Clean syntax, minimal comments, no unnecessary quotes

## Requirements

**Integrations:**
- API Football connector (fixture sync)
- `machina-ai` platform (document storage, workflows)

**Environment Variables:**
- `API_FOOTBALL_KEY` (for fixture sync)

## Installation

```python
# Local container path
mcp_machina-client-dev_get_local_template(
    template="agent-templates/soccer-power-ranking",
    project_path="/app/machina-predictions-templates/agent-templates/soccer-power-ranking"
)

# Or via Git
mcp_machina-client-dev_import_templates_from_git(
    repositories=[{"repo_url": "your-repo", "template": "agent-templates/soccer-power-ranking"}]
)
```

## Setup Agent

The **setup agent** configures the system on first installation, creating document folders and league configurations. **This is required before using any other agents.**

### Usage

```python
# Get setup agent
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-setup")
agent_id = agent['data']['data']['_id']

# Execute setup
mcp_machina-client-dev_execute_agent(
    agent_id=agent_id,
    context={"environment": "dev"},  # or "prd" for production
    messages=[{"role": "user", "content": "Setup system"}]
)
```

### What It Does

1. **setup-leagues**: Creates `api-football-leagues-config` document with league mappings
2. **setup-folders**: Configures document folders in UI for power rankings
3. **setup-predictions-folders**: Configures prediction folders (if predictions-analyst template is installed)

### Document Folders Created

**Soccer Analytics:**
- 📅 **League Fixtures** → `sport:Event` documents
- 🏆 **Power Rankings** → `power-rankings-progressive` documents
- 🎯 **Match Predictions** → `soccer-prediction` documents (if predictions-analyst installed)
- 📊 **Prediction Audits** → `soccer-prediction-audit` documents (if predictions-analyst installed)

### Configuration

- Run once after template installation
- Creates folder structure in Machina UI
- Configures leagues for dev/prd environments
- Status: "inactive" (manual execution only)

## Progressive Agent

Calculates power rankings using local fixture data (no API calls after sync).

### Usage

```python
# Get progressive agent
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-progressive")
ranking_agent_id = agent["data"]["data"]["_id"]

# Calculate rankings for a specific date
mcp_machina-client-dev_execute_agent(
    agent_id=ranking_agent_id,
    context={
        "league_id": "71",
        "date": "2025-04-15",
        "last_matches": 10
    },
    messages=[{"role": "user", "content": "Calculate rankings"}]
)
```

### Parameters

| Parameter | Required | Description |
|-----------|----------|-------------|
| `league_id` | Yes | API Football league ID |
| `season` | No | Season year (derived from date if not provided) |
| `date` | No | Reference date "YYYY-MM-DD" for point-in-time rankings |
| `last_matches` | No | Number of recent matches to consider (default: 10) |

## Simulator Agent

Processes an entire season in a single agent call using `foreach` loops. Generates progressive power rankings for every Monday throughout the season. Recommended for backtesting and historical analysis.

### Usage

```python
# Get simulator agent
agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-simulator")
simulator_agent_id = agent["data"]["data"]["_id"]

# Generate rankings for entire season (38+ weeks in one call)
mcp_machina-client-dev_execute_agent(
    agent_id=simulator_agent_id,
    context={
        "league_id": "71",
        "season": "2025",
        "last_matches": 10
    },
    messages=[{"role": "user", "content": "Simulate season"}]
)

# Other leagues
mcp_machina-client-dev_execute_agent(
    agent_id=simulator_agent_id,
    context={"league_id": "39", "season": "2024"},
    messages=[{"role": "user", "content": "Simulate season"}]
)
```

### Parameters

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `league_id` | Yes | 71 | API Football league ID |
| `season` | Yes | 2025 | Season year |
| `last_matches` | No | 10 | Number of recent matches to consider |

### How It Works

1. **List Fixtures**: Searches for all `sport:Event` documents for league/season
2. **Generate Weeks**: Creates list of Mondays covering entire season span
3. **Get Teams**: Fetches all teams participating in the league/season
4. **Consolidate Combinations**: Creates cartesian product of weeks × teams (e.g., 38 weeks × 20 teams = 760 combinations)
5. **Calculate Metrics (Foreach)**: Iterates over all combinations, calculating team metrics for each week
6. **Aggregate Rankings (Foreach)**: For each week, normalizes metrics and generates final rankings

### Benefits

- **Single Agent Call**: Process 38+ weeks with one execution
- **Automatic Scheduling**: Generates Mondays automatically from fixture dates
- **Progressive History**: Creates time-series of rankings throughout season
- **Backtesting Ready**: Perfect for analyzing ranking evolution over time
- **Efficient Processing**: Uses cartesian product workflow to avoid nested foreach loops
  - Example: 38 weeks × 20 teams = 760 metrics calculated in single batch
  - Agent-level orchestration (no workflow-within-workflow nesting)

## Technical Details

### Workflows

**1. setup-leagues.yml**
- Creates `api-football-leagues-config` document with league mappings
- Configures dev/prd environment-specific league IDs
- One-time execution via setup agent

**2. sync-league-fixtures.yml**
- Delegates to `api-football-sync-fixtures` workflow
- Fetches fixtures from API Football
- Maps to IPTC sport:Event schema
- Stores 380+ documents per season

**3. calculate-rankings.yml**
```yaml
Tasks:
  1. get-league-teams: Get all unique teams from sport:Event documents
  2. calculate-team-metrics: Python connector (foreach team)
     - Filter sport:Event by team URN
     - Calculate attack, defense, outcome metrics
     - Save team-progressive-metrics document
  3. aggregate-rankings: Python connector
     - Load all team-progressive-metrics
     - Normalize metrics (min-max)
     - Calculate power scores
     - Save power-rankings-progressive document
```

**4. simulate-season.yml** (Simulator Agent)
```yaml
Tasks:
  1. load-league-fixtures: Search all sport:Event documents by league/season
     - filters: name = 'sport:Event', metadata.league_id, metadata.season
     - search-limit: 500 (covers full seasons)
     - outputs: fixtures array
  2. generate-weekly-dates: Python connector
     - Extract match dates from fixtures
     - Find first and last match dates
     - Generate Mondays covering the entire span
     - outputs: week_dates array, total_weeks, first_date, last_date
```
- Returns list of Monday dates for foreach loop in simulator agent
- Automatically adapts to season length
- Example output: `["2025-04-07", "2025-04-14", "2025-04-21", ...]`

**5. get-league-teams.yml**
```yaml
Tasks:
  1. search-sport-events: Search all sport:Event documents by league/season
     - Extracts unique teams from sport:competitors
     - Returns array of team objects with id, name, and logo
  2. Output: teams array with complete team information
```
- Used by simulator agent to get all teams before calculating metrics
- Avoids redundant API calls by using cached fixture data

**6. consolidate-week-teams.yml**
```yaml
Tasks:
  1. consolidate-combinations: Python connector
     - Generates cartesian product of week_dates × teams_info
     - Creates flat list of all week-team combinations
     - outputs: combinations array, total_weeks, total_teams, total_combinations
```
- Enables single foreach loop in simulator agent
- Avoids nested foreach loops (not supported by platform)
- Example: 38 weeks × 20 teams = 760 combinations processed efficiently

### Python Scripts

**1. generate_weekly_dates.py**
- Extracts match dates from `sport:Event` documents
- Identifies season start/end dates
- Generates all Mondays (isoweekday == 1) in that range
- Returns list in "YYYY-MM-DD" format

**2. calculate-team-metrics.py**
- Filter sport:Event documents by team URN
- Calculate metrics from match results
- Context-aware: separate home/away performance
- Returns: team_id, metrics (games, wins, goals, rates, strength scores)

**3. aggregate-rankings.py**
- Load all team-progressive-metrics
- Normalize metrics (min-max)
- Calculate power scores (weighted formula)
- Rank teams by power score
- Returns: rankings_home, rankings_away, rankings_total

**4. consolidate-week-teams.py**
- Takes week_dates list and teams_info list as input
- Generates cartesian product (all combinations)
- Returns flat list of dictionaries with week_date, team_id, team_name, team_logo
- Used by simulator agent to process all week-team pairs efficiently
- Example output: `[{"week_date": "2025-04-07", "team_id": "127", "team_name": "Flamengo", ...}, ...]`

### Power Ranking Methodology

**Scoring Formula:**
```
Power Score = 45% × Outcome + 30% × Attack + 25% × Defense
```

**Pillars:**

| Pillar | Weight | Components |
|--------|--------|------------|
| **Outcome** | 45% | Win rate (60%) + Points per game (40%) |
| **Attack** | 30% | Goals per game (70%) + Scoring rate (30%) |
| **Defense** | 25% | Concede rate inverted (60%) + Clean sheet rate (40%) |

**Normalization:**
- Min-Max normalization across all teams: `(value - min) / (max - min)`
- Ensures fair comparison regardless of league characteristics
- Separate rankings for home/away/total performance

**Note:** Discipline score is not available in progressive mode (fixture data doesn't include cards).

## Output Schema

### sport:Event Document (IPTC)

Input document schema used for all fixture data:

```json
{
  "@id": "urn:apifootball:sport_event:1378969",
  "name": "Liverpool vs Bournemouth - Premier League",
  "schema:startDate": "2025-08-15T19:00:00+00:00",
  "sport:competition": {
    "@id": "urn:apifootball:league:39",
    "name": "Premier League"
  },
  "sport:competitors": [
    {
      "@id": "urn:apifootball:team:40",
      "name": "Liverpool",
      "sport:qualifier": "home"
    },
    {
      "@id": "urn:apifootball:team:35",
      "name": "Bournemouth",
      "sport:qualifier": "away"
    }
  ],
  "sport:score": {
    "sport:homeScore": 4,
    "sport:awayScore": 2
  },
  "sport:status": "FT"
}
```

### power-rankings-progressive Document

Output document with calculated power rankings:

```json
{
  "league_id": "71",
  "league_name": "Brasileirão Serie A",
  "date": "2025-04-15",
  "last_matches": 10,
  "rankings_home": [
    {
      "rank": 1,
      "team_id": "127",
      "team_name": "Flamengo",
      "power_score": 0.7733,
      "breakdown": {
        "outcome_score": 0.7111,
        "attack_score": 1.0,
        "defense_score": 0.6133
      },
      "metrics": {
        "games": 5,
        "wins": 4,
        "draws": 1,
        "losses": 0,
        "goals_for": 12,
        "goals_against": 3
      }
    }
  ],
  "rankings_away": [...],
  "rankings_total": [...],
  "league_stats": {
    "total_teams": 20,
    "avg_power_score": 0.4549
  }
}
```

**Document Types:**
- `rankings_home`: Performance when playing at home
- `rankings_away`: Performance when playing away
- `rankings_total`: Overall performance (all matches)

## Verification

**Check installed components:**

```python
# 1. Verify setup agent
setup_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-setup")
print(f"Setup Agent ID: {setup_agent['data']['data']['_id']}")

# 2. Verify progressive agent
ranking_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-progressive")
print(f"Ranking Agent ID: {ranking_agent['data']['data']['_id']}")

# 3. Verify simulator agent
simulator_agent = mcp_machina-client-dev_get_agent_by_name(name="soccer-power-ranking-simulator")
print(f"Simulator Agent ID: {simulator_agent['data']['data']['_id']}")

# 4. Check for fixtures
fixtures = mcp_machina-client-dev_search_documents(
    filters={"name": "sport:Event", "metadata.league_id": "71"},
    page=1,
    page_size=5
)
print(f"Total fixtures: {fixtures.get('data', {}).get('total', 0)}")

# 5. Check for rankings
rankings = mcp_machina-client-dev_search_documents(
    filters={"name": "power-rankings-progressive"},
    page=1,
    page_size=5,
    sorters=["metadata.date", -1]
)
print(f"Total rankings: {rankings.get('data', {}).get('total', 0)}")
```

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

## Benefits

1. **Unified Schema**: Uses sport:Event (IPTC) for cross-system compatibility
2. **Cost Efficient**: Sync once, simulate unlimited times (0 API calls)
3. **Fast**: No network latency during ranking calculations
4. **Flexible**: Filter by any date without API restrictions
5. **Context-Aware**: Separate home/away/total rankings for better prediction accuracy

## Architecture Notes

### Why Cartesian Product Approach?

The simulator agent processes an entire season (38+ weeks × 20 teams = 760+ calculations) using a **cartesian product workflow** (`consolidate-week-teams`). This design choice addresses platform constraints:

**Problem**: Nested foreach loops are not supported in the platform
```yaml
# ❌ This doesn't work:
foreach week in weeks:
  foreach team in teams:
    calculate_metrics(week, team)
```

**Solution**: Generate all combinations upfront, then use single foreach loop
```yaml
# ✅ This works:
combinations = cartesian_product(weeks, teams)  # 38 × 20 = 760
foreach combo in combinations:
  calculate_metrics(combo.week, combo.team)
```

**Benefits**:
- ✅ Flat iteration structure (single foreach)
- ✅ Agent-level orchestration (no workflow nesting)
- ✅ All combinations processed in one execution
- ✅ Predictable performance (N × M operations)

**Trade-offs**:
- Requires additional workflow (`consolidate-week-teams`)
- All combinations loaded in memory (acceptable for league sizes)
- Sequential processing (parallelization not yet available)
