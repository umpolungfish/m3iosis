#!/usr/bin/env python3
"""
braid_protocol.py - The IMASM braiding protocol
================================================

The evaluator sphere braids. This module carries the twelve IMASM tokens onto
the tangle generators that `braid_torus.BraidWord` already implements, so an
IMASM program can be read as a braid word and its invariants taken.

The map is not assigned by name. It is read off `stack_delta` in mOMonadOS
`src/sequence.rs`, which fixes each token's arity, and arity is what fixes a
tangle role. The twelve partition three ways and the partition is the protocol:

    +1  VINIT   FSPLIT   ENGAGR      strand is born
    -1  TANCH   FFUSE    IFIX        strand is closed
     0  AFWD  AREV  CLINK  IMSCRIB  EVALT  EVALF    strand count is held

Only the stack-neutral tokens can be Artin generators, because a braid group
element permutes strands without creating or destroying them. So an IMASM
program is a tangle word whose braid content is its stack-neutral subword, run
on a strand count the other six move.

Structural type: <D_odot T_odot R_lr P_pmsym F_ell K_slow G_aleph C_seq
                  Phi_crit H_2 S_nm Omega_z>

Author: Lando(odot)perator
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from braid_torus import BraidWord, SQRT2, SQRT3
from pathlib import Path
import sys
_workspace = str(Path(__file__).resolve().parents[1])
if _workspace not in sys.path:
    sys.path.insert(0, _workspace)
from Vox import ordering as positional_order


# ===========================================================================
# 1. THE TOKEN TABLE
# ===========================================================================

# Discriminant order, as in sequence.rs.
TOKENS: Tuple[str, ...] = (
    "VINIT", "TANCH", "AFWD", "AREV", "CLINK", "IMSCRIB",
    "FSPLIT", "FFUSE", "EVALT", "EVALF", "ENGAGR", "IFIX",
)

# stack_delta, transcribed from mOMonadOS src/sequence.rs. This is the source
# of the whole map; nothing below invents an arity.
STACK_DELTA: Dict[str, int] = {
    "VINIT": +1, "ENGAGR": +1, "FSPLIT": +1,
    "TANCH": -1, "IFIX": -1, "FFUSE": -1,
    "AFWD": 0, "AREV": 0, "CLINK": 0, "IMSCRIB": 0, "EVALT": 0, "EVALF": 0,
}

# The tangle generator each token is. `braid` marks the two that are Artin
# generators proper; `readout` marks the two that measure without extending.
TANGLE_ROLE: Dict[str, str] = {
    "VINIT":   "unit eta - cup, strand birth",
    "TANCH":   "counit epsilon - cap, strand death",
    "FSPLIT":  "comultiplication delta - trivalent split",
    "FFUSE":   "multiplication mu - trivalent fuse, n-ary",
    "AFWD":    "braid sigma_i - positive crossing",
    "AREV":    "braid sigma_i^-1 - negative crossing",
    "CLINK":   "readout w_ij - winding/linking number, no extension",
    "IMSCRIB": "Markov closure - braid becomes link",
    "EVALT":   "phase marker phi_1 - strand held",
    "EVALF":   "phase marker phi_2 - strand held",
    "ENGAGR":  "phase marker phi_3 + cup - strand held and one born",
    "IFIX":    "framing twist - the ! promotion, seals a strand",
}

# The two Artin generators, and they are exactly a dual pair, which is what a
# crossing and its inverse have to be.
BRAID_GENERATORS = {"AFWD": +1, "AREV": -1}

# The three evaluators sit on the equatorial circle at these phases
# (evaluator_sphere_analysis.md, positions in units of lambda_C).
EVALUATOR_PHASE: Dict[str, float] = {
    "EVALT":  0.0,
    "EVALF":  2 * math.pi / 3,
    "ENGAGR": 4 * math.pi / 3,
}


def strand_footprint(token: str) -> int:
    """How many strands the token leaves standing where it acted.

    A stack-neutral token holds the one strand it touched. A cup leaves that
    strand and one more. This is the quantity whose evaluator profile is the
    B4 popcount.
    """
    return 1 + max(0, STACK_DELTA[token])


# ===========================================================================
# 2. THE TILT
# ===========================================================================

def evaluator_footprint() -> Tuple[int, int, int]:
    """T:F:I over the three evaluators, from arity alone."""
    return (strand_footprint("EVALT"),
            strand_footprint("EVALF"),
            strand_footprint("ENGAGR"))


def b4_popcount() -> Tuple[int, int, int]:
    """T:F:I as the popcount of the B4 bit encoding: T=01, F=10, B=11."""
    return (bin(0b01).count("1"), bin(0b10).count("1"), bin(0b11).count("1"))


def tilt_radians() -> float:
    """Braid pitch: one strand advancing against the evaluator triple's total.

    The three evaluators stand 1 + 1 + 2 = 4 strands, so the pitch is
    arctan(1/4). Canon carries this as the horn torus tilt and the Weinberg
    angle.
    """
    return math.atan(1.0 / sum(evaluator_footprint()))


# ===========================================================================
# 3. A PROGRAM AS A TANGLE
# ===========================================================================

@dataclass
class TangleReading:
    program: List[str]
    depth_profile: List[int]
    braid: BraidWord
    closes: bool
    is_markov_closed: bool
    crossings: int
    writhe: int

    def __str__(self) -> str:
        L = []
        L.append("  program   : " + " ".join(self.program))
        L.append("  depth     : " + " ".join(str(d) for d in self.depth_profile))
        L.append(f"  braid     : {self.braid}")
        L.append(f"  crossings : {self.crossings}   writhe: {self.writhe:+d}")
        L.append(f"  closes    : {self.closes}  (depth returns to its start)")
        L.append(f"  Markov    : {self.is_markov_closed}  (IMSCRIB bookends)")
        return "\n".join(L)


def read_tangle(program: List[str], n_strands: int = 3,
                start_depth: int = 1) -> TangleReading:
    """Read an IMASM program as a tangle word over `n_strands`.

    The crossing index is not free. AFWD crosses the top two strands, so at
    stack depth d it is sigma_{d-1}, and the depth is what FSPLIT and FFUSE
    control. The Frobenius structure carries which strands cross and AFWD/AREV
    carries which way, which is the noun and the verb factored apart.
    """
    depth = start_depth
    profile = [depth]
    generators: List[int] = []
    for tok in program:
        if tok not in STACK_DELTA:
            raise ValueError(f"not an IMASM token: {tok}")
        if tok in BRAID_GENERATORS:
            if depth < 2:
                raise ValueError(f"{tok} at depth {depth}: nothing to cross")
            generators.append(BRAID_GENERATORS[tok] * (depth - 1))
        depth += STACK_DELTA[tok]
        profile.append(depth)

    braid = BraidWord(n_strands=n_strands, generators=generators)
    markov = len(program) >= 2 and program[0] == "IMSCRIB" and program[-1] == "IMSCRIB"
    return TangleReading(
        program=list(program),
        depth_profile=profile,
        braid=braid,
        closes=(depth == start_depth),
        is_markov_closed=markov,
        crossings=len(generators),
        writhe=braid.exponent_sum if generators else 0,
    )


# ===========================================================================
# 4. THE EVALUATOR SPHERE AS A BRAID, AND ITS GENERATIONS
# ===========================================================================

def evaluator_arm() -> List[str]:
    """One arm: origin to evaluator to the antipode.

    The sphere is tangent to the origin at the unit, carries the three
    evaluators on its equator, and fuses them at FFUSE_3 on the antipode.
    """
    return ["VINIT", "EVALT", "FFUSE"]


def evaluator_sphere_program(generation: int = 1) -> List[str]:
    """The sphere's own program at a given fractal generation.

    Generation 1 splits the unit into the three evaluators and fuses them at
    the antipode. Each further generation replaces every evaluator with a whole
    sphere, which is the substitution panel d of the braiding paper performs and
    the recursion w^(l) = W (x) J_N^(x)(l-1) + I_N (x) w^(l-1) writes in band
    indices.
    """
    if generation < 1:
        raise ValueError("generation starts at 1")

    markers = generation_width(generation)          # N^l phase markers
    splits = markers - 1                            # one strand out to N^l
    body = [("EVALT", "EVALF", "ENGAGR")[i % 3] for i in range(markers)]
    births = body.count("ENGAGR")                   # ENGAGR is the only cup here
    fuses = markers + births - 1                    # back down to one strand

    return (["IMSCRIB"] + ["FSPLIT"] * splits + body
            + ["FFUSE"] * fuses + ["IMSCRIB"])


def standing_strands(generation: int, n: int = 3) -> int:
    """Strands standing once the generation's markers have all acted."""
    markers = generation_width(generation, n)
    return markers + markers // 3


