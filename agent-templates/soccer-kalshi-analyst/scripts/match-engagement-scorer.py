from datetime import datetime, timedelta
import json


# --- League tier scores ---
LEAGUE_TIERS = {
    "39": 30,     # EPL
    "2": 28,      # Champions League
    "140": 27,    # La Liga
    "135": 25.5,  # Serie A
    "78": 24,     # Bundesliga
    "71": 20,     # Brasileirao
    "94": 18,     # Liga Portugal
}

LEAGUE_NAMES = {
    "39": "EPL",
    "2": "Champions League",
    "140": "La Liga",
    "135": "Serie A",
    "78": "Bundesliga",
    "71": "Brasileirao",
    "94": "Liga Portugal",
}

# --- Branded teams (Tier 1 = 20pts, Tier 2 = 10pts) ---
BRANDED_TEAMS_TIER1 = {
    # EPL
    "Manchester United", "Liverpool", "Arsenal", "Chelsea", "Manchester City", "Tottenham",
    # La Liga
    "Real Madrid", "Barcelona", "Atletico Madrid",
    # Serie A
    "Juventus", "AC Milan", "Inter Milan", "Inter",
    # Bundesliga
    "Bayern Munich", "Bayern München", "Borussia Dortmund",
    # Champions League / global brands
    "Paris Saint-Germain", "Paris Saint Germain", "PSG",
    # Brasileirao
    "Flamengo", "Corinthians", "Palmeiras", "São Paulo", "Sao Paulo",
}

BRANDED_TEAMS_TIER2 = {
    # EPL
    "Newcastle", "Newcastle United", "Aston Villa", "West Ham", "West Ham United",
    # La Liga
    "Sevilla", "Real Betis", "Athletic Bilbao", "Athletic Club", "Valencia", "Villarreal",
    # Serie A
    "Napoli", "AS Roma", "Roma", "Lazio", "Fiorentina", "Atalanta",
    # Bundesliga
    "Bayer Leverkusen", "RB Leipzig", "Eintracht Frankfurt",
    # Liga Portugal
    "Benfica", "Porto", "FC Porto", "Sporting CP", "Sporting",
    # Brasileirao
    "Santos", "Grêmio", "Gremio", "Internacional", "Atlético Mineiro", "Atletico Mineiro",
    "Cruzeiro", "Botafogo", "Vasco da Gama", "Fluminense",
}

# --- Derby / rivalry pairs ---
DERBIES = [
    # EPL
    ("Manchester United", "Manchester City"),
    ("Manchester United", "Liverpool"),
    ("Arsenal", "Tottenham"),
    ("Liverpool", "Everton"),
    ("Chelsea", "Tottenham"),
    ("Chelsea", "Arsenal"),
    ("Newcastle United", "Sunderland"),
    ("Aston Villa", "Wolverhampton"),
    ("Aston Villa", "Birmingham"),
    # La Liga
    ("Real Madrid", "Barcelona"),
    ("Real Madrid", "Atletico Madrid"),
    ("Barcelona", "Atletico Madrid"),
    ("Sevilla", "Real Betis"),
    ("Athletic Bilbao", "Real Sociedad"),
    ("Athletic Club", "Real Sociedad"),
    ("Valencia", "Villarreal"),
    # Serie A
    ("AC Milan", "Inter Milan"),
    ("AC Milan", "Inter"),
    ("Juventus", "Inter Milan"),
    ("Juventus", "Inter"),
    ("Juventus", "AC Milan"),
    ("AS Roma", "Lazio"),
    ("Roma", "Lazio"),
    ("Napoli", "Juventus"),
    # Bundesliga
    ("Bayern Munich", "Borussia Dortmund"),
    ("Bayern München", "Borussia Dortmund"),
    ("Borussia Dortmund", "Schalke 04"),
    # Liga Portugal
    ("Benfica", "Porto"),
    ("Benfica", "FC Porto"),
    ("Benfica", "Sporting CP"),
    ("Benfica", "Sporting"),
    ("Porto", "Sporting CP"),
    ("FC Porto", "Sporting CP"),
    ("Porto", "Sporting"),
    ("FC Porto", "Sporting"),
    # Brasileirao
    ("Flamengo", "Fluminense"),
    ("Flamengo", "Vasco da Gama"),
    ("Corinthians", "Palmeiras"),
    ("Corinthians", "São Paulo"),
    ("Corinthians", "Sao Paulo"),
    ("São Paulo", "Palmeiras"),
    ("Sao Paulo", "Palmeiras"),
    ("Grêmio", "Internacional"),
    ("Gremio", "Internacional"),
    ("Atlético Mineiro", "Cruzeiro"),
    ("Atletico Mineiro", "Cruzeiro"),
    ("Santos", "Corinthians"),
    ("Santos", "São Paulo"),
    ("Santos", "Sao Paulo"),
    ("Botafogo", "Flamengo"),
    ("Botafogo", "Fluminense"),
    ("Botafogo", "Vasco da Gama"),
    # Champions League cross-border
    ("Real Madrid", "Manchester City"),
    ("Barcelona", "Paris Saint-Germain"),
    ("Liverpool", "Real Madrid"),
    ("Bayern Munich", "Real Madrid"),
    ("Bayern München", "Real Madrid"),
]


