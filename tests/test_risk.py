import pytest
from modules.risk_assessment import calculate_risk

def test_risk_boundaries():
    assert calculate_risk(1,5) == (5,"Low")
    assert calculate_risk(2,3) == (6,"Medium")
    assert calculate_risk(3,5) == (15,"High")
    assert calculate_risk(4,4) == (16,"Critical")
    assert calculate_risk(5,5) == (25,"Critical")

def test_invalid_risk():
    with pytest.raises(ValueError): calculate_risk(0,5)
