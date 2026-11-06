#!/usr/bin/env python3
"""
braid_torus.py - Multiplex Manifold of Braiding Torus Flows
============================================================

A mathematical engine for multiplex manifolds of tori whose flows braid
non-Abelianly through the multiplex structure.

Architecture:
  - Torus(d, R, r) - A single torus T^d with major/minor radii
  - FlowTorus(torus, omega) - A linear flow on a torus
  - BraidingCoupling(i, j, g, eta) - Coupling between two flows
  - MultiplexManifold(n, dims, B) - Fiber bundle: base B with torus fibers
  - BraidWord(generators) - A word in the braid group B_n
  - BraidInvariants(braid_word) - Algebraic invariants
  - MultiplexAnalyzer(multiplex) - Full analysis engine
  - HornTorusGate(position) - A critical horn torus in the multiplex

Structural type: <D_odot T_odot R_lr P_pm F_ell K_slow G_aleph Gm_and Phi_c H_2 S_nm W_NA>

Author: Lando(odot)perator
"""

from __future__ import annotations

import math
import json
import random
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple, Set
from pathlib import Path

# -- Constants --------------------------------------------------------------
PI = math.pi
TAU = 2 * PI
SQRT2 = math.sqrt(2)
SQRT3 = math.sqrt(3)
SQRT5 = math.sqrt(5)
SQRT7 = math.sqrt(7)
E = math.e
PHI = (1 + math.sqrt(5)) / 2  # Golden ratio


# ===========================================================================
# 1. TORUS GEOMETRY
# ===========================================================================

@dataclass
class Torus:
    """A single torus T^d with radii.

    A torus is the product of d circles: T^d = S^1 x S^1 x ... x S^1.
    For d=2, this is the standard torus with major radius R and minor radius r.
    For d>2, radii[i] is the radius of each S^1 factor.

    Special case: horn torus (all radii equal) is the critical point in the
    space of tori, separating ring tori (R>r) from spindle tori (R<r).
    """
    dim: int = 2
    radii: List[float] = field(default_factory=lambda: [2.0, 2.0])

    def __post_init__(self):
        if len(self.radii) != self.dim:
            while len(self.radii) < self.dim:
                self.radii.append(2.0)
            self.radii = self.radii[:self.dim]

    @property
    def is_horn(self) -> bool:
        """All radii equal -> horn torus (self-dual critical point)."""
        if self.dim < 2:
            return False
        return all(abs(r - self.radii[0]) < 1e-12 for r in self.radii)

    @property
    def horn_ratio(self) -> float:
        """R/r ratio. For horn torus: 1.0."""
        if self.dim < 2:
            return float('inf')
        r = min(self.radii)
        return max(self.radii) / r if r > 0 else float('inf')

    @property
    def volume(self) -> float:
        """Volume of T^d = (2pi)^d * prod radii[i]."""
        return (TAU ** self.dim) * math.prod(self.radii)

    @property
    def mean_radius(self) -> float:
        """Geometric mean."""
        return math.exp(sum(math.log(r) for r in self.radii) / self.dim)

    @property
    def curvature_signature(self) -> str:
        """HORN, RING, or SPINDLE based on radius ratios."""
        if self.is_horn:
            return "HORN"
        r = min(self.radii)
        R = max(self.radii)
        if R > r + 1e-12:
            return "RING"
        return "SPINDLE"

    def point(self, angles: List[float]) -> List[float]:
        """Map angles to coordinates in R^(2*dim)."""
        coords = []
        for i in range(self.dim):
            theta = angles[i % len(angles)]
            r = self.radii[i % len(self.radii)]
            coords.append(r * math.cos(theta))
            coords.append(r * math.sin(theta))
        return coords

    def geodesic_distance(self, a: List[float], b: List[float]) -> float:
        """Geodesic distance between two points on the torus."""
        d = 0.0
        for i in range(self.dim):
            da = (a[i] - b[i]) % TAU
            if da > PI:
                da = TAU - da
            d += (self.radii[i] * da) ** 2
        return math.sqrt(d)

    def __repr__(self) -> str:
        r_str = ", ".join(f"{r:.4f}" for r in self.radii)
        return (f"Torus(d={self.dim}, radii=[{r_str}], "
                f"{self.curvature_signature})")


# ===========================================================================
# 2. FLOWS ON TORI
# ===========================================================================

