"""
Lab 6 - Branch coverage tests for phone_repair_quote.py

Goal: make every decision (if / elif / else, and each part of compound
and/or conditions) evaluate to both True and False, plus boundary values.
Run:
    coverage run --branch -m pytest BranchCoverageTest_phone_repair_quote.py
    coverage report -m
"""
import pytest
from phone_repair_quote import repair_quote, repair_days, trade_in_value


# ============================================================
# repair_quote(part, brand_tier, under_warranty, express)
# ============================================================

# --- if part not in PART_COST  (True / False) ---
@pytest.mark.parametrize("part", ["speaker", "", "SCREEN"])
def test_unknown_part_raises(part):
    with pytest.raises(ValueError, match="unknown part"):
        repair_quote(part, "budget", False, False)


@pytest.mark.parametrize("part, base", [
    ("screen", 4000), ("battery", 1500), ("camera", 2500), ("charging_port", 800),
])
def test_every_known_part_budget(part, base):
    labour = 600 if part == "screen" else 300
    assert repair_quote(part, "budget", False, False) == base + labour


# --- if brand_tier not in (...)  (True / False) ---
@pytest.mark.parametrize("tier", ["midrange", "", "Flagship"])
def test_unknown_brand_tier_raises(tier):
    with pytest.raises(ValueError, match="unknown brand tier"):
        repair_quote("battery", tier, False, False)


# --- if brand_tier == "flagship"  (True / False) ---
def test_flagship_doubles_part_cost():
    assert repair_quote("camera", "flagship", False, False) == 2500 * 2 + 300


def test_budget_does_not_double_part_cost():
    assert repair_quote("camera", "budget", False, False) == 2500 + 300


# --- if part == "screen"  (True -> labour 600 / False -> labour 300) ---
def test_screen_labour_600():
    assert repair_quote("screen", "budget", False, False) == 4600


def test_non_screen_labour_300():
    assert repair_quote("charging_port", "budget", False, False) == 1100


# --- if under_warranty and part != "screen" ---
def test_warranty_true_non_screen_part_is_free():
    # both sub-conditions True -> cost becomes 0, only labour charged
    assert repair_quote("battery", "budget", True, False) == 300


def test_warranty_true_screen_not_covered():
    # under_warranty True but part == "screen" -> condition False
    assert repair_quote("screen", "budget", True, False) == 4600


def test_warranty_false_non_screen_part_charged():
    # under_warranty False (short-circuits) -> condition False
    assert repair_quote("battery", "budget", False, False) == 1800


def test_warranty_flagship_non_screen_still_free():
    assert repair_quote("camera", "flagship", True, False) == 300


# --- if express  (True / False) ---
def test_express_adds_500():
    assert repair_quote("battery", "budget", False, True) == 1800 + 500


def test_no_express_no_surcharge():
    assert repair_quote("battery", "budget", False, False) == 1800


def test_all_options_flagship_screen_warranty_express():
    # flagship screen 8000 (warranty ignored for screen) + 600 + 500
    assert repair_quote("screen", "flagship", True, True) == 9100


# ============================================================
# repair_days(part, parts_in_stock, technicians_free)
# ============================================================

# --- if technicians_free == 0  (True / False) ---
def test_no_technicians_in_stock():
    assert repair_days("battery", True, 0) == 3


def test_technician_free_in_stock():
    assert repair_days("battery", True, 2) == 1


# --- if not parts_in_stock  (True / False) and
#     if part == "screen" or part == "camera"  (each operand) ---
def test_screen_out_of_stock():
    # first operand True
    assert repair_days("screen", False, 1) == 6


def test_camera_out_of_stock():
    # first operand False, second operand True
    assert repair_days("camera", False, 1) == 6


@pytest.mark.parametrize("part", ["battery", "charging_port"])
def test_other_part_out_of_stock(part):
    # both operands False -> else branch (+2)
    assert repair_days(part, False, 1) == 3


def test_worst_case_no_tech_screen_out_of_stock():
    assert repair_days("screen", False, 0) == 8


def test_no_tech_battery_out_of_stock():
    assert repair_days("battery", False, 0) == 5


# ============================================================
# trade_in_value(original_price, age_months, screen_cracked)
# ============================================================

# --- if original_price <= 0 or age_months < 0 ---
@pytest.mark.parametrize("price, age", [
    (0, 5),       # first operand True (boundary)
    (-100, 5),    # first operand True
    (10000, -1),  # first operand False, second operand True
])
def test_invalid_input_raises(price, age):
    with pytest.raises(ValueError, match="invalid input"):
        trade_in_value(price, age, False)


# --- if age_months > 48  (True / False, boundary 48/49) ---
def test_older_than_48_months_worth_nothing():
    assert trade_in_value(50000, 49, False) == 0


def test_exactly_48_months_still_has_value():
    assert trade_in_value(50000, 48, False) == 10000


# --- if age <= 12 / elif age <= 24 / else  (boundaries 0, 12, 13, 24, 25) ---
@pytest.mark.parametrize("age, expected", [
    (0, 30000),    # brand new, 60%
    (12, 30000),   # upper edge of 60% band
    (13, 20000),   # lower edge of 40% band
    (24, 20000),   # upper edge of 40% band
    (25, 10000),   # lower edge of 20% band
])
def test_age_bands(age, expected):
    assert trade_in_value(50000, age, False) == expected


# --- if screen_cracked  (True / False) ---
def test_cracked_screen_halves_value():
    assert trade_in_value(50000, 6, True) == 15000


def test_cracked_screen_in_middle_band():
    assert trade_in_value(50000, 18, True) == 10000


def test_cracked_screen_in_oldest_band():
    assert trade_in_value(50000, 36, True) == 5000


def test_cracked_but_too_old_still_zero():
    # early return happens before the cracked check
    assert trade_in_value(50000, 60, True) == 0


def test_integer_floor_division():
    # 999 * 60 // 100 = 599, cracked -> 599 // 2 = 299
    assert trade_in_value(999, 1, True) == 299