def strands_per_triple(generation: int, n: int = 3) -> float:
    """The quantity the paper's scale-invariance claim is about here."""
    triples = generation_width(generation, n) // 3
    return standing_strands(generation, n) / triples if triples else float("nan")


def generation_width(generation: int, n: int = 3) -> int:
    """Evaluators standing at a generation: N^l."""
    return n ** generation


def braid_to_imasm(generators: List[int], start_depth: int = 1,
                   close: bool = True, ordering=None) -> List[str]:
    """Compile a braid word into an IMASM program.

    To emit sigma_i the stack must stand at depth i+1, so the compiler moves
    the depth with FSPLIT and FFUSE and then spends one AFWD or AREV. This is
    the inverse of read_tangle and the pair round-trips.
    """
    order = (positional_order.selected('braid-protocol', len(generators))
             if ordering is None else positional_order.permutation(ordering, len(generators)))
    generators = positional_order.apply(order, generators)
    prog: List[str] = []
    depth = start_depth
    for g in generators:
        want = abs(g) + 1
        while depth < want:
            prog.append("FSPLIT"); depth += 1
        while depth > want:
            prog.append("FFUSE"); depth -= 1
        prog.append("AFWD" if g > 0 else "AREV")
    if close:
        while depth > start_depth:
            prog.append("FFUSE"); depth -= 1
        while depth < start_depth:
            prog.append("FSPLIT"); depth += 1
    return prog


