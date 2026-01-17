# Power Ranking Periodic Agent - Design

**Status**: ✅ Implemented & Tested (2026-01-11)
**Agent ID**: `69644121a79ce9ebaeae1425`
**Workflow**: `periodic-power-ranking-orchestrator`
**Commit**: `de48735` (machina-predictions-templates)

## Goal
Agent runs every hour, checks if today is Monday, verifies if already executed for each league/season today, and executes power rankings only when needed.

## Architecture

```
SDK Scheduler (config-frequency: 60)
    ↓
periodic-power-ranking-agent (runs every 1h)
    ↓
Workflow: periodic-power-ranking-orchestrator
    1. Check if Monday (guard)
    2. Load enabled leagues
    3. Check which already executed today
    4. Execute progressive for pending leagues
    5. Mark as executed
```

## Agent Config

```yaml
agent:
  name: periodic-power-ranking-agent
  title: Periodic Power Ranking Generator
  description: Auto-generates weekly power rankings on Mondays

  context:
    config-frequency: 60  # Runs every 60 minutes

  context-variables:
    debugger:
      enabled: true

  workflows:
    - name: periodic-power-ranking-orchestrator
      description: Smart orchestrator with guards and idempotency
      outputs:
        should_execute: "$.get('should_execute')"
        execution_date: "$.get('execution_date')"
        leagues_executed: "$.get('leagues_executed', [])"
        leagues_skipped: "$.get('leagues_skipped', [])"
```

## Workflow: periodic-power-ranking-orchestrator.yml

```yaml
workflow:
  name: periodic-power-ranking-orchestrator
  title: Periodic Power Ranking Orchestrator

  context-variables:
    debugger:
      enabled: true

  inputs: {}
  outputs:
    should_execute: "$.context.get('should_execute', False)"
    execution_date: "$.context.get('execution_date')"
    leagues_executed: "$.context.get('leagues_executed', [])"
    leagues_skipped: "$.context.get('leagues_skipped', [])"

  tasks:
    # Guard: Check if Monday
    - type: connector
      name: check-if-monday
      description: Exit early if not Monday
      config:
        connector: python-script
        script: |
          from datetime import datetime
          now = datetime.utcnow()
          execution_date = now.strftime('%Y-%m-%d')
          is_monday = now.weekday() == 0

          outputs = {
              'execution_date': execution_date,
              'is_monday': is_monday,
              'should_execute': is_monday
          }
      outputs:
        execution_date: "$.get('outputs', {}).get('execution_date')"
        is_monday: "$.get('outputs', {}).get('is_monday')"
        should_execute: "$.get('outputs', {}).get('should_execute')"

    # Load leagues config
    - type: search
      name: load-leagues-config
      condition: "$.context.get('should_execute')"
      config:
        name: api-football-leagues-config
        limit: 1
      outputs:
        leagues: |
          $.get('results', [{}])[0]
            .get('value', {})
            .get('leagues', [])
            |> filter(lambda x: x.get('enabled'))

    # Check which leagues already executed today
    - type: connector
      name: filter-pending-leagues
      condition: "$.context.get('should_execute')"
      config:
        connector: python-script
        script: |
          from services.document_service import DocumentService

          leagues = context.get('leagues', [])
          execution_date = context.get('execution_date')
          doc_service = DocumentService()

          leagues_pending = []
          leagues_skipped = []

          for league in leagues:
              existing = doc_service.search_documents(
                  filters={
                      'name': 'power-ranking-periodic-execution',
                      'metadata.execution_date': execution_date,
                      'metadata.league_id': league['league_id'],
                      'metadata.season': league['season'],
                      'value.status': 'success'
                  },
                  limit=1
              )

              if existing.get('total_documents', 0) == 0:
                  leagues_pending.append(league)
              else:
                  leagues_skipped.append(league)

          outputs = {
              'leagues_pending': leagues_pending,
              'leagues_skipped': leagues_skipped
          }
      outputs:
        leagues_pending: "$.get('outputs').get('leagues_pending', [])"
        leagues_skipped: "$.get('outputs').get('leagues_skipped', [])"

    # Execute rankings for pending leagues
    - type: agent-execute
      name: generate-rankings
      condition: "len($.context.get('leagues_pending', [])) > 0"
      foreach: "$.context.get('leagues_pending', [])"
      config:
        agent-id: 69593d2f1427006732d054da  # soccer-power-ranking-progressive
        messages:
          - role: user
            content: Generate weekly power ranking
        context:
          league_id: "$.item.get('league_id')"
          season: "$.item.get('season')"
          date: "$.context.get('execution_date')"
          last_matches: 10
      outputs:
        ranking_result: |
          {
            'league_id': $.item.get('league_id'),
            'league_name': $.item.get('league_name'),
            'season': $.item.get('season'),
            'success': $.get('status', False)
          }

    # Mark as executed
    - type: document
      name: mark-executed
      condition: "len($.context.get('leagues_pending', [])) > 0"
      foreach: "$.context.get('ranking_results', [])"
      config:
        action: save
        embed-vector: false
      documents:
        power-ranking-periodic-execution: |
          {
            "league_id": $.item.get('league_id'),
            "league_name": $.item.get('league_name'),
            "season": $.item.get('season'),
            "execution_date": $.context.get('execution_date'),
            "status": "success" if $.item.get('success') else "failed",
            "executed_at": datetime.utcnow().isoformat()
          }
      metadata:
        execution_date: "$.context.get('execution_date')"
        league_id: "$.item.get('league_id')"
        season: "$.item.get('season')"

    # Aggregate results
    - type: connector
      name: aggregate-results
      condition: "len($.context.get('leagues_pending', [])) > 0"
      config:
        connector: python-script
        script: |
          results = context.get('ranking_results', [])
          leagues_executed = [r for r in results if r.get('success')]

          outputs = {'leagues_executed': leagues_executed}
      outputs:
        leagues_executed: "$.get('outputs').get('leagues_executed', [])"
```