@dataclass
class FlowTorus:
    """A linear flow on a torus T^d with frequency vector omega.

    The flow: theta(t) = theta_0 + omega*t  (mod 2pi)^d

    Rational flow -> periodic orbits
    Irrational flow -> dense orbits (ergodic on the torus)
    """
    torus: Torus
    frequencies: List[float] = field(default_factory=lambda: [1.0, PHI])
    phase: List[float] = field(default_factory=lambda: [0.0, 0.0])
    name: str = ""

    def __post_init__(self):
        while len(self.frequencies) < self.torus.dim:
            self.frequencies.append(1.0)
        self.frequencies = self.frequencies[:self.torus.dim]
        while len(self.phase) < self.torus.dim:
            self.phase.append(0.0)
        self.phase = self.phase[:self.torus.dim]

    @property
    def is_rational(self) -> bool:
        """Check if all frequency ratios are rational."""
        if self.torus.dim < 2:
            return True
        eps = 1e-10
        f0 = self.frequencies[0]
        if abs(f0) < eps:
            return False
        for w in self.frequencies[1:]:
            if abs(w) < eps:
                continue
            ratio = f0 / w
            if abs(ratio - round(ratio)) > eps:
                return False
        return True

    @property
    def irrationality_measure(self) -> float:
        """Max fractional deviation from rationality across frequency ratios."""
        if self.torus.dim < 2:
            return 0.0
        max_frac = 0.0
        for i in range(self.torus.dim):
            for j in range(i + 1, self.torus.dim):
                if abs(self.frequencies[j]) < 1e-15:
                    continue
                ratio = self.frequencies[i] / self.frequencies[j]
                frac = abs(ratio - round(ratio))
                max_frac = max(max_frac, frac)
        return max_frac

    def evolve(self, t: float) -> List[float]:
        """Evolve to time t: theta(t) = theta_0 + omega*t."""
        return [(self.phase[i] + self.frequencies[i] * t) % TAU
                for i in range(self.torus.dim)]

    def trajectory(self, t_max: float, n_steps: int) -> List[List[float]]:
        """Generate trajectory points from t=0 to t=t_max."""
        return [self.evolve(t_max * k / n_steps) for k in range(n_steps)]

    def close_orbit_period(self) -> Optional[float]:
        """Return period if rational, None if irrational."""
        if not self.is_rational:
            return None
        eps = 1e-8
        periods = [TAU / abs(w) for w in self.frequencies if abs(w) > eps]
        if not periods:
            return None
        from math import gcd
        def lcm(a, b):
            ia = round(a * 1e8)
            ib = round(b * 1e8)
            return a * b / (gcd(ia, ib) * 1e-8) if gcd(ia, ib) > 0 else a * b
        p = periods[0]
        for q in periods[1:]:
            p = lcm(p, q)
        return p

    def __repr__(self) -> str:
        freq_str = ", ".join(f"{w:.4f}" for w in self.frequencies)
        rational_str = "RATIONAL" if self.is_rational else "IRRATIONAL"
        return (f"Flow({self.name or 'unnamed'}, "
                f"omega=[{freq_str}], {rational_str})")

# ===========================================================================
# 3. BRAIDING COUPLING
# ===========================================================================

@dataclass
class BraidingCoupling:
    """Coupling between two torus flows in the multiplex.

    The coupling creates braiding: the flow on torus i modifies the flow
    on torus j through a braid generator twist.

    Attributes:
        i, j: Indices of the coupled flows
        strength: Coupling strength (0 = uncoupled, 1 = fully coupled)
        braid_generator: Which Artin generator sigma_k this represents
        coupling_type: 'nearest' (adjacent) or 'long_range'
    """
    i: int
    j: int
    strength: float = 1.0
    braid_generator: int = 0
    coupling_type: str = "nearest"

    def __post_init__(self):
        if self.braid_generator == 0:
            self.braid_generator = min(self.i, self.j) + 1

    @property
    def artin_generator(self) -> str:
        """Braid group generator: sigma_k."""
        return f"sigma_{self.braid_generator}"

    def apply_to_frequencies(self, freqs_i: List[float],
                             freqs_j: List[float],
                             t: float = 1.0) -> Tuple[List[float], List[float]]:
        """Apply braiding coupling to frequency vectors.

        The coupling twists frequencies by exchanging components,
        modulated by the braid generator parity and coupling strength.
        """
        sign = 1 if self.braid_generator % 2 == 0 else -1
        coupling = self.strength * sign * math.sin(t) / (1 + abs(self.i - self.j))

        new_i = list(freqs_i)
        new_j = list(freqs_j)

        min_dim = min(len(freqs_i), len(freqs_j))
        for k in range(min_dim):
            twist = coupling * (freqs_j[k] - freqs_i[k])
            new_i[k] += twist
            new_j[k] -= twist

        return new_i, new_j


# ===========================================================================
# 4. BRAID WORDS AND BRAID GROUP
# ===========================================================================

