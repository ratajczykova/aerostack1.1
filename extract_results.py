"""Extract the key results of the Round 2 Simcenter Nastran run (SOL 101).

Reads the solver input deck (.dat) and binary results (.op2) in ../solver,
prints a summary, writes results/summary.csv and draws top-view contour plots.

Units in the deck are mm / mN / kg, so stresses come out in mN/mm² (= kPa)
and are converted to MPa here.

Usage:
    pip install -r requirements.txt
    python scripts/extract_results.py            # summary + CSV
    python scripts/extract_results.py --plot     # also redraw the images
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from pyNastran.bdf.bdf import read_bdf
from pyNastran.bdf.mesh_utils.mass_properties import mass_properties
from pyNastran.op2.op2 import read_op2

ROOT = Path(__file__).resolve().parent
DECK = ROOT / "model_final_sim1-solution_1.dat"
OP2 = ROOT / "model_final_sim1-solution_1.op2"
OUT = ROOT

# Same allowable as the Round 1 Tech Trek: Al 6061-T6 yield 276 MPa / FoS 1.25.
# Change these if the Round 2 brief specifies something else.
YIELD_MPA = 276.0
FOS = 1.25


def main(plot: bool) -> None:
    bdf = read_bdf(str(DECK), xref=True, debug=None)
    op2 = read_op2(str(OP2), debug=None, build_dataframe=False)

    xyz = np.array([bdf.nodes[n].get_position() for n in sorted(bdf.nodes)])
    size = xyz.max(0) - xyz.min(0)
    mass, _, _ = mass_properties(bdf)

    # Applied load: sum of the reaction forces (mN -> N)
    reaction_n = op2.spc_forces[1].data[0, :, 2].sum() / 1000.0

    disp = op2.displacements[1]
    u = disp.data[0, :, :3]
    umag = np.linalg.norm(u, axis=1)

    st = op2.op2_results.stress.ctetra_stress[1]
    vm_mpa = st.data[0, :, -1] / 1000.0  # kPa -> MPa
    centroid = st.element_node[:, 1] == 0

    allowable = YIELD_MPA / FOS
    vm_max = vm_mpa.max()
    mos = allowable / vm_max - 1

    rows = [
        ("Model envelope X x Y x Z (mm)", " x ".join(f"{s:.0f}" for s in size)),
        ("Nodes", len(bdf.nodes)),
        ("CTETRA elements", len(bdf.elements)),
        ("Structural mass (kg)", f"{mass:.0f}"),
        ("Total applied load (N)", f"{reaction_n:.0f}"),
        ("Max displacement (mm)", f"{umag.max():.3f}"),
        ("Max von Mises, corner nodes (MPa)", f"{vm_max:.2f}"),
        ("Max von Mises, element centroids (MPa)", f"{vm_mpa[centroid].max():.2f}"),
        ("Allowable stress (MPa)", f"{allowable:.1f}"),
        ("Margin of Safety", f"{mos:.1f}"),
    ]
    width = max(len(k) for k, _ in rows)
    for k, v in rows:
        print(f"{k:<{width}}  {v}")

    OUT.mkdir(exist_ok=True)
    with open(OUT / "summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["quantity", "value"])
        w.writerows(rows)

    if plot:
        draw(bdf, disp, umag, st, vm_mpa, centroid)


def draw(bdf, disp, umag, st, vm_mpa, centroid) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    # One-hue sequential ramp, light (near zero) to dark (high)
    ramp = LinearSegmentedColormap.from_list(
        "blue", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
    )
    imgs = OUT
    imgs.mkdir(parents=True, exist_ok=True)

    nid = disp.node_gridtype[:, 0]
    pos = np.array([bdf.nodes[n].get_position() for n in nid])
    # Use the top-surface nodes only so the plan view is not blurred by depth
    top = pos[:, 2] > pos[:, 2].max() - 1.0
    _plan(plt, ramp, pos[top, 1] / 1000, pos[top, 0] / 1000, umag[top],
          "Displacement magnitude (mm), top surface",
          imgs / "displacement_top_view.png")

    eids = st.element_node[centroid, 0]
    cents = np.array([bdf.elements[e].Centroid() for e in eids])
    _plan(plt, ramp, cents[:, 1] / 1000, cents[:, 0] / 1000, vm_mpa[centroid],
          "Von Mises stress (MPa), element centroids",
          imgs / "vonmises_top_view.png")
    print(f"Images written to {imgs}")


def _plan(plt, cmap, x, y, val, title, path) -> None:
    fig, ax = plt.subplots(figsize=(11, 3.6), dpi=150)
    tc = ax.tricontourf(x, y, val, levels=14, cmap=cmap)
    cb = fig.colorbar(tc, ax=ax, pad=0.01)
    cb.outline.set_visible(False)
    ax.set_aspect("equal")
    ax.set_xlabel("Y (m)", color="#555")
    ax.set_ylabel("X (m)", color="#555")
    ax.set_title(title, loc="left", fontsize=11)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(colors="#555", length=0)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--plot", action="store_true", help="redraw the result images")
    main(p.parse_args().plot)