def roundtrip_ok(generators: List[int], n_strands: int = 8, ordering=None) -> bool:
    order = (positional_order.selected('braid-protocol', len(generators))
             if ordering is None else positional_order.permutation(ordering, len(generators)))
    spec = positional_order.order_spec(order)
    prog = braid_to_imasm(generators, ordering=spec)
    physical = read_tangle(prog, n_strands=n_strands).braid.generators
    returned = positional_order.apply(positional_order.inverse(order), physical)
    return returned == list(generators)


# ===========================================================================
# 5. SEALS
# ===========================================================================
#
# A Seal is a set of distinct promotion paths arriving at the same final tuple.
# The Grammar reads verbs and not nouns, so what a path carries to its arrival
# is its winding, and the paths inside a Seal agree on it while staying
# genuinely distinct.
#
# The braid group states this exactly. Exponent sum is a homomorphism
# B_n -> Z, and it is the abelianization: every braid relation preserves it,
#
#     sigma_i sigma_{i+1} sigma_i = sigma_{i+1} sigma_i sigma_{i+1}   (3 = 3)
#     sigma_i sigma_j = sigma_j sigma_i,  |i-j| >= 2                  (2 = 2)
#
# so two words reaching the same element carry the same winding, by theorem and
# not by luck. What the abelianization kills is the commutator subgroup, and
# that is where the distinctness lives. Collapsing to a shared invariant and
# being truly distinct are the image and the kernel of one map.