def _normalize_team_name(name):
    """Normalize team name for matching."""
    if not name:
        return ""
    return name.strip()


def _team_brand_score(team_name):
    """Return brand score for a team."""
    name = _normalize_team_name(team_name)
    if name in BRANDED_TEAMS_TIER1:
        return 20
    if name in BRANDED_TEAMS_TIER2:
        return 10
    return 0


def _is_derby(home_name, away_name):
    """Check if two teams form a known derby/rivalry."""
    h = _normalize_team_name(home_name)
    a = _normalize_team_name(away_name)
    for t1, t2 in DERBIES:
        if (h == t1 and a == t2) or (h == t2 and a == t1):
            return True
    return False


def _score_match(event):
    """Score a single match for engagement potential."""
    value = event.get('value', event) if isinstance(event, dict) else {}
    if not isinstance(value, dict):
        value = {}

    # Extract league info
    league_id = str(value.get('league_id', value.get('sport:league_id', '')))
    league_name = value.get('league_name', value.get('sport:league_name', LEAGUE_NAMES.get(league_id, 'Unknown')))

    # Extract team names
    competitors = value.get('sport:competitors', [])
    home_name = ""
    away_name = ""
    for c in (competitors if isinstance(competitors, list) else []):
        if not isinstance(c, dict):
            continue
        if c.get('sport:qualifier') == 'home':
            home_name = c.get('schema:name', c.get('name', ''))
        elif c.get('sport:qualifier') == 'away':
            away_name = c.get('schema:name', c.get('name', ''))

    # Calculate score
    league_score = LEAGUE_TIERS.get(league_id, 10)
    home_brand = _team_brand_score(home_name)
    away_brand = _team_brand_score(away_name)
    derby_bonus = 25 if _is_derby(home_name, away_name) else 0
    both_branded_bonus = 5 if (home_brand > 0 and away_brand > 0) else 0

    total = league_score + home_brand + away_brand + derby_bonus + both_branded_bonus

    return {
        "total_score": total,
        "league_id": league_id,
        "league_name": league_name,
        "home_team": home_name,
        "away_team": away_name,
        "breakdown": {
            "league_tier": league_score,
            "home_brand": home_brand,
            "away_brand": away_brand,
            "derby_bonus": derby_bonus,
            "both_branded_bonus": both_branded_bonus
        }
    }


def check_execution_window(request_data):
    """
    Daily guard: check for previo-daily-execution marker for today.
    Returns whether we should proceed with execution.

    Parameters:
        existing_markers: List of previo-daily-execution documents found
    """
    try:
        if isinstance(request_data, str):
            try:
                request_data = json.loads(request_data)
            except Exception:
                pass
        if not isinstance(request_data, dict):
            request_data = {}

        params = request_data.get('params', request_data)
        if not isinstance(params, dict):
            params = {}

        existing_markers = params.get('existing_markers', [])
        if not isinstance(existing_markers, list):
            existing_markers = []

        today_str = datetime.utcnow().strftime('%Y-%m-%d')

        already_ran = False
        for marker in existing_markers:
            marker_val = marker.get('value', marker) if isinstance(marker, dict) else {}
            if isinstance(marker_val, dict):
                marker_date = marker_val.get('execution_date', '')
                if marker_date == today_str:
                    already_ran = True
                    break

        return {
            "status": True,
            "data": {
                "should_execute": not already_ran,
                "today": today_str,
                "already_ran": already_ran
            },
            "message": f"Daily guard: {'already ran today, skipping' if already_ran else 'proceeding with execution'}"
        }

    except Exception as e:
        return {
            "status": False,
            "data": {"error": str(e), "should_execute": False},
            "message": f"Execution window check failed: {str(e)}"
        }


