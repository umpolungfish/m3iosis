#!/usr/bin/env python3
"""
visualize_braids.py - Visualization suite for the Multiplex Manifold of Braiding Torus Flows
=============================================================================================

Generates 7 publication-quality figures:
  1. Network graph of multiplex manifold configurations
  2. Braid diagrams (strand crossings)
  3. Horn torus geometry (cross-section + flow top-view)
  4. Phase evolution with crossing detection
  5. Invariant comparison across configurations
  6. Burau eigenvalue spectra
  7. Configuration summary table

Author: Lando(odot)perator
"""

import os, sys, math
import numpy as np
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
import matplotlib.patches as mpatches

from m3iosis.braid_torus import (
    Torus, BraidWord, MultiplexManifold, MultiplexAnalyzer,
    CONFIGURATIONS, create_multiplex,
    PI, TAU, PHI
)

OUTPUT_DIR = Path(os.path.dirname(os.path.abspath(__file__))) / "visuals"
OUTPUT_DIR.mkdir(exist_ok=True)

# ===================================================================
# FIGURE 1: Network Graphs
# ===================================================================

def fig1_network():
    config_names = list(CONFIGURATIONS.keys())
    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    fig.suptitle("Multiplex Manifold — Torus Coupling Networks", fontsize=18, y=0.98)
    dim_colors = {2: '#4A90D9', 3: '#E67E22', 4: '#2ECC71'}

    for idx, (cfg_name, config) in enumerate(CONFIGURATIONS.items()):
        ax = axes[idx // 3][idx % 3]
        m = create_multiplex(cfg_name)
        n = m.n_tori
        angles = [2 * PI * i / n - PI/2 for i in range(n)]
        positions = {i: (math.cos(a), math.sin(a)) for i, a in enumerate(angles)}

        drawn = set()
        for c in m.couplings:
            key = (min(c.i, c.j), max(c.i, c.j))
            if key in drawn: continue
            drawn.add(key)
            i, j = key
            x1, y1 = positions[i]; x2, y2 = positions[j]
            ax.plot([x1, x2], [y1, y2], color='#7F8C8D', lw=1.5, alpha=0.6, zorder=1)

        for hi in m.horn_gates:
            x, y = positions[hi]
            ax.add_patch(plt.Circle((x, y), 0.35, color='#F1C40F', alpha=0.15, zorder=1))

        for i in range(n):
            x, y = positions[i]
            d = m.dimensions[i]
            is_horn = i in m.horn_gates
            ax.scatter(x, y, s=800, c=dim_colors.get(d, '#95A5A6'),
                      edgecolors='#F1C40F' if is_horn else 'white',
                      linewidths=3 if is_horn else 1.5, zorder=3, alpha=0.9)
            ax.text(x, y, f'T$^{d}$', ha='center', va='center',
                    fontsize=9, fontweight='bold', color='white', zorder=4)
            ax.text(x, y - 0.28, f'#{i}', ha='center', va='center',
                    fontsize=7, color='#2C3E50', zorder=4)

        gate_str = f" [{len(m.horn_gates)} horn]" if m.horn_gates else ""
        ax.set_title(f"{cfg_name}{gate_str}", fontsize=13, pad=8)
        ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.4, 1.4)
        ax.set_aspect('equal'); ax.axis('off')

    legend_elements = [
        mpatches.Patch(color='#4A90D9', label='T² (ring torus)'),
        mpatches.Patch(color='#E67E22', label='T³ (3-torus)'),
        mpatches.Patch(color='#2ECC71', label='T⁴ (4-torus)'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#F1C40F',
               markersize=12, label='Horn gate (⊙ critical)'),
    ]
    fig.legend(handles=legend_elements, loc='lower center',
               ncol=4, fontsize=11, bbox_to_anchor=(0.5, 0.01))
    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    plt.savefig(str(OUTPUT_DIR / "fig1_network.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print(f"  ✓ fig1_network.png")

# ===================================================================
# FIGURE 2: Braid Diagrams
# ===================================================================

def fig2_braid_diagram():
    fig, axes = plt.subplots(1, 3, figsize=(18, 7))
    fig.suptitle("Braid Words from Torus Flow Evolution", fontsize=18, y=0.98)
    configs = ["trinity", "wild_braid", "hyperbolic_triple"]

    for idx, cfg_name in enumerate(configs):
        ax = axes[idx]
        m = create_multiplex(cfg_name)
        n = m.n_tori
        m.compute_braid_evolution(t_max=50.0, n_steps=1200)
        gens = m.braid_word.reduce().generators[:80]

        if not gens:
            ax.text(0.5, 0.5, "Identity braid", ha='center', va='center', fontsize=14)
            ax.set_title(f"{cfg_name}", fontsize=14); ax.axis('off'); continue

        y_start, y_end = 1.0, -1.0
        x_positions = np.linspace(-0.8, 0.8, n)
        t_vals = np.linspace(0, len(gens), 200)
        strand_colors = ['#3498DB', '#E74C3C', '#2ECC71', '#F39C12', '#9B59B6']

        for s in range(n):
            trace_x, trace_y = [], []
            for t in t_vals:
                bx = x_positions[s]
                perturb = 0.0
                for gi, g in enumerate(gens):
                    sk = abs(g)
                    dist = abs(t - (gi + 0.5))
                    if dist < 0.5:
                        if sk == s + 1:
                            perturb += (0.15 if g > 0 else -0.15) * (1 - dist * 2)
                        elif sk == s:
                            perturb += (0.05 if g > 0 else -0.05) * (1 - dist * 2)
                trace_x.append(bx + perturb)
                trace_y.append(y_start + (y_end - y_start) * t / (len(gens) or 1))
            ax.plot(trace_x, trace_y, color=strand_colors[s % len(strand_colors)],
                    lw=2.5, alpha=0.85, zorder=3)

        for gi, g in enumerate(gens):
            sk = abs(g)
            t_pos = gi + 0.5
            y_pos = y_start + (y_end - y_start) * t_pos / (len(gens) or 1)
            i1, i2 = sk - 1, sk
            if i1 < n and i2 < n:
                over_strand = i1 if g > 0 else i2
                ax.scatter(x_positions[over_strand], y_pos, s=50,
                          c='#E67E22' if g > 0 else '#8E44AD',
                          zorder=5, edgecolors='white', linewidths=1, alpha=0.8)

        ax.set_xlim(-1.1, 1.1); ax.set_ylim(y_end - 0.05, y_start + 0.05)
        ax.set_title(f"{cfg_name}\n({len(m.braid_word)} crossings)", fontsize=14)
        ax.set_ylabel("time →", fontsize=10)
        ax.set_yticks([]); ax.set_xticks([])
        for spine in ['top', 'right', 'left']:
            ax.spines[spine].set_visible(False)
        ax.tick_params(axis='both', length=0)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(str(OUTPUT_DIR / "fig2_braid.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print(f"  ✓ fig2_braid.png")


# ===================================================================
# FIGURE 3: Horn Torus Geometry (2D Cross-Section)
# ===================================================================

def fig3_horn_torus():
    fig = plt.figure(figsize=(18, 8))
    titles = ["Ring Torus (R > r)\nClassical geometry",
              "Horn Torus (R = r)\n⊙ Critical Gate",
              "Spindle Torus (R < r)\nSelf-intersecting"]
    params = [(2.0, 0.8), (2.0, 2.0), (2.0, 3.2)]
    colors = ['#3498DB', '#F1C40F', '#E74C3C']

    for idx, (R, r) in enumerate(params):
        ax = fig.add_subplot(2, 3, idx + 1)
        ax.set_aspect('equal')
        phi_cross = np.linspace(0, 2*PI, 100)
        cross_x = R + r * np.cos(phi_cross)
        cross_y = r * np.sin(phi_cross)

        if idx == 0:  # Ring
            ax.fill(cross_x, cross_y, color=colors[idx], alpha=0.3,
                   edgecolor=colors[idx], lw=2)
            inner_x = R - r * np.cos(phi_cross)
            inner_y = r * np.sin(phi_cross)
            ax.fill(inner_x + 0.15, inner_y, color='white', alpha=0.8)
            ax.annotate('R', xy=(R + r/2, -0.1), fontsize=12, ha='center',
                       arrowprops=dict(arrowstyle='<->', color='#2C3E50', lw=1.5))
            ax.annotate('r', xy=(R + r + 0.2, r/2), fontsize=12, ha='center',
                       arrowprops=dict(arrowstyle='<->', color='#E74C3C', lw=1.5))
        elif idx == 1:  # Horn - critical gate
            for i, scale in enumerate([1.0, 0.8, 0.6]):
                ax.fill(cross_x * scale, cross_y * scale,
                       color=colors[idx], alpha=0.1*(3-i), edgecolor='none')
            ax.fill(cross_x, cross_y, color=colors[idx], alpha=0.4,
                   edgecolor='#E67E22', lw=2.5)
            ax.scatter(R, 0, s=150, c='red', zorder=10,
                      edgecolors='white', linewidths=2, label='Horn point (R=r)')
            ax.plot([-R, R], [0, 0], '--', color='#8B4513', alpha=0.5, lw=1)
            ax.plot([0, 0], [-r, r], '--', color='#8B4513', alpha=0.5, lw=1)
            ax.text(R + 0.3, 0.3, '⊙', fontsize=20, color='#E67E22', fontweight='bold')
            ax.legend(fontsize=9, loc='upper right')
        else:  # Spindle
            ax.fill(cross_x, cross_y, color=colors[idx], alpha=0.3,
                   edgecolor=colors[idx], lw=2)
            ax.fill_between(cross_x, -cross_y, cross_y,
                          where=(cross_x < R - r + 0.1) & (cross_x > -R + r - 0.1),
                          color='#8E44AD', alpha=0.15)
            ax.scatter(R - r, 0, s=80, c='#8E44AD', zorder=5, alpha=0.7,
                      label='Self-intersection')

        ax.set_xlim(-max(R, r) - 1, R + r + 1)
        ax.set_ylim(-r - 0.5, r + 0.5)
        ax.axhline(y=0, color='gray', alpha=0.2, lw=0.5)
        ax.set_title(titles[idx], fontsize=14, pad=10)
        ax.set_xlabel("x (major axis)"); ax.set_ylabel("z (minor axis)")

    for idx, (R, r) in enumerate(params):
        ax = fig.add_subplot(2, 3, idx + 4)
        ax.set_aspect('equal')
        theta = np.linspace(0, 2*PI, 200)
        outer_r, inner_r = R + r, abs(R - r)
        ax.plot(outer_r * np.cos(theta), outer_r * np.sin(theta),
               color=colors[idx], lw=1.5, alpha=0.4)
        if idx != 2:
            ax.plot(inner_r * np.cos(theta), inner_r * np.sin(theta),
                   color=colors[idx], lw=1.5, alpha=0.4)

        for t0 in np.linspace(0, 2*PI, 8, endpoint=False):
            t = t0 + np.linspace(0, 6*PI, 200)
            if idx == 1:
                x = (R + r * np.cos(t * 0.5 + t0)) * np.cos(t * 0.7)
                y = (R + r * np.cos(t * 0.5 + t0)) * np.sin(t * 0.7)
            else:
                x = (R + r * np.cos(t * 0.3 + t0)) * np.cos(t * PHI * 0.1)
                y = (R + r * np.cos(t * 0.3 + t0)) * np.sin(t * PHI * 0.1)
            alpha = 0.6 if idx != 1 else 0.8
            lw = 1.0 if idx != 1 else 1.8
            ax.plot(x, y, color=colors[idx], alpha=alpha, lw=lw)

        if idx == 1:
            for angle in [0, PI/2, PI, 3*PI/2]:
                ax.scatter(R * np.cos(angle), R * np.sin(angle),
                          s=100, c='red', zorder=10,
                          edgecolors='white', linewidths=1.5)

        ax.set_xlim(-R - r - 0.5, R + r + 0.5)
        ax.set_ylim(-R - r - 0.5, R + r + 0.5)
        ax.set_xlabel("x"); ax.set_ylabel("y")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(str(OUTPUT_DIR / "fig3_horn_torus.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print(f"  ✓ fig3_horn_torus.png")

# ===================================================================
# FIGURE 4: Phase Evolution
# ===================================================================

def fig4_phase_evolution():
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle("Torus Flow Phase Evolution & Braid Crossing Detection", fontsize=18, y=0.98)
    configs = [("trinity", axes[0][0]), ("hyperbolic_triple", axes[0][1]),
               ("wild_braid", axes[1][0]), ("pentabraid", axes[1][1])]

    for cfg_name, ax in configs:
        m = create_multiplex(cfg_name)
        n = m.n_tori
        t_max, n_steps = 20.0, 500
        t_vals = np.linspace(0, t_max, n_steps)
        m.braid_word = BraidWord(n_strands=n)
        crossings = {i: [] for i in range(n)}
        old_states = None
        all_phases = []

        for k, t in enumerate(t_vals):
            m._prev_states = old_states
            new_states = [flow.evolve(t) for flow in m.flows]
            if old_states is not None:
                for c in m.couplings:
                    i, j = c.i, c.j
                    ao = old_states[i][0] if old_states[i] else 0.0
                    bo = old_states[j][0] if old_states[j] else 0.0
                    an = new_states[i][0] if new_states[i] else 0.0
                    bn = new_states[j][0] if new_states[j] else 0.0
                    ro = (ao - bo) % TAU; rn = (an - bn) % TAU
                    if (ro > PI and rn < PI) or (ro < PI and rn > PI):
                        crossings[i].append(t); crossings[j].append(t)
            old_states = new_states
            all_phases.append([s[0] for s in new_states])

        all_phases = np.array(all_phases)
        strand_colors = ['#3498DB', '#E74C3C', '#2ECC71', '#F39C12', '#9B59B6']
        for s in range(n):
            ax.plot(t_vals, all_phases[:, s],
                   color=strand_colors[s % len(strand_colors)],
                   lw=1.5, alpha=0.8, label=f'Torus {s}')

        highlighted = set()
        for s in range(n):
            for ct in crossings[s]:
                if ct not in highlighted:
                    ax.axvline(x=ct, color='#E74C3C', alpha=0.12, lw=0.5)
                    highlighted.add(ct)

        for hi in m.horn_gates:
            ax.axhspan(0, TAU, xmin=0, xmax=1, alpha=0.05, facecolor='#F1C40F', zorder=-1)
            ax.text(0.02, TAU * 0.02, f'⚡ Horn gate T{hi}', fontsize=8, color='#B8860B', alpha=0.7)

        ax.set_xlim(0, t_max); ax.set_ylim(0, TAU)
        ax.set_xlabel("Time (t)", fontsize=10); ax.set_ylabel("Phase θ (rad)", fontsize=10)
        ax.set_title(f"{cfg_name} ({n} tori, {len(m.horn_gates)} horn gates)", fontsize=13)
        ax.legend(fontsize=8, loc='upper right'); ax.grid(True, alpha=0.2)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(str(OUTPUT_DIR / "fig4_phase_evolution.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print(f"  ✓ fig4_phase_evolution.png")


# ===================================================================
# FIGURE 5: Invariant Comparison
# ===================================================================

def fig5_invariants():
    config_names = list(CONFIGURATIONS.keys())
    data = {}
    for cfg_name in config_names:
        m = create_multiplex(cfg_name)
        data[cfg_name] = MultiplexAnalyzer(m).analyze(t_max=40.0, n_steps=1000)

    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle("Braid Invariant Comparison Across Multiplex Configurations", fontsize=18, y=0.98)

    # 1. Braid length
    ax = axes[0][0]
    lengths = [data[c].braid_length for c in config_names]
    colors = ['#4A90D9' if l < 50 else '#E74C3C' for l in lengths]
    bars = ax.bar(config_names, lengths, color=colors, alpha=0.8, edgecolor='white')
    ax.set_title("Braid Word Length", fontsize=13); ax.set_ylabel("Crossings")
    ax.tick_params(axis='x', rotation=30)

    # 2. Exponent sum
    ax = axes[0][1]
    exps = [data[c].braid_exponent_sum for c in config_names]
    colors = ['#2ECC71' if e > 0 else '#E74C3C' if e < 0 else '#95A5A6' for e in exps]
    bars = ax.bar(config_names, exps, color=colors, alpha=0.8, edgecolor='white')
    ax.set_title("Exponent Sum (handedness)", fontsize=13); ax.set_ylabel("Σ sign(g)")
    ax.axhline(y=0, color='black', lw=0.5); ax.tick_params(axis='x', rotation=30)

    # 3. Pure braid?
    ax = axes[0][2]
    pure = [1 if data[c].is_pure_braid else 0 for c in config_names]
    colors = ['#2ECC71' if p else '#E74C3C' for p in pure]
    bars = ax.bar(config_names, pure, color=colors, alpha=0.8, edgecolor='white')
    ax.set_title("Pure Braid?", fontsize=13); ax.set_ylabel("Yes (1) / No (0)")
    ax.set_ylim(-0.2, 1.4); ax.tick_params(axis='x', rotation=30)
    for bar, p in zip(bars, pure):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.08,
                "✓" if p else "✗", ha='center', fontsize=12, fontweight='bold')

    # 4. Burau trace
    ax = axes[1][0]
    traces = [abs(data[c].burau_trace) for c in config_names]
    colors = plt.cm.coolwarm(np.linspace(0.2, 0.8, len(config_names)))
    bars = ax.bar(config_names, traces, color=colors, alpha=0.8, edgecolor='white')
    ax.set_title("|Burau Trace| (q=-1)", fontsize=13); ax.set_ylabel("|Tr(ρ)|")
    ax.tick_params(axis='x', rotation=30)

    # 5. Alexander invariant
    ax = axes[1][1]
    alex = [abs(data[c].alexander_invariant) for c in config_names]
    colors = plt.cm.viridis(np.linspace(0.2, 0.9, len(config_names)))
    bars = ax.bar(config_names, alex, color=colors, alpha=0.8, edgecolor='white')
    ax.set_title("|Alexander Invariant| (q=-1)", fontsize=13); ax.set_ylabel("|Δ(t)|")
    ax.tick_params(axis='x', rotation=30)

    # 6. Connectivity & Horn gates
    ax = axes[1][2]
    conns = [data[c].connectivity for c in config_names]
    horn_counts = [data[c].n_horn_gates for c in config_names]
    x = np.arange(len(config_names)); w = 0.35
    bars1 = ax.bar(x - w/2, conns, w, color='#3498DB', alpha=0.8, edgecolor='white', label='Connectivity')
    ax2 = ax.twinx()
    bars2 = ax2.bar(x + w/2, horn_counts, w, color='#F1C40F', alpha=0.8, edgecolor='white', label='Horn gates')
    ax.set_title("Connectivity & Critical Gates", fontsize=13)
    ax.set_ylabel("Braiding connectivity"); ax2.set_ylabel("Horn gates")
    ax.set_xticks(x); ax.set_xticklabels(config_names, rotation=30, fontsize=9)
    ax.legend(loc='upper left', fontsize=9); ax2.legend(loc='upper right', fontsize=9)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(str(OUTPUT_DIR / "fig5_invariants.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print(f"  ✓ fig5_invariants.png")

# ===================================================================
# FIGURE 6: Burau Eigenvalue Spectra
# ===================================================================

def fig6_burau_spectra():
    config_names = list(CONFIGURATIONS.keys())
    n = len(config_names)
    cols, rows = 3, (n + 2) // 3

    fig, axes = plt.subplots(rows, cols, figsize=(16, 3 * rows))
    fig.suptitle("Burau Representation: Eigenvalue Spectrum (q = e^{2πi/12})",
                fontsize=18, y=0.98)

    for idx in range(n, rows * cols):
        axes.flat[idx].axis('off')

    for idx, cfg_name in enumerate(config_names):
        ax = axes.flat[idx]
        m = create_multiplex(cfg_name)
        m.compute_braid_evolution(t_max=30.0, n_steps=800)
        braid = m.braid_word.reduce()

        q = complex(math.cos(2*PI/12), math.sin(2*PI/12))
        burau = braid.to_burau_matrix(q)

        try:
            burau_np = np.array(burau, dtype=complex)
            eigenvalues = np.linalg.eigvals(burau_np)

            theta = np.linspace(0, 2*PI, 200)
            ax.plot(np.cos(theta), np.sin(theta), '--', color='#CCCCCC', lw=1, alpha=0.5)
            ax.axhline(y=0, color='#CCCCCC', lw=0.5, alpha=0.3)
            ax.axvline(x=0, color='#CCCCCC', lw=0.5, alpha=0.3)
            colors = plt.cm.hsv(np.linspace(0, 1, len(eigenvalues)))

            for i, ev in enumerate(eigenvalues):
                ax.scatter(ev.real, ev.imag, s=120, c=[colors[i]],
                         edgecolors='black', linewidths=1, zorder=5)
            ax.scatter(0, 0, s=30, c='black', alpha=0.3, zorder=2)
            ax.set_xlim(-2, 2); ax.set_ylim(-2, 2); ax.set_aspect('equal')

            mags = [abs(ev) for ev in eigenvalues]
            ax.text(0.95, 0.05, f"max|λ|={max(mags):.3f}\nmin|λ|={min(mags):.3f}",
                   transform=ax.transAxes, fontsize=8, ha='right', va='bottom',
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
        except Exception as e:
            ax.text(0.5, 0.5, f"Error: {e}", ha='center', va='center', fontsize=10, color='red')

        ax.set_title(f"{cfg_name} (B_{braid.n_strands})", fontsize=12)
        if idx % cols == 0: ax.set_ylabel("Imaginary")
        if idx >= (rows - 1) * cols: ax.set_xlabel("Real")

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    plt.savefig(str(OUTPUT_DIR / "fig6_burau_spectra.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print(f"  ✓ fig6_burau_spectra.png")


# ===================================================================
# FIGURE 7: Summary Table
# ===================================================================

def fig7_summary_table():
    config_names = list(CONFIGURATIONS.keys())
    rows_data = []
    for cfg_name in config_names:
        m = create_multiplex(cfg_name)
        report = MultiplexAnalyzer(m).analyze(t_max=40.0, n_steps=1000)
        rows_data.append([
            cfg_name,
            ",".join(str(d) for d in report.dimensions),
            str(report.n_horn_gates),
            f"{report.connectivity:.2f}",
            str(report.braid_length),
            str(report.braid_exponent_sum),
            "✓" if report.is_pure_braid else "✗",
            f"{abs(report.alexander_invariant):.3f}",
            f"{abs(report.burau_trace):.3f}"
        ])

    fig, ax = plt.subplots(figsize=(18, 5))
    ax.axis('off')
    col_labels = ["Config", "Dims T^d", "Horns", "Conn",
                  "Length", "ExpSum", "Pure?", "|Alex|", "|Burau|"]
    table = ax.table(cellText=rows_data, colLabels=col_labels,
                     cellLoc='center', loc='center',
                     colWidths=[0.14, 0.10, 0.07, 0.07, 0.10, 0.08, 0.07, 0.10, 0.10])
    table.auto_set_font_size(False); table.set_fontsize(11)

    for j in range(len(col_labels)):
        table[0, j].set_facecolor('#2C3E50')
        table[0, j].set_text_props(color='white', fontweight='bold')
    for i in range(len(config_names)):
        for j in range(len(col_labels)):
            cell = table[i + 1, j]
            cell.set_facecolor('#EBF5FB' if i % 2 == 0 else 'white')
            if j == 2 and rows_data[i][2] != "0":
                cell.set_facecolor('#FEF9E7')
            if j == 6:
                if rows_data[i][6] == "✓":
                    cell.set_text_props(fontweight='bold', color='#27AE60')
                else:
                    cell.set_text_props(color='#E74C3C')

    table.scale(1, 1.6)
    fig.suptitle("Multiplex Manifold Configuration Summary", fontsize=18, y=0.82)
    plt.tight_layout()
    plt.savefig(str(OUTPUT_DIR / "fig7_summary.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print(f"  ✓ fig7_summary.png")


# ===================================================================
# MAIN
# ===================================================================

def main():
    print("=" * 65)
    print("  M3iosis — Multiplex Braiding Torus Manifold Visualization Suite")
    print("  Generating 7 figures to: m3iosis/visuals/")
    print("=" * 65)
    print()

    print("[Fig 1/7] Multiplex Network Graphs...")
    fig1_network()
    print("[Fig 2/7] Braid Diagrams...")
    fig2_braid_diagram()
    print("[Fig 3/7] Horn Torus Geometry...")
    fig3_horn_torus()
    print("[Fig 4/7] Phase Evolution...")
    fig4_phase_evolution()
    print("[Fig 5/7] Invariant Comparison...")
    fig5_invariants()
    print("[Fig 6/7] Burau Eigenvalue Spectra...")
    fig6_burau_spectra()
    print("[Fig 7/7] Configuration Summary Table...")
    fig7_summary_table()

    print()
    print("=" * 65)
    print(f"  All 7 figures saved to: {OUTPUT_DIR}/")
    print("=" * 65)
    for f in sorted(OUTPUT_DIR.glob("*.png")):
        size_kb = f.stat().st_size / 1024
        print(f"    {f.name:35s} {size_kb:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
