
def calculate_forecast_params(request_data):
    """
    Main function: Calculate all forecast parameters from power rankings.

    Input structure (from Machina pyscript pattern):
    {
        'home_ranking': {...},
        'away_ranking': {...},
        'home_team_name': str,
        'away_team_name': str,
        'venue_name': str,
        'match_date': str
    }

    Returns:
    {
        'status': True,
        'data': {
            'home_expected_goals': float,
            'away_expected_goals': float,
            'variance_multiplier': float,
            'confidence': float,
            'abstain': bool,
            'tactical_factors': {...},
            'power_ranking_context': {...},
            'flags': [...]
        },
        'message': str
    }
    """
    try:
        # Extract inputs (Machina pattern)
        params = request_data.get("params", request_data)

        home_ranking = params.get("home_ranking", {})
        away_ranking = params.get("away_ranking", {})
        venue_name = params.get("venue_name", "")

        # Validate inputs
        if not home_ranking or not away_ranking:
            return {
                "status": False,
                "data": {},
                "message": "Missing home_ranking or away_ranking",
            }

        # PHASE 1: Calculate baseline xG (INLINED)
        # Extract team metrics
        home_power_score = home_ranking.get("power_score", 0.5)
        home_goals_per_game = home_ranking.get("metrics", {}).get("goals_per_game", 1.0)
        home_attack_score = home_ranking.get("breakdown", {}).get("attack_score", 0.5)
        home_defense_score = home_ranking.get("breakdown", {}).get("defense_score", 0.5)
        
        away_power_score = away_ranking.get("power_score", 0.5)
        away_goals_per_game = away_ranking.get("metrics", {}).get("goals_per_game", 1.0)
        away_attack_score = away_ranking.get("breakdown", {}).get("attack_score", 0.5)
        away_defense_score = away_ranking.get("breakdown", {}).get("defense_score", 0.5)
        
        # Home baseline (attack vs away defense)
        home_baseline = (
            home_power_score * 2.5 + home_goals_per_game * 0.7
        ) * home_attack_score * (1.0 - away_defense_score * 0.4)

        # Away baseline (attack vs home defense)
        away_baseline = (
            away_power_score * 2.5 + away_goals_per_game * 0.7
        ) * away_attack_score * (1.0 - home_defense_score * 0.4)

        # PHASE 2: Apply tactical adjustments

        # Home advantage (INLINED)
        elite_venues = [
            "maracanã",
            "maracana",
            "allianz parque",
            "neo quimica arena",
            "morumbi",
            "morumbis",
            "mineirão",
            "mineirao",
            "arena do grêmio",
            "arena do gremio",
            "fonte nova",
        ]
        venue_lower = venue_name.lower() if venue_name else ""
        home_advantage = (
            0.4 if any(elite in venue_lower for elite in elite_venues) else 0.3
        )
        home_baseline += home_advantage

        # Form adjustments (INLINED)
        home_win_rate = home_ranking.get("metrics", {}).get("win_rate", 0.5)
        away_win_rate = away_ranking.get("metrics", {}).get("win_rate", 0.5)

        # Home form
        if home_win_rate >= 0.7:
            home_form_class, home_form_adj = "excellent", 0.1
        elif home_win_rate >= 0.5:
            home_form_class, home_form_adj = "good", 0.0
        elif home_win_rate >= 0.3:
            home_form_class, home_form_adj = "average", 0.0
        else:
            home_form_class, home_form_adj = "poor", -0.1

        # Away form
        if away_win_rate >= 0.7:
            away_form_class, away_form_adj = "excellent", 0.1
        elif away_win_rate >= 0.5:
            away_form_class, away_form_adj = "good", 0.0
        elif away_win_rate >= 0.3:
            away_form_class, away_form_adj = "average", 0.0
        else:
            away_form_class, away_form_adj = "poor", -0.1

        home_baseline += home_form_adj
        away_baseline += away_form_adj

        # Ranking differential adjustment
        home_power = home_ranking.get("power_score", 0.5)
        away_power = away_ranking.get("power_score", 0.5)
        power_diff = abs(home_power - away_power)

        if power_diff > 0.3:
            # Large gap: multiply underdog by 0.9
            if home_power < away_power:
                home_baseline *= 0.9
            else:
                away_baseline *= 0.9
        elif power_diff > 0.15:
            # Moderate gap: multiply underdog by 0.95
            if home_power < away_power:
                home_baseline *= 0.95
            else:
                away_baseline *= 0.95

        # PHASE 3: Calculate variance and confidence (INLINED)
        # Variance
        variance = 1.0
        home_gd = abs(home_ranking.get("metrics", {}).get("goal_difference", 0))
        away_gd = abs(away_ranking.get("metrics", {}).get("goal_difference", 0))
        if home_gd > 10 or away_gd > 10:
            variance *= 1.1
        if power_diff < 0.05:
            variance *= 1.15
        variance = min(variance, 2.0)

        # Confidence
        home_games = home_ranking.get("metrics", {}).get("games", 10)
        away_games = away_ranking.get("metrics", {}).get("games", 10)
        base_confidence = min(home_games, away_games) / 10.0
        if power_diff > 0.4:
            base_confidence *= 0.9
        confidence = max(0.3, min(base_confidence, 0.95))

        # PHASE 4: Determine abstention (INLINED)
        abstain = False
        if home_games < 5 or away_games < 5:
            abstain = True
        elif power_diff > 0.5:
            abstain = True
        elif not home_ranking.get("power_score") or not away_ranking.get("power_score"):
            abstain = True

        # Generate flags (INLINED)
        flags = []
        if min(home_games, away_games) < 10:
            flags.append("low_sample_size")
        if power_diff > 0.4:
            flags.append("extreme_mismatch")

        # Clamp xG to realistic bounds (0.3 to 4.0)
        home_xg = max(0.3, min(home_baseline, 4.0))
        away_xg = max(0.3, min(away_baseline, 4.0))

        # Build output
        result = {
            "home_expected_goals": round(home_xg, 2),
            "away_expected_goals": round(away_xg, 2),
            "variance_multiplier": round(variance, 2),
            "correlation_rho": -0.12,  # Dixon-Coles correlation for soccer
            "confidence": round(confidence, 2),
            "abstain": abstain,
            "tactical_factors": {
                "home_advantage": home_advantage,
                "form_impact_home": home_form_adj,
                "form_impact_away": away_form_adj,
                "ranking_differential": round(power_diff, 4),
            },
            "power_ranking_context": {
                "home_power_score": round(home_power, 4),
                "away_power_score": round(away_power, 4),
                "home_rank": int(home_ranking.get("rank", 0)),
                "away_rank": int(away_ranking.get("rank", 0)),
                "home_form": home_form_class,
                "away_form": away_form_class,
            },
            "flags": flags,
        }

        return {
            "status": True,
            "data": result,
            "message": f"Calculated xG: Home {home_xg:.2f}, Away {away_xg:.2f}",
        }

    except Exception as e:
        return {
            "status": False,
            "data": {},
            "message": f"Error calculating forecast params: {str(e)}",
        }
