#!/usr/bin/env python3
"""
three_body_horn.py — 3-Body Problem Parameterized onto the Horn Torus
======================================================================

Implements the parameterization: mapping the planar 3-body problem onto
a 3-torus multiplex manifold where the horn torus (R=r) acts as the
critical topological threshold separating bound states from scattering/escape.

Core mapping:
  Action-angle variables (E, J) → horn torus radii R∝J, r∝|E|
  Jacobi angular coordinates → torus angles θ₁, θ₂, θ₃
  Gravitational coupling → braiding generators σ₁, σ₂
  Shape space (McGehee blow-up) → spindle region of the torus

The horn gate condition (R=r) is precisely the Jacobian critical energy
where the system transitions between elliptic (bound) and hyperbolic (escape)
states. At this critical point, the braid word collapses into a pure braid
with minimal word length — the topological signature of a figure-8
choreography or triple collision.

Author: Lando(odot)perator
"""

from __future__ import annotations
import math, json, sys, os
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Tuple, Dict
from pathlib import Path

# --- m3iosis imports ---
from m3iosis.braid_torus import (
    Torus, FlowTorus, BraidingCoupling, BraidWord,
    MultiplexManifold, MultiplexAnalyzer, HornTorusGate,
    PI, TAU, PHI, SQRT2, SQRT3, SQRT5, SQRT7, E
)

# === Normalized Constants ===
G = 1.0       # Gravitational constant
M_SUN = 1.0   # Solar mass
AU = 1.0      # Astronomical unit

# ===================================================================
# 1. ACTION-ANGLE → RADII MAPPING
# ===================================================================

def horn_ratio_from_actions(J: float, E: float) -> float:
    """
    Map action variables (J, E) to the horn torus radius ratio R/r.

    Physics:
      R ∝ J            — major radius proportional to total angular momentum
      r ∝ |E|          — minor radius proportional to binding energy
      R/r = J/|E|      — horn at R/r = 1.0

    Returns:
      horn_ratio = R/r
       > 1.1  → ring torus (bound, KAM-stable)
       ~ 1.0  → horn torus (critical, escape threshold)
       < 0.9  → spindle torus (scattering, chaotic)
    """
    if abs(E) < 1e-15:
        return float('inf') if J > 0 else 1.0
    return abs(J) / abs(E)

def classify_orbit(horn_ratio: float) -> str:
    """Classify the orbital regime from the horn ratio."""
    if horn_ratio > 1.1:
        return "BOUND (Ring Torus)"
    elif horn_ratio >= 0.9:
        return "CRITICAL (Horn Torus)"
    else:
        return "SCATTERING (Spindle Torus)"

def map_actions_to_radii(J: float, E: float,
                          base_scale: float = 2.0) -> Tuple[float, float]:
    """
    Map (J, E) to explicit torus radii.

    R = base_scale * J/J_ref  (major radius)
    r = base_scale * |E|/E_ref  (minor radius)

    At horn: R = r = base_scale.
    """
    J_ref = 1.0
    E_ref = 1.0
    R = base_scale * abs(J) / J_ref if J != 0 else base_scale * 0.5
    r = base_scale * abs(E) / E_ref if E != 0 else base_scale * 0.5
    # Clamp to prevent degenerate tori
    R = max(R, 0.1)
    r = max(r, 0.1)
    return R, r

# ===================================================================
# 2. JACOBI COORDINATES → TORUS ANGLES
# ===================================================================