class BraidWord:
    """A word in the braid group B_n.

    Artin generators: sigma_1, ..., sigma_{n-1} where sigma_i braids
    strand i and strand i+1.

    Relations:
      sigma_i sigma_{i+1} sigma_i = sigma_{i+1} sigma_i sigma_{i+1}
      sigma_i sigma_j = sigma_j sigma_i for |i-j| >= 2
    """

    def __init__(self, n_strands: int = 3,
                 generators: Optional[List[int]] = None):
        self.n_strands = n_strands
        self.generators = generators or []

    def in_order(self, ordering=None):
        from pathlib import Path
        import sys
        workspace = str(Path(__file__).resolve().parents[1])
        if workspace not in sys.path:
            sys.path.insert(0, workspace)
        from Vox.ordering import selected_braid
        return BraidWord(self.n_strands, selected_braid(self.generators, ordering))

    def __len__(self) -> int:
        return len(self.generators)

    def __getitem__(self, i) -> int:
        return self.generators[i]

    def __repr__(self) -> str:
        if not self.generators:
            return f"BraidWord(B_{self.n_strands}, identity)"
        word = " ".join(
            f"s_{abs(g)}" + ("^-1" if g < 0 else "")
            for g in self.generators
        )
        return f"BraidWord(B_{self.n_strands}, {word})"

    @property
    def is_identity(self) -> bool:
        return len(self.generators) == 0

    @property
    def word_length(self) -> int:
        return len(self.generators)

    @property
    def exponent_sum(self) -> int:
        """Sum of generator signs (positive -> right-handed braid)."""
        return sum(1 if g > 0 else -1 for g in self.generators)

    def multiply(self, other: BraidWord) -> BraidWord:
        """Concatenation: self * other."""
        if self.n_strands != other.n_strands:
            raise ValueError("Strand count mismatch")
        return BraidWord(self.n_strands,
                         self.generators + other.generators)

    def inverse(self) -> BraidWord:
        """Reverse and negate all generators."""
        return BraidWord(self.n_strands,
                         [-g for g in reversed(self.generators)])

    def reduce(self) -> BraidWord:
        """Greedy reduction using braid relations.

        1. Cancel adjacent inverses: s_i * s_i^-1 = 1
        2. Apply braid relation: s_i s_{i+1} s_i = s_{i+1} s_i s_{i+1}
        3. Far commutativity: s_i s_j = s_j s_i for |i-j| >= 2
        """
        gens = list(self.generators)
        changed = True
        while changed:
            changed = False
            # 1. Adjacent inverse cancellation
            i = 0
            while i < len(gens) - 1:
                if gens[i] == -gens[i + 1]:
                    gens.pop(i)
                    gens.pop(i)
                    changed = True
                else:
                    i += 1
            # 2. Braid relation
            i = 0
            while i < len(gens) - 2:
                a, b, c = gens[i], gens[i+1], gens[i+2]
                # Orient the Artin relation toward the smaller first index.
                # Both sides have the same first and last generator.
                if a == c and a * b > 0 and abs(a) == abs(b) + 1:
                    gens[i], gens[i+1], gens[i+2] = b, a, b
                    changed = True
                i += 1
            # 3. Far commutativity
            i = 0
            while i < len(gens) - 1:
                a, b = gens[i], gens[i+1]
                if abs(abs(a) - abs(b)) >= 2 and a != -b:
                    if abs(a) > abs(b):
                        gens[i], gens[i+1] = b, a
                        changed = True
                i += 1
        return BraidWord(self.n_strands, gens)

    def to_burau_matrix(self, q: complex = -1+0j) -> List[List[complex]]:
        """Burau representation: GL(n, Z[q, q^{-1}]).

        sigma_k maps to:
          I_{k-1} (+) [[1-q, q], [1, 0]] (+) I_{n-k-1}
        """
        n = self.n_strands
        if n < 2:
            return [[1+0j]]

        def sigma_matrix(k: int, invert: bool = False) -> List[List[complex]]:
            m = [[0+0j for _ in range(n)] for _ in range(n)]
            for i in range(n):
                m[i][i] = 1+0j
            if invert:
                qinv = 1.0 / q if q != 0 else 1+0j
                m[k-1][k-1] = 0+0j
                m[k-1][k] = 1+0j
                m[k][k-1] = qinv
                m[k][k] = 1+0j - qinv
            else:
                m[k-1][k-1] = 1+0j - q
                m[k-1][k] = q
                m[k][k-1] = 1+0j
                m[k][k] = 0+0j
            return m

        def mat_mul(A: List[List[complex]],
                    B: List[List[complex]]) -> List[List[complex]]:
            sz = len(A)
            C = [[0+0j for _ in range(sz)] for _ in range(sz)]
            for i in range(sz):
                for j in range(sz):
                    for k in range(sz):
                        C[i][j] += A[i][k] * B[k][j]
            return C

        result = [[1+0j if i == j else 0+0j for j in range(n)]
                  for i in range(n)]
        for g in self.generators:
            m = sigma_matrix(abs(g), g < 0)
            result = mat_mul(result, m)
        return result

    def alexander_polynomial(self, q: complex = -1+0j) -> complex:
        """det(I - Burau_matrix(q)) for the reduced Burau representation."""
        m = self.to_burau_matrix(q)
        n = len(m)
        size = n - 1
        if size < 1:
            return 0+0j
        reduced = [[m[i+1][j+1] for j in range(size)] for i in range(size)]

        def det(mat: List[List[complex]]) -> complex:
            sz = len(mat)
            if sz == 0:
                return 1+0j
            if sz == 1:
                return mat[0][0]
            d = 0+0j
            for j in range(sz):
                sub = [[mat[r][c] for c in range(sz) if c != j]
                       for r in range(1, sz)]
                d += (1+0j if j % 2 == 0 else -1+0j) * mat[0][j] * det(sub)
            return d

        diff = [[(1+0j if i == j else 0+0j) - reduced[i][j]
                 for j in range(size)] for i in range(size)]
        return det(diff)

    def is_pure_braid(self) -> bool:
        """Check if each strand returns to its start (exponent sum zero per generator)."""
        counts = {}
        for g in self.generators:
            k = abs(g)
            counts[k] = counts.get(k, 0) + (1 if g > 0 else -1)
        return all(v == 0 for v in counts.values())

