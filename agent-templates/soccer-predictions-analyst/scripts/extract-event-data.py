"""
Extract structured data from sport:Event documents.

This script transforms IPTC sport:Event schema into clean Python objects
for use in prediction workflows.
"""

import json


def extract_event_data(request_data):
    """
    Extract all relevant data from a sport:Event document.
    Returns in the standard pyscript pattern: {status, data, message}
    
    Input params:
        event_document: Complete MCP document with metadata and value
    
    Output data:
        home_team_id: str
        away_team_id: str
        home_team_name: str
        away_team_name: str
        league_id: str
        league_name: str
        venue_name: str
        match_date: str (ISO datetime)
        event_value: dict (original value for updates)
    """
    try:
        # Parse request_data (standard pyscript pattern)
        if isinstance(request_data, str):
            try:
                request_data = json.loads(request_data)
            except:
                pass
        
        if not isinstance(request_data, dict):
            request_data = {}
        
        # Get params from request_data
        params = request_data.get('params', request_data)
        if not isinstance(params, dict):
            params = {}
        
        # Extract event_document
        event_document = params.get('event_document', {})
        if not isinstance(event_document, dict):
            return {
                "status": False,
                "data": {},
                "message": "event_document must be a dictionary"
            }
        
        # Extract value
        value = event_document.get('value', {})
        if not isinstance(value, dict) or not value:
            return {
                "status": False,
                "data": {},
                "message": "event_document.value is empty or invalid"
            }
        
        # Extract competitors
        competitors = value.get('sport:competitors', [])
        if not isinstance(competitors, list) or not competitors:
            return {
                "status": False,
                "data": {},
                "message": "No competitors found in sport:Event"
            }
        
        home_competitor = None
        away_competitor = None
        
        for competitor in competitors:
            if not isinstance(competitor, dict):
                continue
            qualifier = competitor.get('sport:qualifier')
            if qualifier == 'home':
                home_competitor = competitor
            elif qualifier == 'away':
                away_competitor = competitor
        
        if not home_competitor:
            return {
                "status": False,
                "data": {},
                "message": "Home team not found in competitors"
            }
        
        if not away_competitor:
            return {
                "status": False,
                "data": {},
                "message": "Away team not found in competitors"
            }
        
        # Extract team IDs (from URN format: urn:apifootball:team:40)
        home_urn = home_competitor.get('@id', '')
        away_urn = away_competitor.get('@id', '')
        
        home_team_id = home_urn.split(':')[-1] if home_urn else ''
        away_team_id = away_urn.split(':')[-1] if away_urn else ''
        
        if not home_team_id:
            return {
                "status": False,
                "data": {},
                "message": f"Invalid home team ID: {home_urn}"
            }
        
        if not away_team_id:
            return {
                "status": False,
                "data": {},
                "message": f"Invalid away team ID: {away_urn}"
            }
        
        # Extract team names
        home_team_name = home_competitor.get('name', '')
        away_team_name = away_competitor.get('name', '')
        
        if not home_team_name:
            return {
                "status": False,
                "data": {},
                "message": "Home team name is missing"
            }
        
        if not away_team_name:
            return {
                "status": False,
                "data": {},
                "message": "Away team name is missing"
            }
        
        # Extract competition/league
        competition = value.get('sport:competition', {})
        if not isinstance(competition, dict):
            competition = {}
        
        league_urn = competition.get('@id', '')
        league_id = league_urn.split(':')[-1] if league_urn else ''
        league_name = competition.get('name', '')
        
        if not league_id:
            return {
                "status": False,
                "data": {},
                "message": f"Invalid league ID: {league_urn}"
            }
        
        if not league_name:
            return {
                "status": False,
                "data": {},
                "message": "League name is missing"
            }
        
        # Extract venue
        venue = value.get('sport:venue', {})
        if not isinstance(venue, dict):
            venue = {}
        venue_name = venue.get('name', 'Unknown')
        
        # Extract match date
        match_date = value.get('schema:startDate', '')
        if not match_date:
            return {
                "status": False,
                "data": {},
                "message": "Match date (schema:startDate) is missing"
            }
        
        # Return success with extracted data
        return {
            "status": True,
            "data": {
                "home_team_id": home_team_id,
                "away_team_id": away_team_id,
                "home_team_name": home_team_name,
                "away_team_name": away_team_name,
                "league_id": league_id,
                "league_name": league_name,
                "venue_name": venue_name,
                "match_date": match_date,
                "event_value": value
            },
            "message": "Event data extracted successfully"
        }
    
    except Exception as e:
        return {
            "status": False,
            "data": {},
            "message": f"Extraction Exception: {str(e)}"
        }
