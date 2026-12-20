# AeroStack 1.1

**Cargo deck design and structural analysis in Siemens Simcenter 3D**
Team DLInfinity · SIDC 2026 (Siemens) · Round 2

![Simcenter 3D](https://img.shields.io/badge/Simcenter%203D-2506-0e3d7e)
![Solver](https://img.shields.io/badge/Nastran-SOL%20101%20linear%20statics-1b64be)
![Python](https://img.shields.io/badge/Python-pyNastran-338ced)
![License](https://img.shields.io/badge/license-MIT-lightgrey)
![Award](https://img.shields.io/badge/SIDC%202026-Top%2010%20%C2%B7%20Highly%20Recommended-f5a623)

![Deck displacement under the full cargo load](displacement_top_view.png)

## Overview

<!-- Check this paragraph and adjust it to your own words. -->
AeroStack is our cargo deck concept for an aircraft hold. We laid out standard, long and wide pallets in
**balanced** and **unbalanced** arrangements in Siemens NX, then checked the deck structure with finite element
analysis in Simcenter 3D under a uniform cargo load of 3.26 kPa (about 330 kg per m²) over a 6.2 m × 24 m floor.

## Demo

[![AeroStack 1.1 demo video](https://img.youtube.com/vi/yrDwircrSoo/hqdefault.jpg)](https://youtu.be/yrDwircrSoo)

▶ [Watch the AeroStack demo on YouTube](https://youtu.be/yrDwircrSoo)

## Highlights

- 🏆 **Top 10 team at SIDC 2026** and awarded a **Highly Recommended** certificate
- **0.55 mm** maximum deflection of the deck under 484 kN of distributed cargo load
- **2.1 MPa** peak von Mises stress, far below the 220.8 MPa allowable for Al 6061-T6 with a 1.25 safety factor
- Solver converged in 314 iterations to 1e-8
- Results extracted and plotted with a Python script that reads the raw Nastran output, so every number here can be reproduced

## Gallery

| Balanced cargo | Unbalanced cargo | FEA model |
|---|---|---|
| ![](cargo_balanced_preview.jpg) | ![](cargo_unbalanced_preview.jpg) | ![](fea_model_preview.jpg) |

| Von Mises stress | Solver convergence |
|---|---|
| ![](vonmises_top_view.png) | ![](solver_convergence.png) |

## What this project shows

- 3D assembly modelling in **Siemens NX** (deck, pallets, cargo arrangements)
- Meshing, boundary conditions and loads in **Simcenter 3D**
- Linear static analysis with **Simcenter Nastran**
- Post-processing in **Python** (pyNastran, NumPy, Matplotlib) straight from the solver's binary results

## Simulation setup

| | |
|---|---|
| Solver | Simcenter Nastran 2506, SOL 101 linear statics, iterative solver |
| FEA model | Simplified solid deck, 6197 × 23975 × 150 mm |
| Material | Aluminium 6061: E = 68.98 GPa, ν = 0.33, ρ = 2711 kg/m³ |
| Mesh | 4220 CTETRA elements, 8787 nodes |
| Load | Uniform pressure 3.26 kPa on the top face (484 kN total) |
| Constraints | All 6 DOF fixed on the four outer edges |

## Results

| | Value |
|---|---|
| Max displacement | **0.554 mm** |
| Max von Mises stress | **2.12 MPa** |
| Allowable stress (Al 6061-T6, 276 MPa ÷ 1.25) | 220.8 MPa |
| Margin of Safety | +103 |
| Total applied load | 484 kN (3.26 kPa over 148.6 m²) |
| Solver convergence | 314 iterations to 1e-8 |

Peak stress sits along the long clamped edges and peak deflection at the middle of the deck, the expected pattern for a plate fixed on all four sides.

Margin of Safety = allowable ÷ max stress − 1 = 220.8 ÷ 2.12 − 1 ≈ +103.
The large margin points to the next step: a lighter ribbed or sandwich deck.

## Next steps
- Refine the mesh through the 150 mm thickness to confirm the peak stress
- Add self-weight and flight load factors as separate load cases
- Model the balanced and unbalanced cargo as local loads instead of a uniform pressure
- Remove mass using the stress margin

## Reproduce the numbers

```bash
git lfs install
pip install -r requirements.txt
python extract_results.py --plot
```

## Files

| File | Contents |
|---|---|
| `AeroStack_1.1.x_t` | AeroStack geometry (Parasolid) |
| `AeroStack 1.1 ... Cargo Exemple).prt` | Balanced and unbalanced cargo arrangements (NX) |
| `model_FINAL*.prt`, `.fem`, `.sim` | Simcenter 3D model |
| `model_final_sim1-solution_1.*` | Nastran input deck and results |
| `summary.csv`, `*.png`, `solution_monitor_graphs.html` | Results and plots |
| `extract_results.py` | Reproduces the numbers |

## Team

Built by team **DLInfinity** for SIDC 2026 (Siemens).
Simulations were run in Simcenter 3D Student Edition for educational purposes.
Code and write-up are released under the [MIT License](LICENSE); Siemens software and organizer-provided parts are not covered.
