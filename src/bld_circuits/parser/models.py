"""SPICE component models.

Each component type has associated BLD properties:
- Boundaries: Operating mode transitions
- Links: Electrical coupling to other nodes
- Dimensions: Internal repetition (e.g., finger count)
"""

from dataclasses import dataclass, field
from typing import Literal
from abc import ABC, abstractmethod


def parse_value(s: str) -> float:
    """Parse SPICE value notation (e.g., '10k', '1u', '100p')."""
    if not s:
        return 0.0

    s = s.strip().upper()
    multipliers = {
        'T': 1e12,
        'G': 1e9,
        'MEG': 1e6,
        'K': 1e3,
        'M': 1e-3,
        'U': 1e-6,
        'N': 1e-9,
        'P': 1e-12,
        'F': 1e-15,
    }

    for suffix, mult in multipliers.items():
        if s.endswith(suffix):
            try:
                return float(s[:-len(suffix)]) * mult
            except ValueError:
                return 0.0

    try:
        return float(s)
    except ValueError:
        return 0.0


@dataclass
class Component(ABC):
    """Base class for SPICE components."""
    name: str
    nodes: tuple[str, ...]

    @property
    @abstractmethod
    def component_type(self) -> str:
        """SPICE component type letter."""
        ...

    @abstractmethod
    def get_boundaries(self) -> list[dict]:
        """Return boundary definitions for this component."""
        ...

    @abstractmethod
    def get_links(self) -> list[dict]:
        """Return link definitions for this component."""
        ...


@dataclass
class Resistor(Component):
    """Resistor: R<name> <n+> <n-> <value>"""
    value: float = 0.0  # Ohms

    @property
    def component_type(self) -> str:
        return "R"

    def get_boundaries(self) -> list[dict]:
        # Resistors have no mode boundaries (linear element)
        return []

    def get_links(self) -> list[dict]:
        return [{
            "source": self.nodes[0],
            "target": self.nodes[1],
            "link_type": "resistive",
            "value": self.value,
            "component": self.name,
        }]


@dataclass
class Capacitor(Component):
    """Capacitor: C<name> <n+> <n-> <value>"""
    value: float = 0.0  # Farads

    @property
    def component_type(self) -> str:
        return "C"

    def get_boundaries(self) -> list[dict]:
        # Capacitors have no mode boundaries (linear element)
        return []

    def get_links(self) -> list[dict]:
        return [{
            "source": self.nodes[0],
            "target": self.nodes[1],
            "link_type": "capacitive",
            "value": self.value,
            "component": self.name,
        }]


@dataclass
class Inductor(Component):
    """Inductor: L<name> <n+> <n-> <value>"""
    value: float = 0.0  # Henries

    @property
    def component_type(self) -> str:
        return "L"

    def get_boundaries(self) -> list[dict]:
        # Inductors have no mode boundaries (linear element)
        return []

    def get_links(self) -> list[dict]:
        return [{
            "source": self.nodes[0],
            "target": self.nodes[1],
            "link_type": "inductive",
            "value": self.value,
            "component": self.name,
        }]


@dataclass
class Diode(Component):
    """Diode: D<name> <n+> <n-> <model>

    BLD: Has boundary at V_threshold (forward/reverse modes)
    """
    model: str = ""
    v_threshold: float = 0.7  # Default silicon diode

    @property
    def component_type(self) -> str:
        return "D"

    def get_boundaries(self) -> list[dict]:
        return [{
            "name": f"{self.name}_mode",
            "discriminator": f"V({self.nodes[0]},{self.nodes[1]})",
            "threshold": self.v_threshold,
            "regions": ("reverse", "forward"),
            "component": self.name,
        }]

    def get_links(self) -> list[dict]:
        # Diode has dynamic resistance depending on mode
        # For now, model as signal link (current path)
        return [{
            "source": self.nodes[0],
            "target": self.nodes[1],
            "link_type": "signal",
            "value": 0.0,  # Dynamic
            "component": self.name,
        }]


