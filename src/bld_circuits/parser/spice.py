"""SPICE netlist parser.

Parses standard SPICE format (.sp, .cir) files into component models
that can be analyzed for BLD structure.
"""

from dataclasses import dataclass, field
from pathlib import Path
import re

from .models import (
    Component, Resistor, Capacitor, Inductor, Diode,
    MOSFET, BJT, VSource, ISource, parse_value
)


@dataclass
class SpiceNetlist:
    """Parsed SPICE netlist."""
    title: str = ""
    components: list[Component] = field(default_factory=list)
    subcircuits: dict[str, "SpiceNetlist"] = field(default_factory=dict)
    parameters: dict[str, float] = field(default_factory=dict)

    def get_nodes(self) -> set[str]:
        """Get all unique nodes in the netlist."""
        nodes = set()
        for comp in self.components:
            nodes.update(comp.nodes)
        return nodes

    def get_components_by_type(self, type_letter: str) -> list[Component]:
        """Get all components of a given type (R, C, L, M, Q, D, V, I)."""
        return [c for c in self.components if c.component_type == type_letter]

    def count_by_type(self) -> dict[str, int]:
        """Count components by type."""
        counts: dict[str, int] = {}
        for comp in self.components:
            t = comp.component_type
            counts[t] = counts.get(t, 0) + 1
        return counts


def parse_spice(source: str | Path) -> SpiceNetlist:
    """Parse a SPICE netlist from file or string.

    Args:
        source: Either a file path or the netlist content as a string

    Returns:
        Parsed SpiceNetlist object
    """
    if isinstance(source, Path) or (isinstance(source, str) and '\n' not in source and Path(source).exists()):
        path = Path(source)
        content = path.read_text()
    else:
        content = source

    return _parse_content(content)


def _parse_content(content: str) -> SpiceNetlist:
    """Parse SPICE content into a netlist."""
    lines = content.strip().split('\n')
    if not lines:
        return SpiceNetlist()

    netlist = SpiceNetlist()

    # First line is title
    netlist.title = lines[0].strip()

    # Join continuation lines (lines starting with +)
    joined_lines: list[str] = []
    for line in lines[1:]:
        line = line.strip()
        if not line or line.startswith('*'):  # Skip empty and comments
            continue
        if line.startswith('+') and joined_lines:
            joined_lines[-1] += ' ' + line[1:].strip()
        else:
            joined_lines.append(line)

    # Parse each line
    for line in joined_lines:
        line_upper = line.upper()

        # Skip control statements for now
        if line_upper.startswith('.'):
            # Handle .PARAM
            if line_upper.startswith('.PARAM'):
                _parse_param(line, netlist)
            continue

        # Parse component
        comp = _parse_component(line)
        if comp:
            netlist.components.append(comp)

    return netlist


def _parse_param(line: str, netlist: SpiceNetlist) -> None:
    """Parse .PARAM statement."""
    # .PARAM name=value
    match = re.search(r'\.PARAM\s+(\w+)\s*=\s*(\S+)', line, re.IGNORECASE)
    if match:
        name = match.group(1)
        value = parse_value(match.group(2))
        netlist.parameters[name] = value


def _parse_component(line: str) -> Component | None:
    """Parse a single component line."""
    parts = line.split()
    if not parts:
        return None

    name = parts[0]
    type_char = name[0].upper()

    try:
        match type_char:
            case 'R':
                return _parse_resistor(name, parts[1:])
            case 'C':
                return _parse_capacitor(name, parts[1:])
            case 'L':
                return _parse_inductor(name, parts[1:])
            case 'D':
                return _parse_diode(name, parts[1:])
            case 'M':
                return _parse_mosfet(name, parts[1:])
            case 'Q':
                return _parse_bjt(name, parts[1:])
            case 'V':
                return _parse_vsource(name, parts[1:])
            case 'I':
                return _parse_isource(name, parts[1:])
            case _:
                return None
    except (IndexError, ValueError):
        return None