def jacobi_angles(m1: float, m2: float, m3: float,
                  theta1: float = 0.0, theta2: float = PI/3,
                  theta3: float = 2*PI/3) -> List[List[float]]:
    """
    Map Jacobi angular coordinates for the 3-body system onto
    the 3-torus angles.

    For the planar 3-body problem, we fix the center of mass and
    use Jacobi coordinates:
      - ρ₁: vector from m₁ to the center of mass of (m₂+m₃)
      - ρ₂: vector from m₂ to m₃

    The angles of ρ₁ and ρ₂ define the shape-space orientation.
    We map these to the torus angles θ₁, θ₂, θ₃ for each body.

    Args:
      m1, m2, m3: masses
      theta1, theta2, theta3: initial angular positions (radians)

    Returns:
      List of angle lists: [[th1_a, th1_b], [th2_a, th2_b], [th3_a, th3_b]]
      representing the two angular degrees of freedom per body.
    """
    # Total mass
    M = m1 + m2 + m3
    # Mass ratios for Jacobi coordinate system
    mu12 = (m1 * m2) / (m1 + m2)
    mu123 = (m1 + m2) * m3 / M

    # Jacobi angles: the angle of ρ₁ (outer pair) and ρ₂ (inner pair)
    phi_outer = theta1  # angle of body 1 relative to COM of (m2+m3)
    phi_inner = theta2 - theta3  # relative angle between bodies 2 and 3

    # Map to torus angles: each body gets 2 angles (the S¹×S¹ of T²)
    # Body 1: COM angle + outer Jacobi angle
    angles_1 = [phi_outer % TAU, (phi_outer + PI/2) % TAU]
    # Body 2: inner Jacobi angle + relative phase
    angles_2 = [phi_inner % TAU, (phi_inner + PI/3) % TAU]
    # Body 3: inner Jacobi angle + conjugate phase
    angles_3 = [(-phi_inner) % TAU, ((-phi_inner) + PI/3) % TAU]

    return [angles_1, angles_2, angles_3]

# ===================================================================
# 3. THREE-BODY HORN MANIFOLD
# ===================================================================