@dataclass
class MOSFET(Component):
    """MOSFET: M<name> <drain> <gate> <source> <bulk> <model> [params]

    BLD: Has boundaries at V_th (cutoff/linear) and V_dsat (linear/saturation)
    This is the key example: a 10-MOSFET array has:
    - Same B (3 modes: cutoff/linear/saturation) - topological invariant
    - 10× L (capacitance, resistance) - geometric scaling
    """
    model: str = ""
    w: float = 1e-6      # Width (m)
    l: float = 100e-9    # Length (m)
    nf: int = 1          # Number of fingers (internal D!)
    v_th: float = 0.4    # Threshold voltage

    @property
    def component_type(self) -> str:
        return "M"

    @property
    def drain(self) -> str:
        return self.nodes[0]

    @property
    def gate(self) -> str:
        return self.nodes[1]

    @property
    def source(self) -> str:
        return self.nodes[2]

    @property
    def bulk(self) -> str:
        return self.nodes[3] if len(self.nodes) > 3 else self.source

    def get_boundaries(self) -> list[dict]:
        """MOSFET has 3 operating regions: cutoff, linear, saturation.

        Key insight: This boundary structure is TOPOLOGICAL.
        Whether you have 1 finger or 100, the mode count is the same.
        """
        return [
            {
                "name": f"{self.name}_vgs",
                "discriminator": f"V({self.gate},{self.source})",
                "threshold": self.v_th,
                "regions": ("cutoff", "on"),  # Below/above V_th
                "component": self.name,
            },
            {
                "name": f"{self.name}_region",
                "discriminator": f"V({self.drain},{self.source})",
                "threshold": 0.0,  # V_dsat (depends on V_gs)
                "regions": ("linear", "saturation"),
                "component": self.name,
            },
        ]

    def get_links(self) -> list[dict]:
        """MOSFET capacitances and channel resistance.

        Key insight: These scale with finger count (internal D).
        - C_gs scales with W (and thus with nf if W is per-finger)
        - C_gd scales with W
        - R_on scales inversely with W
        """
        # Approximate capacitances (very simplified)
        c_ox = 1e-2  # F/m² (approximate)
        c_gs = c_ox * self.w * self.l * 2/3  # Gate-source
        c_gd = c_ox * self.w * self.l * 1/3  # Gate-drain (overlap)

        return [
            {
                "source": self.gate,
                "target": self.source,
                "link_type": "capacitive",
                "value": c_gs * self.nf,  # Scales with fingers!
                "component": self.name,
            },
            {
                "source": self.gate,
                "target": self.drain,
                "link_type": "capacitive",
                "value": c_gd * self.nf,  # Scales with fingers!
                "component": self.name,
            },
            {
                "source": self.drain,
                "target": self.source,
                "link_type": "signal",  # Channel (for timing)
                "value": 0.0,  # Dynamic (depends on mode)
                "component": self.name,
            },
        ]


@dataclass
class BJT(Component):
    """BJT: Q<name> <collector> <base> <emitter> [substrate] <model>

    BLD: Has boundaries at V_be (cutoff/active) and V_ce (active/saturation)
    """
    model: str = ""
    v_be_on: float = 0.7   # Base-emitter on voltage
    v_ce_sat: float = 0.2  # Collector-emitter saturation

    @property
    def component_type(self) -> str:
        return "Q"

    @property
    def collector(self) -> str:
        return self.nodes[0]

    @property
    def base(self) -> str:
        return self.nodes[1]

    @property
    def emitter(self) -> str:
        return self.nodes[2]

    def get_boundaries(self) -> list[dict]:
        return [
            {
                "name": f"{self.name}_vbe",
                "discriminator": f"V({self.base},{self.emitter})",
                "threshold": self.v_be_on,
                "regions": ("cutoff", "on"),
                "component": self.name,
            },
            {
                "name": f"{self.name}_region",
                "discriminator": f"V({self.collector},{self.emitter})",
                "threshold": self.v_ce_sat,
                "regions": ("saturation", "active"),
                "component": self.name,
            },
        ]

    def get_links(self) -> list[dict]:
        # Simplified BJT model
        return [
            {
                "source": self.base,
                "target": self.emitter,
                "link_type": "signal",
                "value": 0.0,
                "component": self.name,
            },
            {
                "source": self.collector,
                "target": self.emitter,
                "link_type": "signal",
                "value": 0.0,
                "component": self.name,
            },
        ]


@dataclass
class VSource(Component):
    """Voltage Source: V<name> <n+> <n-> <value>"""
    dc_value: float = 0.0
    ac_value: float = 0.0

    @property
    def component_type(self) -> str:
        return "V"

    def get_boundaries(self) -> list[dict]:
        return []

    def get_links(self) -> list[dict]:
        # Voltage source is ideal (no coupling cost)
        return []


@dataclass
class ISource(Component):
    """Current Source: I<name> <n+> <n-> <value>"""
    dc_value: float = 0.0
    ac_value: float = 0.0

    @property
    def component_type(self) -> str:
        return "I"

    def get_boundaries(self) -> list[dict]:
        return []

    def get_links(self) -> list[dict]:
        return []