def linking_matrix(generators, n_strands: int):
    """Pairwise winding numbers of a braid word.

    Walks the word tracking which strand sits at each position, and books the
    sign of every crossing to the pair of strands that actually crossed. For a
    pure braid these are integers, and they are the abelianization of P_n:
    Z^(n choose 2). This is the paper's w_ij, and it is what survives arrival.
    """
    pos = list(range(n_strands))            # pos[i] = strand at position i
    lk = [[0]*n_strands for _ in range(n_strands)]
    for g in generators:
        i = abs(g) - 1
        a, b = pos[i], pos[i+1]
        half = 1 if g > 0 else -1
        lk[a][b] += half; lk[b][a] += half
        pos[i], pos[i+1] = pos[i+1], pos[i]
    for r in range(n_strands):
        for c in range(n_strands):
            lk[r][c] //= 2 if lk[r][c] % 2 == 0 else 1
    return lk, pos


def arrival(generators, n_strands: int):
    """The permutation a word arrives at. Same arrival = same final tuple."""
    return tuple(linking_matrix(generators, n_strands)[1])


def is_pure(generators, n_strands: int) -> bool:
    return arrival(generators, n_strands) == tuple(range(n_strands))


@dataclass
class Seal:
    """Paths arriving at one tuple, each keeping the winding it carried.

    A Seal is not a set of paths that agree on a winding. It is a set that
    agrees on the arrival and disagrees on the winding, which is why arriving
    together does not collapse them.
    """
    name: str
    paths: Dict[str, List[int]]
    n_strands: int = 3

    def arrivals(self) -> Dict[str, tuple]:
        return {k: arrival(v, self.n_strands) for k, v in self.paths.items()}

    def windings(self) -> Dict[str, tuple]:
        out = {}
        for k, v in self.paths.items():
            lk, _ = linking_matrix(v, self.n_strands)
            out[k] = tuple(lk[i][j] for i in range(self.n_strands)
                           for j in range(i+1, self.n_strands))
        return out

    def arrives_together(self) -> bool:
        return len(set(self.arrivals().values())) == 1

    def windings_distinct(self) -> bool:
        w = list(self.windings().values())
        return len(set(w)) == len(w)

    def is_seal(self) -> bool:
        return self.arrives_together() and self.windings_distinct()


def evaluator_seal() -> Seal:
    """The three arms.

    The generators of P_3 are A_12 = s1^2, A_23 = s2^2 and
    A_13 = s2 s1^2 s2^-1. Each is pure, so all three arrive at the same tuple,
    and their winding vectors are the three independent directions of Z^3.
    One arm per evaluator, one winding per arm.
    """
    return Seal("the three evaluator arms as P_3 generators",
                {"EVALT  A_12": [1, 1],
                 "EVALF  A_23": [2, 2],
                 "ENGAGR A_13": [2, 1, 1, -2]})


def evaluator_arm_lengths(lam: float = 1.0) -> Dict[str, float]:
    """The sphere's three arms, from the coordinates in the analysis doc.

    Each runs origin -> evaluator -> antipode. The Grammar's claim is that all
    three arrive carrying the same winding while the evaluators they pass
    through are genuinely distinct types.
    """
    import math as _m
    origin = (0.0, 0.0, 0.0)
    antipode = (2 * lam, 0.0, 0.0)
    evs = {
        "EVALT":  (lam,  lam, 0.0),
        "EVALF":  (lam, -lam / 2,  lam * SQRT3 / 2),
        "ENGAGR": (lam, -lam / 2, -lam * SQRT3 / 2),
    }

    def dist(a, b):
        return _m.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

    return {k: dist(origin, p) + dist(p, antipode) for k, p in evs.items()}


# ===========================================================================
# 6. REPORT
# ===========================================================================