class ThreeBodyHornManifold:
    """
    A 3-torus multiplex manifold parameterizing the planar 3-body problem.

    The manifold encodes:
      - 3 tori (one per body), each T²
      - Keplerian angular frequencies on each torus
      - Gravitational couplings as braiding generators
      - A horn gate at the critical escape/collision boundary

    Structural type:
      ⟨𐑦𐑸𐑾𐑹𐑐𐑧𐑔𐑠⊙𐑖𐑳𐑭⟩
      (self-written topology, bidirectional coupling, Frobenius-special parity,
       quantum fidelity, slow kinetics, maximal cardinality, sequential composition,
       critical self-modeling, 2-step chirality, heterogeneous stoichiometry,
       integer winding)
    """

    def __init__(self, m1: float = 1.0, m2: float = 1.0, m3: float = 1.0,
                 E: float = -1.0, J: float = 1.0,
                 theta1: float = 0.0, theta2: float = PI/3,
                 theta3: float = 2*PI/3,
                 name: str = "three_body_horn"):
        self.masses = [m1, m2, m3]
        self.E = E          # Total orbital energy
        self.J = J          # Total angular momentum
        self.name = name

        # 1. Compute horn ratio
        self.horn_ratio = horn_ratio_from_actions(J, E)
        self.orbit_class = classify_orbit(self.horn_ratio)
        self.R, self.r = map_actions_to_radii(J, E)

        # 2. Compute Jacobi angles
        self.jacobi_angles = jacobi_angles(m1, m2, m3, theta1, theta2, theta3)

        # 3. Create the multiplex manifold
        self.multiplex = self._build_multiplex()

        # 4. Analysis results (populated by analyze())
        self.report = None
        self.braid_word = None
        self.braid_reduced = None


    def _gravitational_coupling_strength(self, mi: float, mj: float,
                                          dist: float = 1.0) -> float:
        """Gravitational coupling strength proportional to G*m_i*m_j/r²."""
        return G * mi * mj / (dist * dist) if dist > 0 else 1.0

    def _kepler_frequencies(self, body_idx: int, R: float) -> List[float]:
        """
        Keplerian angular frequencies from Jacobi coordinate structure,
        scaled by binding energy AND angular momentum.

        ω_i = |E|^(3/2) * f_i(body_idx) * g(J, E)

        where:
          f_i depends on Jacobi coordinate structure:
            Body 0: outer orbit around COM of (m2+m3)
            Body 1: inner pair member, intermediate
            Body 2: inner pair member, tightest

          g(J, E) = √(|E| / |J|)  — centrifugal scaling:
            J >> |E| (ring torus, high J):   orbits expand → ω decreases
            J << |E| (spindle, low J):       orbits tighten → ω increases
            J = |E| (horn torus, critical):  g = 1.0 (natural frequency)

        This captures the 3-body physics: high angular momentum systems
        have slower orbital frequencies (more spread out) and produce
        less braiding. Low-J systems are tighter, faster, and braid more.
        """
        m1, m2, m3 = self.masses
        M_total = m1 + m2 + m3

        # Centrifugal scaling: J >> |E| → slower frequencies
        # Prevent blow-up at J=0 (figure-8 choreography)
        J_eff = abs(self.J) if abs(self.J) > 1e-15 else 0.01
        centrifugal = math.sqrt(abs(self.E) / J_eff) if abs(self.E) > 1e-15 else 1.0

        # Energy scaling: ω ∝ |E|^(3/2) from Kepler's third law
        energy_scale = abs(self.E) ** 1.5 if abs(self.E) > 1e-15 else 1.0

        # Jacobi structural factors (frequency ratios between bodies)
        if body_idx == 0:
            M_eff = m2 + m3
            a_factor = 1.5  # outer orbit
        elif body_idx == 1:
            M_eff = M_total
            a_factor = 0.8  # inner pair, intermediate
        else:
            M_eff = M_total
            a_factor = 0.5  # inner pair, tightest

        # Base Jacobi frequency factor
        omega_jacobi = math.sqrt(M_eff / (a_factor ** 3)) if a_factor > 0 else 1.0

        # Full Keplerian frequency with all scalings
        omega_base = energy_scale * omega_jacobi * centrifugal

        # Two components: Keplerian + PHI drift for irrationality
        return [omega_base, omega_base * PHI]
    def _build_multiplex(self) -> MultiplexManifold:
        """Build the 3-torus multiplex from (E,J) parameters."""
        m1, m2, m3 = self.masses
        n = 3

        # Create base manifold
        mp = MultiplexManifold(n_tori=n, dimensions=[2, 2, 2],
                               name=self.name)

        # Configure each torus with Jacobi-inspired radii
        for i in range(n):
            # Major radius R (∝ J), Minor radius r (∝ |E|)
            mp.tori[i] = Torus(dim=2, radii=[self.R, self.r])

            # Keplerian frequencies on each torus
            mp.flows[i].frequencies = self._kepler_frequencies(
                i, self.R
            )
            # Set initial phases from Jacobi angles
            mp.flows[i].phase = self.jacobi_angles[i]

        # Set up gravitational braiding couplings
        # In the planar 3-body problem, the three bodies form a triangle.
        # Close approaches between pairs generate braid crossings.
        # We map gravitational potential G*m_i*m_j/r_ij to coupling strength.

        # Coupling 1: Body 1 ↔ Body 2  (σ₁ generator)
        g12 = self._gravitational_coupling_strength(m1, m2)
        c1 = BraidingCoupling(0, 1, strength=g12 * PHI,
                              braid_generator=1)
        mp.couplings.append(c1)

        # Coupling 2: Body 2 ↔ Body 3  (σ₂ generator)
        g23 = self._gravitational_coupling_strength(m2, m3)
        c2 = BraidingCoupling(1, 2, strength=g23 * PHI,
                              braid_generator=2)
        mp.couplings.append(c2)

        # Coupling 3: Body 1 ↔ Body 3  (long-range, σ₁σ₂σ₁)
        g13 = self._gravitational_coupling_strength(m1, m3, dist=1.5)
        c3 = BraidingCoupling(0, 2, strength=g13 * PHI * 0.5,
                              braid_generator=1,
                              coupling_type="long_range")
        mp.couplings.append(c3)

        # Horn gate condition: if J/|E| ≈ 1, set torus 0 as horn gate
        if 0.9 <= self.horn_ratio <= 1.1:
            mp.add_horn_torus_gate(0)
            # At horn gate, amplify all couplings by PHI
            for c in mp.couplings:
                c.strength *= PHI

        return mp

    def compute_braid_evolution(self, t_max: float = 20.0,
                                 n_steps: int = 800) -> BraidWord:
        """Evolve the 3-body system and compute its braid word."""
        self.braid_word = self.multiplex.compute_braid_evolution(t_max, n_steps)
        self.braid_reduced = self.braid_word.reduce()
        return self.braid_reduced

    def analyze(self, t_max: float = 20.0, n_steps: int = 800) -> dict:
        """Full analysis of the 3-body horn torus system."""
        self.compute_braid_evolution(t_max, n_steps)
        braid = self.braid_reduced
        n = 3

        # Burau representation
        burau = braid.to_burau_matrix(-1+0j)
        trace = sum(burau[i][i] for i in range(min(n, len(burau))))

        # Alexander polynomial
        alex = braid.alexander_polynomial(-1+0j)

        # Horn gate analysis
        is_at_horn = 0.9 <= self.horn_ratio <= 1.1
        horn_deviation = abs(self.horn_ratio - 1.0)

        self.report = {
            "name": self.name,
            "masses": self.masses,
            "E": self.E,
            "J": self.J,
            "horn_ratio": self.horn_ratio,
            "orbit_class": self.orbit_class,
            "horn_condition": is_at_horn,
            "horn_deviation": horn_deviation,
            "R_major": self.R,
            "r_minor": self.r,
            "torus_type": "HORN" if is_at_horn else ("RING" if self.R > self.r else "SPINDLE"),
            "braid_word": str(braid),
            "braid_length": len(braid),
            "exponent_sum": braid.exponent_sum,
            "is_pure_braid": braid.is_pure_braid(),
            "n_horn_gates": len(self.multiplex.horn_gates),
            "burau_trace": trace.real if abs(trace.imag) < 1e-10 else trace,
            "alexander_invariant": alex.real if abs(alex.imag) < 1e-10 else alex,
        }
        return self.report

    def print_report(self) -> None:
        """Pretty-print the analysis report."""
        if not self.report:
            self.analyze()
        r = self.report
        print(f"\n{'='*60}")
        print(f"  Three-Body Horn Torus Analysis: {r['name']}")
        print(f"{'='*60}")
        print(f"\n  Masses:              {r['masses']}")
        print(f"  Energy:              {r['E']:.4f}")
        print(f"  Angular Momentum:    {r['J']:.4f}")
        print(f"  Horn Ratio (R/r):    {r['horn_ratio']:.4f}")
        print(f"  Orbit Class:         {r['orbit_class']}")
        print(f"  Torus Type:          {r['torus_type']}")
        print(f"  R (major radius):    {r['R_major']:.4f}")
        print(f"  r (minor radius):    {r['r_minor']:.4f}")
        print(f"\n  Horn Gates:          {r['n_horn_gates']}")
        print(f"\n  --- Braid Invariants ---")
        print(f"  Braid Word:          {r['braid_word'][:80]}")
        bw = r['braid_word']
        if len(bw) > 80:
            print(f"  ... ({len(bw)-80} more chars)")
        print(f"  Braid Length:        {r['braid_length']}")
        print(f"  Exponent Sum:        {r['exponent_sum']}")
        print(f"  Pure Braid:          {r['is_pure_braid']}")
        print(f"  Burau Trace:         {r['burau_trace']:.6f}")
        print(f"  Alexander Invariant: {r['alexander_invariant']:.6f}")

        # Physical interpretation
        print(f"\n  --- Physical Interpretation ---")
        if r['is_pure_braid']:
            print(f"  ✓ Pure braid: system has a periodic orbit")
            print(f"    (figure-8 choreography or recurrent orbit)")
        else:
            print(f"  ✗ Impure braid: chaotic / scattering state")
        if r['horn_condition']:
            print(f"  ⚠  CRITICAL: System at horn torus boundary!")
            print(f"     Escape/collision threshold.")
        print(f"  Burau trace {r['burau_trace']:.2f}: ", end="")
        bt = r['burau_trace']
        if abs(bt) <= 3.0:
            print(f"minimal trace — pure braid signature")
        elif abs(bt) <= PHI * 3:
            print(f"amplified by horn gate (×PHI)")
        else:
            print(f"wild — chaotic regime")
        print()

    def to_json(self) -> str:
        """Serialize analysis to JSON."""
        if not self.report:
            self.analyze()
        return json.dumps(self.report, indent=2, default=str)