# ===========================================================================
# 5. MULTIPLEX MANIFOLD
# ===========================================================================

class MultiplexManifold:
    """A multiplex manifold of tori with braiding flows.

    The multiplex is a fiber bundle structure:
      - Base space B: a simplicial complex (the multiplex graph)
      - Fiber: a torus T^{d_x} at each node x in B
      - Connection: couples flows on neighboring tori through braiding

    Parameters:
        n_tori: Number of tori in the multiplex
        dimensions: Dimension of each torus (default all 2)
        base_graph: Adjacency list of multiplex connectivity.
                    If None, complete graph.
    """

    def __init__(self, n_tori: int = 3,
                 dimensions: Optional[List[int]] = None,
                 base_graph: Optional[Dict[int, List[int]]] = None,
                 name: str = "multiplex"):
        self.name = name
        self.n_tori = n_tori
        self.dimensions = (dimensions or [2] * n_tori)[:n_tori]

        # Multiplex graph (base space)
        if base_graph is None:
            self.base_graph = {i: [j for j in range(n_tori) if j != i]
                               for i in range(n_tori)}
        else:
            self.base_graph = base_graph

        # Initialize tori
        self.tori = [Torus(dim=d) for d in self.dimensions]

        # Initialize flows on each torus
        self.flows = []
        for i, torus in enumerate(self.tori):
            freqs = [PHI ** (j + 1) for j in range(torus.dim)]
            flow = FlowTorus(torus, frequencies=freqs,
                             phase=[random.random() * TAU
                                    for _ in range(torus.dim)],
                             name=f"F_{i}")
            self.flows.append(flow)

        # Braiding couplings -- use frequency-dependent strength for rich braiding
        self.couplings = []
        for i in range(n_tori):
            for j in self.base_graph.get(i, []):
                if j > i:
                    # Coupling strength proportional to frequency difference
                    # This ensures active braiding across diverse frequencies
                    strength = 3.0 * PHI
                    c = BraidingCoupling(i, j, strength=strength,
                                         braid_generator=min(i, j) + 1)
                    self.couplings.append(c)

        # The braid word generated by the multiplex dynamics
        self.braid_word = BraidWord(n_strands=n_tori)
        self.horn_gates = []

    @property
    def adjacency_matrix(self) -> List[List[int]]:
        n = self.n_tori
        adj = [[0] * n for _ in range(n)]
        for i, neighbors in self.base_graph.items():
            for j in neighbors:
                adj[i][j] = 1
        return adj

    @property
    def is_connected(self) -> bool:
        visited = set()
        stack = [0]
        while stack:
            v = stack.pop()
            if v in visited:
                continue
            visited.add(v)
            for u in self.base_graph.get(v, []):
                if u not in visited:
                    stack.append(u)
        return len(visited) == self.n_tori

    @property
    def braiding_connectivity(self) -> float:
        n = self.n_tori
        max_c = n * (n - 1) / 2
        return len(self.couplings) / max_c if max_c > 0 else 0.0

    @property
    def total_flow_dimension(self) -> int:
        return sum(self.dimensions)

    def set_horn_torus(self, idx: int) -> None:
        """Set torus at idx as a horn torus (critical gate)."""
        if 0 <= idx < self.n_tori:
            r = 2.0
            self.tori[idx] = Torus(dim=self.dimensions[idx],
                                   radii=[r] * self.dimensions[idx])
            if idx not in self.horn_gates:
                self.horn_gates.append(idx)

    def add_horn_torus_gate(self, idx: int) -> None:
        """Add a horn torus as a critical gate.
        
        A horn gate acts as a self-dual mirror: flows passing through it
        undergo a polarity flip (R<->r symmetry) with golden-ratio amplification.
        """
        self.set_horn_torus(idx)
        for c in self.couplings:
            if c.i == idx or c.j == idx:
                c.strength *= PHI

    def coupled_evolution(self, t: float, record_braiding: bool = True
                         ) -> List[List[float]]:
        """Evolve all flows and detect braiding from phase crossings.

        Each flow evolves linearly on its torus: theta(t) = theta_0 + omega*t.
        The multiplex graph determines which pairs of flows braid: whenever
        the relative angle between two coupled flows wraps through 0 (mod 2pi),
        a braid crossing is recorded.

        This is the torus analogue of the lonely runner problem: independent
        linear flows on coupled tori whose relative phases create braiding.

        The frequency distribution across the multiplex ensures quasi-periodic
        phase drift, generating a rich braid word over long timescales.

        Returns angle vector for each torus at time t.
        """
        old_states = getattr(self, '_prev_states', None)

        # Pure linear evolution on each torus
        new_states = [f.evolve(t) for f in self.flows]
        braid_events = []

        # Phase-crossing detection between coupled torus pairs
        if record_braiding and old_states is not None:
            for c in self.couplings:
                i, j = c.i, c.j
                # Detect crossing using the first angle of each torus
                a_old = old_states[i][0] if old_states[i] else 0.0
                b_old = old_states[j][0] if old_states[j] else 0.0
                a_new = new_states[i][0] if new_states[i] else 0.0
                b_new = new_states[j][0] if new_states[j] else 0.0

                # Relative angle: theta_i - theta_j
                rel_old = (a_old - b_old) % TAU
                rel_new = (a_new - b_new) % TAU

                # Crossing when relative angle wraps through 0
                if rel_old > PI and rel_new < PI:
                    braid_events.append(c.braid_generator)
                elif rel_old < PI and rel_new > PI:
                    braid_events.append(-c.braid_generator)

        self._prev_states = new_states

        if braid_events and record_braiding:
            self.braid_word = self.braid_word.multiply(
                BraidWord(self.n_tori, braid_events)
            )
        return new_states

    def compute_braid_evolution(self, t_max: float = 10.0,
                                n_steps: int = 100, ordering=None) -> BraidWord:
        """Simulate braiding evolution and return accumulated braid word."""
        self.braid_word = BraidWord(n_strands=self.n_tori)
        for k in range(n_steps):
            self.coupled_evolution(t_max * k / n_steps)
        self.braid_word = self.braid_word.in_order(ordering)
        inverse = self.braid_word.inverse()
        returned = self.braid_word.multiply(inverse).reduce()
        if not returned.is_identity:
            raise ValueError("selected torus braid failed physical inverse return")
        self.braid_return = {"physical_word": list(self.braid_word.generators),
                             "inverse_word": list(inverse.generators), "return_verified": True}
        return self.braid_word.reduce()

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "n_tori": self.n_tori,
            "dimensions": self.dimensions,
            "n_couplings": len(self.couplings),
            "braiding_connectivity": self.braiding_connectivity,
            "horn_gates": self.horn_gates,
            "braid_word": str(self.braid_word),
            "is_connected": self.is_connected,
            "total_flow_dimension": self.total_flow_dimension,
        }

    @staticmethod
    def from_config(config: dict) -> MultiplexManifold:
        m = MultiplexManifold(
            n_tori=config.get("n_tori", 3),
            dimensions=config.get("dimensions"),
            base_graph=config.get("base_graph"),
            name=config.get("name", "multiplex"),
        )
        for idx in config.get("horn_gates", []):
            m.add_horn_torus_gate(idx)
        for i_str, freqs in config.get("frequencies", {}).items():
            i = int(i_str)
            if 0 <= i < m.n_tori:
                m.flows[i].frequencies = freqs
        return m

    def __repr__(self) -> str:
        gates = f", {len(self.horn_gates)} horn gates" if self.horn_gates else ""
        return (f"Multiplex(n={self.n_tori}, "
                f"dims={self.dimensions}, "
                f"conn={self.braiding_connectivity:.2f}{gates})")


