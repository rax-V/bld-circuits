"""Tests for SPICE parser."""

import pytest
from pathlib import Path

from bld_circuits.parser import parse_spice
from bld_circuits.parser.models import MOSFET, Resistor, Capacitor


FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_inverter():
    """Test parsing a simple CMOS inverter."""
    netlist = parse_spice(FIXTURES / "inverter.sp")

    assert netlist.title == "* CMOS Inverter"

    # Should have: 2 MOSFETs, 1 capacitor, 2 voltage sources
    counts = netlist.count_by_type()
    assert counts.get("M", 0) == 2
    assert counts.get("C", 0) == 1
    assert counts.get("V", 0) == 3  # VDD, VSS, VIN


def test_parse_transistor_array():
    """Test parsing transistor array."""
    netlist = parse_spice(FIXTURES / "transistor_array.sp")

    # Should have 4 NMOS transistors
    mosfets = netlist.get_components_by_type("M")
    assert len(mosfets) == 4

    # All should have same W, L
    for m in mosfets:
        assert isinstance(m, MOSFET)
        assert m.w == pytest.approx(1e-6)
        assert m.l == pytest.approx(100e-9)


def test_parse_value_notation():
    """Test SPICE value parsing."""
    from bld_circuits.parser.models import parse_value

    assert parse_value("10k") == pytest.approx(10_000)
    assert parse_value("1u") == pytest.approx(1e-6)
    assert parse_value("100n") == pytest.approx(100e-9)
    assert parse_value("10p") == pytest.approx(10e-12)
    assert parse_value("1.5") == pytest.approx(1.5)


def test_parse_mosfet_with_params():
    """Test MOSFET parameter parsing."""
    netlist = parse_spice("""Test
M1 d g s b NMOS W=2u L=180n NF=4
""")

    mosfets = netlist.get_components_by_type("M")
    assert len(mosfets) == 1

    m = mosfets[0]
    assert isinstance(m, MOSFET)
    assert m.w == pytest.approx(2e-6)
    assert m.l == pytest.approx(180e-9)
    assert m.nf == 4


def test_get_nodes():
    """Test node extraction."""
    netlist = parse_spice(FIXTURES / "inverter.sp")

    nodes = netlist.get_nodes()
    assert "vdd" in nodes
    assert "out" in nodes
    assert "in" in nodes
