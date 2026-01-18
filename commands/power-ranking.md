---
description: Generate retroactive power rankings for an entire soccer season
---

# Predictions: Power Ranking

Generate retroactive power rankings for an entire soccer season, calculating weekly rankings for all past matches to analyze historical team performance trends.

## Trigger

User says:
- `/predictions:power-ranking`
- "Generate power rankings for [league]"
- "Calculate retroactive rankings for [season]"

## Overview

This skill calculates weekly power rankings (every Monday) for all past matches in a season, allowing analysis of historical team performance trends.

## When This Skill Applies

Use this skill when the user wants to:
- Generate historical power rankings for a league
- Analyze team performance trends over a season
- Create ranking snapshots for prediction training
- Generate season retrospective data

## Required Information

The skill will prompt you for:
- **League** (required): The league to generate rankings for
- **Season** (required): The season year (e.g., "2025", "2024")
- **Last Matches** (optional): Number of recent matches to consider (default: 10)

## Available Leagues

| League | ID | Example |
|--------|-----|---------|
| Serie A Italy | 135 | "Serie A", "Italy" |
| Premier League | 39 | "Premier League", "England" |
| Bundesliga | 78 | "Bundesliga", "Germany" |
| La Liga | 140 | "La Liga", "Spain" |
| Brasileirao | 71 | "Brasileirao", "Brazil" |
| Liga Portugal | 94 | "Liga Portugal", "Portugal" |

## Step-by-Step Process

### 1. Gather Parameters

Ask the user for:
1. League selection (from available leagues)
2. Season year (e.g., 2025)
3. Last matches count (default: 10)

### 2. Verify Fixtures Exist

Check that sport:Event documents exist for the target league/season:

```javascript
mcp__machina_client_dev__search_documents({
  filters: {
    "name": "sport:Event",
    "metadata.league.id": [league_id],
    "metadata.season": season
  },
  page_size: 10
})
```

If no fixtures found, inform user to sync fixtures first.

### 3. Fetch All Fixtures

Retrieve all fixtures for the league/season:

```javascript
mcp__machina_client_dev__search_documents({
  filters: {
    "name": "sport:Event",
    "metadata.league.id": [league_id],
    "metadata.season": season,
    "metadata.fixture.status.short": "FT"  // Only finished matches
  },
  page_size: 500
})
```

### 4. Generate Weekly Dates

Calculate all Monday dates covering the season span:
- Find earliest and latest fixture dates
- Generate list of Mondays between those dates
- Each Monday represents a ranking snapshot

### 5. Execute Power Ranking Agent

For each Monday, execute the power ranking agent:

```javascript
mcp__machina_client_dev__execute_agent({
  agent_id: "6959446ebed721c9b2762a17",  // soccer-power-ranking-simulator
  messages: [{ "role": "user", "content": "run" }],
  context: {
    "context-agent": {
      "league_id": league_id,
      "season": season,
      "date": monday_date,
      "last_matches": last_matches
    }
  }
})
```

### 6. Create Historical Snapshots

Each execution creates a `power-rankings-progressive` document containing:
- Ranking date
- Teams ranked by power score
- Detailed metrics for each team
- Home/Away/Total context rankings

### 7. Report Results

Provide summary to user:

```
Generated retroactive power rankings for [League] [Season]

Weekly Snapshots: [N] documents created
Date Range: [Start Date] to [End Date]
Teams Analyzed: [N] teams
Matches Processed: [N] fixtures

Documents created: power-rankings-progressive
Agent used: soccer-power-ranking-simulator
```

## Power Score Calculation

Rankings are calculated based on weighted metrics:

| Factor | Weight | Metrics |
|--------|--------|---------|
| Outcome | 45% | Win rate, points per game |
| Attack | 30% | Goals per game, scoring rate |
| Defense | 25% | Concede rate, clean sheet rate |

### Contexts

Rankings are calculated for three contexts:
- **Home**: Performance in home matches
- **Away**: Performance in away matches
- **Total**: Overall performance

## Prerequisites

**IMPORTANT**: This skill requires that fixtures (sport:Event documents) are already synced in the database for the target league/season.

If fixtures are not available:
1. Use the sportradar sync workflow to fetch fixtures
2. Or contact an administrator to sync fixtures via API Football

## Execution Time

- Processing time depends on season length
- Typical season (38 weeks, 20 teams): ~2-5 minutes
- Processes **760 combinations** (38 weeks x 20 teams)

## Task Tracking

Use TodoWrite to track progress:

```javascript
[
  { content: "Gather league, season, and parameters", status: "in_progress", activeForm: "Gathering parameters" },
  { content: "Verify fixtures exist in database", status: "pending", activeForm: "Verifying fixtures" },
  { content: "Fetch all fixtures for league/season", status: "pending", activeForm: "Fetching fixtures" },
  { content: "Generate weekly Monday dates", status: "pending", activeForm: "Calculating dates" },
  { content: "Execute power ranking agent for each week", status: "pending", activeForm: "Generating rankings" },
  { content: "Report results to user", status: "pending", activeForm: "Reporting results" }
]
```

## Example Usage

```
User: /predictions:power-ranking
Assistant: Which league? (Serie A Italy, Premier League, Bundesliga, etc.)
User: Serie A Italy
Assistant: Which season year? (e.g., 2025, 2024)
User: 2025
Assistant: How many last matches to consider? (default: 10)
User: 10
Assistant: Generating retroactive power rankings for Serie A Italy 2025/26...
[Processes 38+ weeks of data]
Assistant: Generated 38 weekly power ranking snapshots from 2025-08-18 to 2026-05-25
```

## Edge Cases

**No fixtures found**
- Inform user fixtures need to be synced first
- Suggest using sportradar sync workflow

**Partial season**
- Still generates rankings for available dates
- Informs user about limited date range

**Agent execution timeout**
- Agent continues running in background
- Check execution status with get_agent_execution

**Existing rankings**
- Skill can regenerate rankings (overwrites existing)
- No duplicate prevention - new documents created

## Technical Details

- **Agent**: soccer-power-ranking-simulator (ID: 6959446ebed721c9b2762a17)
- **Workflow**: Batch simulation with cartesian product optimization
- **Data Source**: Local sport:Event documents (no API calls during calculation)
- **Storage**: Documents with name="power-rankings-progressive"

## Related Skills

- `/sync-league-fixtures` - Sync fixtures from API Football
- `/analyze-power-ranking` - Analyze ranking trends over time

## Success Criteria

- League and season parameters gathered
- Fixtures verified in database
- Weekly dates generated
- Power ranking agent executed for each week
- Results reported to user