# ===================================================================
# 4. EXPERIMENTAL SWEEPS
# ===================================================================

def sweep_energy(J: float = 1.0, E_range: Tuple[float, float] = (-5.0, -0.2),
                 n_points: int = 10) -> List[dict]:
    """
    Sweep across energy values at fixed J.
    Shows the transition from BOUND → HORN → SCATTERING as |E| decreases.
    """
    results = []
    for k in range(n_points):
        E = E_range[0] + (E_range[1] - E_range[0]) * k / (n_points - 1)
        tbh = ThreeBodyHornManifold(E=E, J=J, name=f"sweep_E_{k}")
        rep = tbh.analyze(t_max=30.0, n_steps=600)
        results.append(rep)
    return results

def sweep_horn_ratio(n_points: int = 21) -> List[dict]:
    """
    Sweep the horn ratio R/r from 0.5 to 2.0, tracking invariants.
    Demonstrates the topological simplifier effect at R/r=1.0.
    """
    results = []
    for k in range(n_points):
        ratio = 0.5 + 1.5 * k / (n_points - 1)
        E = -1.0
        J = ratio * abs(E)
        tbh = ThreeBodyHornManifold(E=E, J=J, name=f"horn_sweep_{k:.3f}")
        rep = tbh.analyze(t_max=20.0, n_steps=400)
        results.append(rep)
    return results