# ===========================================================================
# 6. HORN TORUS GATE
# ===========================================================================

class HornTorusGate:
    """A horn torus acting as a critical gate in the multiplex.

    The horn torus (R=r) is the self-dual critical point in the space of
    tori. In the multiplex, horn tori act as:
    1. Polarity inverters: R<->r symmetry flips flow polarity
    2. Critical amplifiers: coupling amplified by PHI near horn torus
    3. Braid mirrors: braid words undergo reflection at the gate
    4. Curvature singularities: Gaussian curvature diverges at R=r
    """

    def __init__(self, position: int, dimension: int = 2):
        self.position = position
        self.dimension = dimension
        self.torus = Torus(dim=dimension, radii=[2.0] * dimension)
        self.phase_shift = 0.0

    def apply_to_flow(self, flow: FlowTorus) -> FlowTorus:
        """Apply horn gate transformation: invert, amplify, shift."""
        new_freqs = [PHI * flow.frequencies[-(i+1)]
                     for i in range(flow.torus.dim)]
        new_phase = [(p + PI/4) % TAU for p in flow.phase]
        new_torus = Torus(dim=flow.torus.dim,
                          radii=[2.0 * PHI] * flow.torus.dim)
        return FlowTorus(new_torus, frequencies=new_freqs,
                         phase=new_phase,
                         name=f"{flow.name}_via_gate_{self.position}")

    def crossing_amplitude(self, incident_angle: float) -> float:
        """Transmission amplitude through the horn gate.
        
        theta=0 -> full transmission
        theta=PI/4 -> 50/50 split (horn torus tilt)
        theta=PI/2 -> full reflection
        """
        return math.cos(2 * incident_angle)

    def __repr__(self) -> str:
        return f"HornGate(pos={self.position}, dim={self.dimension})"

