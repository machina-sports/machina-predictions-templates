# Power Ranking Recurrent Configuration

## Overview
Configure automated, recurring power ranking generation for soccer leagues. This ensures rankings are updated regularly without manual intervention.

## Available Approaches

### 1. Cron-Based Automation (Recommended)

Schedule the progressive agent to run weekly using cron jobs.

#### Setup Script
Create `/scripts/cron/weekly_power_rankings.sh`:

```bash
#!/bin/bash
# Weekly Power Rankings Update
# Runs every Monday at 2 AM

cd /path/to/machina-client-api

# Activate virtual environment
source venv/bin/activate

# Configuration
LEAGUES=("135" "39" "78" "140")  # Serie A, Premier League, Bundesliga, La Liga
SEASON="2025"
LAST_MATCHES="10"

for LEAGUE_ID in "${LEAGUES[@]}"; do
    echo "Generating power ranking for league $LEAGUE_ID..."

    python3 scripts/power_ranking_progressive.py \
        --league "$LEAGUE_ID" \
        --season "$SEASON" \
        --last-matches "$LAST_MATCHES" \
        --date "$(date +%Y-%m-%d)"

    # Small delay between leagues
    sleep 5
done

echo "Weekly power rankings update completed!"
```

#### Crontab Entry
```bash
# Edit crontab
crontab -e

# Add this line (runs every Monday at 2 AM)
0 2 * * 1 /path/to/scripts/cron/weekly_power_rankings.sh >> /var/log/power_rankings.log 2>&1

# Alternative: Run daily at 2 AM
0 2 * * * /path/to/scripts/cron/weekly_power_rankings.sh >> /var/log/power_rankings.log 2>&1
```

#### Progressive Agent Script
Create `/scripts/power_ranking_progressive.py`:

```python
#!/usr/bin/env python3
"""
Power Ranking Progressive - Single Date Calculator
Generates power rankings for a specific date.
"""

import argparse
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'server'))
from services.machina_client import MachinaClient

PROGRESSIVE_AGENT_ID = '69593d2f1427006732d054da'

def generate_progressive_ranking(league_id, season, date=None, last_matches=10):
    """Generate power ranking for a specific date."""
    if not date:
        date = datetime.now().strftime('%Y-%m-%d')

    client = MachinaClient()

    result = client.execute_agent(
        agent_id=PROGRESSIVE_AGENT_ID,
        messages=[{'role': 'user', 'content': 'Calculate current power rankings'}],
        context={
            'league_id': league_id,
            'season': season,
            'date': date,
            'last_matches': last_matches
        }
    )

    if result.get('status'):
        print(f"✓ Power ranking generated for league {league_id}, date {date}")
        return result
    else:
        print(f"✗ Failed: {result.get('message', 'Unknown error')}")
        sys.exit(1)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--league', required=True)
    parser.add_argument('--season', required=True)
    parser.add_argument('--date', help='YYYY-MM-DD (default: today)')
    parser.add_argument('--last-matches', type=int, default=10)
    args = parser.parse_args()

    generate_progressive_ranking(
        args.league,
        args.season,
        args.date,
        args.last_matches
    )
```

### 2. Celery Periodic Tasks

Use Celery Beat for scheduled tasks within the application.

#### Configuration

Add to `server/tasks/periodic.py`:

```python
from celery import Celery
from celery.schedules import crontab
from services.machina_client import MachinaClient

celery = Celery('machina-client')

@celery.task
def update_power_rankings():
    """Weekly power ranking update task."""
    leagues = [
        {'league_id': '135', 'name': 'Serie A'},
        {'league_id': '39', 'name': 'Premier League'},
        {'league_id': '78', 'name': 'Bundesliga'},
        {'league_id': '140', 'name': 'La Liga'},
    ]

    client = MachinaClient()

    for league in leagues:
        try:
            result = client.execute_agent(
                agent_id='69593d2f1427006732d054da',  # Progressive agent
                messages=[{'role': 'user', 'content': 'Calculate rankings'}],
                context={
                    'league_id': league['league_id'],
                    'season': '2025',
                    'date': datetime.now().strftime('%Y-%m-%d'),
                    'last_matches': 10
                }
            )
            print(f"✓ {league['name']} rankings updated")
        except Exception as e:
            print(f"✗ {league['name']} failed: {e}")

# Schedule configuration
celery.conf.beat_schedule = {
    'weekly-power-rankings': {
        'task': 'tasks.periodic.update_power_rankings',
        'schedule': crontab(hour=2, minute=0, day_of_week=1),  # Monday 2 AM
    },
}
```

Start Celery Beat:
```bash
celery -A server.celery_app beat --loglevel=info
```

### 3. Kubernetes CronJob

Deploy as Kubernetes CronJob for cloud environments.

#### CronJob Manifest

`k8s/power-rankings-cronjob.yaml`:

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: power-rankings-weekly
  namespace: machina-client