def classic_figure_eight() -> dict:
    """
    Test the Chenciner-Montgomery figure-8 choreography parameters.
    Equal masses, zero angular momentum, specific energy.
    The figure-8 has J=0, so horn_ratio→0 → spindle torus.
    """
    tbh = ThreeBodyHornManifold(m1=1.0, m2=1.0, m3=1.0,
                                 E=-1.5, J=0.01,
                                 name="figure_eight")
    return tbh.analyze(t_max=40.0, n_steps=1000)

def lagrange_equilateral() -> dict:
    """
    Lagrange equilateral triangle solution.
    Equal masses, specific ratio of J/E.
    """
    tbh = ThreeBodyHornManifold(m1=1.0, m2=1.0, m3=1.0,
                                 E=-1.0, J=0.577,
                                 theta1=0.0, theta2=2*PI/3, theta3=4*PI/3,
                                 name="lagrange_equilateral")
    return tbh.analyze(t_max=20.0, n_steps=400)

# ===================================================================
# 5. VISUALIZATION
# ===================================================================

def plot_horn_sweep(results: List[dict],
                    save_path: Optional[str] = None) -> None:
    """
    Plot braid invariants as a function of horn ratio R/r.
    Shows the topological simplifier effect at the critical point.
    """
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not available, skipping plot")
        return

    ratios = [r['horn_ratio'] for r in results]
    lengths = [r['braid_length'] for r in results]
    pure = [1.0 if r['is_pure_braid'] else 0.0 for r in results]
    traces = [r['burau_trace'] for r in results]
    alex = [r['alexander_invariant'] for r in results]

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle("3-Body Horn Torus Sweep: Topological Simplifier Effect",
                 fontsize=14, fontweight='bold')

    # Braid length vs horn ratio
    ax = axes[0, 0]
    ax.plot(ratios, lengths, 'o-', color='#4A90D9', lw=2, markersize=6)
    ax.axvline(x=1.0, color='gold', lw=3, ls='--', alpha=0.7, label='Horn gate (R=r)')
    ax.set_xlabel('Horn Ratio R/r')
    ax.set_ylabel('Braid Length')
    ax.set_title('Braid Word Length')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Pure braid status
    ax = axes[0, 1]
    ax.plot(ratios, pure, 's-', color='#2ECC71', lw=2, markersize=8)
    ax.axvline(x=1.0, color='gold', lw=3, ls='--', alpha=0.7)
    ax.set_xlabel('Horn Ratio R/r')
    ax.set_ylabel('Pure Braid? (1=yes, 0=no)')
    ax.set_title('Pure Braid Detection')
    ax.set_ylim(-0.1, 1.1)
    ax.grid(True, alpha=0.3)

    # Burau trace
    ax = axes[1, 0]
    ax.plot(ratios, traces, 'D-', color='#E67E22', lw=2, markersize=6)
    ax.axvline(x=1.0, color='gold', lw=3, ls='--', alpha=0.7)
    ax.axhline(y=3.0, color='gray', lw=1, ls=':', alpha=0.5,
               label='Pure braid bound')
    ax.axhline(y=-3.0, color='gray', lw=1, ls=':', alpha=0.5)
    ax.set_xlabel('Horn Ratio R/r')
    ax.set_ylabel('Burau Trace')
    ax.set_title('Burau Representation Trace')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Alexander invariant
    ax = axes[1, 1]
    ax.plot(ratios, alex, 'v-', color='#9B59B6', lw=2, markersize=6)
    ax.axvline(x=1.0, color='gold', lw=3, ls='--', alpha=0.7)
    ax.axhline(y=0, color='gray', lw=1, ls=':', alpha=0.5)
    ax.set_xlabel('Horn Ratio R/r')
    ax.set_ylabel('Alexander Invariant')
    ax.set_title('Alexander Polynomial at q=-1')
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"Saved: {save_path}")
    plt.close()


