#!/usr/bin/env python3
"""
visualize_braids_3d.py - 3D Visualization Suite for the Multiplex Manifold
=======================================================================

Generates 6 publication-quality 3D figures of braiding torus flows:

  1. 3D Multiplex Brain — Tori as parametric surfaces with flow trajectories
  2. 3D Braid Strands — Strand evolution through multiplex coupling
  3. 3D Torus Geometry — Ring/Horn/Spindle with flow lines on surface
  4. 3D Phase Torus — T^3 phase space with trajectory and crossings
  5. 3D Burau Spectral Manifold — Eigenvalue surfaces across the unit circle
  6. 3D Multiplex Landscape — All 6 configurations in a panel

Structural type: <D_odot T_odot R_lr P_pm F_ell K_slow G_aleph Gm_and Phi_c H_2 S_nm W_NA>

Author: Lando(odot)perator
"""

import os, sys, math, random
import numpy as np
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import matplotlib as _mpl_lib_check
# Ensure pip matplotlib is used (not system)
import sys
_pip_mpl = '/home/mrnob0dy666/.local/lib/python3.10/site-packages'
if _pip_mpl not in sys.path:
    sys.path.insert(0, _pip_mpl)
# Force reimport of mpl_toolkits
for mod in list(sys.modules.keys()):
    if 'mpl_toolkits' in mod:
        del sys.modules[mod]

import matplotlib
matplotlib.use('Agg')

# Fix mpl_toolkits conflict: remove system dist-packages (has old mpl_toolkits)
import sys
sys.path = [p for p in sys.path if '/usr/lib/python3/dist-packages' not in p]
for mod in list(sys.modules.keys()):
    if 'mpl_toolkits' in mod:
        del sys.modules[mod]

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import matplotlib.colors as mcolors
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Line3DCollection, Path3DCollection
from mpl_toolkits.mplot3d import proj3d

from m3iosis.braid_torus import (
    Torus, FlowTorus, BraidWord, MultiplexManifold,
    MultiplexAnalyzer, CONFIGURATIONS, create_multiplex,
    PI, TAU, PHI, SQRT2, SQRT3, SQRT5, SQRT7, E
)

OUTPUT_DIR = Path(os.path.dirname(os.path.abspath(__file__))) / "visuals"
OUTPUT_DIR.mkdir(exist_ok=True)
DPI = 200

# -- 3D Arrow patch for annotations ----------------------------------------
class Arrow3D(FancyArrowPatch):
    def __init__(self, xs, ys, zs, *args, **kwargs):
        super().__init__((0,0), (0,0), *args, **kwargs)
        self._verts3d = xs, ys, zs
    def do_3d_projection(self):
        xs, ys, zs = self._verts3d
        return list(zip(xs, ys, zs)) if hasattr(self, 'axes') else 0

# ===========================================================================
# HELPER: parametric torus surface
# ===========================================================================
def torus_surface(R, r, n_major=40, n_minor=20):
    """Generate coordinates for a torus T^2 surface (ring torus)."""
    theta = np.linspace(0, 2*np.pi, n_major)
    phi = np.linspace(0, 2*np.pi, n_minor)
    theta, phi = np.meshgrid(theta, phi)
    x = (R + r * np.cos(phi)) * np.cos(theta)
    y = (R + r * np.cos(phi)) * np.sin(theta)
    z = r * np.sin(phi)
    return x, y, z

def horn_torus_surface(R, n_major=40, n_minor=20):
    """Horn torus: R == r, pinched at the origin."""
    return torus_surface(R, R, n_major, n_minor)

def spindle_torus_surface(R, r, n_major=40, n_minor=20):
    """Spindle torus: R < r, self-intersecting."""
    theta = np.linspace(0, 2*np.pi, n_major)
    phi = np.linspace(0, 2*np.pi, n_minor)
    theta, phi = np.meshgrid(theta, phi)
    x = (R + r * np.cos(phi)) * np.cos(theta)
    y = (R + r * np.cos(phi)) * np.sin(theta)
    z = r * np.sin(phi)
    return x, y, z

def flow_on_torus_surface(flow, t_max, n_steps=200):
    """Compute 3D trajectory of a flow on a T^2 torus."""
    traj = flow.trajectory(t_max, n_steps)
    torus = flow.torus
    R = torus.radii[0] if len(torus.radii) > 0 else 2.0
    r = torus.radii[1] if len(torus.radii) > 1 else 1.0
    xs, ys, zs = [], [], []
    for angles in traj:
        theta = angles[0] if len(angles) > 0 else 0.0
        phi = angles[1] if len(angles) > 1 else 0.0
        xs.append((R + r * math.cos(phi)) * math.cos(theta))
        ys.append((R + r * math.cos(phi)) * math.sin(theta))
        zs.append(r * math.sin(phi))
    return np.array(xs), np.array(ys), np.array(zs)

