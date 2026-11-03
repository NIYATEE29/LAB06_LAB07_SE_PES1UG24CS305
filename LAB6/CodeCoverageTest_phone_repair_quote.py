"""
Lab 6 - Code (line) coverage tests for phone_repair_quote.py

Goal: execute every line of the module at least once.
Run:
    coverage run -m pytest CodeCoverageTest_phone_repair_quote.py
    coverage report -m
"""
import pytest
from phone_repair_quote import repair_quote, repair_days, trade_in_value


# ---------------- repair_quote ----------------

def test_budget_screen():
    # budget tier, screen labour 600, no warranty, no express
    assert repair_quote("screen", "budget", False, False) == 4600


def test_unknown_part_raises():
    with pytest.raises(ValueError, match="unknown part"):
        repair_quote("speaker", "budget", False, False)


def test_unknown_brand_tier_raises():
    with pytest.raises(ValueError, match="unknown brand tier"):
        repair_quote("battery", "midrange", False, False)


def test_flagship_battery_warranty_express():
    # flagship doubles cost, non-screen labour 300,
    # warranty makes parts free, express adds 500
    assert repair_quote("battery", "flagship", True, True) == 300 + 500


# ---------------- repair_days ----------------

def test_in_stock_quick():
    assert repair_days("battery", True, 2) == 1


def test_no_technician_screen_out_of_stock():
    # 3 days (no tech free) + 5 days (screen not in stock)
    assert repair_days("screen", False, 0) == 8


def test_battery_out_of_stock():
    # 1 day + 2 days (other part not in stock)
    assert repair_days("battery", False, 1) == 3


# ---------------- trade_in_value ----------------

def test_trade_in_invalid_input_raises():
    with pytest.raises(ValueError, match="invalid input"):
        trade_in_value(0, 5, False)


def test_trade_in_too_old_is_zero():
    assert trade_in_value(50000, 60, False) == 0


def test_trade_in_under_one_year():
    assert trade_in_value(50000, 6, False) == 30000


def test_trade_in_one_to_two_years():
    assert trade_in_value(50000, 18, False) == 20000


def test_trade_in_two_to_four_years_cracked():
    # 20% of price, then halved for cracked screen
    assert trade_in_value(50000, 36, True) == 5000
