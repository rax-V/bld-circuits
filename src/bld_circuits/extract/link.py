"""Link extraction from circuit components.

Question 2: What connects to what?

For circuits, links are electrical couplings:
- Resistive: I²R power loss
- Capacitive: ½CV²f energy
- Inductive: ½LI² energy
- Thermal: P × R_th temperature rise
- Signal: RC delay

Key property: Links are GEOMETRIC.
A 10-transistor array has 10× the capacitance of 1 transistor.
This is why D multiplies L, not B.
"""

from ..parser.models import Component
from .structure import Link, LinkType


def extract_links(components: list[Component]) -> list[Link]:
    """Extract all links from circuit components.

    Link costs scale with dimension D. This is the geometric
    property that makes L different from B in the cost model.
    """
    links: list[Link] = []

    for comp in components:
        for l_dict in comp.get_links():
            link = Link(
                source=l_dict["source"],
                target=l_dict["target"],
                link_type=LinkType(l_dict["link_type"]),
                value=l_dict["value"],
                properties=l_dict.get("properties", {}),
            )
            links.append(link)

    return links


def total_capacitance(links: list[Link]) -> float:
    """Sum of all capacitive links.

    This scales with D (geometric property).
    """
    return sum(
        link.value for link in links
        if link.link_type == LinkType.CAPACITIVE
    )


def total_resistance(links: list[Link]) -> float:
    """Sum of all resistive links (for series paths).

    More sophisticated analysis would consider topology.
    """
    return sum(
        link.value for link in links
        if link.link_type == LinkType.RESISTIVE
    )


def links_between(links: list[Link], node_a: str, node_b: str) -> list[Link]:
    """Find all links between two nodes."""
    return [
        link for link in links
        if (link.source == node_a and link.target == node_b) or
           (link.source == node_b and link.target == node_a)
    ]


def build_connectivity_graph(links: list[Link]) -> dict[str, set[str]]:
    """Build adjacency list from links."""
    graph: dict[str, set[str]] = {}

    for link in links:
        if link.source not in graph:
            graph[link.source] = set()
        if link.target not in graph:
            graph[link.target] = set()

        graph[link.source].add(link.target)
        graph[link.target].add(link.source)

    return graph