def plot_braid_word_comparison(results: List[dict],
                                save_path: Optional[str] = None) -> None:
    """
    Bar chart comparing braid word metrics across the 3-body regimes.
    """
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not available, skipping plot")
        return

    # Pick 3 representative results: bound, critical, scattering
    bound_idx = min(range(len(results)),
                    key=lambda i: abs(results[i]['horn_ratio'] - 2.0))
    horn_idx = min(range(len(results)),
                   key=lambda i: abs(results[i]['horn_ratio'] - 1.0))
    scatter_idx = min(range(len(results)),
                      key=lambda i: abs(results[i]['horn_ratio'] - 0.5))

    labels = ['Bound\n(R/r=2.0)', 'Horn Gate\n(R/r=1.0)', 'Scattering\n(R/r=0.5)']
    reps = [results[bound_idx], results[horn_idx], results[scatter_idx]]

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    fig.suptitle("3-Body Braid Invariants by Orbital Regime",
                 fontsize=14, fontweight='bold')

    # Braid length
    ax = axes[0]
    vals = [r['braid_length'] for r in reps]
    colors = ['#4A90D9', 'gold', '#E74C3C']
    bars = ax.bar(labels, vals, color=colors, edgecolor='black', lw=1)
    ax.set_ylabel('Braid Length')
    ax.set_title('Braid Word Length')
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                str(v), ha='center', fontweight='bold')

    # Pure braid status
    ax = axes[1]
    vals = [1.0 if r['is_pure_braid'] else 0.0 for r in reps]
    bars = ax.bar(labels, vals, color=colors, edgecolor='black', lw=1)
    ax.set_ylabel('Pure Braid (1=yes)')
    ax.set_title('Braid Purity')
    ax.set_ylim(0, 1.2)
    for bar, v in zip(bars, vals):
        label = "Pure" if v else "Impure"
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.03,
                label, ha='center', fontweight='bold')

    # Burau trace
    ax = axes[2]
    vals = [r['burau_trace'] for r in reps]
    bars = ax.bar(labels, vals, color=colors, edgecolor='black', lw=1)
    ax.axhline(y=3.0, color='gray', lw=1, ls='--', alpha=0.5)
    ax.axhline(y=-3.0, color='gray', lw=1, ls='--', alpha=0.5)
    ax.set_ylabel('Burau Trace')
    ax.set_title('Burau Trace at q=-1')
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                f"{v:.2f}", ha='center', fontweight='bold')

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=200, bbox_inches='tight')
        print(f"Saved: {save_path}")
    plt.close()

# ===================================================================
# 6. CLI ENTRY POINT
# ===================================================================

