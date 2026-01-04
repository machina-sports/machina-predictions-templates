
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
        model_config = params.get("model_config", {})

        # Validate inputs
        if not home_ranking or not away_ranking:
            return {
                "status": False,
                "data": {},
                "message": "Missing home_ranking or away_ranking",
            }
        
        # Load xG parameters from model config (with fallback defaults)
        xg_params = model_config.get("xg_params", {})
        power_score_multiplier = xg_params.get("power_score_multiplier", 2.5)
        goals_per_game_weight = xg_params.get("goals_per_game_weight", 0.7)
        defensive_impact_factor = xg_params.get("defensive_impact_factor", 0.4)
        
        home_adv_config = xg_params.get("home_advantage", {})
        home_adv_default = home_adv_config.get("default", 0.3)
        home_adv_elite = home_adv_config.get("elite_venues", 0.4)
        
        form_adj_config = xg_params.get("form_adjustments", {})
        form_excellent_threshold = form_adj_config.get("excellent_threshold", 0.7)
        form_excellent_bonus = form_adj_config.get("excellent_bonus", 0.1)
        form_poor_threshold = form_adj_config.get("poor_threshold", 0.3)
        form_poor_penalty = form_adj_config.get("poor_penalty", -0.1)
        
        rank_diff_config = xg_params.get("ranking_differential", {})
        large_gap_threshold = rank_diff_config.get("large_gap_threshold", 0.3)
        large_gap_multiplier = rank_diff_config.get("large_gap_multiplier", 0.9)
        moderate_gap_threshold = rank_diff_config.get("moderate_gap_threshold", 0.15)
        moderate_gap_multiplier = rank_diff_config.get("moderate_gap_multiplier", 0.95)
        
        dixon_coles_config = model_config.get("dixon_coles", {})
        correlation_rho = dixon_coles_config.get("rho", -0.12)
        
        variance_config = xg_params.get("variance", {})
        variance_base = variance_config.get("base", 1.0)
        variance_high_gd_threshold = variance_config.get("high_gd_threshold", 10)
        variance_high_gd_multiplier = variance_config.get("high_gd_multiplier", 1.1)
        variance_close_threshold = variance_config.get("close_match_threshold", 0.05)
        variance_close_multiplier = variance_config.get("close_match_multiplier", 1.15)
        variance_max = variance_config.get("max_variance", 2.0)
        
        xg_bounds_config = xg_params.get("xg_bounds", {})
        xg_min = xg_bounds_config.get("min", 0.3)
        xg_max = xg_bounds_config.get("max", 4.0)
        
        confidence_config = model_config.get("confidence", {})
        confidence_base_threshold = confidence_config.get("base_games_threshold", 10)
        confidence_mismatch_penalty = confidence_config.get("extreme_mismatch_penalty", 0.9)
        confidence_mismatch_threshold = confidence_config.get("extreme_mismatch_threshold", 0.4)
        confidence_min = confidence_config.get("min_confidence", 0.3)
        confidence_max = confidence_config.get("max_confidence", 0.95)
        
        abstention_config = model_config.get("abstention", {})
        abstention_min_games = abstention_config.get("min_games", 5)
        abstention_power_diff = abstention_config.get("extreme_power_diff", 0.5)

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
            home_power_score * power_score_multiplier + home_goals_per_game * goals_per_game_weight
        ) * home_attack_score * (1.0 - away_defense_score * defensive_impact_factor)

        # Away baseline (attack vs home defense)
        away_baseline = (
            away_power_score * power_score_multiplier + away_goals_per_game * goals_per_game_weight
        ) * away_attack_score * (1.0 - home_defense_score * defensive_impact_factor)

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
            home_adv_elite if any(elite in venue_lower for elite in elite_venues) else home_adv_default
        )
        home_baseline += home_advantage

        # Form adjustments (INLINED)
        home_win_rate = home_ranking.get("metrics", {}).get("win_rate", 0.5)
        away_win_rate = away_ranking.get("metrics", {}).get("win_rate", 0.5)

        # Home form
        if home_win_rate >= form_excellent_threshold:
            home_form_class, home_form_adj = "excellent", form_excellent_bonus
        elif home_win_rate >= 0.5:
            home_form_class, home_form_adj = "good", 0.0
        elif home_win_rate >= form_poor_threshold:
            home_form_class, home_form_adj = "average", 0.0
        else:
            home_form_class, home_form_adj = "poor", form_poor_penalty

        # Away form
        if away_win_rate >= form_excellent_threshold:
            away_form_class, away_form_adj = "excellent", form_excellent_bonus
        elif away_win_rate >= 0.5:
            away_form_class, away_form_adj = "good", 0.0
        elif away_win_rate >= form_poor_threshold:
            away_form_class, away_form_adj = "average", 0.0
        else:
            away_form_class, away_form_adj = "poor", form_poor_penalty

        home_baseline += home_form_adj
        away_baseline += away_form_adj

        # Ranking differential adjustment
        home_power = home_ranking.get("power_score", 0.5)
        away_power = away_ranking.get("power_score", 0.5)
        power_diff = abs(home_power - away_power)

        if power_diff > large_gap_threshold:
            # Large gap: multiply underdog by configured multiplier
            if home_power < away_power:
                home_baseline *= large_gap_multiplier
            else:
                away_baseline *= large_gap_multiplier
        elif power_diff > moderate_gap_threshold:
            # Moderate gap: multiply underdog by configured multiplier
            if home_power < away_power:
                home_baseline *= moderate_gap_multiplier
            else:
                away_baseline *= moderate_gap_multiplier

        # PHASE 3: Calculate variance and confidence (using model config)
        # Variance
        variance = variance_base
        home_gd = abs(home_ranking.get("metrics", {}).get("goal_difference", 0))
        away_gd = abs(away_ranking.get("metrics", {}).get("goal_difference", 0))
        if home_gd > variance_high_gd_threshold or away_gd > variance_high_gd_threshold:
            variance *= variance_high_gd_multiplier
        if power_diff < variance_close_threshold:
            variance *= variance_close_multiplier
        variance = min(variance, variance_max)

        # Confidence
        home_games = home_ranking.get("metrics", {}).get("games", 10)
        away_games = away_ranking.get("metrics", {}).get("games", 10)
        base_confidence = min(home_games, away_games) / confidence_base_threshold
        if power_diff > confidence_mismatch_threshold:
            base_confidence *= confidence_mismatch_penalty
        confidence = max(confidence_min, min(base_confidence, confidence_max))

        # PHASE 4: Determine abstention (using model config)
        abstain = False
        if home_games < abstention_min_games or away_games < abstention_min_games:
            abstain = True
        elif power_diff > abstention_power_diff:
            abstain = True
        elif not home_ranking.get("power_score") or not away_ranking.get("power_score"):
            abstain = True

        # Generate flags (using model config)
        flags = []
        if min(home_games, away_games) < confidence_base_threshold:
            flags.append("low_sample_size")
        if power_diff > confidence_mismatch_threshold:
            flags.append("extreme_mismatch")

        # Clamp xG to realistic bounds (from model config)
        home_xg = max(xg_min, min(home_baseline, xg_max))
        away_xg = max(xg_min, min(away_baseline, xg_max))

        # Build output
        result = {
            "home_expected_goals": round(home_xg, 2),
            "away_expected_goals": round(away_xg, 2),
            "variance_multiplier": round(variance, 2),
            "correlation_rho": correlation_rho,  # Dixon-Coles correlation from model config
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
