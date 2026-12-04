import pytest
from phone_repair_quote import repair_quote, repair_days, trade_in_value

#Example test cases:
def test_budget_screen():
    assert repair_quote("screen", "budget", False, False) == 4600

def test_in_stock_quick():
    assert repair_days("battery", True, 2) == 1

# ---------------- repair_quote ----------------

def test_unknown_part_raises():
    with pytest.raises(ValueError, match="unknown part"):
        repair_quote("speaker", "budget", False, False)

def test_unknown_brand_tier_raises():
    with pytest.raises(ValueError, match="unknown brand tier"):
        repair_quote("battery", "midrange", False, False)

@pytest.mark.parametrize("part, expected", [
    ("screen", 4000 + 600),
    ("battery", 1500 + 300),
    ("camera", 2500 + 300),
    ("charging_port", 800 + 300),
])
def test_every_part_budget(part, expected):
    assert repair_quote(part, "budget", False, False) == expected

def test_flagship_doubles_part_cost():
    assert repair_quote("camera", "flagship", False, False) == 2500 * 2 + 300

def test_warranty_makes_non_screen_part_free():
    # only labour is charged
    assert repair_quote("battery", "budget", True, False) == 300

def test_warranty_does_not_cover_screen():
    assert repair_quote("screen", "budget", True, False) == 4600

def test_express_adds_500():
    assert repair_quote("battery", "budget", False, True) == 1800 + 500

def test_flagship_screen_warranty_express():
    # 8000 (warranty ignored for screen) + 600 labour + 500 express
    assert repair_quote("screen", "flagship", True, True) == 9100

def test_flagship_battery_warranty_express():
    # flagship cost cancelled by warranty, 300 labour + 500 express
    assert repair_quote("battery", "flagship", True, True) == 800

# ---------------- repair_days ----------------

def test_no_technician_free_in_stock():
    assert repair_days("battery", True, 0) == 3

def test_screen_out_of_stock():
    assert repair_days("screen", False, 1) == 6

def test_camera_out_of_stock():
    assert repair_days("camera", False, 1) == 6

def test_other_part_out_of_stock():
    assert repair_days("charging_port", False, 1) == 3

def test_no_technician_screen_out_of_stock():
    # 3 days + 5 days
    assert repair_days("screen", False, 0) == 8

def test_no_technician_battery_out_of_stock():
    # 3 days + 2 days
    assert repair_days("battery", False, 0) == 5

# ---------------- trade_in_value ----------------

@pytest.mark.parametrize("price, age", [(0, 5), (-100, 5), (10000, -1)])
def test_trade_in_invalid_input_raises(price, age):
    with pytest.raises(ValueError, match="invalid input"):
        trade_in_value(price, age, False)

def test_trade_in_older_than_48_months_is_zero():
    assert trade_in_value(50000, 49, False) == 0

def test_trade_in_exactly_48_months():
    assert trade_in_value(50000, 48, False) == 10000

@pytest.mark.parametrize("age, expected", [
    (0, 30000),   # 60%
    (12, 30000),
    (13, 20000),  # 40%
    (24, 20000),
    (25, 10000),  # 20%
])
def test_trade_in_age_bands(age, expected):
    assert trade_in_value(50000, age, False) == expected

def test_trade_in_cracked_screen_halves_value():
    assert trade_in_value(50000, 6, True) == 15000

def test_trade_in_cracked_but_too_old_is_zero():
    assert trade_in_value(50000, 60, True) == 0

def test_trade_in_floor_division():
    # 999 * 60 // 100 = 599, halved -> 299
    assert trade_in_value(999, 1, True) == 299