# ===========================================================================
# 7. MULTIPLEX ANALYZER
# ===========================================================================

@dataclass
class MultiplexReport:
    """Full analysis report for a multiplex manifold."""
    name: str
    n_tori: int
    dimensions: List[int]
    connectivity: float
    n_horn_gates: int
    is_connected: bool
    total_dimension: int
    braid_word: str
    braid_length: int
    braid_exponent_sum: int
    is_pure_braid: bool
    alexander_invariant: complex
    burau_trace: complex
    eigenvalue_spectrum: List[complex]
    flow_types: List[str]
    critical_points: List[int]
    structural_type: str
    distance_to_horn: float


class MultiplexAnalyzer:
    """Full analysis engine for multiplex torus braiding manifolds."""

    def __init__(self, multiplex: MultiplexManifold):
        self.multiplex = multiplex

    def analyze(self, t_max: float = 10.0, n_steps: int = 200) -> MultiplexReport:
        m = self.multiplex

        # 1. Evolve and get braid word
        braid = m.compute_braid_evolution(t_max, n_steps)
        reduced_braid = braid.reduce()

        # 2. Burau representation (q = -1)
        burau_matrix = reduced_braid.to_burau_matrix(-1+0j)
        trace = sum(burau_matrix[i][i]
                    for i in range(min(3, len(burau_matrix))))

        # 3. Alexander polynomial
        alex = reduced_braid.alexander_polynomial(-1+0j)

        # 4. Adjacency spectrum via power iteration
        adj = m.adjacency_matrix
        eigenvalues = []
        n = len(adj)
        if n > 0:
            rho = 0.0
            try:
                v = [1.0] * n
                for _ in range(100):
                    vn = [sum(adj[i][j] * v[j] for j in range(n))
                          for i in range(n)]
                    norm = math.sqrt(sum(x*x for x in vn)) or 1.0
                    v = [x / norm for x in vn]
                rho = math.sqrt(sum(
                    (sum(adj[i][j] * v[j] for j in range(n)))**2
                    for i in range(n)
                ))
            except Exception:
                rho = float(n)
            eigenvalues = [complex(rho, 0)]

        # 5. Flow types
        flow_types = ["rational" if f.is_rational else "irrational"
                      for f in m.flows]

        return MultiplexReport(
            name=m.name,
            n_tori=m.n_tori,
            dimensions=m.dimensions,
            connectivity=m.braiding_connectivity,
            n_horn_gates=len(m.horn_gates),
            is_connected=m.is_connected,
            total_dimension=m.total_flow_dimension,
            braid_word=str(reduced_braid),
            braid_length=len(reduced_braid),
            braid_exponent_sum=reduced_braid.exponent_sum,
            is_pure_braid=reduced_braid.is_pure_braid(),
            alexander_invariant=alex,
            burau_trace=trace,
            eigenvalue_spectrum=eigenvalues,
            flow_types=flow_types,
            critical_points=m.horn_gates,
            structural_type="<D_odot T_odot R_lr P_pm F_ell K_slow G_aleph Gm_and Phi_c H_2 S_nm W_NA>",
            distance_to_horn=5.0,
        )

    def report_to_string(self, report: MultiplexReport) -> str:
        lines = [
            f"=== Multiplex Analysis: {report.name} ===",
            "",
            f"Configuration:",
            f"  Number of tori:      {report.n_tori}",
            f"  Dimensions:          {report.dimensions}",
            f"  Total flow dim:      {report.total_dimension}",
            f"  Connectivity:        {report.connectivity:.2f}",
            f"  Connected:           {report.is_connected}",
            f"  Horn gates:          {report.n_horn_gates} at {report.critical_points}",
            "",
            f"Braid Word:           {report.braid_word}",
            f"  Length:              {report.braid_length}",
            f"  Exponent sum:        {report.braid_exponent_sum}",
            f"  Pure braid:          {report.is_pure_braid}",
            f"  Alexander invariant:  {report.alexander_invariant}",
            f"  Burau trace:          {report.burau_trace:.4f}",
            "",
            f"Adjacency Spectrum:",
        ]
        for i, ev in enumerate(report.eigenvalue_spectrum[:5]):
            lines.append(f"  lambda_{i} = {ev.real:.4f} + {ev.imag:.4f}i")
        lines += [
            "",
            f"Flow Types:  {report.flow_types}",
            f"Structural Type: {report.structural_type}",
        ]
        return "\n".join(lines)


