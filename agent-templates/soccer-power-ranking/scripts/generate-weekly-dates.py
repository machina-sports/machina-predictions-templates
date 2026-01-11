"""
Generate Weekly Dates for Power Ranking Simulation

Generates a list of Mondays covering the entire span of a season's fixtures.
Used by the soccer-power-ranking-simulator agent to create progressive rankings
for each week of the competition.
"""


def generate_weekly_dates(request_data):
    """
    Generate list of Monday dates covering the season span.

    Args:
        request_data: Dict containing 'documents' (list of sport:Event documents)

    Returns:
        Dict with status, data (week_dates list), and message
    """
    try:
        from datetime import datetime, timedelta
        
        params = request_data.get("params", request_data)
        documents = params.get("documents", [])

        if not documents:
            return {
                "status": False,
                "data": {"week_dates": [], "total_weeks": 0},
                "message": "No documents provided",
            }

        # Extract all match dates from sport:Event documents
        match_dates = []
        for doc in documents:
            value = doc.get("value", {})

            # FILTER: Only process finished matches
            status = value.get("sport:status", "")
            if status != "FT":
                continue

            start_date_str = value.get("schema:startDate")

            if start_date_str:
                try:
                    # Parse ISO format date (e.g., "2025-04-17T19:00:00+00:00")
                    if "T" in start_date_str:
                        match_date = datetime.fromisoformat(
                            start_date_str.replace("Z", "+00:00")
                        )
                    else:
                        match_date = datetime.strptime(start_date_str, "%Y-%m-%d")

                    match_dates.append(match_date.date())
                except (ValueError, AttributeError):
                    continue

        if not match_dates:
            return {
                "status": False,
                "data": {"week_dates": [], "total_weeks": 0},
                "message": "No valid dates found in documents",
            }

        # Find min and max dates
        min_date = min(match_dates)
        max_date = max(match_dates)

        # Generate list of Mondays between min and max
        week_dates = []

        # Start from the Monday on or before min_date
        current_date = min_date
        days_until_monday = (current_date.weekday() - 0) % 7  # 0 = Monday
        first_monday = current_date - timedelta(days=days_until_monday)

        current_monday = first_monday

        # Generate Mondays until we pass max_date
        while current_monday <= max_date + timedelta(days=7):  # Add buffer week
            week_dates.append(current_monday.strftime("%Y-%m-%d"))
            current_monday += timedelta(days=7)

        return {
            "status": True,
            "data": {
                "week_dates": week_dates,
                "total_weeks": len(week_dates),
                "first_date": min_date.strftime("%Y-%m-%d"),
                "last_date": max_date.strftime("%Y-%m-%d"),
            },
            "message": f"Generated {len(week_dates)} weekly dates from {min_date} to {max_date} (finished matches only)",
        }

    except Exception as e:
        return {
            "status": False,
            "data": {"week_dates": [], "total_weeks": 0},
            "message": f"Error generating weekly dates: {str(e)}",
        }
