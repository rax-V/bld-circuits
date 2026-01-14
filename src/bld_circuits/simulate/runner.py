"""Run ngspice simulations and capture results.

Uses ngspice in batch mode for reproducible, scriptable simulation.
"""

import subprocess
import tempfile
import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class SimulationResult:
    """Results from a SPICE simulation."""
    netlist_path: Path
    success: bool
    stdout: str = ""
    stderr: str = ""

    # Extracted measurements
    measurements: dict[str, float] = field(default_factory=dict)

    # Operating point data
    node_voltages: dict[str, float] = field(default_factory=dict)
    branch_currents: dict[str, float] = field(default_factory=dict)

    # Transient data (if available)
    time_data: list[float] = field(default_factory=list)
    waveforms: dict[str, list[float]] = field(default_factory=dict)

    def __repr__(self) -> str:
        status = "OK" if self.success else "FAILED"
        n_meas = len(self.measurements)
        return f"SimulationResult({self.netlist_path.name}: {status}, {n_meas} measurements)"


def run_simulation(
    netlist_path: Path | str,
    timeout: float = 30.0,
    verbose: bool = False,
) -> SimulationResult:
    """Run ngspice simulation on a netlist.

    Args:
        netlist_path: Path to SPICE netlist file
        timeout: Maximum simulation time in seconds
        verbose: Print ngspice output

    Returns:
        SimulationResult with extracted data
    """
    netlist_path = Path(netlist_path)

    if not netlist_path.exists():
        return SimulationResult(
            netlist_path=netlist_path,
            success=False,
            stderr=f"Netlist not found: {netlist_path}",
        )

    # Run ngspice in batch mode
    try:
        result = subprocess.run(
            ["ngspice", "-b", str(netlist_path)],
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        stdout = result.stdout
        stderr = result.stderr
        success = result.returncode == 0

        if verbose:
            print(stdout)
            if stderr:
                print("STDERR:", stderr)

    except subprocess.TimeoutExpired:
        return SimulationResult(
            netlist_path=netlist_path,
            success=False,
            stderr=f"Simulation timed out after {timeout}s",
        )
    except FileNotFoundError:
        return SimulationResult(
            netlist_path=netlist_path,
            success=False,
            stderr="ngspice not found - is it installed?",
        )

    # Parse results
    sim_result = SimulationResult(
        netlist_path=netlist_path,
        success=success,
        stdout=stdout,
        stderr=stderr,
    )

    # Extract measurements
    sim_result.measurements = _parse_measurements(stdout)

    # Extract operating point
    sim_result.node_voltages, sim_result.branch_currents = _parse_operating_point(stdout)

    return sim_result


def _parse_measurements(output: str) -> dict[str, float]:
    """Parse .MEASURE results from ngspice output."""
    measurements = {}

    # Pattern: measurement_name = value [optional extra info]
    # ngspice outputs like: "period = 4.922286e-10 targ= ..." or "t_pd = 8.20381e-11"
    pattern = re.compile(r'^\s*(\w+)\s*=\s*([+-]?\d+\.?\d*[eE][+-]?\d+)', re.MULTILINE)

    for match in pattern.finditer(output):
        name = match.group(1).lower()
        try:
            value = float(match.group(2))
            measurements[name] = value
        except ValueError:
            pass

    return measurements


def _parse_operating_point(output: str) -> tuple[dict[str, float], dict[str, float]]:
    """Parse .OP results from ngspice output."""
    node_voltages = {}
    branch_currents = {}

    # Look for operating point section
    in_op_section = False

    for line in output.split('\n'):
        line = line.strip()

        if 'Operating Point' in line or 'Node' in line and 'Voltage' in line:
            in_op_section = True
            continue

        if in_op_section:
            # Pattern: V(node) = value or node = value
            v_match = re.match(r'[Vv]\((\w+)\)\s*=?\s*([+-]?\d+\.?\d*[eE]?[+-]?\d*)', line)
            if v_match:
                node = v_match.group(1).lower()
                try:
                    value = float(v_match.group(2))
                    node_voltages[node] = value
                except ValueError:
                    pass

            # Pattern: I(source) = value
            i_match = re.match(r'[Ii]\((\w+)\)\s*=?\s*([+-]?\d+\.?\d*[eE]?[+-]?\d*)', line)
            if i_match:
                branch = i_match.group(1).lower()
                try:
                    value = float(i_match.group(2))
                    branch_currents[branch] = value
                except ValueError:
                    pass

            # End of OP section (empty line or new section)
            if line == '' and (node_voltages or branch_currents):
                in_op_section = False

    return node_voltages, branch_currents


def run_transient(
    netlist_path: Path | str,
    nodes: list[str],
    timeout: float = 60.0,
) -> SimulationResult:
    """Run transient simulation and capture waveforms.

    This creates a temporary netlist with .PRINT commands to capture
    node voltages over time.
    """
    netlist_path = Path(netlist_path)
    content = netlist_path.read_text()

    # Add .PRINT TRAN for requested nodes
    print_cmd = ".PRINT TRAN " + " ".join(f"V({n})" for n in nodes)

    # Insert before .END
    if ".end" in content.lower():
        content = re.sub(r'\.end', f'{print_cmd}\n.end', content, flags=re.IGNORECASE)
    else:
        content += f"\n{print_cmd}\n.END\n"

    # Write to temp file and simulate
    with tempfile.NamedTemporaryFile(mode='w', suffix='.sp', delete=False) as f:
        f.write(content)
        temp_path = Path(f.name)

    try:
        result = run_simulation(temp_path, timeout=timeout)
        result.netlist_path = netlist_path  # Use original path in result

        # TODO: Parse waveform data from output

        return result
    finally:
        temp_path.unlink()
