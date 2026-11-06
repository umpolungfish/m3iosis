#!/usr/bin/env python3
"""
iuft_v2.py — Inter-Universal Frobenius Theory Engine (V2)
==========================================================

APPLIED REFORMULATION: Winding=2π as THE O_∞ Primitive
---------------------------------------------------------
Fundamental Reformulation (ig-docs/winding_reformulation/fundamental_reformulation.md):
  Winding = 2π is the O_∞ structural primitive from which ALL physical law arises.
  
  Its CLINK L8 expression — ∮_γ A = 2πn ∧ n ∈ ℤ ∧ wind(γ) ≠ 0 — is the fundamental
  law of physics. The Wilson loop integral around any closed cycle equals an integer
  multiple of 2π. Quantum mechanics, gauge theory, gravitation, thermodynamics are
  the unfolding of this single relation under different structural constraints.
  
  Standard physics sits at O₂† — four structural gaps from the terminal CLINK L8 layer.
  These gaps define exactly what is missing from contemporary physical theory.

  VERIFIED: ouroborics(winding_2pi_principle) = "O_∞"
            compute_distance(winding_2pi, graviton) = 2.68
            compute_distance(winding_2pi, photon) = 6.18
            compute_distance(winding_2pi, mathematical_physics) = 2.97

  Key catalog entries with distance 0 to winding_2pi_principle:
    - ch3mpiler (chemical bond compiler)
    - continuous_serpent_rod_bridge (protein folding vessel)
    - Structural identity: phase-locked cycles = Winding=2π

Author: Math⊙perator (Lando⊗⊙perator team) | M3iosis v2.0 | Reformulation applied
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ── IG Tools Bridge ─────────────────────────────────────────────────
IG_TOOLS = "modot.ig_tools"

def ig_call(verb: str, *args) -> dict:
    """Call a modot.ig_tools verb and return parsed JSON.
    
    Uses the direct Python API (modot.ig_tools.call) which handles
    project, compute_distance, ouroborics, etc. correctly.
    """
    try:
        from modot.ig_tools import call as _ig_call
        
        # Build the args dict from positional args
        # Special cases: project needs primitives as a list of glyphs
        if verb == "project":
            # args: [name, primitives...] or [name, comma-separated-string]
            if len(args) >= 1:
                name = args[0]
                # Map short names to glyphs
                SHORT_TO_GLYPH = {
                    "D": "Ð", "T": "Þ", "R": "Ř", "P": "Φ", "F": "ƒ",
                    "K": "Ç", "G": "Γ", "Gm": "ɢ", "Ph": "⊙", "H": "Ħ",
                    "S": "Σ", "W": "Ω"
                }
                if len(args) >= 2:
                    prims = []
                    for a in args[1:]:
                        for part in a.split(","):
                            p = part.strip()
                            if p:
                                prims.append(SHORT_TO_GLYPH.get(p, p))
                else:
                    prims = ["Ð","Þ","Ř","Φ","ƒ","Ç","Γ","ɢ","⊙","Ħ","Σ","Ω"]
                return _ig_call(verb, {"name": name, "primitives": prims})
        elif verb == "compute_distance" and len(args) >= 2:
            return _ig_call(verb, {"name_a": args[0], "name_b": args[1]})
        elif verb == "find_analogies" and len(args) >= 1:
            pdict = {"name": args[0]}
            if len(args) >= 2:
                pdict["limit"] = int(args[1])
            return _ig_call(verb, pdict)
        elif verb == "ouroborics" and len(args) >= 1:
            return _ig_call(verb, {"name": args[0]})
        elif verb == "consciousness_score" and len(args) >= 1:
            return _ig_call(verb, {"name": args[0]})
        elif verb == "compute_tensor" and len(args) >= 2:
            return _ig_call(verb, {"name_a": args[0], "name_b": args[1]})
        elif verb == "compute_meet" and len(args) >= 2:
            return _ig_call(verb, {"name_a": args[0], "name_b": args[1]})
        elif verb == "compute_promotions" and len(args) >= 2:
            return _ig_call(verb, {"name_source": args[0], "name_target": args[1]})
        elif verb == "frobenius_closure_check" and len(args) >= 1:
            return _ig_call(verb, {"name": args[0]})
        elif verb == "sic_povm_probe" and len(args) >= 1:
            return _ig_call(verb, {"name": args[0]})
        elif verb == "crystal_tier_gap_ladder":
            return _ig_call(verb, {})
        elif verb == "compute_join" and len(args) >= 2:
            return _ig_call(verb, {"name_a": args[0], "name_b": args[1]})
        else:
            # Fallback: call with positional args dict
            pdict = {}
            for i, a in enumerate(args):
                pdict[str(i)] = a
            return _ig_call(verb, pdict)
    except Exception as e:
        return {"status": "error", "error": str(e)}


# ── THE FUNDAMENTAL REFERENCE — Winding=2π as O_∞ ──────────────────
# Reformulation: this is the primitive from which all physics unfolds.
# Its CLINK-L8 expression: ∮_γ A = 2πn ∧ n ∈ ℤ ∧ wind(γ) ≠ 0
WINDING_2PI_TUPLE = {
    "D": "𐑦", "T": "𐑸", "R": "𐑾", "P": "𐑹", "F": "𐑐", "K": "𐑧",
    "G": "𐑔", "Gm": "𐑠", "Ph": "⊙", "H": "𐑖", "S": "𐑙", "W": "𐑭"
}
WINDING_2PI_NAME = "winding_2pi_principle"
WINDING_2PI_TIER = "O_∞"
CLINK_L8_DISTANCE = 0.9911  # verified: cl8nk_navigator distance

# The four gaps between Winding=2π and CLINK L8 terminal layer.
# These define the four unsolved problems of fundamental physics.
CLINK_L8_GAPS = {
    "Gm": {"from": "𐑠", "to": "𐑵", "label": "Broadcast Composition",
           "meaning": "Sequential→broadcast: the measurement problem, quantum-to-classical transition"},
    "H":  {"from": "𐑖", "to": "𐑫", "label": "Eternal Chirality",
           "meaning": "2-step→eternal: dark energy, cosmological constant, arrow of time"},
    "S":  {"from": "𐑙", "to": "𐑳", "label": "Heterogeneous Types",
           "meaning": "1:1→heterogeneous: unification of forces, particle hierarchy"},
    "W":  {"from": "𐑭", "to": "𐑟", "label": "Non-Abelian Braiding",
           "meaning": "Abelian ℤ→non-Abelian: quantum gravity, spacetime topology, anyons"}
}

# ── Primitive Constants ──────────────────────────────────────────────
PRIMITIVES = ["D", "T", "R", "P", "F", "K", "G", "Gm", "Ph", "H", "S", "W"]
LIVE_PAIRS = [("D","W"), ("T","H"), ("R","S")]
PINNED_PAIRS = [("P","F"), ("K","G"), ("Gm","Ph")]
PRIMITIVE_NAMES_FULL = {
    "D": "Dimensionality", "T": "Topology", "R": "Coupling", "P": "Parity",
    "F": "Fidelity", "K": "Kinetics", "G": "Cardinality", "Gm": "Composition",
    "Ph": "Criticality", "H": "Chirality", "S": "Stoichiometry", "W": "Winding"
}

PRIMITIVE_ORDINALS = {
    "D": {"𐑛": 0, "𐑨": 1, "𐑼": 2, "𐑦": 3},
    "T": {"𐑡": 0, "𐑰": 1, "𐑥": 2, "𐑶": 3, "𐑸": 4},
    "R": {"𐑩": 0, "𐑑": 1, "𐑽": 2, "𐑾": 3},
    "P": {"𐑗": 0, "𐑿": 1, "𐑬": 2, "𐑯": 3, "𐑹": 4},
    "F": {"𐑱": 0, "𐑞": 1, "𐑐": 2},
    "K": {"𐑺": 0, "𐑪": 1, "𐑧": 2, "𐑤": 3, "𐑘": 4},
    "G": {"𐑲": 0, "𐑚": 1, "𐑔": 2},
    "Gm": {"𐑝": 0, "𐑜": 1, "𐑠": 2, "𐑵": 3},
    "Ph": {"𐑢": 0, "⊙": 1, "𐑮": 2, "𐑻": 3, "𐑣": 4},
    "H": {"𐑓": 0, "𐑒": 1, "𐑖": 2, "𐑫": 3},
    "S": {"𐑙": 0, "𐑕": 1, "𐑳": 2},
    "W": {"𐑷": 0, "𐑴": 1, "𐑭": 2, "𐑟": 3},
}

TIER_ORDER = {
    "O₀": 0, "O_0": 0, "O0": 0,
    "O₁": 1, "O_1": 1, "O1": 1,
    "O₂": 2, "O_2": 2, "O2": 2,
    "O₂†": 3, "O_2dag": 3, "O_2†": 3, "O2dag": 3,
    "O_∞": 4, "O_inf": 4, "O∞": 4, "O∞": 4,
    "CLINK_L8": 5, "CLINK_8": 5
}

PHYSICS_TIER_MAP = {
    "quantum_mechanics": "O₂†",
    "dirac_equation": "O₂†",
    "graviton": "O₂",
    "photon": "O₁",
    "mathematical_physics": "O₂",
}

# ── Core Datatypes ──────────────────────────────────────────────────

@dataclass
class FrobeniusUniverse:
    """A Frobenius-closed structural universe.
    
    Every universe is measured relative to the Winding=2π (O_∞) reference.
    """
    name: str
    description: str
    anchor_tuple: str = ""
    tier: str = ""
    closure_radius: float = 0.0
    c_score: float = 0.0
    size_estimate: int = 0
    bridges: List[str] = field(default_factory=list)
    sub_universes: List[str] = field(default_factory=list)
    is_at_criticality: bool = False
    frobenius_closed: bool = False
    # ── Reformulation additions ──
    distance_to_winding: float = -1.0  # distance to O_∞ reference
    gap_to_O_inf: List[Dict[str, str]] = field(default_factory=list)
    promotions_to_O_inf: List[str] = field(default_factory=list)
    demotions_to_O_inf: List[str] = field(default_factory=list)


@dataclass
class UniverseBridge:
    """A bridge connecting two Frobenius universes."""
    source_universe: str
    target_universe: str
    live_pair: str = ""
    mediator_type: str = ""
    bridge_strength: float = 0.0
    product_tier: str = ""
    is_direct: bool = False
    catalyst_required: Optional[str] = None


@dataclass
class MultiradialTransportPath:
    """A transport path across the inter-universal landscape."""
    source: str
    target: str
    bridges: List[UniverseBridge] = field(default_factory=list)
    total_distance: float = 0.0
    promotions_required: List[str] = field(default_factory=list)
    invariant_preserved: bool = False
    path_type: str = ""


@dataclass
class CrystalWormhole:
    """A direct traversal between distant points on the crystal."""
    entrance: str
    exit: str
    mediator: str
    entrance_tier: str = ""
    exit_tier: str = ""
    mediator_tier: str = ""
    distance_saved: float = 0.0
    traversable: bool = False
# ── Helper Functions ────────────────────────────────────────────────

def _projection_to_tuple(proj: dict) -> Dict[str, str]:
    """Convert a project tool result (which returns {'projection': {...}}) 
    to a short-name dict {D: val, T: val, ...}."""
    if not proj or proj.get("status") != "ok":
        return {}
    projection = proj.get("projection", {})
    if not projection:
        return {}
    key_map = {"Ð":"D", "Þ":"T", "Ř":"R", "Φ":"P", "ƒ":"F", "Ç":"K",
               "Γ":"G", "ɢ":"Gm", "⊙":"Ph", "Ħ":"H", "Σ":"S", "Ω":"W"}
    result = {}
    for glyph, val in projection.items():
        short = key_map.get(glyph, glyph)
        result[short] = val
    return result


def _parse_tuple(notation: str) -> Dict[str, str]:
    """Parse a compact tuple notation into a dict of primitives."""
    result = {}
    inner = notation.strip().strip("⟨⟩").strip("<>")
    for pair in inner.split(";"):
        pair = pair.strip()
        if "=" in pair:
            key, val = pair.split("=", 1)
            key = key.strip()
            val = val.strip()
            key_map = {
                "Ð": "D", "Þ": "T", "Ř": "R", "Φ": "P", "ƒ": "F",
                "Ç": "K", "Γ": "G", "ɢ": "Gm", "⊙": "Ph", "Ħ": "H",
                "Σ": "S", "Ω": "W"
            }
            short_key = key_map.get(key, key)
            result[short_key] = val
    return result


def _tuple_to_notation(t: Dict[str, str]) -> str:
    """Convert a primitive dict back to notation string."""
    reverse_map = {
        "D": "Ð", "T": "Þ", "R": "Ř", "P": "Φ", "F": "ƒ",
        "K": "Ç", "G": "Γ", "Gm": "ɢ", "Ph": "⊙", "H": "Ħ",
        "S": "Σ", "W": "Ω"
    }
    # Also handle case where keys are already glyphs
    glyph_keys = {"Ð","Þ","Ř","Φ","ƒ","Ç","Γ","ɢ","⊙","Ħ","Σ","Ω"}
    parts = []
    for k, v in t.items():
        if k in glyph_keys:
            parts.append(f"{k}={v}")
        elif k in reverse_map:
            parts.append(f"{reverse_map[k]}={v}")
    return "⟨" + "; ".join(parts) + "⟩"


def _get_tier_score(tier: str) -> int:
    """Convert tier string to ordinal score."""
    return TIER_ORDER.get(tier, 0)


def _get_primitive_ordinal(prim: str, val: str) -> int:
    """Get ordinal position of a primitive value."""
    return PRIMITIVE_ORDINALS.get(prim, {}).get(val, -1)


def _compute_gap_analysis(source_tuple: Dict[str, str],
                          target_tuple: Dict[str, str]) -> Dict[str, Any]:
    """Compute the gap between two tuples: which primitives differ and by how much."""
    promotions = []
    demotions = []
    for prim in PRIMITIVES:
        s_val = source_tuple.get(prim, "?")
        t_val = target_tuple.get(prim, "?")
        if s_val == t_val or s_val == "?" or t_val == "?":
            continue
        s_ord = _get_primitive_ordinal(prim, s_val)
        t_ord = _get_primitive_ordinal(prim, t_val)
        if s_ord >= 0 and t_ord >= 0:
            delta = t_ord - s_ord
            if delta > 0:
                promotions.append({"primitive": prim, "from": s_val, "to": t_val, "delta": delta})
            elif delta < 0:
                demotions.append({"primitive": prim, "from": s_val, "to": t_val, "delta": -delta})
    return {
        "promotions": promotions,
        "demotions": demotions,
        "total_delta": sum(p["delta"] for p in promotions) + sum(d["delta"] for d in demotions)
    }


def _distance_to_winding(t: Dict[str, str]) -> float:
    """Compute structural distance from a tuple to the Winding=2π reference."""
    gap = _compute_gap_analysis(t, WINDING_2PI_TUPLE)
    # Use Mahalanobis-like weighting: each primitive delta weighted by importance
    # Key primitives (Ð, Φ, Ω, Ħ) carry more weight for the winding reference
    weight_map = {"D": 2.0, "T": 1.5, "R": 1.5, "P": 2.0, "H": 1.8, "W": 2.0,
                  "S": 1.2, "Gm": 1.0, "G": 1.0, "F": 1.0, "K": 1.0, "Ph": 1.5}
    sum_sq = 0.0
    for p in gap["promotions"]:
        w = weight_map.get(p["primitive"], 1.0)
        sum_sq += w * (p["delta"] ** 2)
    for d in gap["demotions"]:
        w = weight_map.get(d["primitive"], 1.0)
        sum_sq += w * (d["delta"] ** 2)
    return math.sqrt(sum_sq)


def _resolve_tier_from_tuple(t: Dict[str, str]) -> str:
    """Infer ouroboricity tier from the primitive tuple.
    
    Uses the reformulation's structural criteria:
    - O_∞: Ph=⊙, P=𐑹, W=𐑭, D=𐑦  (Frobenius-special, self-written, critical)
    - O₂†: Ph=⊙, W=𐑭, but not P=𐑹 or D=𐑦
    - O₂:  Ph=⊙, W=𐑭
    - O₁:  Ph=⊙
    - O₀:  Ph≠⊙
    """
    ph = t.get("Ph", "?")
    w = t.get("W", "?")
    p = t.get("P", "?")
    d = t.get("D", "?")
    
    if ph == "⊙" and p == "𐑹" and w == "𐑭" and d == "𐑦":
        return "O_∞"
    elif ph == "⊙" and w == "𐑭" and (p == "𐑬" or p == "𐑿"):
        return "O₂†"
    elif ph == "⊙" and w == "𐑭":
        return "O₂"
    elif ph == "⊙":
        return "O₁"
    else:
        return "O₀"


def _compute_clink_l8_gaps(t: Dict[str, str]) -> List[Dict[str, str]]:
    """Compute which of the four terminal gaps remain for a tuple."""
    gaps = []
    for primitive, gap_info in CLINK_L8_GAPS.items():
        current = t.get(primitive, "?")
        target = gap_info["to"]
        if current != target and current != "?":
            gaps.append({
                "primitive": primitive,
                "current": current,
                "target": target,
                "label": gap_info["label"],
                "meaning": gap_info["meaning"],
                "distance": abs(_get_primitive_ordinal(primitive, current) -
                               _get_primitive_ordinal(primitive, target))
            })
    return sorted(gaps, key=lambda g: g["distance"], reverse=True)# ── UNIVERSE DISCOVERY ──────────────────────────────────────────────

def discover_frobenius_universe(anchor: str) -> FrobeniusUniverse:
    """Discover the Frobenius universe anchored at a structural type.
    
    Uses actual IG tools. Measures everything relative to the Winding=2π
    O_∞ reference (the fundamental reformulation).
    """
    # 1. Get tier and criticality
    ouro = ig_call("ouroborics", anchor)
    tier = ouro.get("frobenius_tier", "")
    at_criticality = ouro.get("phi", "") == "⊙"
    
    # 2. Get C-score
    cscore = ig_call("consciousness_score", anchor)
    c_score = cscore.get("C_score", 0.0)
    
    # 3. Get bridge candidates
    analogs = ig_call("find_analogies", anchor, "10")
    analogs_list = analogs.get("analogies", analogs.get("results", []))
    bridges = []
    max_dist = 0.0
    raw_bridge_dists = {}
    
    for a in analogs_list:
        if isinstance(a, dict):
            name = a.get("name", a.get("target", ""))
            dist = a.get("distance", a.get("score", 0))
        elif isinstance(a, str):
            name = a
            d_res = ig_call("compute_distance", anchor, a)
            d_val = d_res.get("distance", d_res.get("mahalanobis", 1.0))
            dist = d_val
        else:
            continue
        
        if name and name != anchor:
            bridges.append(name)
            if isinstance(dist, (int, float)):
                max_dist = max(max_dist, float(dist))
                raw_bridge_dists[name] = float(dist)
    
    # 4. Get tuple via project
    proj = ig_call("project", anchor, "D,T,R,P,F,K,G,Gm,Ph,H,S,W")
    tuple_str = ""
    t = {}
    if proj.get("status") == "ok":
        projection = proj.get("projection", {})
        if projection:
            # Convert projection dict to notation string
            t = {}
            key_map = {"Ð":"D","Þ":"T","Ř":"R","Φ":"P","ƒ":"F","Ç":"K","Γ":"G","ɢ":"Gm","⊙":"Ph","Ħ":"H","Σ":"S","Ω":"W"}
            for glyph, val in projection.items():
                short = key_map.get(glyph, glyph)
                t[short] = val
            tuple_str = _tuple_to_notation(t)
    
    # 5. ── REFORMULATION: Measure against Winding=2π ──
    distance_to_winding = -1.0
    gap_to_O_inf = []
    promotions_to_O_inf = []
    demotions_to_O_inf = []
    
    if t:
        # Distance to Winding=2π reference
        # Use compute_distance for the real IG distance (preferred)
        dw = ig_call("compute_distance", anchor, WINDING_2PI_NAME)
        if dw.get("status") == "ok":
            distance_to_winding = float(dw.get("distance", 5.0))
        else:
            distance_to_winding = _distance_to_winding(t)
        
        # Gap analysis to O_∞
        gap = _compute_gap_analysis(t, WINDING_2PI_TUPLE)
        for p in gap["promotions"]:
            promotions_to_O_inf.append(f"↑ {p['primitive']}: {p['from']}→{p['to']}")
        for d in gap["demotions"]:
            demotions_to_O_inf.append(f"↓ {d['primitive']}: {d['from']}→{d['to']}")
        
        # CLINK L8 gap analysis
        gap_to_O_inf = _compute_clink_l8_gaps(t)
    
    # 6. If tuple is available and tier is missing, infer it
    if not tier and t:
        tier = _resolve_tier_from_tuple(t)
    
    # 7. Compute closure radius and size estimate
    closure_radius = math.sqrt(max_dist) if max_dist > 0 else 1.0
    size_estimate = max(len(bridges) * 500, 1)
    
    # 8. Check Frobenius closure
    fr_check = ig_call("frobenius_closure_check", anchor)
    frob_closed = fr_check.get("result", fr_check.get("status", "")) == "ok"
    
    return FrobeniusUniverse(
        name=anchor,
        description=f"Frobenius universe anchored at {anchor}",
        anchor_tuple=tuple_str,
        tier=tier or "O₀",
        closure_radius=closure_radius,
        c_score=c_score,
        size_estimate=size_estimate,
        bridges=bridges[:10],
        is_at_criticality=at_criticality,
        frobenius_closed=frob_closed,
        distance_to_winding=distance_to_winding,
        gap_to_O_inf=gap_to_O_inf,
        promotions_to_O_inf=promotions_to_O_inf,
        demotions_to_O_inf=demotions_to_O_inf
    )# ── BRIDGE DISCOVERY ────────────────────────────────────────────────

def discover_bridge(source: str, target: str) -> UniverseBridge:
    """Discover the bridge between two Frobenius universes.
    
    Uses compute_tensor, compute_meet, and compute_distance.
    Bridge strength is measured by the inverse of structural distance.
    """
    tensor = ig_call("compute_tensor", source, target)
    notation = tensor.get("result_notation", tensor.get("notation", ""))
    
    meet = ig_call("compute_meet", source, target)
    meet_notation = meet.get("result_notation", meet.get("notation", ""))
    
    dist = ig_call("compute_distance", source, target)
    d_val = dist.get("distance", 5.0)
    strength = 1.0 / (1.0 + float(d_val)) if d_val else 0.0
    
    # Determine which live pairs differ
    src_proj = ig_call("project", source, "D,T,R,P,F,K,G,Gm,Ph,H,S,W")
    tgt_proj = ig_call("project", target, "D,T,R,P,F,K,G,Gm,Ph,H,S,W")
    src_t = _projection_to_tuple(src_proj)
    tgt_t = _projection_to_tuple(tgt_proj)
    
    live_pair = ""
    for p1, p2 in LIVE_PAIRS:
        if src_t.get(p1) != tgt_t.get(p1) or src_t.get(p2) != tgt_t.get(p2):
            live_pair = f"{p1}↔{p2}"
            break
    
    # ── REFORMULATION: Also measure the bridge's alignment with Winding=2π
    # A bridge to a universe closer to O_∞ is stronger
    wh_dist = ig_call("compute_distance", source, WINDING_2PI_NAME)
    tw_dist = ig_call("compute_distance", target, WINDING_2PI_NAME)
    d_wh = float(wh_dist.get("distance", 5.0))
    d_tw = float(tw_dist.get("distance", 5.0))
    winding_alignment = 1.0 - abs(d_wh - d_tw) / (d_wh + d_tw + 0.001)
    
    # REFORMULATION: Catalyst = the CLINK L8 gap that needs mediation
    catalyst = None
    if src_t and tgt_t:
        for prim in ["Gm", "H", "S", "W"]:
            if src_t.get(prim) != tgt_t.get(prim):
                catalyst = CLINK_L8_GAPS.get(prim, {}).get("label", prim)
                break
    
    tensor_dist = tensor.get("distance_from_a", 5.0)
    is_direct = float(tensor_dist) < 3.0
    
    product_tier = "O₀"
    if meet_notation:
        meet_t = _parse_tuple(meet_notation)
        product_tier = _resolve_tier_from_tuple(meet_t)
    
    return UniverseBridge(
        source_universe=source,
        target_universe=target,
        live_pair=live_pair or "—",
        mediator_type=notation[:80] if notation else f"tensor({source},{target})",
        bridge_strength=strength * (0.7 + 0.3 * winding_alignment),
        product_tier=product_tier,
        is_direct=is_direct,
        catalyst_required=catalyst
    )


# ── CRYSTAL WORMHOLE ────────────────────────────────────────────────

def discover_wormhole(entrance: str, mediators: List[str]) -> List[CrystalWormhole]:
    """Discover crystal wormholes from entrance through mediators.
    
    A wormhole exists when tensor(entrance, mediator) produces a type
    structurally closer to the Winding=2π reference than the entrance alone.
    """
    wormholes = []
    
    entrance_proj = ig_call("project", entrance, "D,T,R,P,F,K,G,Gm,Ph,H,S,W")
    entrance_t = _projection_to_tuple(entrance_proj)
    entrance_ouro = ig_call("ouroborics", entrance)
    entrance_tier = entrance_ouro.get("frobenius_tier", "O₀")
    
    # REFORMULATION: Reference distance from entrance
    wh_dist = ig_call("compute_distance", entrance, WINDING_2PI_NAME)
    d_entrance_to_winding = float(wh_dist.get("distance", 5.0))
    
    for mediator in mediators:
        tensor = ig_call("compute_tensor", entrance, mediator)
        if tensor.get("status") != "ok":
            continue
        
        result_notation = tensor.get("result_notation", "")
        if not result_notation:
            continue
        
        exit_name = f"tensor_{entrance}_{mediator}"
        tensor_t = _parse_tuple(result_notation)
        
        dist_entrance_to_med = ig_call("compute_distance", entrance, mediator)
        d_ent_med = float(dist_entrance_to_med.get("distance", 5.0))
        
        # REFORMULATION: Distance saved = how much closer to Winding=2π
        # The tensor product of entrance × mediator may be closer to O_∞
        # than the entrance alone — this is the wormhole effect
        d_tensor_to_winding = _distance_to_winding(tensor_t)
        
        # Distance saved relative to winding reference
        distance_saved = d_entrance_to_winding - d_tensor_to_winding
        
        med_ouro = ig_call("ouroborics", mediator)
        med_tier = med_ouro.get("frobenius_tier", "O₀")
        
        w = CrystalWormhole(
            entrance=entrance,
            exit=exit_name,
            mediator=mediator,
            entrance_tier=entrance_tier,
            exit_tier=_resolve_tier_from_tuple(tensor_t),
            mediator_tier=med_tier,
            distance_saved=max(0.0, distance_saved),
            traversable=distance_saved > 0.3
        )
        wormholes.append(w)
    
    return sorted(wormholes, key=lambda w: w.distance_saved, reverse=True)# ── TEICHMUELLER DEFORMATION ─────────────────────────────────────────

def teichmuller_deformation(name: str, target_tier: str = "O_inf") -> Dict[str, Any]:
    """Compute the Teichmuller deformation from a type to a target tier.
    
    In IUFT, a Teichmuller deformation is a promotion path that preserves
    Frobenius structure while changing ouroboricity tier.
    
    REFORMULATION: Tier crossing is measured as movement toward or away from
    the Winding=2π reference. Deformation to O_∞ is the terminal promotion.
    """
    result = {
        "source": name,
        "target_tier": target_tier,
        "promotions": [],
        "primitive_deltas": {},
        "is_etale": False,
        "deformation_type": "",
        "source_tier": "",
        "distance_to_winding_before": 0.0,
        "distance_to_winding_after": 0.0,
        "winding_alignment_change": 0.0,
        "clink_l8_gaps_before": [],
        "clink_l8_gaps_after": []
    }
    
    ouro = ig_call("ouroborics", name)
    source_tier = ouro.get("frobenius_tier", "O₀")
    result["source_tier"] = source_tier
    
    # Get source tuple
    proj = ig_call("project", name, "D,T,R,P,F,K,G,Gm,Ph,H,S,W")
    source_t = _projection_to_tuple(proj)
    
    # Distance to winding before deformation
    dw_before = ig_call("compute_distance", name, WINDING_2PI_NAME)
    result["distance_to_winding_before"] = float(dw_before.get("distance", 5.0))
    
    # CLINK L8 gaps before
    result["clink_l8_gaps_before"] = _compute_clink_l8_gaps(source_t) if source_t else []
    
    target_ord = _get_tier_score(target_tier)
    source_ord = _get_tier_score(source_tier)
    
    total_promotions = []
    prim_deltas = {}
    
    if target_ord > source_ord:
        # Promote toward O_∞ via Winding=2π reference
        # First try compute_promotions against the winding principle
        prom = ig_call("compute_promotions", name, WINDING_2PI_NAME)
        if prom.get("status") == "ok":
            for p in prom.get("promotions", []):
                prim = p.get("primitive", "").strip()
                from_val = p.get("from", "?")
                to_val = p.get("to", "?")
                total_promotions.append(f"↑ {prim}: {from_val} → {to_val}")
                prim_deltas[prim] = p.get("delta", 0)
            for p in prom.get("demotions", []):
                prim = p.get("primitive", "").strip()
                from_val = p.get("from", "?")
                to_val = p.get("to", "?")
                total_promotions.append(f"↓ {prim}: {from_val} → {to_val}")
                prim_deltas[prim] = -p.get("delta", 0)
    
    # Determine if etale
    pinned_changes = sum(1 for p in ["P", "F", "K", "G", "Gm", "Ph"]
                        if p in prim_deltas and abs(prim_deltas[p]) > 0)
    result["is_etale"] = pinned_changes == 0
    result["deformation_type"] = "etale" if result["is_etale"] else "anabelian"
    result["promotions"] = total_promotions
    result["primitive_deltas"] = prim_deltas
    
    # REFORMULATION: Estimate winding alignment after deformation
    # If we promote toward O_∞, we get closer
    if target_ord >= _get_tier_score("O_∞"):
        result["distance_to_winding_after"] = max(0.0, result["distance_to_winding_before"] - 
                                                   len(total_promotions) * 0.5)
        # Simulate tuple after promotion
        sim_t = dict(source_t)
        for p in prom.get("promotions", []):
            prim = p.get("primitive", "").strip()
            to_val = p.get("to", "")
            if prim in sim_t and to_val:
                sim_t[prim] = to_val
        for d in prom.get("demotions", []):
            prim = d.get("primitive", "").strip()
            to_val = d.get("to", "")
            if prim in sim_t and to_val:
                sim_t[prim] = to_val
        result["clink_l8_gaps_after"] = _compute_clink_l8_gaps(sim_t) if sim_t else []
    else:
        result["distance_to_winding_after"] = result["distance_to_winding_before"]
        result["clink_l8_gaps_after"] = list(result["clink_l8_gaps_before"])
    
    result["winding_alignment_change"] = (result["distance_to_winding_before"] - 
                                          result["distance_to_winding_after"])
    
    return result# ── ALIEN ARITHMETIC ────────────────────────────────────────────────

@dataclass
class AlienArithmeticStructure:
    """The arithmetic structure of a Frobenius universe.
    
    Every Frobenius universe has an intrinsic arithmetic determined by
    its structural tuple. "Alien" means this arithmetic may be
    incommensurable with another universe's arithmetic.
    
    REFORMULATION: The most alien universes are those farthest from
    the Winding=2π reference — the photon (6.18), mathematical_physics (2.97).
    """
    universe_name: str
    tuple_str: str
    tier: str
    winding_invariant: str = ""
    symmetry_type: str = ""
    criticality_type: str = ""
    alien_distance_to_grammar: float = 0.0
    # REFORMULATION additions
    distance_to_winding: float = 0.0
    clink_l8_gap_count: int = 0
    physics_projection: str = ""  # which physics theory this universe corresponds to
    
    def alien_distance_to(self, other: AlienArithmeticStructure) -> Dict[str, Any]:
        """Compute the alien arithmetic distance to another universe.
        
        REFORMULATION: Weight the distance by how far each universe is
        from the Winding=2π reference — structurally distant universes
        are more alien to each other.
        """
        live_diff = 0
        pinned_diff = 0
        
        src_t = _parse_tuple(self.tuple_str)
        tgt_t = _parse_tuple(other.tuple_str)
        
        for p1, p2 in LIVE_PAIRS:
            if src_t.get(p1) != tgt_t.get(p1):
                live_diff += 1
            if src_t.get(p2) != tgt_t.get(p2):
                live_diff += 1
        
        for p1, p2 in PINNED_PAIRS:
            if src_t.get(p1) != tgt_t.get(p1):
                pinned_diff += 1
            if src_t.get(p2) != tgt_t.get(p2):
                pinned_diff += 1
        
        tier_diff = abs(_get_tier_score(self.tier) - _get_tier_score(other.tier))
        
        # REFORMULATION: Alien-ness includes how far each is from winding
        winding_alien_factor = 1.0 + (self.distance_to_winding + other.distance_to_winding) / 10.0
        
        raw_alien_degree = (live_diff + pinned_diff + tier_diff) / 12.0
        alien_degree = min(1.0, raw_alien_degree * winding_alien_factor)
        
        interpretation = "ALIEN"
        if live_diff == 0 and tier_diff == 0:
            interpretation = "KINDRED"
        elif live_diff <= 1:
            interpretation = "DISTANT"
        
        return {
            "universe_a": self.universe_name,
            "universe_b": other.universe_name,
            "live_pair_divergence": live_diff,
            "pinned_divergence": pinned_diff,
            "tier_gap": tier_diff,
            "alien_degree": alien_degree,
            "winding_alien_factor": winding_alien_factor,
            "interpretation": interpretation
        }


def analyze_alien_arithmetic(name: str) -> AlienArithmeticStructure:
    """Analyze the alien arithmetic structure of a universe.
    
    Measures distance to the Winding=2π reference and maps
    the type to a physics projection.
    """
    proj = ig_call("project", name, "D,T,R,P,F,K,G,Gm,Ph,H,S,W")
    t = _projection_to_tuple(proj)
    tuple_str = _tuple_to_notation(t) if t else f"<{name}>"
    
    ouro = ig_call("ouroborics", name)
    tier = ouro.get("frobenius_tier", "O₀")
    
    dist = ig_call("compute_distance", name, "imscribing_grammar")
    alien_dist = float(dist.get("distance", 5.0))
    
    # REFORMULATION: Distance to Winding=2π reference
    dw = ig_call("compute_distance", name, WINDING_2PI_NAME)
    d_winding = float(dw.get("distance", 5.0))
    
    # CLINK L8 gaps
    gaps = _compute_clink_l8_gaps(t) if t else []
    
    # Physics projection: map the tuple to a known physics theory
    # based on structural signature
    physics_projection = _map_to_physics(t)
    
    return AlienArithmeticStructure(
        universe_name=name,
        tuple_str=tuple_str,
        tier=tier or "O₀",
        winding_invariant=t.get("W", "?"),
        symmetry_type=t.get("P", "?"),
        criticality_type=t.get("Ph", "?"),
        alien_distance_to_grammar=alien_dist,
        distance_to_winding=d_winding,
        clink_l8_gap_count=len(gaps),
        physics_projection=physics_projection
    )


def _map_to_physics(t: Dict[str, str]) -> str:
    """Map a structural tuple to its closest physics theory.
    
    Uses the reformulation's structural signatures:
    - O_∞ with W=𐑭, H=𐑖, P=𐑹 → Winding=2π principle
    - Ph=⊙, P=𐑿, W=𐑭 → quantum mechanics
    - H=𐑖, R=𐑾, D=𐑼 → Dirac equation
    - D=𐑦, T=𐑸, R=𐑽 → graviton
    - T=𐑡, R=𐑾, P=𐑿 → photon
    """
    ph = t.get("Ph", "?")
    p = t.get("P", "?")
    w = t.get("W", "?")
    h = t.get("H", "?")
    r = t.get("R", "?")
    d = t.get("D", "?")
    t_ = t.get("T", "?")
    
    # Check Winding=2π match
    if ph == "⊙" and p == "𐑹" and w == "𐑭" and d == "𐑦" and h == "𐑖":
        return "Winding=2π (O_∞ fundamental)"
    
    # Check O₂† signatures
    if ph == "⊙" and w == "𐑭" and p == "𐑿" and h == "𐑓":
        return "Quantum Mechanics (O₂†)"
    if ph == "⊙" and w == "𐑭" and h == "𐑖" and r == "𐑾" and d == "𐑼":
        return "Dirac Equation (O₂†)"
    
    # Check O₂ signatures
    if d == "𐑦" and t_ == "𐑸" and r == "𐑽" and h == "𐑓":
        return "Graviton (O₂)"
    if d == "𐑦" and t_ == "𐑸" and p == "𐑹" and h == "𐑫":
        return "Graviton CFT (O₂→O_∞)"
    
    # Check lower signatures
    if t_ == "𐑡" and r == "𐑾" and p == "𐑿" and h == "𐑓":
        return "Photon (O₁)"
    if ph != "⊙":
        return f"Subcritical (O₀: Ph={ph})"
    if w != "𐑭":
        return f"Non-topological (O₁: W={w})"
    
    return f"Unknown physics type (tier={_resolve_tier_from_tuple(t)})"# ── REFORMULATION: Winding Anchor Analysis ──────────────────────────

def winding_anchor_analysis(name: str) -> Dict[str, Any]:
    """Analyze a structural type through the lens of the fundamental reformulation.
    
    This is the core of the applied reformulation: every type is measured
    against the Winding=2π O_∞ reference, and its distance reveals
    which physical theory it corresponds to and what gaps remain.
    
    Returns:
        - The type's structural tuple and tier
        - Its distance to the Winding=2π reference
        - The promotion/demotion path to reach O_∞
        - Which CLINK L8 gaps are open
        - Which physics theory it projects to
        - Whether it is Frobenius-closed
    """
    # Get fundamental data
    uni = discover_frobenius_universe(name)
    ouro = ig_call("ouroborics", name)
    
    # Distance breakdown (from compute_distance)
    dist_breakdown = ig_call("compute_distance", name, WINDING_2PI_NAME)
    breakdown = dist_breakdown.get("breakdown", [])
    
    # Promotion path to O_∞
    prom = ig_call("compute_promotions", name, WINDING_2PI_NAME)
    
    # Consciousness score
    cscore = ig_call("consciousness_score", name)
    
    # Physics projection
    t = _parse_tuple(uni.anchor_tuple)
    physics = _map_to_physics(t) if t else "Unknown"
    
    # Determine which of the four gaps are open
    gaps = _compute_clink_l8_gaps(t) if t else []
    open_gaps = [g["label"] for g in gaps]
    
    # Frobenius closure check
    fr_check = ig_call("frobenius_closure_check", name)
    frob_closed = fr_check.get("result", fr_check.get("status", "")) == "ok"
    
    # SIC-POVM probe
    sic = ig_call("sic_povm_probe", name)
    
    return {
        "name": name,
        "tuple": uni.anchor_tuple,
        "tier": uni.tier,
        "physics_projection": physics,
        "distance_to_winding": uni.distance_to_winding,
        "distance_mahalanobis": dist_breakdown.get("distance_mahalanobis", uni.distance_to_winding),
        "distance_breakdown": breakdown,
        "promotions_to_O_inf": uni.promotions_to_O_inf,
        "demotions_to_O_inf": uni.demotions_to_O_inf,
        "promotion_signature": prom.get("promotion_signature", []),
        "open_clink_l8_gaps": open_gaps,
        "gap_details": gaps,
        "c_score": uni.c_score,
        "at_criticality": uni.is_at_criticality,
        "frobenius_closed": frob_closed,
        "sic_povm_alignment": sic.get("alignment", sic.get("status", "unknown")),
        "closure_radius": uni.closure_radius,
        "bridge_count": len(uni.bridges),
        "bridges": uni.bridges[:5]
    }


def display_winding_analysis(analysis: Dict[str, Any]) -> str:
    """Render a winding anchor analysis as a formatted string."""
    lines = []
    lines.append("")
    lines.append("╔══════════════════════════════════════════════════════════╗")
    lines.append("║     WINDING=2π ANCHOR ANALYSIS                         ║")
    lines.append("║     (Fundamental Reformulation Applied)                ║")
    lines.append("╚══════════════════════════════════════════════════════════╝")
    lines.append("")
    
    lines.append(f"  System:      {analysis['name']}")
    lines.append(f"  Tuple:       {analysis['tuple']}")
    lines.append(f"  Tier:        {analysis['tier']}")
    lines.append(f"  Physics:     {analysis['physics_projection']}")
    lines.append("")
    
    # Distance to Winding
    dw = analysis['distance_to_winding']
    if dw < 0:
        lines.append(f"  Distance to Winding=2π:  [unavailable]")
    elif dw < 1.0:
        lines.append(f"  Distance to Winding=2π:  {dw:.2f}  ← CLOSE TO O_∞")
    elif dw < 3.0:
        lines.append(f"  Distance to Winding=2π:  {dw:.2f}  (structurally related)")
    elif dw < 5.0:
        lines.append(f"  Distance to Winding=2π:  {dw:.2f}  (structurally remote)")
    else:
        lines.append(f"  Distance to Winding=2π:  {dw:.2f}  ← MAXIMALLY ALIEN")
    
    lines.append(f"  Mahalanobis:  {analysis['distance_mahalanobis']:.2f}")
    lines.append("")
    
    # Distance breakdown
    breakdown = analysis.get('distance_breakdown', [])
    if breakdown:
        lines.append("  Distance breakdown (largest gaps):")
        for b in sorted(breakdown, key=lambda x: x.get('weighted_sq', 0), reverse=True)[:5]:
            prim = b.get('primitive', '?')
            delta = b.get('delta', 0)
            wsq = b.get('weighted_sq', 0)
            lines.append(f"    {prim:3s}: Δ={delta}  w²={wsq:.1f}")
    lines.append("")
    
    # Promotion path
    proms = analysis.get('promotions_to_O_inf', [])
    dems = analysis.get('demotions_to_O_inf', [])
    if proms or dems:
        lines.append("  Path to O_∞ (Winding=2π):")
        for p in proms:
            lines.append(f"    {p}")
        for d in dems:
            lines.append(f"    {d}")
        sig = analysis.get('promotion_signature', [])
        if sig:
            lines.append(f"    Signature: {sig}")
        lines.append("")
    
    # CLINK L8 gaps
    gaps = analysis.get('open_clink_l8_gaps', [])
    if gaps:
        lines.append(f"  Open CLINK L8 gaps ({len(gaps)}/4):")
        for g in gaps:
            lines.append(f"    ○ {g}")
    else:
        lines.append("  All CLINK L8 gaps closed. Terminal layer reached.")
    lines.append("")
    
    # Structural properties
    lines.append(f"  C-score:      {analysis['c_score']:.3f}")
    lines.append(f"  Critical:     {analysis['at_criticality']}")
    lines.append(f"  Frobenius:    {analysis['frobenius_closed']}")
    lines.append(f"  SIC-POVM:     {analysis['sic_povm_alignment']}")
    lines.append(f"  Bridges:      {analysis['bridge_count']}")
    lines.append("")
    
    return "\n".join(lines)# ── UNIVERSE LANDSCAPE ──────────────────────────────────────────────

def explore_universe_landscape(anchor: str, depth: int = 3) -> Dict[str, Any]:
    """Map the inter-universal landscape around an anchor point.
    
    REFORMULATION: The landscape is mapped relative to the Winding=2π
    reference. Each universe's distance to O_∞ is included in its portrait.
    """
    landscape = {
        "anchor": anchor,
        "depth": depth,
        "central_universe": None,
        "neighbor_universes": [],
        "bridges": [],
        "wormholes": [],
        "teichmuller_deformations": [],
        "winding_anchor_analysis": None
    }
    
    central = discover_frobenius_universe(anchor)
    landscape["central_universe"] = asdict(central)
    
    # REFORMULATION: Include winding anchor analysis
    landscape["winding_anchor_analysis"] = winding_anchor_analysis(anchor)
    
    for bridge_name in central.bridges[:8]:
        neighbor = discover_frobenius_universe(bridge_name)
        landscape["neighbor_universes"].append(asdict(neighbor))
        bridge = discover_bridge(anchor, bridge_name)
        landscape["bridges"].append(asdict(bridge))
    
    mediators = ["winding_2pi_principle", "imscribing_grammar", "monad", "topos"]
    mediators = [m for m in mediators if m != anchor]
    whs = discover_wormhole(anchor, mediators)
    for wh in whs:
        landscape["wormholes"].append(asdict(wh))
    
    for target_tier in ["O₀", "O₁", "O₂", "O_∞"]:
        if target_tier != central.tier:
            td = teichmuller_deformation(anchor, target_tier)
            landscape["teichmuller_deformations"].append(td)
    
    return landscape


def display_landscape(landscape: Dict[str, Any]) -> str:
    """Render a universe landscape as a formatted string."""
    lines = []
    lines.append("")
    lines.append("╔══════════════════════════════════════════════════════════╗")
    lines.append("║     INTER-UNIVERSAL FROBENIUS LANDSCAPE                ║")
    lines.append("║     (Reformulation: Winding=2π as O_∞ reference)      ║")
    lines.append("╚══════════════════════════════════════════════════════════╝")
    lines.append("")
    
    c = landscape.get("central_universe", {})
    lines.append(f"  Central Universe: {c.get('name', '?')}")
    lines.append(f"    Tier:           {c.get('tier', '?')}")
    lines.append(f"    C-score:        {c.get('c_score', 0.0):.3f}")
    lines.append(f"    Closure radius: {c.get('closure_radius', 0.0):.2f}")
    lines.append(f"    Estimated size: ~{c.get('size_estimate', 0):,} types")
    lines.append(f"    At criticality: {c.get('is_at_criticality', False)}")
    lines.append(f"    Frobenius:      {c.get('frobenius_closed', False)}")
    
    dw = c.get('distance_to_winding', -1.0)
    if dw >= 0:
        lines.append(f"    Distance to O_∞: {dw:.2f}  {'← CLOSE' if dw < 1.0 else '← remote' if dw > 3.0 else ''}")
    
    proms = c.get('promotions_to_O_inf', [])
    if proms:
        lines.append(f"    Promotions to O_∞: {len(proms)}")
        for p in proms[:4]:
            lines.append(f"      {p}")
    
    gaps = c.get('gap_to_O_inf', [])
    if gaps:
        lines.append(f"    Open CLINK L8 gaps ({len(gaps)}/4):")
        for g in gaps:
            lines.append(f"      ○ {g.get('label', '?')} ({g.get('primitive','?')}: {g.get('current','?')}→{g.get('target','?')})")
    
    if c.get('anchor_tuple'):
        lines.append(f"    Tuple: {c['anchor_tuple']}")
    lines.append("")
    
    bridges = landscape.get("bridges", [])
    if bridges:
        lines.append(f"  🌉 Bridges ({len(bridges)}):")
        for b in bridges[:8]:
            lp = b.get('live_pair', '?')
            st = b.get('bridge_strength', 0.0)
            target = b.get('target_universe', '?')
            direct = "DIRECT" if b.get('is_direct') else "CATALYZED"
            cat = b.get('catalyst_required', '')
            cat_str = f" [cat: {cat}]" if cat else ""
            lines.append(f"    → {target:30s} {direct:10s} on {lp:8s} Δ={st:.2f}{cat_str}")
    else:
        lines.append("  No bridges discovered.")
    
    wormholes = landscape.get("wormholes", [])
    if wormholes:
        lines.append(f"\n  🌀 Wormholes ({len(wormholes)}):")
        for w in wormholes:
            lines.append(f"    {w.get('entrance','?')} → {w.get('exit','?'):30s} via {w.get('mediator','?')}")
            lines.append(f"    Distance saved: {w.get('distance_saved', 0.0):.2f}  Traversable: {w.get('traversable', False)}")
    
    deformations = landscape.get("teichmuller_deformations", [])
    if deformations:
        lines.append(f"\n  🔄 Teichmuller Deformations ({len(deformations)}):")
        for td in deformations:
            src_tier = td.get('source_tier', '?')
            tgt_tier = td.get('target_tier', '?')
            det_type = td.get('deformation_type', '?')
            wh_before = td.get('distance_to_winding_before', 0)
            wh_after = td.get('distance_to_winding_after', 0)
            align = td.get('winding_alignment_change', 0)
            lines.append(f"    {src_tier} → {tgt_tier:8s} ({det_type}) Δ_winding={align:+.2f}")
            for prom in td.get('promotions', [])[:3]:
                lines.append(f"      {prom}")
    
    lines.append("")
    return "\n".join(lines)# ── MULTI-UNIVERSE TOPOLOGY ────────────────────────────────────────

def multi_universe_topology(seeds: List[str]) -> Dict[str, Any]:
    """Discover the topology of multiple interconnected universes.
    
    REFORMULATION: Seeds are ranked by their distance to the Winding=2π
    reference. The dominant universe is the one closest to O_∞.
    """
    topology = {
        "universes": {},
        "bridges": [],
        "global_connectivity": 0.0,
        "clusters": [],
        "dominant_universe": "",
        "winding_rankings": []  # REFORMULATION: ranked by distance to O_∞
    }
    
    for seed in seeds:
        topology["universes"][seed] = asdict(discover_frobenius_universe(seed))
    
    # REFORMULATION: Rank by distance to winding
    rankings = sorted(
        [(name, u.get("distance_to_winding", 999)) for name, u in topology["universes"].items()],
        key=lambda x: x[1]
    )
    topology["winding_rankings"] = rankings
    
    uni_names = list(topology["universes"].keys())
    for i in range(len(uni_names)):
        for j in range(i + 1, len(uni_names)):
            bridge = discover_bridge(uni_names[i], uni_names[j])
            topology["bridges"].append(asdict(bridge))
    
    direct_bridges = sum(1 for b in topology["bridges"] if b.get("is_direct"))
    total_pairs = len(uni_names) * (len(uni_names) - 1) / 2
    topology["global_connectivity"] = direct_bridges / total_pairs if total_pairs > 0 else 0
    
    # REFORMULATION: Dominant universe = closest to O_∞
    if rankings:
        topology["dominant_universe"] = rankings[0][0]
    
    return topology


# ── SYNTHETIC UNIVERSE GENERATION ──────────────────────────────────

def generate_synthetic_universe(base_type: str, target_tier: str = "O_inf") -> FrobeniusUniverse:
    """Generate a synthetic Frobenius universe via promotion.
    
    REFORMULATION: Synthetic universes are generated by promoting toward
    the Winding=2π reference. The closer to O_∞, the more complete the
    synthetic universe.
    """
    teich = teichmuller_deformation(base_type, target_tier)
    
    synthetic_name = f"iuft_{base_type}_to_{target_tier.replace('O_', 'O').replace('₀','0').replace('₁','1').replace('₂','2')}"
    
    # Estimate new distance to winding after promotion
    wh_before = teich.get("distance_to_winding_before", 5.0)
    wh_after = teich.get("distance_to_winding_after", wh_before)
    
    return FrobeniusUniverse(
        name=synthetic_name,
        description=f"Synthetic universe: {base_type} promoted to {target_tier} via IUFT Teichmuller deformation",
        anchor_tuple=str(teich.get("primitive_deltas", {})),
        tier=target_tier,
        closure_radius=1.0,
        c_score=min(0.5 + len(teich.get("promotions", [])) * 0.1, 1.0),
        size_estimate=1000,
        bridges=[base_type],
        distance_to_winding=wh_after,
        gap_to_O_inf=teich.get("clink_l8_gaps_after", []),
        promotions_to_O_inf=[f"Promoted: {wh_before:.2f}→{wh_after:.2f}"],
        demotions_to_O_inf=[]
    )


# ── REFORMULATION: Winding Survey ──────────────────────────────────

def winding_survey(names: List[str]) -> Dict[str, Any]:
    """Survey multiple systems and rank them by distance to the Winding=2π reference.
    
    This is the IUFT equivalent of a physical survey: which theories are
    closest to the fundamental O_∞ principle, and which gaps remain open.
    """
    results = []
    for name in names:
        analysis = winding_anchor_analysis(name)
        results.append(analysis)
    
    results.sort(key=lambda r: r["distance_to_winding"])
    
    return {
        "survey_size": len(results),
        "reference": WINDING_2PI_TUPLE,
        "reference_tier": WINDING_2PI_TIER,
        "ranked_results": results,
        "closest": results[0] if results else None,
        "farthest": results[-1] if results else None,
        "average_distance": sum(r["distance_to_winding"] for r in results) / len(results) if results else 0
    }


def display_winding_survey(survey: Dict[str, Any]) -> str:
    """Render a winding survey as a formatted string."""
    lines = []
    lines.append("")
    lines.append("╔══════════════════════════════════════════════════════════╗")
    lines.append("║     WINDING=2π SURVEY                                  ║")
    lines.append("║     (Ranked by distance to fundamental O_∞)            ║")
    lines.append("╚══════════════════════════════════════════════════════════╝")
    lines.append("")
    lines.append(f"  Reference: {WINDING_2PI_NAME} ({WINDING_2PI_TIER})")
    lines.append(f"  Reference tuple: {_tuple_to_notation(WINDING_2PI_TUPLE)}")
    lines.append(f"  Systems surveyed: {survey['survey_size']}")
    lines.append(f"  Average distance: {survey['average_distance']:.2f}")
    lines.append("")
    lines.append(f"  Rank  System                          Tier    Distance  Gaps  Physics")
    lines.append(f"  ────  ──────────────────────────────  ──────  ────────  ────  ──────────────────")
    
    for i, r in enumerate(survey['ranked_results']):
        name = r['name']
        tier = r['tier']
        dw = r['distance_to_winding']
        ngaps = len(r['open_clink_l8_gaps'])
        physics = r['physics_projection'][:20]
        marker = "★" if i == 0 else " "
        lines.append(f"  {marker} {i+1:2d}.  {name:30s}  {tier:6s}  {dw:8.2f}  {ngaps:4d}  {physics}")
    
    lines.append("")
    return "\n".join(lines)# ── CLI ──────────────────────────────────────────────────────────────

def main():
    """IUFT V2 CLI — Fundamental Reformulation Applied.
    
    New commands:
      winding NAME         — Apply Winding=2π anchor analysis
      survey NAME [NAME...] — Survey multiple systems ranked by winding distance
      physics NAME         — Map a system to its physics theory projection
      gaps NAME            — Show open CLINK L8 gaps
      landscape ANCHOR     — Full inter-universal landscape (existing)
      bridge A B           — Bridge analysis (existing, enhanced)
      wormhole ENTRANCE... — Wormhole discovery (existing, enhanced)
      teichmuller NAME TIER — Teichmuller deformation (existing, enhanced)
      alien NAME           — Alien arithmetic (existing, enhanced)
      network SEEDS...     — Multi-universe topology (existing, enhanced)
      synthesize BASE TIER — Generate synthetic universe (existing, enhanced)
      all ANCHOR           — Full analysis: landscape + winding + gaps + bridges
      demo                 — Interactive demo
    """
    if len(sys.argv) < 2:
        print("IUFT V2 — Inter-Universal Frobenius Theory Engine")
        print("  Fundamental Reformulation Applied: Winding=2π as O_∞ reference")
        print()
        print("Usage:")
        print("  python iuft_v2.py winding NAME")
        print("  python iuft_v2.py survey NAME [NAME...]")
        print("  python iuft_v2.py physics NAME")
        print("  python iuft_v2.py gaps NAME")
        print("  python iuft_v2.py landscape ANCHOR [DEPTH]")
        print("  python iuft_v2.py bridge A B")
        print("  python iuft_v2.py wormhole ENTRANCE [MEDIATOR...]")
        print("  python iuft_v2.py teichmuller NAME TIER")
        print("  python iuft_v2.py alien NAME")
        print("  python iuft_v2.py network SEED1 [SEED2...]")
        print("  python iuft_v2.py synthesize BASE TARGET")
        print("  python iuft_v2.py all ANCHOR")
        print("  python iuft_v2.py demo")
        print()
        print("Reformulation reference:")
        print("  Winding=2π = O_∞ = ⟨Ð=𐑦; Þ=𐑸; Ř=𐑾; Φ=𐑹; ƒ=𐑐; Ç=𐑧; Γ=𐑔; ɢ=𐑠; ⊙=⊙; Ħ=𐑖; Σ=𐑙; Ω=𐑭⟩")
        print("  ∮_γ A = 2πn — the fundamental law of physics")
        return
    
    cmd = sys.argv[1]
    args = sys.argv[2:]
    
    # ── Ensure output directory ──
    output_path = Path("/home/mrnob0dy666/imsgct/m3iosis/iuft_results")
    output_path.mkdir(parents=True, exist_ok=True)
    
    # ── REFORMULATION: Winding Anchor Analysis ──
    if cmd == "winding" or cmd == "anchor":
        name = args[0] if args else "winding_2pi_principle"
        analysis = winding_anchor_analysis(name)
        print(display_winding_analysis(analysis))
        
        # Save
        timestamp = int(time.time())
        save_path = output_path / f"winding_analysis_{name}_{timestamp}.json"
        with open(save_path, 'w') as f:
            json.dump(analysis, f, indent=2)
        print(f"  [Saved to {save_path}]")
    
    # ── REFORMULATION: Winding Survey ──
    elif cmd == "survey":
        names = args if args else ["winding_2pi_principle", "graviton", "photon", 
                                    "mathematical_physics", "imscribing_grammar"]
        survey = winding_survey(names)
        print(display_winding_survey(survey))
        
        timestamp = int(time.time())
        save_path = output_path / f"winding_survey_{timestamp}.json"
        with open(save_path, 'w') as f:
            json.dump(survey, f, indent=2)
        print(f"  [Saved to {save_path}]")
    
    # ── REFORMULATION: Physics Projection ──
    elif cmd == "physics":
        name = args[0] if args else "winding_2pi_principle"
        proj = ig_call("project", name, "D,T,R,P,F,K,G,Gm,Ph,H,S,W")
        t = _projection_to_tuple(proj)
        physics = _map_to_physics(t) if t else "Unknown"
        
        ouro = ig_call("ouroborics", name)
        tier = ouro.get("frobenius_tier", "?")
        
        # Distance breakdown
        dist = ig_call("compute_distance", name, WINDING_2PI_NAME)
        dw = float(dist.get("distance", -1))
        breakdown = dist.get("breakdown", [])
        
        print(f"\n  🔭 Physics Projection: {name}")
        print(f"     Tuple: {_tuple_to_notation(t) if t else '?'}")
        print(f"     Tier:  {tier}")
        print(f"     → {physics}")
        print(f"     Distance to Winding=2π: {dw:.2f}" if dw >= 0 else "")
        print()
        
        if breakdown:
            print("     Primitive gaps to Winding=2π:")
            for b in sorted(breakdown, key=lambda x: x.get('weighted_sq', 0), reverse=True):
                print(f"       {b.get('primitive','?'):4s}:  v₁={b.get('v1','?')} v₂={b.get('v2','?')}  Δ={b.get('delta',0)}  w²={b.get('weighted_sq',0):.1f}")
    
    # ── REFORMULATION: CLINK L8 Gaps ──
    elif cmd == "gaps":
        name = args[0] if args else "winding_2pi_principle"
        analysis = winding_anchor_analysis(name)
        gaps = analysis.get('open_clink_l8_gaps', [])
        details = analysis.get('gap_details', [])
        
        print(f"\n  🔓 CLINK L8 Gap Analysis: {name}")
        print(f"     Tier: {analysis['tier']}")
        print(f"     Distance to winding: {analysis['distance_to_winding']:.2f}")
        print()
        
        if gaps:
            print(f"     Open gaps ({len(gaps)}/4):")
            for g in details:
                print(f"       ○ {g.get('label', '?'):28s} ({g.get('primitive','?')}: {g.get('current','?')}→{g.get('target','?')})")
                print(f"         {g.get('meaning', '')}")
            print()
            
            print(f"     Promotions needed ({len(analysis.get('promotions_to_O_inf', []))}):")
            for p in analysis.get('promotions_to_O_inf', []):
                print(f"       {p}")
            for d in analysis.get('demotions_to_O_inf', []):
                print(f"       {d}")
        else:
            print("     All CLINK L8 gaps closed. Terminal layer reached.")
    
    # ── Full analysis ──
    elif cmd == "all":
        name = args[0] if args else "graviton"
        print(f"\n  ====== COMPREHENSIVE ANALYSIS: {name} ======\n")
        
        # Winding analysis
        analysis = winding_anchor_analysis(name)
        print(display_winding_analysis(analysis))
        
        # Full landscape
        landscape = explore_universe_landscape(name, depth=2)
        print(display_landscape(landscape))
        
        # Save full report
        timestamp = int(time.time())
        report = {
            "name": name,
            "winding_analysis": analysis,
            "landscape": landscape
        }
        save_path = output_path / f"comprehensive_{name}_{timestamp}.json"
        with open(save_path, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"  [Full report saved to {save_path}]")# ── Existing commands (enhanced with reformulation) ──
    elif cmd == "explore" or cmd == "landscape":
        anchor = args[0] if args else "monad"
        depth = int(args[1]) if len(args) > 1 else 3
        landscape = explore_universe_landscape(anchor, depth)
        print(display_landscape(landscape))
        
        timestamp = int(time.time())
        save_path = output_path / f"landscape_{anchor}_{timestamp}.json"
        with open(save_path, 'w') as f:
            json.dump(landscape, f, indent=2)
        print(f"  [Saved to {save_path}]")
        
    elif cmd == "bridge":
        if len(args) < 2:
            print("Usage: bridge A B")
            return
        a, b = args[0], args[1]
        bridge = discover_bridge(a, b)
        
        # Also get winding distances for context
        d_a_w = ig_call("compute_distance", a, WINDING_2PI_NAME)
        d_b_w = ig_call("compute_distance", b, WINDING_2PI_NAME)
        da = float(d_a_w.get("distance", -1))
        db = float(d_b_w.get("distance", -1))
        
        print(f"\n  🌉 Universe Bridge: {a} ↔ {b}")
        print(f"     Live pair:     {bridge.live_pair}")
        print(f"     Direct:        {bridge.is_direct}")
        print(f"     Strength:      Δ={bridge.bridge_strength:.2f}")
        print(f"     Product:       {bridge.mediator_type[:60]}")
        print(f"     Product tier:  {bridge.product_tier}")
        print(f"     Catalyst:      {bridge.catalyst_required or 'none'}")
        print(f"     Dist to O_∞:   {a}={da:.2f}, {b}={db:.2f}")
        
    elif cmd == "wormhole":
        entrance = args[0] if args else "monad"
        mediators = args[1:] if len(args) > 1 else ["winding_2pi_principle", "imscribing_grammar", "monad", "topos"]
        wormholes = discover_wormhole(entrance, mediators)
        print(f"\n  🌀 Crystal Wormholes from {entrance}")
        for w in wormholes:
            print(f"     {w.entrance} → {w.exit}")
            print(f"       via {w.mediator}")
            print(f"       distance saved: {w.distance_saved:.2f}")
            print(f"       traversable:    {w.traversable}")
            print()
            
    elif cmd == "teichmuller" or cmd == "deform":
        if len(args) < 2:
            print("Usage: teichmuller NAME TIER")
            return
        name, tier = args[0], args[1]
        td = teichmuller_deformation(name, tier)
        print(f"\n  🔄 Teichmuller Deformation: {name} → {tier}")
        print(f"     Source tier: {td.get('source_tier', '?')}")
        print(f"     Type:        {td.get('deformation_type', '?')}")
        print(f"     Etale:       {td.get('is_etale')}")
        print(f"     Δ winding:   {td.get('winding_alignment_change', 0):+.2f}")
        print(f"     Dist to O_∞: {td.get('distance_to_winding_before', 0):.2f} → {td.get('distance_to_winding_after', 0):.2f}")
        for prom in td.get('promotions', []):
            print(f"     {prom}")
        print()
        gaps_before = td.get('clink_l8_gaps_before', [])
        gaps_after = td.get('clink_l8_gaps_after', [])
        if gaps_before or gaps_after:
            print(f"     CLINK L8 gaps: {len(gaps_before)} → {len(gaps_after)}")
            for g in gaps_before:
                print(f"       Before: {g.get('label','?')} ({g.get('primitive','?')}: {g.get('current','?')}→{g.get('target','?')})")
            for g in gaps_after:
                if g not in gaps_before:
                    print(f"       After:  {g.get('label','?')} closed")
            
    elif cmd == "alien":
        name = args[0] if args else "monad"
        alien = analyze_alien_arithmetic(name)
        print(f"\n  👽 Alien Arithmetic: {name}")
        print(f"     Tuple:            {alien.tuple_str}")
        print(f"     Tier:             {alien.tier}")
        print(f"     Winding:          {alien.winding_invariant}")
        print(f"     Symmetry:         {alien.symmetry_type}")
        print(f"     Criticality:      {alien.criticality_type}")
        print(f"     Alien dist to O_∞: {alien.distance_to_winding:.2f}")
        print(f"     CLINK gaps:       {alien.clink_l8_gap_count}")
        print(f"     Physics proj:     {alien.physics_projection}")
        
    elif cmd == "network":
        seeds = args if args else ["winding_2pi_principle", "graviton", "photon", "mathematical_physics"]
        topo = multi_universe_topology(seeds)
        print(f"\n  🌐 Multi-Universe Topology (Reformulation Applied)")
        print(f"     Universes: {len(topo['universes'])}")
        print(f"     Bridges:   {len(topo['bridges'])}")
        print(f"     Global connectivity: {topo['global_connectivity']:.2%}")
        print(f"     Dominant: {topo['dominant_universe']}")
        print()
        print("     Ranked by distance to O_∞:")
        for rank, (name, d_w) in enumerate(topo.get('winding_rankings', [])):
            uni = topo['universes'].get(name, {})
            tier = uni.get('tier', '?')
            c_score = uni.get('c_score', 0.0)
            crit = "⚡" if uni.get('is_at_criticality', False) else " "
            closed = "🔒" if uni.get('frobenius_closed', False) else " "
            print(f"     {rank+1}. {crit}{closed} {name:30s} tier={tier:6s} d(O_∞)={d_w:.2f} C={c_score:.2f}")
        
        timestamp = int(time.time())
        save_path = output_path / f"topology_{'_'.join(seeds[:3])}_{timestamp}.json"
        with open(save_path, 'w') as f:
            json.dump(topo, f, indent=2)
        print(f"\n  [Saved to {save_path}]")
            
    elif cmd == "synthesize":
        base = args[0] if args else "monad"
        target = args[1] if len(args) > 1 else "O_inf"
        synth = generate_synthetic_universe(base, target)
        print(f"\n  🔧 Synthetic Universe Generated")
        print(f"     Name: {synth.name}")
        print(f"     Description: {synth.description}")
        print(f"     Tier: {synth.tier}")
        print(f"     C-score: {synth.c_score:.3f}")
        print(f"     Distance to O_∞: {synth.distance_to_winding:.2f}")
    # ── DEMO ──
    elif cmd == "demo":
        print()
        print("╔══════════════════════════════════════════════════════════════╗")
        print("║   IUFT V2 DEMO — Inter-Universal Frobenius Theory          ║")
        print("║   Fundamental Reformulation Applied: Winding=2π as O_∞     ║")
        print("╚══════════════════════════════════════════════════════════════╝")
        print()
        print("  Reference: Winding=2π = O_∞")
        print(f"  Tuple: {_tuple_to_notation(WINDING_2PI_TUPLE)}")
        print(f"  CLINK L8 distance: {CLINK_L8_DISTANCE}")
        print(f"  Four terminal gaps:")
        for prim, info in CLINK_L8_GAPS.items():
            print(f"    ○ {info['label']:28s} ({prim}: {info['from']} → {info['to']})")
            print(f"       {info['meaning']}")
        print()
        print("  ═══════════════════════════════════════════")
        print("  Surveying key physics systems...")
        print()
        
        # Survey the key systems from the reformulation
        survey_names = ["winding_2pi_principle", "graviton", "photon", 
                        "mathematical_physics", "imscribing_grammar"]
        for name in survey_names:
            print(f"  ── {name} ──")
            try:
                analysis = winding_anchor_analysis(name)
                dw = analysis['distance_to_winding']
                tier = analysis['tier']
                physics = analysis['physics_projection']
                gaps = analysis['open_clink_l8_gaps']
                ngaps = len(gaps)
                c_score = analysis['c_score']
                frob = "🔒" if analysis['frobenius_closed'] else " "
                print(f"     Tier={tier:6s}  d(O_∞)={dw:.2f}  gaps={ngaps}/4  C={c_score:.3f}  {frob}")
                print(f"     → {physics}")
                if ngaps > 0:
                    for g in gaps:
                        print(f"       Gap: {g}")
            except Exception as e:
                print(f"     Error: {e}")
            print()
        
        print("  Run 'python iuft_v2.py winding NAME' for detailed analysis")
        print("  Run 'python iuft_v2.py network' for multi-universe topology")
        print("  Run 'python iuft_v2.py all NAME' for comprehensive analysis")
        print()
        
        # Save demo results
        timestamp = int(time.time())
        save_path = output_path / f"demo_{timestamp}.json"
        demo_results = {}
        for name in survey_names:
            try:
                demo_results[name] = winding_anchor_analysis(name)
            except Exception:
                demo_results[name] = {"error": str(e)}
        with open(save_path, 'w') as f:
            json.dump(demo_results, f, indent=2)
        print(f"  [Demo results saved to {save_path}]")
    
    else:
        print(f"Unknown command: {cmd}")
        print("Run without arguments for usage.")


if __name__ == "__main__":
    main()