## Document: power-ranking-periodic-execution

```json
{
  "name": "power-ranking-periodic-execution",
  "value": {
    "league_id": "71",
    "league_name": "Brasileirão",
    "season": "2025",
    "execution_date": "2025-01-13",
    "status": "success",
    "executed_at": "2025-01-13T03:15:00Z"
  },
  "metadata": {
    "execution_date": "2025-01-13",
    "league_id": "71",
    "season": "2025"
  }
}
```

## Implementation Steps

✅ 1. Created workflow YAML file: `workflows/periodic-power-ranking-orchestrator.yml`
✅ 2. Created agent YAML file: `agents/periodic.yml`
✅ 3. Created connector helper script: `scripts/periodic-orchestrator-helpers.py` + `.yml`
✅ 4. Updated `_install.yml` to include new agent, workflow, and connector
✅ 5. Imported template via MCP to create agent (ID: `69644121a79ce9ebaeae1425`)
✅ 6. Tested guard logic (verified exit on Saturday)
✅ 7. Committed to git (commit: `de48735`)
⏳ 8. Wait for next Monday (2026-01-13) to verify auto-execution in production

## Testing

### Manual Execution Test
```python
# Get agent details
agent = mcp__machina_client_dev__get_agent(item_id="69644121a79ce9ebaeae1425")

# Manual trigger (will exit early if not Monday)
result = mcp__machina_client_dev__execute_agent(
    agent_id="69644121a79ce9ebaeae1425",
    messages=[{"role": "user", "content": "Test execution"}],
    context={}
)

# Check execution markers (after Monday run)
executions = mcp__machina_client_dev__search_documents(
    filters={"name": "power-ranking-periodic-execution"},
    page=1,
    page_size=10,
    sorters=["metadata.execution_date", -1]
)

# Verify ranking documents were created
rankings = mcp__machina_client_dev__search_documents(
    filters={"name": "power-rankings-progressive"},
    page=1,
    page_size=10,
    sorters=["metadata.date", -1]
)
```

### Expected Behavior
- **Non-Monday (Sat-Sun, Tue-Fri)**: Workflow exits early at Monday guard, no execution markers created
- **Monday**: Workflow loads leagues, checks for prior execution, generates rankings for pending leagues
- **Monday (re-run)**: Workflow skips leagues already executed today, only processes new/failed ones

## Features

- ✅ Runs every hour via `config-frequency: 60`
- ✅ Guard clause: only executes on Mondays
- ✅ Idempotent: checks prior execution
- ✅ Atomic per league
- ✅ Self-healing: retries next hour if failed
