import pytest
import numpy as np
from app.color_engine.database import COLOR_DATABASE, hex_to_rgb
from app.color_engine.analyzer import AnalysisMetrics
from app.color_engine.scoring import ColorScorer, RecommendationOutput

def test_color_database_size():
    # Database must contain at least 150 colors
    assert len(COLOR_DATABASE) >= 150

def test_hex_conversion():
    # Test hex conversion
    rgb = hex_to_rgb("#FF0000")
    assert rgb == (255, 0, 0)
    
    rgb_black = hex_to_rgb("#000000")
    assert rgb_black == (0, 0, 0)
    
    rgb_white = hex_to_rgb("#FFFFFF")
    assert rgb_white == (255, 255, 255)

def test_color_database_attributes():
    # Verify that color database entries are valid
    for sc in COLOR_DATABASE:
        assert len(sc.name) > 0
        assert sc.hex_code.startswith("#")
        assert len(sc.hex_code) == 7
        assert len(sc.rgb) == 3
        assert len(sc.lab) == 3
        assert len(sc.hsv) == 3
        assert sc.temperature in ["Warm", "Cool", "Neutral"]
        assert sc.brightness in ["Light", "Medium", "Dark"]
        assert sc.chroma in ["Bright", "Muted", "Neutral", "Moderate"]
        assert 0.0 <= sc.saturation <= 1.0

def test_scoring_with_mock_metrics():
    # Generate mock metrics for a warm, high-contrast, bright skin individual (Clear Spring)
    mock_metrics = AnalysisMetrics(
        skin_hex="#F5C29A",
        hair_hex="#2D1F18",
        eye_hex="#3A6A55",
        skin_rgb=(245, 194, 154),
        skin_lab=(80.5, 13.5, 25.4),
        skin_hsv=(26.0, 0.37, 0.96),
        skin_xyz=(0.58, 0.58, 0.40),
        hair_rgb=(45, 31, 24),
        hair_lab=(13.5, 5.2, 7.8),
        hair_hsv=(20.0, 0.46, 0.17),
        eye_rgb=(58, 106, 85),
        eye_lab=(40.5, -20.2, 8.4),
        eye_hsv=(153.0, 0.45, 0.41),
        undertone_score=0.45,
        undertone="Warm",
        brightness=80.5,
        chroma=28.8,
        contrast=0.67,
        season_4="Spring",
        season_12="Clear Spring",
        explanation="Mock Explanation"
    )
    
    output = ColorScorer.score_colors(mock_metrics)
    
    # Assert return structure
    assert isinstance(output, RecommendationOutput)
    assert len(output.top_5) == 5
    assert len(output.top_20) == 20
    assert len(output.avoid) > 0
    assert len(output.neutrals) > 0
    assert len(output.accents) > 0
    
    # Ranks must be sorted descending by score
    scores = [sc.score for sc in output.top_20]
    assert all(scores[i] >= scores[i+1] for i in range(len(scores)-1))
    
    # Warm user should have mostly Warm colors in top 5
    top_5_temps = [sc.color.temperature for sc in output.top_5]
    # Warm or Neutral is expected, should not be all Cool
    assert any(t in ["Warm", "Neutral"] for t in top_5_temps)

    # Avoid list should have low scores
    assert output.avoid[0].score <= output.top_5[0].score
