import pytest

from color_conversions import (
    ncs_to_rgb, load_ral_colors, ral_to_rgb, load_profel_colors, profel_to_rgb,
    load_db_colors, db_to_rgb, load_bs_colors, bs_to_rgb, load_granit_colors, granit_to_rgb,
)


@pytest.mark.parametrize("code", ["NCS S 0580-Y10R", "S0580-Y10R", "ncs 0580-y10r", "NCS (S 0580-Y10R)"])
def test_ncs_formats(code):
    assert ncs_to_rgb(code) == {"r": 255, "g": 202, "b": 32}


def test_ncs_neutral():
    assert ncs_to_rgb("S 9000-N") == {"r": 25, "g": 25, "b": 25}


@pytest.mark.parametrize("code", ["", "0580-Y10Q", "0580-Y10B", "0580-N10R", "580-Y10R", "foo"])
def test_ncs_invalid(code):
    assert ncs_to_rgb(code) is False


@pytest.mark.parametrize("code", ["RAL 1000", "RAL1000", "1000", " ral 1000 "])
def test_ral_formats(code):
    assert ral_to_rgb(code, load_ral_colors()) == (204 / 255, 197 / 255, 143 / 255)


@pytest.mark.parametrize("load, lookup, code", [
    (load_ral_colors, ral_to_rgb, "RAL 1003"),
    (load_profel_colors, profel_to_rgb, "p692rm"),
    (load_db_colors, db_to_rgb, "DB703"),
    (load_bs_colors, bs_to_rgb, "BS18B25"),
    (load_granit_colors, granit_to_rgb, "G01"),
])
def test_lookup(load, lookup, code):
    colors = load()
    assert all(len(v) == 3 and all(0 <= c <= 1 for c in v) for v in colors.values())
    assert None not in lookup(code, colors)
    assert lookup("nope", colors) == (None, None, None)