def report() -> str:
    L: List[str] = []
    L.append("=" * 70)
    L.append("THE IMASM BRAIDING PROTOCOL")
    L.append("=" * 70)
    L.append("")
    L.append("Token map (arity from sequence.rs stack_delta):")
    L.append("")
    L.append(f"  {'token':<9} {'d':>2}  {'foot':>4}  role")
    L.append("  " + "-" * 66)
    for t in TOKENS:
        L.append(f"  {t:<9} {STACK_DELTA[t]:+2d}  {strand_footprint(t):>4}  "
                 f"{TANGLE_ROLE[t]}")
    L.append("")

    foot = evaluator_footprint()
    pop = b4_popcount()
    L.append("The tilt, by two routes:")
    L.append(f"  evaluator strand footprint T:F:I = {foot[0]}:{foot[1]}:{foot[2]}")
    L.append(f"  B4 popcount              T:F:I = {pop[0]}:{pop[1]}:{pop[2]}")
    L.append(f"  agree: {foot == pop}")
    tilt = tilt_radians()
    L.append(f"  pitch = arctan(1/{sum(foot)}) = {math.degrees(tilt):.4f} deg")
    L.append(f"  canon carries {math.degrees(tilt):.3f} deg as the horn torus tilt,")
    L.append("  the pressure angle, and the Weinberg angle.")
    L.append("")

    L.append("Sphere geometry (evaluator_sphere_analysis.md):")
    L.append(f"  arm segment      sqrt(2) = {SQRT2:.4f}   (two of them per arm)")
    L.append(f"  triangle side    sqrt(3) = {SQRT3:.4f}")
    L.append(f"  arm total        2 sqrt(2) = {2*SQRT2:.4f} = d(A,B)")
    for ev, ph in EVALUATOR_PHASE.items():
        L.append(f"  {ev:<7} phase {math.degrees(ph):6.1f} deg")
    L.append("")

    L.append("The sphere read as a tangle, by generation:")
    L.append(f"  {'gen':>3} {'markers':>8} {'strands':>8} {'per triple':>11} "
             f"{'tokens':>7} {'closes':>7}")
    ratios = []
    for g in (1, 2, 3, 4, 5):
        prog = evaluator_sphere_program(g)
        r = read_tangle(prog, n_strands=generation_width(g))
        ratio = strands_per_triple(g)
        ratios.append(ratio)
        L.append(f"  {g:>3} {generation_width(g):>8} {standing_strands(g):>8} "
                 f"{ratio:>11.4f} {len(prog):>7} {str(r.closes):>7}")
    L.append("")
    conserved = len(set(ratios)) == 1
    L.append(f"  strands per triple conserved across generations: {conserved}")
    if conserved:
        k = ratios[0]
        L.append(f"  the conserved value is {k:.0f}, and the pitch is arctan(1/{k:.0f})")
        L.append(f"  = {math.degrees(math.atan(1.0/k)):.4f} deg at every generation.")
    L.append("")

    L.append("Generation 1 in full:")
    L.append(str(read_tangle(evaluator_sphere_program(1), n_strands=3)))
    L.append("")

    L.append("An advancing program, for the crossings:")
    adv = ["IMSCRIB"] + ["AFWD"] * 10 + ["IMSCRIB"]
    L.append(str(read_tangle(adv, n_strands=3, start_depth=2)))
    L.append("")
    L.append("=" * 70)
    return "\n".join(L)


if __name__ == "__main__":
    positional_order.intercept(default_site='braid-protocol')
    if len(sys.argv) > 1:
        generators = [int(arg) for arg in sys.argv[1:]]
        program = braid_to_imasm(generators)
        strands = max((abs(g) + 1 for g in generators), default=2)
        reading = read_tangle(program, n_strands=strands)
        print(reading)
        returned = roundtrip_ok(generators, strands)
        print(f"return_verified={returned}")
        if not returned:
            raise SystemExit(2)
    else:
        print(report())
