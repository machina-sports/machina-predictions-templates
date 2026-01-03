"""
Consolidate Week-Team Combinations

Generates cartesian product of week_dates and teams_info.
Used by simulator agent to process all combinations in a single foreach loop.
"""


def consolidate_week_teams(request_data):
    """
    Generate cartesian product of week_dates and teams_info.
    
    Args:
        request_data: Dict containing:
            - week_dates: List of date strings
            - teams_info: List of team info dicts
    
    Returns:
        Dict with status, data (combinations list), and message
    """
    try:
        params = request_data.get("params", request_data)
        week_dates = params.get("week_dates", [])
        teams_info = params.get("teams_info", [])
        
        if not week_dates:
            return {
                "status": False,
                "data": {},
                "message": "No week_dates provided"
            }
        
        if not teams_info:
            return {
                "status": False,
                "data": {},
                "message": "No teams_info provided"
            }
        
        # Generate cartesian product
        combinations = []
        for week_date in week_dates:
            for team_info in teams_info:
                combinations.append({
                    "week_date": week_date,
                    "team_id": team_info.get("team_id"),
                    "team_name": team_info.get("team_name"),
                    "team_logo": team_info.get("team_logo")
                })
        
        return {
            "status": True,
            "data": {
                "combinations": combinations,
                "total_weeks": len(week_dates),
                "total_teams": len(teams_info),
                "total_combinations": len(combinations)
            },
            "message": f"Generated {len(combinations)} combinations ({len(week_dates)} weeks × {len(teams_info)} teams)"
        }
        
    except Exception as e:
        return {
            "status": False,
            "data": {},
            "message": f"Error consolidating week-team combinations: {str(e)}"
        }

