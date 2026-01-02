"""
Extract specific team rankings from power-rankings-progressive document.

Given a power ranking document (containing all teams) and team IDs,
extracts the individual rankings for home and away teams.
"""

from typing import Dict, Any, Optional


def extract_team_rankings(request_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract home and away team rankings from power rankings document.
    
    Args:
        request_data: Contains power_rankings_doc, home_team_id, away_team_id
        
    Returns:
        Dictionary with status, data (home_ranking, away_ranking), and message
    """
    try:
        params = request_data.get('params', request_data)
        
        power_rankings_doc = params.get('power_rankings_doc')
        home_team_id = str(params.get('home_team_id', ''))
        away_team_id = str(params.get('away_team_id', ''))
        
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
        
        # Extract rankings array from document
        value = power_rankings_doc.get('value', {})
        rankings = value.get('rankings', [])
        
        if not rankings:
            return {
                "status": False,
                "data": {
                    "home_ranking": None,
                    "away_ranking": None
                },
                "message": "No rankings found in document"
            }
        
        # Find home team ranking
        home_ranking = None
        for team in rankings:
            if str(team.get('team_id', '')) == home_team_id:
                home_ranking = team
                break
        
        # Find away team ranking
        away_ranking = None
        for team in rankings:
            if str(team.get('team_id', '')) == away_team_id:
                away_ranking = team
                break
        
        # Check if both teams were found
        missing = []
        if not home_ranking:
            missing.append(f"home team (ID: {home_team_id})")
        if not away_ranking:
            missing.append(f"away team (ID: {away_team_id})")
        
        if missing:
            return {
                "status": False,
                "data": {
                    "home_ranking": home_ranking,
                    "away_ranking": away_ranking
                },
                "message": f"Rankings not found for: {', '.join(missing)}"
            }
        
        return {
            "status": True,
            "data": {
                "home_ranking": home_ranking,
                "away_ranking": away_ranking
            },
            "message": f"Rankings extracted successfully for teams {home_team_id} and {away_team_id}"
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

