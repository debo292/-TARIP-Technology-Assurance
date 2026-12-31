import pytest
from core.scoring import calculate_risk, risk_band, classify_ai_risk

def test_risk_score_calculation():
    result=calculate_risk(4,5,50)
    assert result["inherent_score"]==20
    assert result["residual_score"]==10
    assert result["inherent_band"]=="Critical"
    assert result["residual_band"]=="Moderate"

def test_invalid_risk_inputs():
    with pytest.raises(ValueError): calculate_risk(0,3,50)
    with pytest.raises(ValueError): calculate_risk(3,3,101)

def test_ai_classification_is_bounded():
    score,tier=classify_ai_risk(5,5,"Autonomous","Highly sensitive")
    assert 0 <= score <= 100
    assert tier=="High"
