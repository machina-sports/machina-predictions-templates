#!/usr/bin/env python3
"""
Periodic Power Ranking Orchestrator Helper Functions

Provides utility functions for the periodic power ranking orchestrator workflow:
- Monday detection
- Idempotency checks via execution markers
- Result aggregation
"""

from datetime import datetime


def check_if_monday(request_data: dict) -> dict:
    """
    Check if today is Monday.

    Args:
        request_data: Request data (not used, but required for connector signature)

    Returns:
        dict: Connector response with status, data, and message
    """
    try:
        now = datetime.utcnow()
        execution_date = now.strftime('%Y-%m-%d')
        is_monday = now.weekday() == 0

        day_name = now.strftime('%A')

        return {
            'status': True,
            'data': {
                'execution_date': execution_date,
                'is_monday': is_monday,
                'should_execute': is_monday
            },
            'message': f'Today is {day_name} ({execution_date}). Execute: {is_monday}'
        }
    except Exception as e:
        return {
            'status': False,
            'data': {},
            'message': f'Error checking day: {str(e)}'
        }


def filter_pending_leagues(request_data: dict) -> dict:
    """
    Filter leagues that haven't been executed today based on search results.

    This function receives pre-fetched execution documents and filters
    leagues that don't have successful executions.

    Args:
        request_data: Must contain params with:
            - leagues: List[dict] with league_id, season, league_name
            - execution_documents: List[dict] of existing executions

    Returns:
        dict: Connector response with status, data, and message
    """
    try:
        if isinstance(request_data, str):
            import json
            request_data = json.loads(request_data)

        params = request_data.get('params', request_data)
        leagues = params.get('leagues', [])
        execution_documents = params.get('execution_documents', [])

        # Build set of executed (league_id, season) tuples
        executed_keys = set()
        for doc in execution_documents:
            value = doc.get('value', {})
            metadata = doc.get('metadata', {})
            if value.get('status') == 'success':
                league_id = metadata.get('league_id') or value.get('league_id')
                season = metadata.get('season') or value.get('season')
                if league_id and season:
                    executed_keys.add((str(league_id), str(season)))

        leagues_pending = []
        leagues_skipped = []

        for league in leagues:
            league_key = (str(league.get('league_id')), str(league.get('season')))
            if league_key in executed_keys:
                leagues_skipped.append(league)
            else:
                leagues_pending.append(league)

        message = f'Pending: {len(leagues_pending)}, Skipped: {len(leagues_skipped)}'

        return {
            'status': True,
            'data': {
                'leagues_pending': leagues_pending,
                'leagues_skipped': leagues_skipped
            },
            'message': message
        }
    except Exception as e:
        return {
            'status': False,
            'data': {},
            'message': f'Error filtering leagues: {str(e)}'
        }


def aggregate_results(request_data: dict) -> dict:
    """
    Aggregate ranking results to identify successful executions.

    Args:
        request_data: Must contain params with:
            - ranking_results: List[dict] with success flag per league

    Returns:
        dict: Connector response with status, data, and message
    """
    try:
        if isinstance(request_data, str):
            import json
            request_data = json.loads(request_data)

        params = request_data.get('params', request_data)
        results = params.get('ranking_results', [])
        leagues_executed = [r for r in results if r.get('success')]

        message = f'Successfully executed: {len(leagues_executed)} of {len(results)} leagues'

        return {
            'status': True,
            'data': {
                'leagues_executed': leagues_executed
            },
            'message': message
        }
    except Exception as e:
        return {
            'status': False,
            'data': {},
            'message': f'Error aggregating results: {str(e)}'
        }
