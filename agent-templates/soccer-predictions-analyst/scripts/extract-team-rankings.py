"""
Extract specific team rankings from power-rankings-progressive document.

Given a power ranking document (containing all teams) and team IDs,
extracts the individual rankings for home and away teams.
If a team is not found, uses the average of all teams as fallback.
"""

from typing import Dict, Any, List


def extract_team_rankings(request_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract home and away team rankings from power rankings document.
    Uses average ranking as fallback for missing teams.
    
    Args:
        request_data: Contains power_rankings_doc, home_team_id, away_team_id,
                     home_team_name (optional), away_team_name (optional)
        
    Returns:
        Dictionary with status, data (home_ranking, away_ranking), and message
    """
    try:
        params = request_data.get('params', request_data)
        
        power_rankings_doc = params.get('power_rankings_doc')
        home_team_id = str(params.get('home_team_id', ''))
        away_team_id = str(params.get('away_team_id', ''))
        home_team_name = params.get('home_team_name', f'Team {home_team_id}')
        away_team_name = params.get('away_team_name', f'Team {away_team_id}')
        
        if not power_rankings_doc:
            return {
                "status": False,
                "data": {
                    "home_ranking": None,
                    "away_ranking": None
                },
                "message": "No power rankings document provided"
            }
        
        if not home_team_id or not away_team_id:
            return {
                "status": False,
                "data": {
                    "home_ranking": None,
                    "away_ranking": None
                },
                "message": f"Invalid team IDs: home={home_team_id}, away={away_team_id}"
            }
        
        # Extract rankings arrays from document (home/away specific)
        value = power_rankings_doc.get('value', {})
        rankings_home = value.get('rankings_home', [])
        rankings_away = value.get('rankings_away', [])
        rankings_total = value.get('rankings_total', [])
        
        if not rankings_home or not rankings_away:
            return {
                "status": False,
                "data": {
                    "home_ranking": None,
                    "away_ranking": None
                },
                "message": "No home/away rankings found in document"
            }
        
        # Find home team ranking (from rankings_home)
        home_ranking = None
        for team in rankings_home:
            if str(team.get('team_id', '')) == home_team_id:
                home_ranking = team
                break
        
        # Find away team ranking (from rankings_away)
        away_ranking = None
        for team in rankings_away:
            if str(team.get('team_id', '')) == away_team_id:
                away_ranking = team
                break
        
        # Calculate average if needed (using total rankings for average)
        used_average = []
        
        if not home_ranking or not away_ranking:
            # Calculate average ranking inline from total rankings
            numerical_fields = [
                'attack_strength', 'defense_strength', 'form_rating',
                'home_advantage', 'recent_goals_scored', 'recent_goals_conceded',
                'win_rate', 'draw_rate', 'loss_rate', 'points_per_game',
                'goals_for_per_game', 'goals_against_per_game', 'goal_difference',
                'power_rating', 'offensive_rating', 'defensive_rating',
                'expected_goals_for', 'expected_goals_against',
                'breakdown.attack_score', 'breakdown.defense_score', 'breakdown.outcome_score',
                'metrics.clean_sheet_rate', 'metrics.clean_sheets', 'metrics.concede_rate',
                'metrics.draws', 'metrics.failed_to_score', 'metrics.games',
                'metrics.goal_difference', 'metrics.goals_against', 'metrics.goals_for',
                'metrics.goals_per_game', 'metrics.losses', 'metrics.points_per_game',
                'metrics.scoring_rate', 'metrics.win_rate', 'metrics.wins',
                'power_score', 'rank'
            ]
            
            avg_ranking = {}
            for field_path in numerical_fields:
                values = []
                for team in rankings_total:
                    # Handle nested fields
                    current_value = team
                    for part in field_path.split('.'):
                        if isinstance(current_value, dict):
                            current_value = current_value.get(part)
                        else:
                            current_value = None
                            break
                    
                    if current_value is not None and isinstance(current_value, (int, float)):
                        values.append(current_value)
                
                if values:
                    avg_ranking[field_path] = sum(values) / len(values)
            
            # Use average for missing teams
            if not home_ranking:
                home_ranking = {
                    'team_id': home_team_id,
                    'team_name': home_team_name,
                    'is_average': True,
                    **avg_ranking
                }
                used_average.append(f"home ({home_team_name})")
            
            if not away_ranking:
                away_ranking = {
                    'team_id': away_team_id,
                    'team_name': away_team_name,
                    'is_average': True,
                    **avg_ranking
                }
                used_average.append(f"away ({away_team_name})")
        
        # Build message
        if used_average:
            message = f"Rankings extracted with average fallback for: {', '.join(used_average)}"
        else:
            message = f"Rankings extracted successfully for teams {home_team_id} and {away_team_id}"
        
        return {
            "status": True,
            "data": {
                "home_ranking": home_ranking,
                "away_ranking": away_ranking,
                "used_average": bool(used_average)
            },
            "message": message
        }
        
    except Exception as e:
        return {
            "status": False,
            "data": {
                "home_ranking": None,
                "away_ranking": None
            },
            "message": f"Error extracting team rankings: {str(e)}"
        }

