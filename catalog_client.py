"""
catalog_client.py — IG Catalog Client for standalone M3iosis
==============================================================

Wraps the MoDoT binary (with --dry-run for instant structural computation)
and the in-memory nature registry to provide catalog lookup, distance
computation, and click analysis WITHOUT requiring the IG harness.

All binary calls use --dry-run to avoid LLM latency — pure structural math.

Author: Lando⊗⊙perator
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ── Paths ──────────────────────────────────────────────────────────────────
MODOOT = Path("/home/mrnob0dy666/imsgct/MoDoT")
M3IOSIS = Path("/home/mrnob0dy666/imsgct/m3iosis")
ASK_BIN = MODOOT / "ask_native" / "target" / "release" / "ask"

# ── Primitive ordinal mapping ──────────────────────────────────────────────
PRIMITIVE_ORDER = {
    "𐑛": 0, "𐑨": 1, "𐑼": 2, "𐑦": 3,   # D
    "𐑡": 0, "𐑰": 1, "𐑥": 2, "𐑶": 3, "𐑸": 4,  # T
    "𐑩": 0, "𐑑": 1, "𐑽": 2, "𐑾": 3,   # R
    "𐑗": 0, "𐑿": 1, "𐑬": 2, "𐑯": 3, "𐑹": 4,  # P
    "𐑱": 0, "𐑞": 1, "𐑐": 2,            # F
    "𐑺": 0, "𐑪": 1, "𐑧": 2, "𐑤": 3, "𐑘": 4,  # K
    "𐑲": 0, "𐑚": 1, "𐑔": 2,            # G
    "𐑝": 0, "𐑜": 1, "𐑠": 2, "𐑵": 3,   # Γ
    "𐑢": 0, "⊙": 1, "𐑮": 2, "𐑻": 3, "𐑣": 4,  # Φ
    "𐑓": 0, "𐑒": 1, "𐑖": 2, "𐑫": 3,   # H
    "𐑙": 0, "𐑕": 1, "𐑳": 2,            # S
    "𐑷": 0, "𐑴": 1, "𐑭": 2, "𐑟": 3,   # Ω
}

LIVE_PAIRS = {"D": "Ω", "Ω": "D", "T": "H", "H": "T", "R": "S", "S": "R"}


def _run_ask(args: List[str]) -> str:
    """Run the MoDoT ask binary with given arguments, always with --dry-run."""
    if not ASK_BIN.exists():
        return f"ERROR: MoDoT binary not found at {ASK_BIN}"
    # Always use --dry-run for instant structural computation
    cmd = [str(ASK_BIN), "--dry-run"] + args
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return result.stdout
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
    except Exception as e:
        return f"ERROR: {e}"


def _extract_tuple(text: str) -> Optional[str]:
    """Extract a 12-glyph compact tuple from text like ⟨⋯⟩."""
    m = re.search(r'⟨([𐑛𐑨𐑼𐑦𐑡𐑰𐑥𐑶𐑸𐑩𐑑𐑽𐑾𐑗𐑿𐑬𐑯𐑹𐑱𐑞𐑐𐑺𐑪𐑧𐑤𐑘𐑲𐑚𐑔𐑝𐑜𐑠𐑵𐑢⊙𐑮𐑻𐑣𐑓𐑒𐑖𐑫𐑙𐑕𐑳𐑷𐑴𐑭𐑟]{12})⟩', text)
    return m.group(1) if m else None


def _parse_tuple(glyphs: str) -> Optional[List[int]]:
    """Convert a 12-glyph compact tuple to ordinal values."""
    if len(glyphs) != 12:
        return None
    try:
        return [PRIMITIVE_ORDER[g] for g in glyphs]
    except KeyError:
        return None


def _ordinal_distance(a: List[int], b: List[int]) -> float:
    """Weighted Euclidean distance between two ordinal vectors."""
    weights = [1.0, 1.2, 1.0, 1.5, 1.0, 1.3, 1.0, 1.1, 1.8, 1.4, 1.0, 1.6]
    total = 0.0
    for i, w in enumerate(weights):
        diff = a[i] - b[i]
        total += w * diff * diff
    return math.sqrt(total)


def catalog_lookup(name: str) -> Optional[Dict[str, Any]]:
    """
    Look up a catalog entry by name using MoDoT --plasma (tuple extraction).
    Instant — no LLM call.
    """
    out = _run_ask(["--plasma", name])
    if "ERROR" not in out and "TIMEOUT" not in out:
        tup = _extract_tuple(out)
        if tup:
            ords = _parse_tuple(tup)
            if ords:
                return {"name": name, "tuple": tup, "ordinates": ords}
    return None


def compute_distance(a_name: str, b_name: str) -> Dict[str, Any]:
    """
    Compute structural distance between two named systems.
    Falls back to Euclidean distance on tuple ordinates.
    """
    a_data = catalog_lookup(a_name)
    b_data = catalog_lookup(b_name)
    
    result = {"distance": None, "a": a_name, "b": b_name}
    
    if a_data and b_data and a_data.get("ordinates") and b_data.get("ordinates"):
        d = _ordinal_distance(a_data["ordinates"], b_data["ordinates"])
        result["distance"] = round(d, 4)
        result["a_tuple"] = a_data["tuple"]
        result["b_tuple"] = b_data["tuple"]
    
    # Click insight
    click_out = _run_ask(["--click", a_name, b_name])
    result["click_output"] = click_out[:500] if click_out else ""
    
    return result


def click_compatibility(a_name: str, b_name: str) -> Dict[str, Any]:
    """
    Check click compatibility between two systems via MoDoT --dry-run --click.
    No LLM calls — pure structural math in the Rust binary.
    """
    out = _run_ask(["--click", a_name, b_name])
    
    result = {
        "a": a_name,
        "b": b_name,
        "raw": out,
        "fuses": False,
        "catalyst_needed": False,
        "product_tier": None,
    }
    
    if "ERROR" in out or "TIMEOUT" in out:
        result["error"] = out
        return result
    
    # Parse result
    if "✓ CLICK" in out:
        result["fuses"] = True
        # Extract product tuple
        tup = _extract_tuple(out)
        if tup:
            result["product_tuple"] = tup
        # Extract live pair
        m = re.search(r'CLICK on (\w+↔\w+)', out)
        if m:
            result["live_pair"] = m.group(1)
    elif "no click" in out.lower() or "conflict" in out.lower() or "doesn" in out.lower():
        result["fuses"] = False
        if "catalyst" in out.lower() or "mediator" in out.lower():
            result["catalyst_needed"] = True
    
    return result


def sweep_source(source: str, top_n: int = 10) -> List[Dict[str, Any]]:
    """Sweep a source against the catalog via MoDoT --dry-run --click."""
    out = _run_ask(["--click", source, "--top", str(top_n)])
    
    results = []
    lines = out.strip().split("\n")
    for line in lines:
        m = re.match(r'^\s*[\d.]+[\):]\s*(\w+)', line)
        if m:
            name = m.group(1)
            results.append({"target": name, "line": line.strip()})
    
    return results