def _parse_resistor(name: str, parts: list[str]) -> Resistor:
    """Parse: R<name> <n+> <n-> <value>"""
    n_plus = parts[0]
    n_minus = parts[1]
    value = parse_value(parts[2]) if len(parts) > 2 else 0.0
    return Resistor(name=name, nodes=(n_plus, n_minus), value=value)


def _parse_capacitor(name: str, parts: list[str]) -> Capacitor:
    """Parse: C<name> <n+> <n-> <value>"""
    n_plus = parts[0]
    n_minus = parts[1]
    value = parse_value(parts[2]) if len(parts) > 2 else 0.0
    return Capacitor(name=name, nodes=(n_plus, n_minus), value=value)


def _parse_inductor(name: str, parts: list[str]) -> Inductor:
    """Parse: L<name> <n+> <n-> <value>"""
    n_plus = parts[0]
    n_minus = parts[1]
    value = parse_value(parts[2]) if len(parts) > 2 else 0.0
    return Inductor(name=name, nodes=(n_plus, n_minus), value=value)


def _parse_diode(name: str, parts: list[str]) -> Diode:
    """Parse: D<name> <n+> <n-> <model>"""
    n_plus = parts[0]
    n_minus = parts[1]
    model = parts[2] if len(parts) > 2 else ""
    return Diode(name=name, nodes=(n_plus, n_minus), model=model)


def _parse_mosfet(name: str, parts: list[str]) -> MOSFET:
    """Parse: M<name> <drain> <gate> <source> <bulk> <model> [W=...] [L=...] [NF=...]"""
    drain = parts[0]
    gate = parts[1]
    source = parts[2]
    bulk = parts[3] if len(parts) > 3 else source

    model = ""
    w = 1e-6
    l = 100e-9
    nf = 1

    # Parse remaining parts for model and parameters
    for part in parts[4:]:
        part_upper = part.upper()
        if '=' in part:
            key, val = part.split('=', 1)
            key = key.upper()
            if key == 'W':
                w = parse_value(val)
            elif key == 'L':
                l = parse_value(val)
            elif key == 'NF':
                nf = int(parse_value(val))
        else:
            if not model:
                model = part

    return MOSFET(
        name=name,
        nodes=(drain, gate, source, bulk),
        model=model,
        w=w,
        l=l,
        nf=nf,
    )


def _parse_bjt(name: str, parts: list[str]) -> BJT:
    """Parse: Q<name> <collector> <base> <emitter> [substrate] <model>"""
    collector = parts[0]
    base = parts[1]
    emitter = parts[2]
    model = parts[-1] if len(parts) > 3 else ""
    return BJT(
        name=name,
        nodes=(collector, base, emitter),
        model=model,
    )


def _parse_vsource(name: str, parts: list[str]) -> VSource:
    """Parse: V<name> <n+> <n-> <value>"""
    n_plus = parts[0]
    n_minus = parts[1]
    dc_value = 0.0
    ac_value = 0.0

    for part in parts[2:]:
        part_upper = part.upper()
        if part_upper.startswith('DC'):
            if '=' in part:
                dc_value = parse_value(part.split('=')[1])
            elif len(parts) > 3:
                # DC value might be next part
                pass
        elif part_upper.startswith('AC'):
            if '=' in part:
                ac_value = parse_value(part.split('=')[1])
        else:
            # Assume DC value
            try:
                dc_value = parse_value(part)
            except:
                pass

    return VSource(name=name, nodes=(n_plus, n_minus), dc_value=dc_value, ac_value=ac_value)


def _parse_isource(name: str, parts: list[str]) -> ISource:
    """Parse: I<name> <n+> <n-> <value>"""
    n_plus = parts[0]
    n_minus = parts[1]
    dc_value = parse_value(parts[2]) if len(parts) > 2 else 0.0
    return ISource(name=name, nodes=(n_plus, n_minus), dc_value=dc_value)