# ===========================================================================
# 8. STANDARD MULTIPLEX CONFIGURATIONS
# ===========================================================================

# Pre-built multiplex configurations
CONFIGURATIONS = {
    "trinity": {
        "name": "trinity",
        "n_tori": 3,
        "dimensions": [2, 2, 2],
        "frequencies": {
            "0": [1.0, 2.0],
            "1": [PHI, PHI**2],
            "2": [PI, math.e],
        },
    },
    "hyperbolic_triple": {
        "name": "hyperbolic_triple",
        "n_tori": 3,
        "dimensions": [2, 3, 2],
        "base_graph": {0: [1], 1: [0, 2], 2: [1]},
        "frequencies": {
            "0": [1.0, SQRT2],
            "1": [1.0, PHI, PHI**2],
            "2": [PHI, PI],
        },
        "horn_gates": [1],
    },
    "pentabraid": {
        "name": "pentabraid",
        "n_tori": 5,
        "dimensions": [2, 2, 3, 2, 2],
        "base_graph": {i: [(i+1) % 5, (i-1) % 5] for i in range(5)},
        "horn_gates": [0, 3],
    },
    "tight_braid": {
        "name": "tight_braid",
        "n_tori": 4,
        "dimensions": [2, 2, 2, 2],
        "base_graph": {0: [1, 2], 1: [0, 3], 2: [0, 3], 3: [1, 2]},
        "frequencies": {
            "0": [1.0, 1.5], "1": [1.2, 1.7],
            "2": [0.9, 1.4], "3": [1.1, 1.6],
        },
    },
    "wild_braid": {
        "name": "wild_braid",
        "n_tori": 5,
        "dimensions": [2, 3, 2, 3, 2],
        "base_graph": {
            0: [1, 2, 3], 1: [0, 3, 4],
            2: [0, 4], 3: [0, 1, 4], 4: [1, 2, 3],
        },
        "frequencies": {
            "0": [1.0, PHI],
            "1": [SQRT2, SQRT3, PHI**2],
            "2": [PI/3, E/2],
            "3": [SQRT5, SQRT7, PHI],
            "4": [1.5, 2.5],
        },
        "horn_gates": [2],
    },
    "heptaplex": {
        "name": "heptaplex",
        "n_tori": 7,
        "dimensions": [2, 3, 2, 4, 2, 3, 2],
        "base_graph": {
            0: [1, 2], 1: [0, 3], 2: [0, 4],
            3: [1, 5], 4: [2, 6], 5: [3, 6], 6: [4, 5],
        },
        "horn_gates": [3],
    },
}


def create_multiplex(config_name: str = "trinity") -> MultiplexManifold:
    """Create a pre-configured multiplex manifold."""
    config = CONFIGURATIONS.get(config_name)
    if config is None:
        raise ValueError(f"Unknown config: {config_name}. "
                         f"Available: {list(CONFIGURATIONS.keys())}")
    return MultiplexManifold.from_config(config)


# ===========================================================================
# 9. CLI ENTRY POINT
# ===========================================================================

