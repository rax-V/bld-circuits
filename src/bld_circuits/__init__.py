"""BLD structural analysis for electrical circuits.

Core insight: D multiplies L, not B.
- B (Boundaries): Operating modes - topological, invariant under scaling
- L (Links): Coupling paths - geometric, scales with D
- D (Dimensions): Repetition multiplier
"""

from .extract.structure import Structure, Boundary, Link, Dimension

__version__ = "0.1.0"
__all__ = ["Structure", "Boundary", "Link", "Dimension"]