spec:
  # Every Monday at 2 AM
  schedule: "0 2 * * 1"
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 3
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: power-rankings
            image: machina-client-api:latest
            command:
            - /bin/bash
            - -c
            - |
              python3 scripts/power_ranking_progressive.py \
                --league 135 --season 2025 && \
              python3 scripts/power_ranking_progressive.py \
                --league 39 --season 2025 && \
              python3 scripts/power_ranking_progressive.py \
                --league 78 --season 2025
            env:
            - name: MONGO_URI
              valueFrom:
                secretKeyRef:
                  name: machina-secrets
                  key: mongo-uri
            resources:
              requests:
                memory: "512Mi"
                cpu: "250m"
              limits:
                memory: "1Gi"
                cpu: "500m"
          restartPolicy: OnFailure
```

Apply:
```bash
kubectl apply -f k8s/power-rankings-cronjob.yaml

# Monitor jobs
kubectl get cronjobs -n machina-client
kubectl get jobs -n machina-client
```

### 4. Manual Scheduling (Agent-Level)

Enable scheduling directly in the agent configuration.

#### Update Agent
```python
from services.machina_client import MachinaClient

client = MachinaClient()

# Enable scheduling on progressive agent
client.update_agent(
    agent_id='69593d2f1427006732d054da',
    config={
        'scheduled': True,
        'schedule_config': {
            'type': 'cron',
            'expression': '0 2 * * 1',  # Every Monday at 2 AM
            'timezone': 'UTC'
        },
        'schedule_context': {
            'league_id': '135',
            'season': '2025',
            'last_matches': 10
        }
    }
)
```

**Note**: Requires Machina Core scheduler service to be running.

## Multi-League Configuration

### Configuration File Approach

Create `config/power_rankings.yaml`:

```yaml
leagues:
  - league_id: "135"
    name: "Serie A"
    season: "2025"
    last_matches: 10
    enabled: true

  - league_id: "39"
    name: "Premier League"
    season: "2025"
    last_matches: 10
    enabled: true

  - league_id: "78"
    name: "Bundesliga"
    season: "2025"
    last_matches: 10
    enabled: false  # Disabled

schedule:
  frequency: "weekly"  # daily, weekly, monthly
  day_of_week: 1  # Monday (0=Sunday, 6=Saturday)
  hour: 2
  minute: 0
  timezone: "UTC"
```

### Dynamic Script

`scripts/power_ranking_multi_league.py`:

```python
#!/usr/bin/env python3
import yaml
from datetime import datetime

with open('config/power_rankings.yaml') as f:
    config = yaml.safe_load(f)

for league in config['leagues']:
    if not league.get('enabled', True):
        continue

    print(f"Processing {league['name']}...")

    # Execute progressive agent
    # ... (implementation similar to progressive script)
```

## Monitoring & Alerts

### Logging Setup
```python
import logging

logging.basicConfig(
    filename='/var/log/machina/power_rankings.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger('power_rankings')
logger.info(f"Power ranking generated: league={league_id}, date={date}")
```

### Slack Notifications
```python
import requests

def notify_slack(message, webhook_url):
    """Send notification to Slack."""
    payload = {
        'text': f'🏆 Power Rankings Update\n{message}'
    }
    requests.post(webhook_url, json=payload)

# Usage
notify_slack(
    f"✓ {league_name} rankings updated for {date}",
    SLACK_WEBHOOK_URL
)
```

### Health Checks
```bash
#!/bin/bash
# Check if power rankings were updated in last 7 days

MONGO_URI="mongodb://localhost:27017/machina"
LEAGUE_ID="135"

LAST_UPDATE=$(mongo $MONGO_URI --quiet --eval \
  "db.documents.find({
    'name': 'power-rankings-progressive',
    'metadata.league_id': '$LEAGUE_ID'
  }).sort({created: -1}).limit(1).pretty()" \
  | grep created | awk '{print $3}')

# Alert if older than 7 days
# ... implementation
```

## Best Practices

1. **Error Handling**: Always include try-catch blocks and logging
2. **Monitoring**: Set up alerts for failed executions
3. **Data Validation**: Verify fixtures are synced before calculating rankings
4. **Resource Management**: Limit concurrent league processing
5. **Backup Strategy**: Store rankings in both primary DB and backup location

## Troubleshooting

### Issue: Rankings not updating
**Solution**: Check if fixtures are synced for the league/season

### Issue: Cron job failing
**Solution**: Check logs, verify Python environment, check permissions

### Issue: High memory usage
**Solution**: Process leagues sequentially instead of parallel, increase resources

## Next Steps

1. Choose an automation approach based on your infrastructure
2. Test the scheduled execution manually first
3. Monitor logs for the first few automated runs
4. Set up alerts for failures
5. Document the chosen approach in your deployment guide

## Related Documentation
- [Power Ranking Retroactive](../skills/power-ranking-retroactive.md)
- [Celery Configuration](../architecture/celery-setup.md)
- [Kubernetes Deployments](../architecture/kubernetes-deployments.md)