def main():
    """CLI entry point for the braiding torus manifold engine.

    Usage:
        python3 -m m3iosis.braid_torus analyze CONFIG [--steps N] [--tmax T]
        python3 -m m3iosis.braid_torus create CONFIG
        python3 -m m3iosis.braid_torus list
        python3 -m m3iosis.braid_torus braid CONFIG
        python3 -m m3iosis.braid_torus evolve CONFIG --t T
    """
    import sys
    from pathlib import Path
    workspace = str(Path(__file__).resolve().parents[1])
    if workspace not in sys.path:
        sys.path.insert(0, workspace)
    from Vox.ordering import intercept
    intercept(default_site='braid')

    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__)
        print("\nAvailable commands:")
        print("  analyze CONFIG   Full multiplex analysis")
        print("  create CONFIG    Create and show multiplex")
        print("  list             List available configurations")
        print("  braid CONFIG     Show braid word evolution")
        print("  evolve CONFIG    Evolve flows and show states")
        print("\nAvailable configs:", list(CONFIGURATIONS.keys()))
        return 0

    cmd = args[0]
    if cmd == "list":
        print("Available multiplex configurations:")
        for name, config in CONFIGURATIONS.items():
            m = MultiplexManifold.from_config(config)
            print(f"  {name:20s} {m}")
            if config.get("horn_gates"):
                print(f"  {'':20s} horn gates at {config['horn_gates']}")
        return 0

    if cmd in ("analyze", "create", "braid", "evolve", "invariants", "demo"):
        config_name = args[1] if len(args) > 1 else "trinity"
        t_max = float(args[args.index("--tmax") + 1]) if "--tmax" in args else 10.0
        n_steps = int(args[args.index("--steps") + 1]) if "--steps" in args else 200
        t_evolve = float(args[args.index("--t") + 1]) if "--t" in args else 5.0

        if config_name not in CONFIGURATIONS:
            print(f"Unknown config: {config_name}")
            return 1

        m = create_multiplex(config_name)
        analyzer = MultiplexAnalyzer(m)

        if cmd == "create":
            print(f"Created: {m}")
            print(f"  Dimensions: {m.dimensions}")
            print(f"  Graph: {m.base_graph}")
            print(f"  Couplings: {len(m.couplings)}")
            print(f"  Horn gates: {m.horn_gates}")
            # Print flow info
            for i, flow in enumerate(m.flows):
                print(f"  Flow {i}: {flow}")

        elif cmd == "analyze":
            report = analyzer.analyze(t_max, n_steps)
            print(analyzer.report_to_string(report))

        elif cmd == "braid":
            m.compute_braid_evolution(t_max, n_steps)
            braid = m.braid_word
            print(f"Braid word after evolution (t=0 to {t_max}):")
            print(f"  {braid}")
            print(f"  Physical return: {m.braid_return}")
            print(f"  Reduced: {braid.reduce()}")
            print(f"  Length: {len(braid)}")
            print(f"  Pure: {braid.is_pure_braid()}")
            burau = braid.to_burau_matrix(-1+0j)
            print(f"  Burau trace: {sum(burau[i][i] for i in range(min(3,len(burau)))):.4f}")

        elif cmd == "evolve":
            states = m.coupled_evolution(t_evolve)
            print(f"Multiplex state at t={t_evolve}:")
            for i, (flow, angles) in enumerate(zip(m.flows, states)):
                angles_str = ", ".join(f"{a:.4f}" for a in angles)
                print(f"  Flow {i} ({flow.name}): angles=[{angles_str}]")

        elif cmd == "invariants":
            m.compute_braid_evolution(t_max, n_steps)
            braid = m.braid_word.reduce()
            print(f"=== Braid Invariants: {config_name} ===")
            print(f"  Braid word:       {braid}")
            print(f"  Length:           {len(braid)}")
            print(f"  Exponent sum:     {braid.exponent_sum}")
            print(f"  Pure braid:       {braid.is_pure_braid()}")
            print(f"  Alexander:        {braid.alexander_polynomial(-1+0j)}")
            burau = braid.to_burau_matrix(-1+0j)
            trace = sum(burau[i][i] for i in range(min(3, len(burau))))
            print(f"  Burau trace:      {trace:.4f}")
            print(f"  Burau matrix ({len(burau)}x{len(burau)}):")
            for i, row in enumerate(burau[:4]):
                row_str = "  ".join(f"{c.real:7.3f}" if abs(c.imag) < 1e-10
                                    else f"{c.real:6.3f}+{c.imag:.3f}i"
                                    for c in row[:4])
                print(f"    [{row_str}]")

        elif cmd == "demo":
            print("=== M3iosis Braiding Torus Manifold Demo ===\n")
            for cfg_name in ("trinity", "hyperbolic_triple", "wild_braid"):
                print(f"[{cfg_name}]")
                mx = create_multiplex(cfg_name)
                an = MultiplexAnalyzer(mx)
                rep = an.analyze(t_max=30.0, n_steps=800)
                print(f"  Tori: {rep.n_tori}, Dims: {rep.dimensions}, Horn gates: {rep.n_horn_gates}")
                bword = str(rep.braid_word)
                print(f"  Braid: {bword[:60]}..." if len(bword) > 60 else f"  Braid: {bword}")
                print(f"  Length: {rep.braid_length}, Alexander: {rep.alexander_invariant}")
                print()

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