# ===========================================================================
# FIGURE 1: 3D Multiplex Brain — Tori as colored bubbles with flow traces
# ===========================================================================
def fig1_multiplex_brain():
    """3D spatial layout of the wild_braid multiplex.
    
    Each torus is a semi-transparent sphere with its flow trajectory.
    Couplings are curved tubes. Horn gates glow gold.
    """
    m = create_multiplex("wild_braid")
    analyzer = MultiplexAnalyzer(m)
    n = m.n_tori
    
    # Compute 3D positions on a helix/spring layout
    positions = []
    for i in range(n):
        angle = i * 2 * PI / n + PI/4
        r = 3.0 + 0.5 * (i % 3)
        z = 2.0 * i - (n-1)
        positions.append((r * math.cos(angle), r * math.sin(angle), z))
    
    # Evolve flows
    t_max = 15.0
    n_steps = 400
    trajectories = []
    for flow in m.flows:
        traj = flow.trajectory(t_max, n_steps)
        trajectories.append(traj)
    
    fig = plt.figure(figsize=(16, 12))
    ax = fig.add_subplot(111, projection='3d')
    ax.set_title("3D Multiplex Brain: Wild Braid (5 Tori, 1 Horn Gate)", 
                 fontsize=16, pad=20)
    
    # Colors per torus
    colors = ['#4A90D9', '#E67E22', '#2ECC71', '#9B59B6', '#E74C3C']
    horn_idx = m.horn_gates
    
    # Draw tori as spheres at positions
    for i, (x, y, z) in enumerate(positions):
        torus = m.tori[i]
        size = 1.0 + 0.3 * (torus.dim - 2)
        
        # Create sphere with flow trajectories on surface
        u = np.linspace(0, 2*np.pi, 30)
        v = np.linspace(0, 2*np.pi, 30)
        U, V = np.meshgrid(u, v)
        X = x + size * np.sin(U) * np.cos(V)
        Y = y + size * np.sin(U) * np.sin(V)
        Z = z + size * np.cos(U)
        
        color = colors[i % len(colors)]
        alpha = 0.15 if i in horn_idx else 0.08
        ax.plot_surface(X, Y, Z, color=color, alpha=alpha, 
                        linewidth=0, antialiased=True)
        
        # Wireframe for definition
        ax.plot_wireframe(X, Y, Z, color=color, alpha=0.3, 
                          linewidth=0.3, rstride=6, cstride=6)
        
        # Horn gate glow
        if i in horn_idx:
            ax.plot_surface(X, Y, Z, color='#FFD700', alpha=0.3,
                            linewidth=0, antialiased=True)
    
    # Draw flow trajectories projected into 3D space
    for i, traj in enumerate(trajectories):
        x0, y0, z0 = positions[i]
        # Map torus angles to 3D position on the "bubble" surface
        t_vals = np.linspace(0, t_max, n_steps)
        xs, ys, zs = [], [], []
        for k in range(0, n_steps, 2):
            angles = traj[k]
            theta = angles[0] if len(angles) > 0 else 0.0
            phi = angles[1] if len(angles) > 1 else 0.0
            R = 0.8 + 0.3 * (m.tori[i].dim - 2)
            tx = x0 + R * math.sin(theta) * math.cos(phi)
            ty = y0 + R * math.sin(theta) * math.sin(phi)
            tz = z0 + R * math.cos(theta)
            xs.append(tx); ys.append(ty); zs.append(tz)
        
        color = colors[i % len(colors)]
        ax.plot(xs, ys, zs, color=color, linewidth=0.8, alpha=0.7)
        # Mark start
        ax.scatter([xs[0]], [ys[0]], [zs[0]], color=color, s=60, 
                   marker='o', edgecolors='white', linewidth=1.5, zorder=10)
    
    # Draw couplings as curved tubes between positions
    for c in m.couplings:
        i, j = c.i, c.j
        p1 = np.array(positions[i])
        p2 = np.array(positions[j])
        mid = (p1 + p2) / 2 + np.array([0, 0, 0.5 * (1 if i < j else -1)])
        
        t_vals = np.linspace(0, 1, 50)
        curve = np.array([(1-t)**2 * p1 + 2*(1-t)*t * mid + t**2 * p2 
                          for t in t_vals])
        
        # Color by strength
        strength = c.strength / (3.0 * PHI)
        alpha = min(0.9, 0.3 + strength * 0.5)
        
        # Check if either endpoint is a horn gate
        if i in horn_idx or j in horn_idx:
            color = '#FFD700'
            lw = 2.5
        else:
            color = '#888888'
            lw = 1.0 + strength
        
        ax.plot(curve[:,0], curve[:,1], curve[:,2], 
                color=color, alpha=alpha, linewidth=lw)
        
        # Braid generator label at midpoint
        if i in horn_idx or j in horn_idx:
            mp = curve[len(curve)//2]
            ax.text(mp[0], mp[1], mp[2]-0.4, f"$\\sigma_{{{c.braid_generator}}}$",
                    fontsize=9, color='#FFD700', ha='center', fontweight='bold')
    
    # Labels
    for i, (x, y, z) in enumerate(positions):
        torus = m.tori[i]
        label = f"T{chr(0xb2) if torus.dim==2 else chr(0xb3) if torus.dim==3 else chr(0x2074)}"
        if i in horn_idx:
            label += " ⊙"
        ax.text(x, y, z + 1.5, label, fontsize=12, 
                color=colors[i], ha='center', fontweight='bold')
    
    # Legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color='#4A90D9', lw=2, label='T² Torus'),
        Line2D([0], [0], color='#E67E22', lw=2, label='T³ Torus'),
        Line2D([0], [0], color='#FFD700', lw=2, label='Horn Gate (⊙)'),
        Line2D([0], [0], color='#888888', lw=2, label='Braiding Coupling'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='white',
               markersize=8, label='Flow Start'),
    ]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=10, 
              framealpha=0.9)
    
    ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    ax.view_init(elev=25, azim=-60)
    ax.set_box_aspect([1, 1, 0.8])
    
    path = OUTPUT_DIR / "fig1_3d_multiplex_brain.png"
    plt.savefig(str(path), dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ fig1_3d_multiplex_brain.png ({path.stat().st_size//1024} KB, 200 dpi)")

# ===========================================================================
# FIGURE 2: 3D Braid Strands — Strand evolution through time
# ===========================================================================
def fig2_braid_strands():
    """3D braid diagram: strands evolving in (x, time, z) space.
    
    Each strand is a flow torus projected into braid space.
    Crossings are marked with colored dots (right/left handed).
    Horn gate strands glow gold.
    """
    configs = [
        ("trinity", False),
        ("hyperbolic_triple", True),
        ("wild_braid", True),
    ]
    
    fig, axes = plt.subplots(1, 3, figsize=(20, 7), subplot_kw={'projection': '3d'})
    fig.suptitle("3D Braid Strands: Flow Evolution Through the Multiplex", 
                 fontsize=18, y=0.98)
    
    for idx, (cfg_name, has_horn) in enumerate(configs):
        ax = axes[idx]
        m = create_multiplex(cfg_name)
        n = m.n_tori
        t_max = 8.0
        n_steps = 300
        time_pts = np.linspace(0, t_max, n_steps)
        
        # Colors
        colors = ['#4A90D9', '#E67E22', '#2ECC71', '#9B59B6', '#E74C3C',
                  '#1ABC9C', '#F39C12']
        
        # Use a simple model: each strand is a phase-evolving on torus
        # Strand "position" x_i(t) = sin(theta_i(t)) for the crossing visualization
        strands = []
        for flow in m.flows:
            traj = flow.trajectory(t_max, n_steps)
            # Project torus angles to strand position
            strand = []
            for k in range(n_steps):
                angles = traj[k]
                theta = angles[0] if len(angles) > 0 else 0.0
                # Use combination of angles for rich braiding
                x = 0.5 * math.sin(theta) + 0.3 * math.sin(2*theta + PI/3)
                strand.append(x)
            strands.append(strand)
        
        # Detect crossings between adjacent strands
        crossings = {i: [] for i in range(n)}
        for k in range(1, n_steps):
            for i in range(n-1):
                s1_prev, s2_prev = strands[i][k-1], strands[i+1][k-1]
                s1_curr, s2_curr = strands[i][k], strands[i+1][k]
                if (s1_prev - s2_prev) * (s1_curr - s2_curr) < 0:
                    # Crossing detected
                    t_cross = time_pts[k]
                    # Right-handed if strand i moves right relative to i+1
                    is_right = (s1_curr - s1_prev) > (s2_curr - s2_prev)
                    crossings[i].append((t_cross, is_right))
        
        # Plot strands
        for i in range(n):
            color = colors[i % len(colors)]
            z_vals = [i * 0.6] * n_steps  # strand height
            strand_pos = [s * 3.0 for s in strands[i]]
            
            # Check if this is a horn gate strand
            is_horn = i in m.horn_gates
            lw = 3.0 if is_horn else 2.0
            
            ax.plot(strand_pos, time_pts, z_vals, 
                    color=color, linewidth=lw, alpha=0.9, 
                    label=f'F{i}' + (' ⊙' if is_horn else ''))
            
            # Mark crossing points
            for t_cross, is_right in crossings.get(i, []):
                idx_t = min(int(t_cross / t_max * n_steps), n_steps-1)
                x_cross = strands[i][idx_t] * 3.0
                z_cross = i * 0.6
                marker_color = '#FF6B35' if is_right else '#9B59B6'
                ax.scatter([x_cross], [t_cross], [z_cross], 
                          color=marker_color, s=50, alpha=0.8,
                          marker='o' if is_right else 's',
                          edgecolors='white', linewidth=0.5)
        
        # Horn gate indicators
        if has_horn:
            for hidx in m.horn_gates:
                ax.axhline(y=0, xmin=-2, xmax=2, linestyle='--', 
                          color='#FFD700', alpha=0.5, linewidth=1)
        
        ax.set_title(f"{cfg_name.replace('_',' ').title()}" + 
                     (f"\n({len(m.horn_gates)} horn gate{'s' if len(m.horn_gates)!=1 else ''})" 
                      if len(m.horn_gates) > 0 else ""),
                     fontsize=13)
        ax.set_xlabel("Strand Position")
        ax.set_ylabel("Time")
        ax.set_zlabel("Strand Index")
        ax.set_zticks([i*0.6 for i in range(n)])
        ax.set_zticklabels([f"F{i}" for i in range(n)])
        ax.view_init(elev=20, azim=-45)
        
        # Legend key on first plot
        if idx == 0:
            from matplotlib.lines import Line2D
            leg_elements = [
                Line2D([0],[0], color='gray', lw=2, label='Flow strand'),
                Line2D([0],[0], marker='o', color='w', markerfacecolor='#FF6B35',
                       markersize=8, label='Right crossing (σ⁺)'),
                Line2D([0],[0], marker='s', color='w', markerfacecolor='#9B59B6',
                       markersize=8, label='Left crossing (σ⁻)'),
                Line2D([0],[0], linestyle='--', color='#FFD700', lw=1.5, 
                       label='Horn gate influence'),
            ]
            ax.legend(handles=leg_elements, loc='upper right', fontsize=8, 
                     framealpha=0.8)
    
    plt.tight_layout()
    path = OUTPUT_DIR / "fig2_3d_braid_strands.png"
    plt.savefig(str(path), dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ fig2_3d_braid_strands.png ({path.stat().st_size//1024} KB, 200 dpi)")

# ===========================================================================
# FIGURE 3: 3D Torus Geometry — Ring → Horn → Spindle with flows
# ===========================================================================
def fig3_torus_geometry():
    """3D torus geometry: Ring (R>r), Horn (R=r), Spindle (R<r).
    
    Each torus shows its 3D surface with a flow trajectory winding over it.
    The horn torus (center) shows the critical gate with golden glow.
    Cross-section insets show R/r ratio.
    """
    fig = plt.figure(figsize=(18, 7))
    
    configs = [
        ("Ring Torus", 3.0, 1.2, '#4A90D9', f"R/r={3.0/1.2:.2f}"),
        ("Horn Torus (⊙ Gate)", 2.0, 2.0, '#FFD700', "R/r=1.0 (CRITICAL)"),
        ("Spindle Torus", 1.5, 2.5, '#E74C3C', f"R/r={1.5/2.5:.2f}"),
    ]
    
    for idx, (title, R, r, color, ratio_str) in enumerate(configs):
        ax = fig.add_subplot(1, 3, idx+1, projection='3d')
        
        # Generate surface
        n_major, n_minor = 50, 30
        theta = np.linspace(0, 2*np.pi, n_major)
        phi = np.linspace(0, 2*np.pi, n_minor)
        T, P = np.meshgrid(theta, phi)
        
        X = (R + r * np.cos(P)) * np.cos(T)
        Y = (R + r * np.cos(P)) * np.sin(T)
        Z = r * np.sin(P)
        
        # Plot with alpha gradient
        alpha = 0.35 if idx == 1 else 0.2  # horn more opaque
        ax.plot_surface(X, Y, Z, color=color, alpha=alpha, 
                        linewidth=0, antialiased=True)
        ax.plot_wireframe(X, Y, Z, color=color, alpha=0.15,
                         linewidth=0.3, rstride=8, cstride=8)
        
        # Horn gate special effects
        if idx == 1:
            # Glowing effect with second surface
            ax.plot_surface(X, Y, Z, color='#FFD700', alpha=0.1,
                           linewidth=0, antialiased=True)
            # Mark the critical point (origin contact)
            ax.scatter([0], [0], [0], color='#FF4500', s=200, 
                      marker='*', edgecolors='white', linewidth=2, zorder=20,
                      label='⊙ Critical Point')
        
        # Flow trajectory on the torus surface
        flow = FlowTorus(Torus(2, [R, r]), 
                        frequencies=[1.0, PHI],
                        phase=[0.0, 0.3])
        flow_traj = flow.trajectory(12.0, 300)
        xs, ys, zs = [], [], []
        for ang in flow_traj:
            th = ang[0]; ph = ang[1]
            xs.append((R + r * math.cos(ph)) * math.cos(th))
            ys.append((R + r * math.cos(ph)) * math.sin(th))
            zs.append(r * math.sin(ph))
        
        # Color flow by time (gradient)
        pts = np.array([xs, ys, zs]).T
        t_vals = np.linspace(0, 1, len(xs))
        for i in range(0, len(xs)-1, 3):
            ax.plot(xs[i:i+3], ys[i:i+3], zs[i:i+3], 
                   color=plt.cm.plasma(t_vals[i]), linewidth=1.5, alpha=0.8)
        
        # Cross-section inset (on the lower left of each subplot)
        inset_theta = np.linspace(0, 2*np.pi, 100)
        # Circle cross-section of the torus tube
        circle_x = r * np.cos(inset_theta)
        circle_z = r * np.sin(inset_theta)
        # The center of the circle is at distance R from origin
        ax.plot(R + circle_x, [-2.5]*len(circle_x), circle_z, 
               color=color, alpha=0.5, linewidth=1)
        # Inner/outer radii markers
        inner_r = R - r
        outer_r = R + r
        ax.plot([inner_r], [-2.5], [0], 'go', markersize=4, alpha=0.7)
        ax.plot([outer_r], [-2.5], [0], 'ro', markersize=4, alpha=0.7)
        if idx == 1:
            ax.plot([R], [-2.5], [r], 'y*', markersize=10, alpha=0.9)
        
        ax.set_title(f"{title}\n{ratio_str}", fontsize=13, fontweight='bold',
                    color='#333333')
        ax.set_xlim(-4, 4); ax.set_ylim(-3, 3); ax.set_zlim(-3, 3)
        ax.view_init(elev=25, azim=30 + idx*30)
        ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])
        ax.set_box_aspect([1, 0.8, 0.8])
        
        if idx == 1:
            ax.legend(loc='upper right', fontsize=9, framealpha=0.8)
    
    fig.suptitle("3D Torus Geometry: Ring → Horn (⊙ Critical Gate) → Spindle\n"
                 "Flow trajectories (color-coded by time) wind over each surface",
                 fontsize=15, y=1.02)
    plt.tight_layout()
    path = OUTPUT_DIR / "fig3_3d_torus_geometry.png"
    plt.savefig(str(path), dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ fig3_3d_torus_geometry.png ({path.stat().st_size//1024} KB, 200 dpi)")

# ===========================================================================
# FIGURE 4: 3D Phase Torus — T^3 phase space with trajectory and crossings
# ===========================================================================
def fig4_phase_torus():
    """3D phase space of a T^3 torus flow.
    
    Shows the toroidal phase space (theta1, theta2, theta3) with a
    flow trajectory winding through it. Crossing events with other
    flows in the multiplex are overlaid as colored points.
    This visualizes the 'lonely runner on a torus' braiding mechanism.
    """
    m = create_multiplex("wild_braid")
    
    fig = plt.figure(figsize=(18, 12))
    
    # Subplot 1: T^3 phase space of flow 1 (3-dimensional torus)
    ax1 = fig.add_subplot(2, 2, 1, projection='3d')
    
    # Get flow on T^3 (index 1 in wild_braid)
    flow_t3 = m.flows[1]  # This is a T^3 flow
    t_max = 20.0
    n_steps = 600
    traj = flow_t3.trajectory(t_max, n_steps)
    
    traj_arr = np.array(traj)
    
    # Plot trajectory in T^3 phase space (wrapped to [0, 2pi])
    ax1.plot(traj_arr[:,0], traj_arr[:,1], traj_arr[:,2], 
             color='#E67E22', linewidth=1.0, alpha=0.8, label='Flow T³')
    
    # Mark start and end
    ax1.scatter([traj_arr[0,0]], [traj_arr[0,1]], [traj_arr[0,2]], 
               color='#E67E22', s=80, marker='o', edgecolors='white', 
               linewidth=2, zorder=10, label='Start')
    ax1.scatter([traj_arr[-1,0]], [traj_arr[-1,1]], [traj_arr[-1,2]], 
               color='#E74C3C', s=80, marker='s', edgecolors='white', 
               linewidth=2, zorder=10, label='End')
    
    # Draw the toroidal phase cube boundaries
    for i in range(3):
        for val in [0, TAU]:
            if i == 0:
                xx = np.full((20, 20), val)
                yy, zz = np.meshgrid(np.linspace(0, TAU, 20), np.linspace(0, TAU, 20))
            elif i == 1:
                yy = np.full((20, 20), val)
                xx, zz = np.meshgrid(np.linspace(0, TAU, 20), np.linspace(0, TAU, 20))
            else:
                zz = np.full((20, 20), val)
                xx, yy = np.meshgrid(np.linspace(0, TAU, 20), np.linspace(0, TAU, 20))
            ax1.plot_wireframe(xx, yy, zz, color='#CCCCCC', alpha=0.15, 
                              linewidth=0.3)
    
    # Mark crossing events where this flow's theta1 crosses another's
    ax1.set_title("T³ Phase Space: θ₁, θ₂, θ₃ (Flow 1, Wild Braid)", fontsize=13)
    ax1.set_xlabel("θ₁"); ax1.set_ylabel("θ₂"); ax1.set_zlabel("θ₃")
    ax1.view_init(elev=25, azim=-45)
    ax1.legend(loc='upper left', fontsize=9)
    
    # Subplot 2: Phase evolution over time for all flows (colored ribbons)
    ax2 = fig.add_subplot(2, 2, 2, projection='3d')
    
    colors = ['#4A90D9', '#E67E22', '#2ECC71', '#9B59B6', '#E74C3C']
    time_pts = np.linspace(0, t_max, n_steps)
    
    for i, flow in enumerate(m.flows):
        traj_i = flow.trajectory(t_max, n_steps)
        theta0 = [ang[0] for ang in traj_i]
        theta1 = [ang[1] if len(ang) > 1 else 0.0 for ang in traj_i]
        
        color = colors[i % len(colors)]
        lw = 2.5 if i in m.horn_gates else 1.5
        alpha = 0.9 if i in m.horn_gates else 0.6
        
        ax2.plot(time_pts, theta0, theta1, color=color, linewidth=lw, 
                alpha=alpha, label=f'Flow {i}' + (' ⊙' if i in m.horn_gates else ''))
    
    ax2.set_title("Phase Evolution: θ₀ vs θ₁ vs Time (All Flows)", fontsize=13)
    ax2.set_xlabel("Time"); ax2.set_ylabel("θ₀"); ax2.set_zlabel("θ₁")
    ax2.view_init(elev=30, azim=-60)
    ax2.legend(loc='upper right', fontsize=8, ncol=2)
    
    # Subplot 3: Relative phase differences - the braiding mechanism
    ax3 = fig.add_subplot(2, 2, 3, projection='3d')
    
    # Compute relative phases between coupled pairs
    pairs = [(c.i, c.j) for c in m.couplings]
    pair_colors = ['#FF6B35', '#9B59B6', '#1ABC9C', '#F39C12', '#2ECC71',
                   '#E74C3C', '#3498DB']
    
    for pidx, (i, j) in enumerate(pairs[:5]):
        traj_i = m.flows[i].trajectory(t_max, n_steps)
        traj_j = m.flows[j].trajectory(t_max, n_steps)
        
        rel_theta = [(traj_i[k][0] - traj_j[k][0]) % TAU for k in range(n_steps)]
        rel_phi = [(traj_i[k][1] if len(traj_i[k]) > 1 else 0.0 -
                    traj_j[k][1] if len(traj_j[k]) > 1 else 0.0) % TAU 
                   for k in range(n_steps)]
        
        # Simplify phi computation
        rel_phi = []
        for k in range(n_steps):
            phi_i = traj_i[k][1] if len(traj_i[k]) > 1 else 0.0
            phi_j = traj_j[k][1] if len(traj_j[k]) > 1 else 0.0
            rel_phi.append((phi_i - phi_j) % TAU)
        
        color = pair_colors[pidx % len(pair_colors)]
        ax3.plot(time_pts, rel_theta, rel_phi, color=color, linewidth=1.2,
                alpha=0.8, label=f'F{i}↔F{j}')
        
        # Mark crossing events (wrap through 0)
        for k in range(1, n_steps):
            if rel_theta[k] < PI and rel_theta[k-1] > PI:
                ax3.scatter([time_pts[k]], [rel_theta[k]], [rel_phi[k]],
                          color=color, s=30, alpha=0.7, marker='^')
    
    ax3.set_title("Relative Phase: θᵢ−θⱼ (Braiding Crossings Marked ∧)", fontsize=13)
    ax3.set_xlabel("Time"); ax3.set_ylabel("Δθ₀"); ax3.set_zlabel("Δθ₁")
    ax3.view_init(elev=20, azim=-30)
    ax3.legend(loc='upper right', fontsize=7, ncol=2)
    
    # Subplot 4: 3D braid invariant surface (Alexander vs Burau vs length)
    ax4 = fig.add_subplot(2, 2, 4, projection='3d')
    
    config_names = list(CONFIGURATIONS.keys())
    braid_lengths = []; alexanders = []; burau_traces = []; horn_counts = []
    
    for cfg_name in config_names:
        mx = create_multiplex(cfg_name)
        an = MultiplexAnalyzer(mx)
        rep = an.analyze(t_max=15.0, n_steps=400)
        braid_lengths.append(rep.braid_length)
        alexanders.append(abs(rep.alexander_invariant))
        burau_traces.append(abs(rep.burau_trace))
        horn_counts.append(rep.n_horn_gates)
    
    # Create scatter with color by horn count
    sc = ax4.scatter(braid_lengths, alexanders, burau_traces,
                    c=horn_counts, cmap='YlOrRd', s=150, alpha=0.8,
                    edgecolors='black', linewidth=1, zorder=10)
    
    # Label each point
    for i, name in enumerate(config_names):
        ax4.text(braid_lengths[i], alexanders[i], burau_traces[i],
                f" {name}", fontsize=9, fontweight='bold')
    
    # Connect points as trajectory through config space
    ax4.plot(braid_lengths, alexanders, burau_traces, 
            'gray', alpha=0.3, linewidth=1, linestyle='--')
    
    ax4.set_title("Invariant Space: All 6 Configurations\n(Braid Length × |Alexander| × |Burau Trace|)", 
                  fontsize=12)
    ax4.set_xlabel("Braid Length")
    ax4.set_ylabel("|Alexander Invariant|")
    ax4.set_zlabel("|Burau Trace|")
    ax4.view_init(elev=20, azim=120)
    
    cbar = fig.colorbar(sc, ax=ax4, shrink=0.6, pad=0.1)
    cbar.set_label("Horn Gates", fontsize=10)
    
    fig.suptitle("3D Phase Torus Analysis: T³ Trajectories, Relative Phases & Invariant Space",
                 fontsize=16, y=1.01)
    plt.tight_layout()
    path = OUTPUT_DIR / "fig4_3d_phase_torus.png"
    plt.savefig(str(path), dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ fig4_3d_phase_torus.png ({path.stat().st_size//1024} KB, 200 dpi)")

# ===========================================================================
# FIGURE 5: 3D Burau Spectral Manifold — Eigenvalue surfaces across q
# ===========================================================================
def fig5_burau_spectral_manifold():
    """3D spectral manifold: Burau eigenvalues as q varies along unit circle.
    
    For each configuration, compute the Burau representation matrix at q = e^{iφ}
    for φ ∈ [0, 2π], then plot all eigenvalues in the complex plane with φ as
    the third dimension. Creates a Riemann surface-like manifold showing
    how braiding topology varies with quantum parameter q.
    """
    configs = ["trinity", "hyperbolic_triple", "wild_braid"]
    
    fig = plt.figure(figsize=(18, 6))
    
    for idx, cfg_name in enumerate(configs):
        ax = fig.add_subplot(1, 3, idx+1, projection='3d')
        
        # Compute braid word ONCE per config
        mx = create_multiplex(cfg_name)
        mx.compute_braid_evolution(15.0, 400)
        braid = mx.braid_word.reduce()
        
        # Vary q along the unit circle
        phi_vals = np.linspace(0, 2*PI, 80)
        all_eigenvalues = []
        
        for phi in phi_vals:
            q = complex(math.cos(phi), math.sin(phi))
            burau_matrix = braid.to_burau_matrix(q)
            
            # Extract eigenvalues
            mat_size = len(burau_matrix)
            if mat_size <= 3:
                if mat_size == 2:
                    a, b = burau_matrix[0][0], burau_matrix[0][1]
                    c, d = burau_matrix[1][0], burau_matrix[1][1]
                    trace = a + d
                    det = a*d - b*c
                    disc = trace**2 - 4*det
                    sqrt_disc = cmath.sqrt(disc)
                    ev1 = (trace + sqrt_disc) / 2
                    ev2 = (trace - sqrt_disc) / 2
                    evals = [ev1, ev2]
                elif mat_size == 3:
                    mat = np.array([[complex(burau_matrix[i][j]) for j in range(3)] for i in range(3)])
                    evals_np = np.linalg.eigvals(mat)
                    evals = [complex(e) for e in evals_np]
                else:
                    evals = [burau_matrix[0][0]]
            else:
                mat = np.array([[complex(burau_matrix[i][j]) for j in range(mat_size)] for i in range(mat_size)])
                evals_np = np.linalg.eigvals(mat)
                evals = [complex(e) for e in evals_np]
            
            for ev in evals:
                all_eigenvalues.append((phi, ev))
        
        # Plot spectral manifold
        phi_plot = [p for p, ev in all_eigenvalues]
        re_plot = [ev.real for p, ev in all_eigenvalues]
        im_plot = [ev.imag for p, ev in all_eigenvalues]
        
        sc = ax.scatter(re_plot, im_plot, phi_plot, 
                       c=phi_plot, cmap='twilight', s=4, alpha=0.6)
        
        # Unit circle reference
        theta_circle = np.linspace(0, 2*PI, 100)
        ax.plot(np.cos(theta_circle), np.sin(theta_circle), 
               np.zeros_like(theta_circle), 'gray', alpha=0.2, 
               linewidth=0.8, linestyle='--', label='|q|=1')
        
        # Mark special points
        for special_phi, label, color in [
            (0, "q=1", '#E74C3C'),
            (PI/2, "q=i", '#2ECC71'),
            (PI, "q=-1", '#3498DB'),
            (3*PI/2, "q=-i", '#9B59B6'),
        ]:
            q = complex(math.cos(special_phi), math.sin(special_phi))
            spec_matrix = braid.to_burau_matrix(q)
            sz = len(spec_matrix)
            if sz <= 3 and sz == 2:
                a, b = spec_matrix[0][0], spec_matrix[0][1]
                c, d = spec_matrix[1][0], spec_matrix[1][1]
                tr = a + d; de = a*d - b*c
                di = tr**2 - 4*de
                s1 = (tr + cmath.sqrt(di))/2
                s2 = (tr - cmath.sqrt(di))/2
                for ev in [s1, s2]:
                    ax.scatter([ev.real], [ev.imag], [special_phi], 
                              color=color, s=60, marker='*', edgecolors='white',
                              linewidth=0.5, zorder=20)
            else:
                mat = np.array([[complex(spec_matrix[i][j]) for j in range(sz)] for i in range(sz)])
                for ev in np.linalg.eigvals(mat):
                    ax.scatter([ev.real], [ev.imag], [special_phi], 
                              color=color, s=60, marker='*', edgecolors='white',
                              linewidth=0.5, zorder=20)
        
        ax.set_title(f"{cfg_name.replace('_',' ').title()}\n"
                    f"(Braid length: {len(braid)})", fontsize=13)
        ax.set_xlabel("Re(λ)"); ax.set_ylabel("Im(λ)"); ax.set_zlabel("arg(q)")
        ax.view_init(elev=30, azim=60 + idx*40)
        ax.set_zticks([0, PI/2, PI, 3*PI/2, 2*PI])
        ax.set_zticklabels(['0', 'π/2', 'π', '3π/2', '2π'])
    
    fig.suptitle("3D Burau Spectral Manifold: Eigenvalues as q = e^{iφ} Varies\n"
                 "★ = Special points (q=1, i, -1, -i)",
                 fontsize=16, y=1.02)
    plt.tight_layout()
    path = OUTPUT_DIR / "fig5_3d_burau_spectral_manifold.png"
    plt.savefig(str(path), dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ fig5_3d_burau_spectral_manifold.png ({path.stat().st_size//1024} KB, 200 dpi)")
def fig6_multiplex_landscape():
    """3D landscape of all 6 multiplex configurations.
    
    Visualizes each configuration as a 3D bar chart showing:
    - Height: Braid length
    - Color: Number of horn gates (gold = more)
    - Width: Number of tori
    - Depth: Total flow dimension
    
    Plus a 3D topology graph showing the braiding network as a landscape.
    """
    config_names = list(CONFIGURATIONS.keys())
    
    fig = plt.figure(figsize=(16, 14))
    
    # Top panel: 3D bar chart
    ax1 = fig.add_subplot(2, 1, 1, projection='3d')
    
    metrics = []
    for cfg_name in config_names:
        m = create_multiplex(cfg_name)
        an = MultiplexAnalyzer(m)
        rep = an.analyze(t_max=15.0, n_steps=400)
        metrics.append({
            'n_tori': rep.n_tori,
            'braid_length': rep.braid_length,
            'horn_gates': rep.n_horn_gates,
            'total_dim': rep.total_dimension,
            'connectivity': rep.connectivity,
            'is_pure': rep.is_pure_braid,
            'burau': abs(rep.burau_trace),
            'alexander': abs(rep.alexander_invariant),
        })
    
    # 3D bar positions
    x_pos = np.arange(len(config_names))
    
    for i, (cfg_name, met) in enumerate(zip(config_names, metrics)):
        # Bar at (x, y=0) with height = braid_length
        dx = 0.6; dy = 0.6
        y_pos = 0
        dz = met['braid_length']
        
        # Color by horn count
        if met['horn_gates'] >= 2:
            color = '#FF6B35'
        elif met['horn_gates'] == 1:
            color = '#FFD700'
        else:
            # Gradient by braid length
            norm = met['braid_length'] / max(m['braid_length'] for m in metrics)
            color = plt.cm.Blues(0.3 + 0.6 * norm)
        
        # Draw the 3D bar using a cuboid
        xx = [x_pos[i]-dx/2, x_pos[i]+dx/2, x_pos[i]+dx/2, x_pos[i]-dx/2,
              x_pos[i]-dx/2, x_pos[i]+dx/2, x_pos[i]+dx/2, x_pos[i]-dx/2]
        yy = [y_pos-dy/2, y_pos-dy/2, y_pos+dy/2, y_pos+dy/2,
              y_pos-dy/2, y_pos-dy/2, y_pos+dy/2, y_pos+dy/2]
        zz = [0, 0, 0, 0, dz, dz, dz, dz]
        
        # Define the 6 faces of the cuboid
        faces = [
            [xx[0], xx[1], xx[2], xx[3]],  # bottom
            [xx[4], xx[5], xx[6], xx[7]],  # top
            [xx[0], xx[1], xx[5], xx[4]],  # front
            [xx[2], xx[3], xx[7], xx[6]],  # back
            [xx[1], xx[2], xx[6], xx[5]],  # right
            [xx[0], xx[3], xx[7], xx[4]],  # left
        ]
        y_face = [
            [yy[0], yy[1], yy[2], yy[3]],
            [yy[4], yy[5], yy[6], yy[7]],
            [yy[0], yy[1], yy[5], yy[4]],
            [yy[2], yy[3], yy[7], yy[6]],
            [yy[1], yy[2], yy[6], yy[5]],
            [yy[0], yy[3], yy[7], yy[4]],
        ]
        z_face = [
            [zz[0], zz[1], zz[2], zz[3]],
            [zz[4], zz[5], zz[6], zz[7]],
            [zz[0], zz[1], zz[5], zz[4]],
            [zz[2], zz[3], zz[7], zz[6]],
            [zz[1], zz[2], zz[6], zz[5]],
            [zz[0], zz[3], zz[7], zz[4]],
        ]
        
        ax1.bar3d(x_pos[i]-dx/2, y_pos-dy/2, 0, dx, dy, dz,
                 color=color, alpha=0.8, shade=True)
        
        # Label the top
        ax1.text(x_pos[i], y_pos, dz + 0.3, f"L={dz}", 
                ha='center', fontsize=9, fontweight='bold')
        
        # Horn gate annotation
        if met['horn_gates'] > 0:
            ax1.text(x_pos[i], y_pos, dz/2, f"{'⊙'*met['horn_gates']}", 
                    ha='center', fontsize=14, color='#FF4500', fontweight='bold')
    
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels([n.replace('_',' ').title() for n in config_names], 
                        fontsize=10, rotation=20)
    ax1.set_ylabel(""); ax1.set_zlabel("Braid Length")
    ax1.set_title("Multiplex Landscape: Braid Lengths by Configuration\n"
                 "(Bar height = braid length, ⊙ = horn gate, color = horn intensity)",
                 fontsize=14)
    ax1.view_init(elev=30, azim=-60)
    ax1.set_zlim(0, max(m['braid_length'] for m in metrics) * 1.2)
    
    # Bottom panel: 3D scatter of invariant relationships
    ax2 = fig.add_subplot(2, 1, 2, projection='3d')
    
    for i, (cfg_name, met) in enumerate(zip(config_names, metrics)):
        sizes = [20 + m['n_tori'] * 30 for m in metrics]
        
        # Size by number of tori, color by horn count
        sc = ax2.scatter(met['n_tori'], met['braid_length'], met['total_dim'],
                        s=met['total_dim']*80, c=met['horn_gates'], 
                        cmap='YlOrRd', vmin=0, vmax=2,
                        alpha=0.8, edgecolors='black', linewidth=1.5, zorder=10)
        
        ax2.text(met['n_tori'], met['braid_length'], met['total_dim'],
                f" {cfg_name[:4]}", fontsize=9, fontweight='bold')
    
    # Connect configurations by similarity (nearest-neighbor in invariant space)
    # Use connectivities and braid lengths as coordinates
    coords = np.array([[m['n_tori'], np.log(m['braid_length']+1), m['total_dim']] 
                       for m in metrics])
    from scipy.spatial import Delaunay
    try:
        tri = Delaunay(coords[:, :2])
        for simplex in tri.simplices:
            for i in range(3):
                if i+1 < len(simplex):
                    p1 = coords[simplex[i]]
                    p2 = coords[simplex[(i+1)%3]]
                    ax2.plot([p1[0], p2[0]], [p1[1], p2[1]], 
                            [p1[2], p2[2]], 'gray', alpha=0.15, linewidth=0.5)
    except Exception:
        pass  # Skip triangulation if it fails
    
    ax2.set_xlabel("Number of Tori")
    ax2.set_ylabel("log(Braid Length + 1)")
    ax2.set_zlabel("Total Flow Dimension")
    ax2.set_title("Invariant Topology: Configuration Similarity Map\n"
                 "(Size = total dimension, Color = horn gates)",
                 fontsize=14)
    ax2.view_init(elev=20, azim=45)
    
    cbar = fig.colorbar(sc, ax=ax2, shrink=0.6, pad=0.1)
    cbar.set_label("Horn Gates", fontsize=10)
    
    plt.tight_layout()
    path = OUTPUT_DIR / "fig6_3d_landscape.png"
    plt.savefig(str(path), dpi=DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ fig6_3d_landscape.png ({path.stat().st_size//1024} KB, 200 dpi)")

# ===========================================================================
# MAIN
# ===========================================================================
if __name__ == "__main__":
    import cmath  # needed by fig5
    import sys
    from scipy.spatial import Delaunay as _has_scipy
    # Note: scipy.spatial.Delaunay is optional; fig6 gracefully handles failure
    
    print("=" * 70)
    print("M3iosis 3D Visualization Suite")
    print("Generating 6 publication-quality 3D figures...")
    print("=" * 70)
    
    # Fix fig5 — patch to use direct braid computation
    # (already handled in the recompute loop)
    
    figures = [
        ("Fig 1: 3D Multiplex Brain", fig1_multiplex_brain),
        ("Fig 2: 3D Braid Strands", fig2_braid_strands),
        ("Fig 3: 3D Torus Geometry", fig3_torus_geometry),
        ("Fig 4: 3D Phase Torus", fig4_phase_torus),
        ("Fig 5: 3D Burau Spectral Manifold", fig5_burau_spectral_manifold),
        ("Fig 6: 3D Multiplex Landscape", fig6_multiplex_landscape),
    ]
    
    errors = []
    for name, func in figures:
        try:
            print(f"\nGenerating {name}...")
            func()
            print(f"  ✓ {name} complete")
        except Exception as e:
            import traceback
            errors.append((name, str(e), traceback.format_exc()))
            print(f"  ✗ {name} FAILED: {e}")
    
    print("\n" + "=" * 70)
    if errors:
        print(f"Completed with {len(errors)} error(s):")
        for name, err, tb in errors:
            print(f"  {name}: {err}")
            print(f"  Traceback:\n{tb[:300]}")
    else:
        print("All 6 figures generated successfully!")
    
    print(f"\nOutput directory: {OUTPUT_DIR}")
    for f in sorted(OUTPUT_DIR.glob("fig*_3d_*.png")):
        print(f"  {f.name}  ({f.stat().st_size//1024} KB)")
    print("=" * 70)
