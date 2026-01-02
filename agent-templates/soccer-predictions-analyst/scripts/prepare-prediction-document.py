"""
Prepare soccer prediction document for storage.

Transforms forecast output and simulation results into the final prediction structure
compatible with the analyst frontend.
"""

from datetime import datetime
from typing import Dict, Any


def prepare_prediction_document(request_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Prepare complete prediction document from forecast and simulation results.
    
    Args:
        request_data: Contains forecast_output, simulation_results, and event metadata
        
    Returns:
        Dictionary with status, data (document + metadata), and message
    """
    try:
        params = request_data.get('params', request_data)
        
        # Extract inputs
        forecast_output = params.get('forecast_output', {})
        simulation_results = params.get('simulation_results', {})
        event_code = params.get('eventCode', '')
        home_team_name = params.get('home_team_name', '')
        away_team_name = params.get('away_team_name', '')
        league_name = params.get('league_name', '')
        league_id = params.get('league_id', '')
        match_date = params.get('match_date', '')
        
        # Validate required fields
        if not all([event_code, home_team_name, away_team_name, match_date]):
            raise ValueError("Missing required event metadata")
        
        if not forecast_output or not simulation_results:
            raise ValueError("Missing forecast_output or simulation_results")
        
        # Extract year from match_date
        match_year = datetime.fromisoformat(match_date[:10]).year
        
        # Build matchup string
        matchup = f"{home_team_name} vs {away_team_name}"
        
        # Build prediction document
        document = {
            'title': f"{matchup} - AI Forecast",
            'fixture_id': str(event_code),
            'matchup': matchup,
            'home_team': home_team_name,
            'away_team': away_team_name,
            'league': league_name,
            'season': str(match_year),
            'match_date': match_date,
            'prediction': {
                'home_win_probability': simulation_results.get('home_win_prob', 0),
                'away_win_probability': simulation_results.get('away_win_prob', 0),
                'draw_probability': simulation_results.get('draw_prob', 0),
                'most_likely_score': simulation_results.get('most_likely_score', '0-0'),
                'expected_total_goals': simulation_results.get('expected_total_goals', 0),
                'over_2_5_probability': simulation_results.get('over_2_5_prob', 0),
                'under_2_5_probability': simulation_results.get('under_2_5_prob', 0),
                'confidence': forecast_output.get('confidence', 0.5),
                'rationale_compact': forecast_output.get('rationale_compact', [])
            },
            'analysis_components': {
                'statistical_baseline': {
                    'home_win_prob': simulation_results.get('home_win_prob', 0),
                    'away_win_prob': simulation_results.get('away_win_prob', 0),
                    'draw_prob': simulation_results.get('draw_prob', 0),
                    'home_xg_baseline': forecast_output.get('home_expected_goals', 0),
                    'away_xg_baseline': forecast_output.get('away_expected_goals', 0),
                    'data_quality_score': forecast_output.get('confidence', 0.5),
                    'rationale': forecast_output.get('rationale', '')
                },
                'ranking_adjustment': forecast_output.get('tactical_factors', {}),
                'simulation_params': {
                    'home_expected_goals': forecast_output.get('home_expected_goals'),
                    'away_expected_goals': forecast_output.get('away_expected_goals'),
                    'variance_multiplier': forecast_output.get('variance_multiplier', 1.0)
                },
                'simulation_results_summary': {
                    'simulations_run': 10000,
                    'method': 'dixon_coles_poisson'
                }
            },
            'power_ranking_context': forecast_output.get('power_ranking_context', {}),
            'confidence': forecast_output.get('confidence', 0.5),
            'abstain_recommended': forecast_output.get('abstain', False),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Build metadata
        metadata = {
            'eventCode': event_code,
            'home_team': home_team_name,
            'away_team': away_team_name,
            'league': league_id,
            'season': str(match_year),
            'match_date': match_date,
            'confidence': forecast_output.get('confidence', 0.5),
            'abstain': forecast_output.get('abstain', False),
            'document_type': 'prediction',
            'phase': 'forecasting'
        }
        
        return {
            "status": True,
            "data": {
                'document': document,
                'metadata': metadata
            },
            "message": "Prediction document prepared successfully"
        }
        
    except Exception as e:
        return {
            "status": False,
            "data": {},
            "message": f"Error preparing prediction document: {str(e)}"
        }