def score_matches(request_data):
    """
    Score fixtures by engagement potential, apply league diversity (max 2 per league),
    and return top 5 matches.

    Parameters:
        fixtures: List of sport:Event documents
        max_per_league: Max matches per league (default: 2)
        top_n: Number of matches to return (default: 5)
    """
    try:
        if isinstance(request_data, str):
            try:
                request_data = json.loads(request_data)
            except Exception:
                pass
        if not isinstance(request_data, dict):
            request_data = {}

        params = request_data.get('params', request_data)
        if not isinstance(params, dict):
            params = {}

        fixtures = params.get('fixtures', [])
        max_per_league = params.get('max_per_league', 2)
        top_n = params.get('top_n', 5)

        if not isinstance(fixtures, list):
            fixtures = []

        # Score all matches
        scored = []
        for fixture in fixtures:
            value = fixture.get('value', fixture) if isinstance(fixture, dict) else {}
            metadata = fixture.get('metadata', {}) if isinstance(fixture, dict) else {}
            event_code = metadata.get('event_code', value.get('event_code', ''))

            score_info = _score_match(fixture)
            scored.append({
                "event_code": event_code,
                "fixture": fixture,
                **score_info
            })

        # Sort by total_score descending
        scored.sort(key=lambda x: x['total_score'], reverse=True)

        # Apply league diversity: greedy selection, max N per league
        selected = []
        league_counts = {}
        for match in scored:
            lid = match['league_id']
            if league_counts.get(lid, 0) >= max_per_league:
                continue
            selected.append(match)
            league_counts[lid] = league_counts.get(lid, 0) + 1
            if len(selected) >= top_n:
                break

        # Build output
        selected_events = []
        for s in selected:
            selected_events.append({
                "event_code": s['event_code'],
                "home_team": s['home_team'],
                "away_team": s['away_team'],
                "league_name": s['league_name'],
                "league_id": s['league_id'],
                "total_score": s['total_score'],
                "breakdown": s['breakdown']
            })

        return {
            "status": True,
            "data": {
                "selected_matches": selected_events,
                "selected_count": len(selected_events),
                "total_fixtures_scored": len(scored),
                "league_distribution": league_counts
            },
            "message": f"Selected {len(selected_events)} matches from {len(scored)} fixtures"
        }

    except Exception as e:
        return {
            "status": False,
            "data": {"error": str(e), "selected_matches": []},
            "message": f"Match scoring failed: {str(e)}"
        }


def filter_already_processed(request_data):
    """
    Remove matches that already have previo-match-execution markers.

    Parameters:
        selected_matches: List of selected match objects (from score_matches)
        existing_markers: List of previo-match-execution documents
    """
    try:
        if isinstance(request_data, str):
            try:
                request_data = json.loads(request_data)
            except Exception:
                pass
        if not isinstance(request_data, dict):
            request_data = {}

        params = request_data.get('params', request_data)
        if not isinstance(params, dict):
            params = {}

        selected_matches = params.get('selected_matches', [])
        existing_markers = params.get('existing_markers', [])

        if not isinstance(selected_matches, list):
            selected_matches = []
        if not isinstance(existing_markers, list):
            existing_markers = []

        # Build set of already-processed event codes
        processed_codes = set()
        for marker in existing_markers:
            if isinstance(marker, dict):
                val = marker.get('value', marker)
                if isinstance(val, dict):
                    ec = val.get('event_code', '')
                    if ec:
                        processed_codes.add(str(ec))
                meta = marker.get('metadata', {})
                if isinstance(meta, dict):
                    ec = meta.get('event_code', '')
                    if ec:
                        processed_codes.add(str(ec))

        # Filter out already processed
        remaining = [m for m in selected_matches if str(m.get('event_code', '')) not in processed_codes]
        filtered_count = len(selected_matches) - len(remaining)

        return {
            "status": True,
            "data": {
                "remaining_matches": remaining,
                "remaining_count": len(remaining),
                "filtered_count": filtered_count,
                "processed_codes": list(processed_codes)
            },
            "message": f"{len(remaining)} matches remaining after filtering {filtered_count} already processed"
        }

    except Exception as e:
        return {
            "status": False,
            "data": {"error": str(e), "remaining_matches": []},
            "message": f"Filter already processed failed: {str(e)}"
        }


def aggregate_orchestrator_results(request_data):
    """
    Summarize daily orchestration results.

    Parameters:
        selected_matches: List of selected match objects
        prediction_results: List of prediction agent results
        social_media_results: List of social media agent results
        video_retry_results: List of video retry results (optional)
    """
    try:
        if isinstance(request_data, str):
            try:
                request_data = json.loads(request_data)
            except Exception:
                pass
        if not isinstance(request_data, dict):
            request_data = {}

        params = request_data.get('params', request_data)
        if not isinstance(params, dict):
            params = {}

        selected_matches = params.get('selected_matches', [])
        prediction_results = params.get('prediction_results', [])
        social_media_results = params.get('social_media_results', [])
        video_retry_results = params.get('video_retry_results', [])

        if not isinstance(selected_matches, list):
            selected_matches = []
        if not isinstance(prediction_results, list):
            prediction_results = []
        if not isinstance(social_media_results, list):
            social_media_results = []
        if not isinstance(video_retry_results, list):
            video_retry_results = []

        summary = {
            "total_matches_selected": len(selected_matches),
            "predictions_attempted": len(prediction_results),
            "social_media_attempted": len(social_media_results),
            "video_retries_attempted": len(video_retry_results),
            "matches": [],
            "execution_timestamp": datetime.utcnow().isoformat()
        }

        for match in selected_matches:
            summary["matches"].append({
                "event_code": match.get('event_code', ''),
                "home_team": match.get('home_team', ''),
                "away_team": match.get('away_team', ''),
                "league_name": match.get('league_name', ''),
                "engagement_score": match.get('total_score', 0)
            })

        return {
            "status": True,
            "data": summary,
            "message": f"Orchestrator summary: {len(selected_matches)} matches selected, {len(prediction_results)} predictions, {len(social_media_results)} social media runs"
        }

    except Exception as e:
        return {
            "status": False,
            "data": {"error": str(e)},
            "message": f"Aggregation failed: {str(e)}"
        }
