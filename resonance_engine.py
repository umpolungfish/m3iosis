"""
m3iosis/resonance_engine.py — Structural Resonance Calculator
==================================================================

Computes the full coupling landscape between any two systems using the
Imscribing Grammar's structural primitives and the MoDoT toolchain.

RESONANCE PRINCIPLE:
  Two systems resonate when their structural types are complementary on
  some primitive axes and congruent on others. The resonance is quantified
  by the click-maths fusion test: if A and B are complementary on exactly
  ONE live conjugate pair (D↔W, T↔H, R↔S), they fuse spontaneously.
  
  If they fuse, the emergent composite has properties neither system
  possesses alone — this is structural catalysis.

IMMEDIATE APPLICATIONS:
  • Drug discovery: protein–ligand structural compatibility
  • Materials science: dopant–host lattice matching
  • Financial modeling: market–instrument structural coupling
  • Consciousness studies: cognitive–environment resonance
  • Chemical synthesis: reactant–catalyst compatibility

Author: Lando⊗⊙perator
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ── Paths ──────────────────────────────────────────────────────────────────
MODOOT_ROOT = Path("/home/mrnob0dy666/imsgct/MoDoT")
ASK_BIN = MODOOT_ROOT / "ask_native" / "target" / "release" / "ask"
sys.path.insert(0, str(MODOOT_ROOT))

from modot.natures import NatureRegistry, cotype as compute_cotype
from modot.jump_tools import paradice_map, universe_jump

from m3iosis.catalog_client import (
    catalog_lookup,
    compute_distance as ig_distance,
    click_compatibility,
    sweep_source,
)

# ── Conjugate Pairs (the "charge table") ───────────────────────────────────
# D↔W, T↔H, R↔S are LIVE — they carry the structural charge
# P↔F, K↔G, Gm↔Ph are PINNED — they carry fixed structural identity
LIVE_PAIRS: Dict[str, str] = {"D": "W", "T": "H", "R": "S", "W": "D", "H": "T", "S": "R"}
PINNED_PAIRS: Dict[str, str] = {"P": "F", "F": "P", "K": "G", "G": "K", "Gm": "Ph", "Ph": "Gm"}

# ── Glyph↔name mapping ────────────────────────────────────────────────────
PRIMITIVE_NAMES: Dict[str, str] = {
    "Ð": "dim", "Þ": "top", "Ř": "rel", "Φ": "pol",
    "ƒ": "fid", "Ç": "kin", "Γ": "gram", "ɢ": "gran",
    "⊙": "crit", "Ħ": "chir", "Σ": "stoi", "Ω": "prot",
}
PRIMITIVE_GLYPHS: Dict[str, str] = {v: k for k, v in PRIMITIVE_NAMES.items()}


@dataclass
class CotypeReport:
    """Cotype divergence between two systems."""
    a_name: str
    b_name: str
    paradigm_count: int          # number of diverged axes
    diverge_axes: List[str]     # which primitives differ
    agree_axes: List[str]       # which primitives agree
    cotype_verdict: str         # T (complementary), F (conflicting), B (both), N (none)
    click_compatible: bool      # true if compatible on exactly 1 live pair
    live_complement: Optional[str] = None  # which live pair is complementary
    pinned_identity: Optional[str] = None  # shared pinned identity


@dataclass
class ResonanceReport:
    """Full structural resonance report between two systems."""
    a_name: str
    b_name: str
    
    # Structural distance metrics
    euclidean_distance: float = 0.0
    mahalanobis_distance: float = 0.0
    cotype_distance: int = 0
    
    # Click compatibility
    click_result: Optional[str] = None  # "fuses" / "no_click" / "conflict"
    catalyst_needed: bool = False
    product_tier: Optional[str] = None
    product_c_score: Optional[float] = None
    
    # Cotype analysis
    cotype: Optional[CotypeReport] = None
    
    # Tensor coupling
    tensor_result: Optional[Dict[str, Any]] = None
    
    # Emergent prediction
    emergent_properties: List[str] = field(default_factory=list)
    application_domains: List[str] = field(default_factory=list)
    
    # Raw data
    raw_click_output: Optional[str] = None


def _run_ask(args: List[str]) -> str:
    """Run the MoDoT ask binary with given arguments."""
    if not ASK_BIN.exists():
        return f"ERROR: MoDoT binary not found at {ASK_BIN}. Build it first."
    cmd = [str(ASK_BIN)] + args
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return result.stdout
    except Exception as e:
        return f"ERROR: {e}"


def _glyph_to_name(glyph: str) -> str:
    """Convert a Shavian glyph to its primitive name."""
    return PRIMITIVE_NAMES.get(glyph, glyph)


def resonance_report(a_name: str, b_name: str) -> ResonanceReport:
    """
    Compute the full structural resonance between two named systems.
    
    Uses the MoDoT binary and in-memory nature registry to compute:
      1. Structural distance via catalog client
      2. Click compatibility via MoDoT --click
      3. Cotype divergence via the 49 natures
      4. Emergent property prediction
    """
    report = ResonanceReport(a_name=a_name, b_name=b_name)
    _reg = NatureRegistry()
    
    # ── 1. Look up both systems & compute distance ────────────────────────
    try:
        dist = ig_distance(a_name, b_name)
        if dist.get("distance") is not None:
            report.euclidean_distance = dist["distance"]
    except Exception as e:
        report.emergent_properties.append(f"Distance lookup: {e}")
    
    # ── 2. Click compatibility via MoDoT binary ──────────────────────────
    try:
        click = click_compatibility(a_name, b_name)
        report.click_result = "fuses" if click.get("fuses") else "no_click"
        report.catalyst_needed = click.get("catalyst_needed", False)
        report.product_tier = click.get("product_tier")
        report.raw_click_output = click.get("raw", "")
    except Exception as e:
        report.click_result = f"error: {e}"
    
    # ── 3. Cotype analysis (via 49 natures) ──────────────────────────────
    try:
        na = _reg.get(a_name)
        nb = _reg.get(b_name)
        if na and nb:
            ct = compute_cotype(na, nb)
            diverge = ct.address()
            d_axes = [PRIMITIVE_GLYPHS.get(d, d) for d in diverge]
            
            # Check click compatibility: complementary on exactly 1 live pair
            live_diverged = [a for a in diverge if a in PRIMITIVE_NAMES and 
                           PRIMITIVE_NAMES[a] in LIVE_PAIRS]
            live_complement = None
            for a in live_diverged:
                pname = PRIMITIVE_NAMES.get(a, "")
                conjugate = LIVE_PAIRS.get(pname, "")
                conjugate_glyph = PRIMITIVE_GLYPHS.get(conjugate, "")
                if len(live_diverged) == 1:
                    live_complement = f"{a}/{conjugate_glyph}"
            
            report.cotype = CotypeReport(
                a_name=a_name,
                b_name=b_name,
                paradigm_count=ct.paradices,
                diverge_axes=diverge,
                agree_axes=[PRIMITIVE_GLYPHS.get(a, a) for a in ct.agree],
                cotype_verdict=str(ct.paradices) if ct.paradices <= 6 else "B",
                click_compatible=live_complement is not None,
                live_complement=live_complement,
            )
            report.cotype_distance = ct.paradices
    except Exception as e:
        report.emergent_properties.append(f"Cotype analysis: {e}")
    
    # ── 4. Emergent property prediction ──────────────────────────────────
    if report.click_result == "fuses":
        report.emergent_properties.append("Structural synergy: emergent composite type")
        report.emergent_properties.append("Catalytic closure: μ∘δ=id possible at composite")
        if report.cotype and report.cotype.live_complement:
            report.emergent_properties.append(
                f"Live-pair drive: {report.cotype.live_complement}")
    
    if report.euclidean_distance < 1.0:
        report.emergent_properties.append("Near-isomorphic: competitive exclusion likely")
    elif report.euclidean_distance < 2.5:
        report.emergent_properties.append("Complementary range: productive coupling possible")
    elif report.euclidean_distance > 5.0:
        report.emergent_properties.append("Distant types: mediated coupling required")
        report.catalyst_needed = True
    
    # Application domain inference
    if report.cotype:
        if "D" in report.cotype.agree_axes or "Ð" in report.cotype.agree_axes:
            report.application_domains.append("quantum systems" if report.euclidean_distance < 2.0 
                                             else "classical systems")
        if "T" in report.cotype.agree_axes or "Þ" in report.cotype.agree_axes:
            report.application_domains.append("network theory")
        if "Φ" in report.cotype.agree_axes or "P" in report.cotype.agree_axes:
            report.application_domains.append("symmetry-protected systems")
        if "⊙" in report.cotype.agree_axes or "Ph" in report.cotype.agree_axes:
            report.application_domains.append("criticality-sensitive systems")
        if "Ω" in report.cotype.agree_axes or "W" in report.cotype.agree_axes:
            report.application_domains.append("topologically ordered systems")
    
    return report


def batch_resonance_matrix(systems: List[str]) -> Dict[str, Dict[str, ResonanceReport]]:
    """
    Compute the full resonance matrix for a list of systems.
    
    Returns an N×N matrix where entry (i,j) is the ResonanceReport
    between systems[i] and systems[j].
    """
    matrix = {}
    for a in systems:
        matrix[a] = {}
        for b in systems:
            if a == b:
                continue
            matrix[a][b] = resonance_report(a, b)
    return matrix


class StructuralResonance:
    """High-level structural resonance interface for interactive use."""
    
    def __init__(self):
        self._registry = NatureRegistry()
        self._history: List[ResonanceReport] = []
    
    def couple(self, a: str, b: str, **kwargs) -> ResonanceReport:
        """Compute resonance between two systems and log to history."""
        report = resonance_report(a, b)
        self._history.append(report)
        return report
    
    def sweep(self, source: str, targets: Optional[List[str]] = None, top_n: int = 10) -> List[ResonanceReport]:
        """Sweep a source against multiple targets and rank by compatibility."""
        if targets is None:
            targets = [n for n in self._registry.names() if n != source]
        
        results = []
        for target in targets[:top_n * 3]:
            try:
                r = resonance_report(source, target)
                results.append(r)
            except Exception:
                continue
        
        # Sort by click result (fuses first), then by distance
        def sort_key(r: ResonanceReport) -> Tuple[int, float]:
            fuse_score = 0 if r.click_result == "fuses" else (1 if r.click_result == "no_click" else 2)
            return (fuse_score, r.euclidean_distance)
        
        results.sort(key=sort_key)
        return results[:top_n]
    
    def history(self) -> List[ResonanceReport]:
        """Return the computation history."""
        return self._history
    
    def matrix(self, systems: List[str]) -> Dict[str, Dict[str, ResonanceReport]]:
        """Compute the full resonance matrix."""
        return batch_resonance_matrix(systems)
    
    def catalog_names(self) -> List[str]:
        """Return all known names from the nature registry."""
        return self._registry.names()
    
    def report_json(self, report: ResonanceReport) -> str:
        """Serialize a resonance report to JSON."""
        return json.dumps(asdict(report), indent=2, default=str)
    
    def explain(self, report: ResonanceReport) -> str:
        """Human-readable explanation of a resonance report."""
        lines = []
        lines.append(f"═══ {report.a_name} ↔ {report.b_name} ═══")
        lines.append(f"  Click: {report.click_result}")
        lines.append(f"  Euclidean distance: {report.euclidean_distance:.2f}")
        lines.append(f"  Cotype distance: {report.cotype_distance}")
        if report.catalyst_needed:
            lines.append(f"  Catalyst needed: yes")
        if report.product_tier:
            lines.append(f"  Product tier: {report.product_tier}")
        if report.cotype and report.cotype.live_complement:
            lines.append(f"  Live-pair complement: {report.cotype.live_complement}")
        if report.emergent_properties:
            lines.append("  Emergent properties:")
            for p in report.emergent_properties:
                lines.append(f"    • {p}")
        if report.application_domains:
            lines.append("  Application domains:")
            for d in report.application_domains:
                lines.append(f"    • {d}")
        return "\n".join(lines)