def main():
    """CLI entry point for the 3-body horn torus parameterization.

    Usage:
        python3 -m m3iosis.three_body_horn analyze [--E E] [--J J]
            [--m1 M1] [--m2 M2] [--m3 M3] [--tmax T] [--steps N]
        python3 -m m3iosis.three_body_horn sweep [--n N] [--plot]
        python3 -m m3iosis.three_body_horn figure_eight
        python3 -m m3iosis.three_body_horn lagrange
        python3 -m m3iosis.three_body_horn all
    """
    import argparse

    parser = argparse.ArgumentParser(
        description="Three-Body Problem → Horn Torus Parameterization"
    )
    parser.add_argument("command", nargs="?", default="analyze",
                        choices=["analyze", "sweep", "figure_eight",
                                 "lagrange", "all", "demo"])
    parser.add_argument("--E", type=float, default=None,
                        help="Total orbital energy")
    parser.add_argument("--J", type=float, default=None,
                        help="Total angular momentum")
    parser.add_argument("--m1", type=float, default=1.0)
    parser.add_argument("--m2", type=float, default=1.0)
    parser.add_argument("--m3", type=float, default=1.0)
    parser.add_argument("--tmax", type=float, default=20.0)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--n", type=int, default=21,
                        help="Number of sweep points")
    parser.add_argument("--plot", action="store_true",
                        help="Generate plots")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")
    parser.add_argument("--output", type=str, default=None,
                        help="Output directory for plots/JSON")

    args = parser.parse_args()
    cmd = args.command

    output_dir = Path(args.output) if args.output else (
        Path(__file__).parent / "visuals"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    # Determine E, J defaults based on command
    if args.E is None:
        E = -2.0 if cmd == "figure_eight" else -1.0
    else:
        E = args.E
    if args.J is None:
        J = 0.01 if cmd == "figure_eight" else (
            0.577 if cmd == "lagrange" else 1.0
        )
    else:
        J = args.J

    if cmd == "analyze":
        tbh = ThreeBodyHornManifold(
            m1=args.m1, m2=args.m2, m3=args.m3,
            E=E, J=J, name="three_body"
        )
        tbh.analyze(t_max=args.tmax, n_steps=args.steps)
        if args.json:
            print(tbh.to_json())
        else:
            tbh.print_report()

        if args.plot:
            # Generate phase visualization
            import numpy as np
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt

            fig, axes = plt.subplots(2, 2, figsize=(14, 10))
            fig.suptitle(
                f"3-Body Horn Torus: E={E:.3f}, J={J:.3f}, "
                f"R/r={tbh.horn_ratio:.3f}",
                fontsize=14, fontweight='bold'
            )

            # Torus radii visualization
            ax = axes[0, 0]
            theta = np.linspace(0, 2*PI, 200)
            R, r = tbh.R, tbh.r
            # Ring torus cross-section
            x = (R + r * np.cos(theta)) * np.cos(theta)
            y = (R + r * np.cos(theta)) * np.sin(theta)
            z = r * np.sin(theta)
            ax.plot(theta, z, 'b-', lw=2, label=f'R={R:.2f}, r={r:.2f}')
            ax.axhline(y=0, color='gold', lw=2, ls='--',
                       label='Horn axis' if tbh.horn_condition else '')
            ax.set_xlabel('Theta')
            ax.set_ylabel('Height')
            ax.set_title(f'Torus Type: {tbh.report["torus_type"]}')
            ax.legend()
            ax.grid(True, alpha=0.3)

            # Braid invariants
            ax = axes[0, 1]
            metrics = ['Length', 'Exponent', 'Pure', 'Horn Gates']
            vals = [tbh.report['braid_length'],
                    tbh.report['exponent_sum'],
                    1 if tbh.report['is_pure_braid'] else 0,
                    tbh.report['n_horn_gates']]
            ax.bar(metrics, vals, color=['#4A90D9', '#E67E22',
                                          '#2ECC71', 'gold'])
            ax.set_title('Braid Invariants')
            for i, v in enumerate(vals):
                ax.text(i, v + 0.3, str(v), ha='center', fontweight='bold')

            # Phase evolution
            ax = axes[1, 0]
            n_steps_show = min(200, args.steps)
            time_pts = np.linspace(0, args.tmax, n_steps_show)
            for i in range(3):
                phase_hist = []
                mp = tbh.multiplex
                mp._prev_states = None
                for t in time_pts:
                    states = mp.coupled_evolution(t, record_braiding=False)
                    if states and i < len(states):
                        phase_hist.append(states[i][0])
                if phase_hist:
                    ax.plot(time_pts, phase_hist, lw=1.5,
                            label=f'Body {i+1}')
            ax.set_xlabel('Time')
            ax.set_ylabel('Phase θ (rad)')
            ax.set_title('Phase Evolution')
            ax.legend()
            ax.grid(True, alpha=0.3)

            # Phase portrait
            ax = axes[1, 1]
            mp = tbh.multiplex
            mp._prev_states = None
            states_hist = {i: [] for i in range(3)}
            for t in time_pts:
                states = mp.coupled_evolution(t, record_braiding=False)
                for i in range(3):
                    if i < len(states) and len(states[i]) >= 2:
                        states_hist[i].append(states[i])
            for i in range(3):
                if states_hist[i]:
                    th0 = [s[0] for s in states_hist[i]]
                    th1 = [s[1] for s in states_hist[i]]
                    ax.plot(th0, th1, lw=0.8, alpha=0.7, label=f'Body {i+1}')
            ax.set_xlabel('θ₀')
            ax.set_ylabel('θ₁')
            ax.set_title('Phase Portrait (θ₀ vs θ₁)')
            ax.legend()
            ax.grid(True, alpha=0.3)

            plt.tight_layout()
            save_path = output_dir / f"three_body_horn_E_{E:.2f}_J_{J:.2f}.png"
            plt.savefig(save_path, dpi=200, bbox_inches='tight')
            print(f"Saved: {save_path}")
            plt.close()

    elif cmd == "sweep":
        results = sweep_horn_ratio(n_points=args.n)

        print(f"\n=== Horn Ratio Sweep ({args.n} points) ===")
        print(f"{'R/r':>8} {'Length':>8} {'Pure':>6} {'Trace':>8} {'Alex':>8} {'Type':>12}")
        print("-" * 60)
        for r in results:
            horn = r['horn_ratio']
            pure = "PURE" if r['is_pure_braid'] else "impure"
            print(f"{horn:>8.3f} {r['braid_length']:>8} {pure:>6} "
                  f"{r['burau_trace']:>8.2f} {r['alexander_invariant']:>8.2f} "
                  f"{r['torus_type']:>12}")

        if args.plot:
            plot_path = output_dir / "three_body_horn_sweep.png"
            plot_horn_sweep(results, str(plot_path))

            comp_path = output_dir / "three_body_horn_comparison.png"
            plot_braid_word_comparison(results, str(comp_path))

        if args.json:
            print(json.dumps(results, indent=2, default=str))

    elif cmd == "figure_eight":
        rep = classic_figure_eight()
        tbh = ThreeBodyHornManifold(E=-1.5, J=0.01, name="figure_eight")
        tbh.report = rep
        tbh.print_report()

    elif cmd == "lagrange":
        rep = lagrange_equilateral()
        tbh = ThreeBodyHornManifold(E=-1.0, J=0.577, name="lagrange")
        tbh.report = rep
        tbh.print_report()

    elif cmd in ("all", "demo"):
        print("\n" + "="*60)
        print("  Three-Body Horn Torus — Complete Demonstration")
        print("="*60)

        # 1. Bound state
        print("\n>>> [1] BOUND STATE (deeply bound, R >> r)")
        b = ThreeBodyHornManifold(E=-3.0, J=1.0, name="bound")
        b.analyze(t_max=30.0, n_steps=600)
        b.print_report()

        # 2. Horn critical state
        print("\n>>> [2] CRITICAL HORN STATE (R = r)")
        h = ThreeBodyHornManifold(E=-1.0, J=1.0, name="critical")
        h.analyze(t_max=30.0, n_steps=600)
        h.print_report()

        # 3. Scattering state
        print("\n>>> [3] SCATTERING STATE (R < r, chaotic)")
        s = ThreeBodyHornManifold(E=-0.3, J=1.0, name="scattering")
        s.analyze(t_max=30.0, n_steps=600)
        s.print_report()

        # 4. Figure-8 choreography
        print("\n>>> [4] FIGURE-8 CHOREOGRAPHY")
        classic_figure_eight()
        f = ThreeBodyHornManifold(E=-1.5, J=0.01, name="figure_eight")
        f.analyze(t_max=40.0, n_steps=800)
        f.print_report()

        # 5. Full horn sweep
        print("\n>>> [5] HORN RATIO SWEEP (R/r: 0.5 → 2.0)")
        results = sweep_horn_ratio(n_points=15)
        pure_count = sum(1 for r in results if r['is_pure_braid'])
        print(f"  Pure braids detected: {pure_count}/{len(results)}")
        print(f"  (Expected: pure braids cluster near R/r ≈ 1.0)")

        if args.plot:
            plot_horn_sweep(results,
                str(output_dir / "three_body_horn_sweep_demo.png"))
            plot_braid_word_comparison(results,
                str(output_dir / "three_body_horn_comparison_demo.png"))
            print(f"\n  Plots saved to {output_dir}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
